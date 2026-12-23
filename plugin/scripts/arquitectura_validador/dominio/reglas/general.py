"""Reglas del RFC, la página de entrada y el modelo de datos (AQR-01 a AQR-04) y entidades del modelo."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import FrozenSet, Iterator, Mapping, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQR_01, AQR_02, AQR_03, AQR_04, ARREGLO_ARCHIVO_VACIO, ARREGLO_RFC_ESTADO, ARREGLO_RFC_FECHA,
    ARREGLO_SECCION_VACIA, ARREGLO_SIN_SECCION, ARREGLO_SIN_TABLA, CIMIENTOS, COLUMNA_COMO_SE_CUMPLE,
    COLUMNA_DECISION, COLUMNA_PARTE, COLUMNAS_CIMIENTOS, COLUMNAS_CONSTRUIDO, ESTADOS_RFC, MOTIVO_ARCHIVO_VACIO,
    MOTIVO_RFC_CAMPO, MOTIVO_SECCION_VACIA, MOTIVO_SIN_SECCION, MOTIVO_SIN_TABLA_EN_SECCION, PATRON_CITA_ADR,
    PATRON_ENLACE_AL_RFC, PATRON_ID_COMO_PALABRA, PATRON_NO_APLICA_SIN_RAZON, PATRON_SIN_DATOS, PREFIJOS_EN_RFC,
    SECCION_CIMIENTOS, SECCION_CONSTRUIDO, SECCION_ENTIDADES, SECCIONES_MODELO, SECCIONES_README, SECCIONES_RFC, SEPARADOR_COLUMNAS, SIN_RESULTADO,
    TABLAS_README, TABLAS_RFC,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import linea_de_campo, sin_codigo
from arquitectura_validador.dominio.tipos import DocumentoArq, IdPieza, NombreEntidad
from prd_validador.constantes import (
    CADENA_VACIA, CAMPO_ESTADO, CAMPO_FECHA, COLUMNA_ID, LINEA_INICIAL, SEPARADOR_LINEAS,
)
from prd_validador.dominio.markdown import (
    Tabla, es_fecha_valida, normalizar_comparacion, secciones_tituladas, subsecciones, tablas,
)
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, IdPrd, Linea, Seccion


@dataclass(frozen=True)
class Generales:
    readme: DocumentoArq
    rfc: DocumentoArq
    modelo: DocumentoArq
    seguridad: DocumentoArq
    contratos: DocumentoArq


def reglas_generales(
    generales: Generales, prd: Optional[Documento], ids_adr: FrozenSet[IdPieza]
) -> Tuple[ErrorArq, ...]:
    return (
        *_estructura(generales),
        *_requisitos_sin_nombrar(generales.rfc, prd),
        *_cimientos_sin_respuesta(generales.rfc),
        *_partes_sin_respaldo(generales.readme, ids_adr),
    )


def entidades_del_modelo(modelo: DocumentoArq) -> FrozenSet[NombreEntidad]:
    """Las `###` de Entidades; ninguna si el producto no guarda datos."""
    seccion = _seccion(modelo, SECCION_ENTIDADES)
    if seccion is None or modelo_sin_datos(modelo):
        return frozenset()
    return frozenset(NombreEntidad(entidad.titulo) for entidad in subsecciones(seccion))


def modelo_sin_datos(modelo: DocumentoArq) -> bool:
    """Entidades empieza por "No aplica: <razón>"."""
    seccion = _seccion(modelo, SECCION_ENTIDADES)
    cuerpo = seccion.cuerpo if seccion else ()
    primera = next((linea.texto.strip() for linea in cuerpo if linea.texto.strip()), CADENA_VACIA)
    return re.match(PATRON_SIN_DATOS, primera) is not None


def _estructura(generales: Generales) -> Tuple[ErrorArq, ...]:
    """AQR-01: secciones, tablas, encabezado del RFC y archivos libres."""
    con_secciones = (
        (generales.readme, SECCIONES_README, TABLAS_README),
        (generales.rfc, SECCIONES_RFC, TABLAS_RFC),
        (generales.modelo, SECCIONES_MODELO, ()),
    )
    return (
        *(e for doc, titulos, _ in con_secciones for e in _secciones_incompletas(doc, titulos)),
        *(e for doc, _, pedidas in con_secciones for e in _tablas_ausentes(doc, pedidas)),
        *_encabezado_del_rfc(generales.rfc),
        *_archivos_vacios((generales.seguridad, generales.contratos)),
    )


def _secciones(documento: DocumentoArq) -> Mapping[str, Seccion]:
    """Un `##` dentro de un bloque de código no abre una sección."""
    return secciones_tituladas(sin_codigo(documento.lineas))


def _seccion(documento: DocumentoArq, titulo: str) -> Optional[Seccion]:
    return _secciones(documento).get(normalizar_comparacion(titulo))


def _tabla(documento: DocumentoArq, titulo: str, columnas: Tuple[str, ...]) -> Optional[Tabla]:
    seccion = _seccion(documento, titulo)
    propias = tablas(seccion.cuerpo) if seccion else ()
    return next((tabla for tabla in propias if tabla.encabezados == columnas), None)


def _falta(documento: DocumentoArq, linea: int, motivo: str, arreglo: str) -> ErrorArq:
    return error_arq(documento.ruta, AQR_01, linea, motivo=motivo, arreglo=arreglo)


def _secciones_incompletas(documento: DocumentoArq, titulos: Sequence[str]) -> Iterator[ErrorArq]:
    escritas = _lineas_escritas(documento)
    for titulo in titulos:
        seccion = _seccion(documento, titulo)
        if seccion is None:
            yield _falta(
                documento, LINEA_INICIAL,
                MOTIVO_SIN_SECCION.format(seccion=titulo), ARREGLO_SIN_SECCION.format(seccion=titulo),
            )
        elif not _tiene_contenido(seccion.cuerpo, escritas):
            yield _falta(documento, seccion.linea, MOTIVO_SECCION_VACIA.format(seccion=titulo), ARREGLO_SECCION_VACIA)


def _lineas_escritas(documento: DocumentoArq) -> FrozenSet[int]:
    """Del texto original: una sección que solo lleva un diagrama tiene contenido."""
    return frozenset(linea.numero for linea in documento.lineas if linea.texto.strip())


def _tiene_contenido(cuerpo: Sequence[Linea], escritas: FrozenSet[int]) -> bool:
    return any(linea.numero in escritas for linea in cuerpo)


def _tablas_ausentes(documento: DocumentoArq, pedidas: Sequence[Tuple[str, Tuple[str, ...]]]) -> Iterator[ErrorArq]:
    """De una sección ausente o vacía ya se informó: aquí solo las que tienen contenido y no su tabla."""
    escritas = _lineas_escritas(documento)
    for titulo, columnas in pedidas:
        seccion = _seccion(documento, titulo)
        if seccion and _tiene_contenido(seccion.cuerpo, escritas) and _tabla(documento, titulo, columnas) is None:
            arreglo = ARREGLO_SIN_TABLA.format(columnas=SEPARADOR_COLUMNAS.join(columnas))
            yield _falta(documento, seccion.linea, MOTIVO_SIN_TABLA_EN_SECCION.format(seccion=titulo), arreglo)


def _encabezado_del_rfc(rfc: DocumentoArq) -> Iterator[ErrorArq]:
    revisiones = (
        (CAMPO_ESTADO, ESTADOS_RFC.__contains__, ARREGLO_RFC_ESTADO),
        (CAMPO_FECHA, es_fecha_valida, ARREGLO_RFC_FECHA),
    )
    return (
        _falta(rfc, linea_de_campo(rfc, campo), MOTIVO_RFC_CAMPO.format(campo=campo), arreglo)
        for campo, es_valido, arreglo in revisiones
        if not es_valido(rfc.campos.get(campo, CADENA_VACIA))
    )


def _archivos_vacios(documentos: Sequence[DocumentoArq]) -> Iterator[ErrorArq]:
    return (
        _falta(documento, LINEA_INICIAL, MOTIVO_ARCHIVO_VACIO, ARREGLO_ARCHIVO_VACIO)
        for documento in documentos
        if not _lineas_escritas(documento)
    )


def _requisitos_sin_nombrar(rfc: DocumentoArq, prd: Optional[Documento]) -> Iterator[ErrorArq]:
    texto = SEPARADOR_LINEAS.join(linea.texto for linea in sin_codigo(rfc.lineas))
    return (
        error_arq(rfc.ruta, AQR_02, LINEA_INICIAL, id=identificador)
        for identificador in _exigidos(prd)
        if not re.search(PATRON_ID_COMO_PALABRA.format(id=identificador), texto)
    )


def _exigidos(prd: Optional[Documento]) -> Sequence[str]:
    """Los NFR- y RES- del PRD, ordenados."""
    definidos = ids_definidos(prd) if prd else ()
    ids = ((identificador, IdPrd.desde_texto(identificador)) for identificador in definidos)
    return sorted(identificador for identificador, leido in ids if leido and leido.prefijo in PREFIJOS_EN_RFC)


def _cimientos_sin_respuesta(rfc: DocumentoArq) -> Iterator[ErrorArq]:
    tabla = _tabla(rfc, SECCION_CIMIENTOS, COLUMNAS_CIMIENTOS)
    if tabla is None:  # Ya es AQR-01.
        return
    filas = {fila.celdas[COLUMNA_ID]: fila for fila in tabla.filas}
    seccion = _seccion(rfc, SECCION_CIMIENTOS)
    for cimiento in CIMIENTOS:
        fila = filas.get(cimiento)
        if fila is None or not _responde(fila.celdas[COLUMNA_COMO_SE_CUMPLE]):
            yield error_arq(rfc.ruta, AQR_03, fila.linea if fila else seccion.linea, id=cimiento)


def _responde(celda: str) -> bool:
    return celda not in SIN_RESULTADO and not re.match(PATRON_NO_APLICA_SIN_RAZON, celda)


def _partes_sin_respaldo(readme: DocumentoArq, ids_adr: FrozenSet[IdPieza]) -> Iterator[ErrorArq]:
    tabla = _tabla(readme, SECCION_CONSTRUIDO, COLUMNAS_CONSTRUIDO)
    return (
        error_arq(readme.ruta, AQR_04, fila.linea, parte=fila.celdas[COLUMNA_PARTE])
        for fila in (tabla.filas if tabla else ())
        if not _respaldada(fila.celdas[COLUMNA_DECISION], ids_adr)
    )


def _respaldada(decision: str, ids_adr: FrozenSet[IdPieza]) -> bool:
    cita_un_adr = not ids_adr.isdisjoint(re.findall(PATRON_CITA_ADR, decision))
    return cita_un_adr or re.search(PATRON_ENLACE_AL_RFC, decision) is not None

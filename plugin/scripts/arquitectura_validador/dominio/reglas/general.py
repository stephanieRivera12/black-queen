"""Reglas del RFC, la página de entrada y el modelo de datos (AQR-01 a AQR-04) y entidades del modelo."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import FrozenSet, Iterator, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQR_01, AQR_02, AQR_03, AQR_04, ARREGLO_ARCHIVO_VACIO, ARREGLO_RFC_ESTADO, ARREGLO_RFC_FECHA,
    ARREGLO_SECCION_VACIA, ARREGLO_SIN_SECCION, ARREGLO_SIN_TABLA, ARREGLO_TABLA_SIN_FILAS, ARREGLO_TIPO_RESTRICCION,
    CIMIENTOS, COLUMNA_COMO_SE_CUMPLE, COLUMNA_DECISION, COLUMNA_PARTE, COLUMNA_TIPO, COLUMNAS_CIMIENTOS,
    COLUMNAS_CONSTRUIDO, COLUMNAS_RESTRICCIONES, ESTADOS_RFC, MOTIVO_ARCHIVO_VACIO, MOTIVO_RFC_CAMPO,
    MOTIVO_SECCION_VACIA, MOTIVO_SIN_SECCION, MOTIVO_SIN_TABLA_EN_SECCION, MOTIVO_TABLA_SIN_FILAS,
    MOTIVO_TIPO_RESTRICCION, PATRON_CITA_ADR, PATRON_ENLACE_A_ADR, PATRON_ENLACE_AL_RFC, PATRON_ID_COMO_PALABRA,
    PATRON_NO_APLICA_CON_RAZON, PATRON_SIN_RESPUESTA, PREFIJO_RESTRICCION, PREFIJOS_EN_RFC, SECCION_CIMIENTOS,
    SECCION_CONSTRUIDO, SECCION_ENTIDADES,
    SECCION_RESTRICCIONES, SECCIONES_MODELO, SECCIONES_README, SECCIONES_RFC, SEPARADOR_COLUMNAS, SEPARADOR_ESTADOS,
    TABLAS_README, TABLAS_RFC, TIPOS_RESTRICCION,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import linea_de_campo, seccion_de, sin_enfasis, tabla_de, tiene_contenido
from arquitectura_validador.dominio.tipos import DocumentoArq, IdPieza, NombreEntidad
from prd_validador.constantes import (
    CADENA_VACIA, CAMPO_ESTADO, CAMPO_FECHA, COLUMNA_ID, LINEA_INICIAL, SEPARADOR_LINEAS,
)
from prd_validador.dominio.markdown import es_fecha_valida, subsecciones
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, IdPrd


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
        *_estructura(generales, prd),
        *_requisitos_sin_nombrar(generales.rfc, prd),
        *_cimientos_sin_respuesta(generales.rfc),
        *_partes_sin_respaldo(generales.readme, ids_adr),
    )


def entidades_del_modelo(modelo: DocumentoArq) -> FrozenSet[NombreEntidad]:
    """Las `###` de Entidades; ninguna si el producto no guarda datos."""
    seccion = seccion_de(modelo, SECCION_ENTIDADES)
    if seccion is None or modelo_sin_datos(modelo):
        return frozenset()
    return frozenset(NombreEntidad(entidad.titulo) for entidad in subsecciones(seccion))


def modelo_sin_datos(modelo: DocumentoArq) -> bool:
    return _dice_no_aplica(modelo, SECCION_ENTIDADES)


def _dice_no_aplica(documento: DocumentoArq, titulo: str) -> bool:
    """La sección empieza por "No aplica: <razón>"."""
    seccion = seccion_de(documento, titulo)
    cuerpo = seccion.cuerpo if seccion else ()
    primera = next((linea.texto.strip() for linea in cuerpo if linea.texto.strip()), CADENA_VACIA)
    return re.match(PATRON_NO_APLICA_CON_RAZON, sin_enfasis(primera)) is not None


def _tablas_del_rfc(rfc: DocumentoArq, prd: Optional[Documento]) -> Tuple[Tuple[str, Tuple[str, ...]], ...]:
    """Sin ningún RES- en el PRD, Restricciones puede decir "No aplica" en lugar de su tabla."""
    sin_restricciones = not _exigidos(prd, (PREFIJO_RESTRICCION,)) and _dice_no_aplica(rfc, SECCION_RESTRICCIONES)
    exentas = (SECCION_RESTRICCIONES,) if sin_restricciones else ()
    return tuple((titulo, columnas) for titulo, columnas in TABLAS_RFC if titulo not in exentas)


def _estructura(generales: Generales, prd: Optional[Documento]) -> Tuple[ErrorArq, ...]:
    """AQR-01: secciones, tablas, encabezado del RFC y archivos libres."""
    con_secciones = (
        (generales.readme, SECCIONES_README, TABLAS_README),
        (generales.rfc, SECCIONES_RFC, _tablas_del_rfc(generales.rfc, prd)),
        (generales.modelo, SECCIONES_MODELO, ()),
    )
    return (
        *(e for doc, titulos, _ in con_secciones for e in _secciones_incompletas(doc, titulos)),
        *(e for doc, _, pedidas in con_secciones for e in _tablas_incompletas(doc, pedidas)),
        *_tipos_de_restriccion(generales.rfc),
        *_encabezado_del_rfc(generales.rfc),
        *_archivos_vacios((generales.seguridad, generales.contratos)),
    )


def _falta(documento: DocumentoArq, hallazgo: Hallazgo) -> ErrorArq:
    linea, motivo, arreglo = hallazgo
    return error_arq(documento.ruta, AQR_01, linea, motivo=motivo, arreglo=arreglo)


def _secciones_incompletas(documento: DocumentoArq, titulos: Sequence[str]) -> Iterator[ErrorArq]:
    for titulo in titulos:
        seccion = seccion_de(documento, titulo)
        if seccion is None:
            motivo = MOTIVO_SIN_SECCION.format(seccion=titulo)
            yield _falta(documento, (LINEA_INICIAL, motivo, ARREGLO_SIN_SECCION.format(seccion=titulo)))
        elif not tiene_contenido(documento, seccion):
            motivo = MOTIVO_SECCION_VACIA.format(seccion=titulo)
            yield _falta(documento, (seccion.linea, motivo, ARREGLO_SECCION_VACIA))


def _tablas_incompletas(documento: DocumentoArq, pedidas: Sequence[Tuple[str, Tuple[str, ...]]]) -> Iterator[ErrorArq]:
    """De una sección ausente o vacía ya se informó: aquí, las escritas sin su tabla o sin filas."""
    for titulo, columnas in pedidas:
        seccion = seccion_de(documento, titulo)
        if seccion is None or not tiene_contenido(documento, seccion):
            continue
        tabla = tabla_de(documento, titulo, columnas)
        if tabla is None:
            arreglo = ARREGLO_SIN_TABLA.format(columnas=SEPARADOR_COLUMNAS.join(columnas))
            yield _falta(documento, (seccion.linea, MOTIVO_SIN_TABLA_EN_SECCION.format(seccion=titulo), arreglo))
        elif not tabla.filas:
            motivo = MOTIVO_TABLA_SIN_FILAS.format(seccion=titulo)
            yield _falta(documento, (seccion.linea, motivo, ARREGLO_TABLA_SIN_FILAS))


def _tipos_de_restriccion(rfc: DocumentoArq) -> Iterator[ErrorArq]:
    tabla = tabla_de(rfc, SECCION_RESTRICCIONES, COLUMNAS_RESTRICCIONES)
    arreglo = ARREGLO_TIPO_RESTRICCION.format(permitidos=SEPARADOR_ESTADOS.join(TIPOS_RESTRICCION))
    return (
        _falta(rfc, (fila.linea, MOTIVO_TIPO_RESTRICCION.format(valor=fila.celdas[COLUMNA_TIPO]), arreglo))
        for fila in (tabla.filas if tabla else ())
        if sin_enfasis(fila.celdas[COLUMNA_TIPO]) not in TIPOS_RESTRICCION
    )


def _encabezado_del_rfc(rfc: DocumentoArq) -> Iterator[ErrorArq]:
    revisiones = (
        (CAMPO_ESTADO, ESTADOS_RFC.__contains__, ARREGLO_RFC_ESTADO),
        (CAMPO_FECHA, es_fecha_valida, ARREGLO_RFC_FECHA),
    )
    return (
        _falta(rfc, (linea_de_campo(rfc, campo), MOTIVO_RFC_CAMPO.format(campo=campo), arreglo))
        for campo, es_valido, arreglo in revisiones
        if not es_valido(rfc.campos.get(campo, CADENA_VACIA))
    )


def _archivos_vacios(documentos: Sequence[DocumentoArq]) -> Iterator[ErrorArq]:
    return (
        _falta(documento, (LINEA_INICIAL, MOTIVO_ARCHIVO_VACIO, ARREGLO_ARCHIVO_VACIO))
        for documento in documentos
        if not documento.escritas
    )


def _requisitos_sin_nombrar(rfc: DocumentoArq, prd: Optional[Documento]) -> Iterator[ErrorArq]:
    texto = sin_enfasis(SEPARADOR_LINEAS.join(linea.texto for linea in rfc.visibles))
    return (
        error_arq(rfc.ruta, AQR_02, LINEA_INICIAL, id=identificador)
        for identificador in _exigidos(prd, PREFIJOS_EN_RFC)
        if not re.search(PATRON_ID_COMO_PALABRA.format(id=identificador), texto)
    )


def _exigidos(prd: Optional[Documento], prefijos: Tuple[str, ...]) -> Sequence[str]:
    """Los ids del PRD con esos prefijos, ordenados."""
    definidos = ids_definidos(prd) if prd else ()
    ids = ((identificador, IdPrd.desde_texto(identificador)) for identificador in definidos)
    return sorted(identificador for identificador, leido in ids if leido and leido.prefijo in prefijos)


def _cimientos_sin_respuesta(rfc: DocumentoArq) -> Iterator[ErrorArq]:
    tabla = tabla_de(rfc, SECCION_CIMIENTOS, COLUMNAS_CIMIENTOS)
    if tabla is None or not tabla.filas:  # Ya es AQR-01.
        return
    filas = {sin_enfasis(fila.celdas[COLUMNA_ID]): fila for fila in tabla.filas}
    seccion = seccion_de(rfc, SECCION_CIMIENTOS)
    for cimiento in CIMIENTOS:
        fila = filas.get(cimiento)
        if fila is None or not _responde(fila.celdas[COLUMNA_COMO_SE_CUMPLE]):
            yield error_arq(rfc.ruta, AQR_03, fila.linea if fila else seccion.linea, id=cimiento)


def _responde(celda: str) -> bool:
    return re.match(PATRON_SIN_RESPUESTA, sin_enfasis(celda)) is None


def _partes_sin_respaldo(readme: DocumentoArq, ids_adr: FrozenSet[IdPieza]) -> Iterator[ErrorArq]:
    tabla = tabla_de(readme, SECCION_CONSTRUIDO, COLUMNAS_CONSTRUIDO)
    return (
        error_arq(readme.ruta, AQR_04, fila.linea, parte=fila.celdas[COLUMNA_PARTE])
        for fila in (tabla.filas if tabla else ())
        if not _respaldada(fila.celdas[COLUMNA_DECISION], ids_adr)
    )


def _respaldada(decision: str, ids_adr: FrozenSet[IdPieza]) -> bool:
    """Nombra un ADR que existe, en el texto o en el destino del enlace, o enlaza el RFC."""
    nombrados = (*re.findall(PATRON_CITA_ADR, sin_enfasis(decision)), *re.findall(PATRON_ENLACE_A_ADR, decision))
    return not ids_adr.isdisjoint(nombrados) or re.search(PATRON_ENLACE_AL_RFC, decision) is not None

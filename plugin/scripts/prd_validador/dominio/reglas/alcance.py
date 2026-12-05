from __future__ import annotations

from typing import Iterable, Optional, Tuple

from prd_validador.constantes import (
    AFECTA_APETITO, ALC_01, ALC_02, APE_01, APE_02, CADENA_VACIA, COLUMNA_ID, COLUMNA_POR_QUE,
    ETIQUETA_APETITO, ETIQUETAS_RECORTE, NUMERO_SECCION_ALCANCE, NUMERO_SECCION_SUPUESTOS,
    REC_01, SEPARADOR_APETITO, SEPARADOR_LISTA, SEPARADOR_VERSION_REDUCIDA, SIN_NO_OBJETIVOS,
    SUBSECCION_DENTRO, SUBSECCION_NO_OBJETIVOS, SUBSECCION_RECORTE, VALOR_SIN_DEFINIR,
)
from prd_validador.dominio.markdown import (
    FilaTabla, error, es_subseccion, normalizar_comparacion, subsecciones_de_seccion,
    tablas_de_ids, texto_de_vineta, valor_de_etiqueta, vinetas,
)
from prd_validador.dominio.reglas.supuestos import afectados
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Linea, Modo, Regla, Seccion


def _subseccion(doc: Documento, titulo: str) -> Optional[Seccion]:
    subsecciones = subsecciones_de_seccion(doc, NUMERO_SECCION_ALCANCE) or ()
    return next((s for s in subsecciones if es_subseccion(s, titulo)), None)


def _vinetas_de(subseccion: Optional[Seccion]) -> Tuple[Linea, ...]:
    return () if subseccion is None else vinetas(subseccion.cuerpo)


def capacidades_dentro(doc: Documento) -> Tuple[str, ...]:
    """Una capacidad por viñeta de "Dentro de la primera versión"."""
    return tuple(texto_de_vineta(v) for v in _vinetas_de(_subseccion(doc, SUBSECCION_DENTRO)))


def regla_lista_dentro(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None or capacidades_dentro(doc):
        return ()
    return (error(ALC_01, seccion.linea),)


def _no_objetivos(doc: Documento) -> Tuple[FilaTabla, ...]:
    subseccion = _subseccion(doc, SUBSECCION_NO_OBJETIVOS)
    if subseccion is None:
        return ()
    return tuple(fila for tabla in tablas_de_ids(subseccion.cuerpo) for fila in tabla.filas)


def regla_no_objetivos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None:
        return ()
    filas = _no_objetivos(doc)
    if not filas:
        return (error(ALC_02, seccion.linea, id=SIN_NO_OBJETIVOS),)
    return tuple(
        error(ALC_02, fila.linea, id=fila.celdas[COLUMNA_ID])
        for fila in filas
        if not fila.celdas.get(COLUMNA_POR_QUE, CADENA_VACIA)
    )


def _apetito(doc: Documento) -> Optional[Tuple[Linea, str]]:
    seccion = doc.secciones[NUMERO_SECCION_ALCANCE]
    valores = ((l, valor_de_etiqueta(l, ETIQUETA_APETITO)) for l in seccion.cuerpo)
    return next(((l, v) for l, v in valores if v is not None), None)


def regla_apetito_presente(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None or _apetito(doc) is not None:
        return ()
    return (error(APE_01, seccion.linea),)


def _esta_sin_definir(valor: str) -> bool:
    plazo = valor.split(SEPARADOR_APETITO)[0]
    return normalizar_comparacion(plazo) == VALOR_SIN_DEFINIR


def _apetito_cubierto(doc: Documento) -> bool:
    return any(AFECTA_APETITO in lista for lista in afectados(doc).values())


def regla_apetito_sin_definir_con_supuesto(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if NUMERO_SECCION_ALCANCE not in doc.secciones or NUMERO_SECCION_SUPUESTOS not in doc.secciones:
        return ()
    apetito = _apetito(doc)
    if apetito is None or not _esta_sin_definir(apetito[1]) or _apetito_cubierto(doc):
        return ()
    return (error(APE_02, apetito[0].numero),)


def _capacidades_nombradas(valor: str) -> Tuple[str, ...]:
    """Lo que sigue a `→` describe la versión reducida, no es una capacidad."""
    elementos = (e.split(SEPARADOR_VERSION_REDUCIDA)[0] for e in valor.split(SEPARADOR_LISTA))
    return tuple(e.strip() for e in elementos if e.strip())


def regla_recorte_nombra_capacidades_dentro(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    conocidas = {normalizar_comparacion(c) for c in capacidades_dentro(doc)}
    if not conocidas:
        return ()
    return tuple(
        error(REC_01, vineta.numero, capacidad=capacidad)
        for vineta in _vinetas_de(_subseccion(doc, SUBSECCION_RECORTE))
        for etiqueta in ETIQUETAS_RECORTE
        for valor in [valor_de_etiqueta(vineta, etiqueta)]
        if valor is not None
        for capacidad in _capacidades_nombradas(valor)
        if normalizar_comparacion(capacidad) not in conocidas
    )


REGLAS_ALCANCE: Tuple[Regla, ...] = (
    regla_lista_dentro,
    regla_no_objetivos,
    regla_apetito_presente,
    regla_apetito_sin_definir_con_supuesto,
    regla_recorte_nombra_capacidades_dentro,
)

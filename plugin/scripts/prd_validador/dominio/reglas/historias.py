from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Optional, Tuple

from prd_validador.constantes import (
    HIS_01, HIS_02, HIS_03, HIS_04, HIS_05, HIS_06, HIS_07, MIN_CRITERIOS_P1,
    NUMERO_SECCION_HISTORIAS, NUMERO_SECCION_OBJETIVOS, NUMERO_SECCION_SEGMENTOS,
    PATRON_COMO_QUIERO_PARA, PATRON_CRITERIO, PATRON_TITULO_HISTORIA, PATRON_TRAZA_HISTORIA,
    PREFIJO_HISTORIA, PRIMERA_LINEA, PRIORIDAD_ALTA,
)
from prd_validador.dominio.markdown import error, subsecciones_de_seccion, vinetas
from prd_validador.dominio.reglas.ids import etiqueta_de_subseccion, ids_con_prefijo
from prd_validador.dominio.reglas.objetivos import objetivos_definidos
from prd_validador.dominio.reglas.segmentos import segmentos_definidos
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Linea, Modo, Regla, Seccion


@dataclass(frozen=True)
class Traza:
    segmento: str
    objetivo: str


def _historias(doc: Documento) -> Tuple[Seccion, ...]:
    """Cada `###` de la sección 6 es una historia, aunque su título esté mal formado."""
    return subsecciones_de_seccion(doc, NUMERO_SECCION_HISTORIAS) or ()


def historias_definidas(doc: Documento) -> Tuple[str, ...]:
    """Solo las historias de la sección 6 cuyo ID es US-NNN bien formado."""
    return ids_con_prefijo(_historias(doc), PREFIJO_HISTORIA)


def _linea_fuente(doc: Documento, historia: Seccion) -> Linea:
    """La línea `### …` completa de la historia: las líneas se numeran desde 1."""
    return doc.lineas[historia.linea - PRIMERA_LINEA]


def _titulo_coincidente(doc: Documento, historia: Seccion) -> Optional["re.Match[str]"]:
    # La sección guarda el título sin `### `; el patrón del spec describe la línea completa.
    return re.match(PATRON_TITULO_HISTORIA, _linea_fuente(doc, historia).texto.rstrip())


def _prioridad(doc: Documento, historia: Seccion) -> Optional[str]:
    coincidencia = _titulo_coincidente(doc, historia)
    return coincidencia.group(2) if coincidencia else None


def _traza(historia: Seccion) -> Optional[Traza]:
    coincidencias = (re.match(PATRON_TRAZA_HISTORIA, linea.texto.strip()) for linea in historia.cuerpo)
    primera = next((coincidencia for coincidencia in coincidencias if coincidencia), None)
    return Traza(primera.group(1), primera.group(2)) if primera else None


def _trazas(doc: Documento) -> Tuple[Traza, ...]:
    return tuple(traza for traza in (_traza(historia) for historia in _historias(doc)) if traza is not None)


def _criterios(historia: Seccion) -> Tuple[Linea, ...]:
    return vinetas(historia.cuerpo)


def _traza_es_valida(doc: Documento, historia: Seccion) -> bool:
    traza = _traza(historia)
    if traza is None:
        return False
    # Como en OBJ-02: si la sección referida falta, SEC-01 ya lo reporta y no se juzga el ID.
    segmento_existe = (
        NUMERO_SECCION_SEGMENTOS not in doc.secciones or traza.segmento in segmentos_definidos(doc)
    )
    objetivo_existe = (
        NUMERO_SECCION_OBJETIVOS not in doc.secciones or traza.objetivo in objetivos_definidos(doc)
    )
    return segmento_existe and objetivo_existe


def regla_titulo_de_la_historia(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(HIS_01, historia.linea, titulo=historia.titulo)
        for historia in _historias(doc)
        if _titulo_coincidente(doc, historia) is None
    )


def regla_como_quiero_para(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(HIS_02, historia.linea, historia=etiqueta_de_subseccion(historia))
        for historia in _historias(doc)
        if not any(re.match(PATRON_COMO_QUIERO_PARA, linea.texto.strip()) for linea in historia.cuerpo)
    )


def regla_traza_de_la_historia(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(HIS_03, historia.linea, historia=etiqueta_de_subseccion(historia))
        for historia in _historias(doc)
        if not _traza_es_valida(doc, historia)
    )


def regla_cobertura_de_historias(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_HISTORIAS)
    if seccion is None:
        return ()
    trazas = _trazas(doc)
    segmentos_cubiertos = {traza.segmento for traza in trazas}
    objetivos_cubiertos = {traza.objetivo for traza in trazas}
    sin_historia = tuple(
        segmento for segmento in segmentos_definidos(doc) if segmento not in segmentos_cubiertos
    ) + tuple(
        objetivo for objetivo in objetivos_definidos(doc) if objetivo not in objetivos_cubiertos
    )
    return tuple(error(HIS_04, seccion.linea, id=identificador) for identificador in sin_historia)


def regla_hay_una_p1(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_HISTORIAS)
    if seccion is None or any(_prioridad(doc, historia) == PRIORIDAD_ALTA for historia in _historias(doc)):
        return ()
    return (error(HIS_05, seccion.linea),)


def regla_formato_de_criterios(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(HIS_06, criterio.numero, criterio=criterio.texto.strip())
        for historia in _historias(doc)
        for criterio in _criterios(historia)
        if not re.match(PATRON_CRITERIO, criterio.texto.strip())
    )


def regla_criterios_de_la_p1(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(HIS_07, historia.linea, historia=etiqueta_de_subseccion(historia),
              cantidad=len(_criterios(historia)))
        for historia in _historias(doc)
        if _prioridad(doc, historia) == PRIORIDAD_ALTA and len(_criterios(historia)) < MIN_CRITERIOS_P1
    )


REGLAS_HISTORIAS: Tuple[Regla, ...] = (
    regla_titulo_de_la_historia,
    regla_como_quiero_para,
    regla_traza_de_la_historia,
    regla_cobertura_de_historias,
    regla_hay_una_p1,
    regla_formato_de_criterios,
    regla_criterios_de_la_p1,
)

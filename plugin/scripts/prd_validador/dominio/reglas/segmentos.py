from __future__ import annotations

import re
from typing import Iterable, Optional, Sequence, Tuple

from prd_validador.constantes import (
    ETIQUETA_PROPUESTA_VALOR, NUMERO_SECCION_SEGMENTOS, PARTES_SEGMENTO,
    PATRON_ETIQUETA_NEGRITA, PREFIJO_SEGMENTO, RANGO_SEGMENTOS, SEG_01, SEG_02, SEG_03,
)
from prd_validador.dominio.markdown import error, subsecciones
from prd_validador.dominio.reglas.ids import es_id_bien_formado, id_del_titulo
from prd_validador.dominio.tipos import Documento, ErrorValidacion, IdPrd, Linea, Modo, Regla, Seccion


def _subsecciones_de_la_seccion_3(doc: Documento) -> Optional[Tuple[Seccion, ...]]:
    """Cada `###` de la sección 3 es un segmento, aunque su ID esté mal formado (lo reporta IDS-01)."""
    seccion = doc.secciones.get(NUMERO_SECCION_SEGMENTOS)
    return None if seccion is None else subsecciones(seccion)


def segmentos_definidos(doc: Documento) -> Tuple[str, ...]:
    """Solo los segmentos de la sección 3 cuyo ID es SEG-NNN bien formado."""
    ids = (id_del_titulo(s) for s in (_subsecciones_de_la_seccion_3(doc) or ()))
    return tuple(dict.fromkeys(
        id_ for id_ in ids
        if id_ is not None and es_id_bien_formado(id_)
        and IdPrd.desde_texto(id_).prefijo == PREFIJO_SEGMENTO
    ))


def _etiqueta(segmento: Seccion) -> str:
    return id_del_titulo(segmento) or segmento.titulo


def _tiene_etiqueta(cuerpo: Sequence[Linea], etiqueta: str) -> bool:
    patron = PATRON_ETIQUETA_NEGRITA.format(etiqueta=re.escape(etiqueta))
    return any(re.match(patron, l.texto) for l in cuerpo)


def regla_cantidad_de_segmentos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    segmentos = _subsecciones_de_la_seccion_3(doc)
    if segmentos is None:
        return ()
    minimo, maximo = RANGO_SEGMENTOS
    if minimo <= len(segmentos) <= maximo:
        return ()
    return (error(SEG_01, doc.secciones[NUMERO_SECCION_SEGMENTOS].linea, cantidad=len(segmentos)),)


def regla_partes_del_segmento(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEG_02, segmento.linea, segmento=_etiqueta(segmento), parte=parte)
        for segmento in (_subsecciones_de_la_seccion_3(doc) or ())
        for parte in PARTES_SEGMENTO
        if not _tiene_etiqueta(segmento.cuerpo, parte)
    )


def regla_propuesta_de_valor(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEG_03, segmento.linea, segmento=_etiqueta(segmento))
        for segmento in (_subsecciones_de_la_seccion_3(doc) or ())
        if not _tiene_etiqueta(segmento.cuerpo, ETIQUETA_PROPUESTA_VALOR)
    )


REGLAS_SEGMENTOS: Tuple[Regla, ...] = (
    regla_cantidad_de_segmentos,
    regla_partes_del_segmento,
    regla_propuesta_de_valor,
)

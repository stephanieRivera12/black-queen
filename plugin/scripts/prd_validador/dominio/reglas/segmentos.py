from __future__ import annotations

import re
from typing import Iterable, Optional, Sequence, Tuple

from prd_validador.constantes import (
    ETIQUETA_PROPUESTA_VALOR, NUMERO_SECCION_SEGMENTOS, PARTES_SEGMENTO,
    PATRON_ETIQUETA_NEGRITA, PREFIJO_SEGMENTO, RANGO_SEGMENTOS, SEG_01, SEG_02, SEG_03,
)
from prd_validador.dominio.markdown import error, subsecciones_de_seccion
from prd_validador.dominio.reglas.ids import etiqueta_de_subseccion, ids_con_prefijo
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Linea, Modo, Regla, Seccion


def _subsecciones_de_la_seccion_3(doc: Documento) -> Optional[Tuple[Seccion, ...]]:
    """Cada `###` de la sección 3 es un segmento, aunque su ID esté mal formado (lo reporta IDS-01)."""
    return subsecciones_de_seccion(doc, NUMERO_SECCION_SEGMENTOS)


def segmentos_definidos(doc: Documento) -> Tuple[str, ...]:
    """Solo los segmentos de la sección 3 cuyo ID es SEG-NNN bien formado."""
    return ids_con_prefijo(_subsecciones_de_la_seccion_3(doc) or (), PREFIJO_SEGMENTO)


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
        error(SEG_02, segmento.linea, segmento=etiqueta_de_subseccion(segmento), parte=parte)
        for segmento in (_subsecciones_de_la_seccion_3(doc) or ())
        for parte in PARTES_SEGMENTO
        if not _tiene_etiqueta(segmento.cuerpo, parte)
    )


def regla_propuesta_de_valor(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEG_03, segmento.linea, segmento=etiqueta_de_subseccion(segmento))
        for segmento in (_subsecciones_de_la_seccion_3(doc) or ())
        if not _tiene_etiqueta(segmento.cuerpo, ETIQUETA_PROPUESTA_VALOR)
    )


REGLAS_SEGMENTOS: Tuple[Regla, ...] = (
    regla_cantidad_de_segmentos,
    regla_partes_del_segmento,
    regla_propuesta_de_valor,
)

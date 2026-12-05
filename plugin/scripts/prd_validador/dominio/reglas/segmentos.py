from __future__ import annotations

import re
from typing import Iterable, Optional, Sequence, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, ETIQUETA_PROPUESTA_VALOR, NUMERO_SECCION_SEGMENTOS, PARTES_SEGMENTO,
    PATRON_ETIQUETA_NEGRITA, PREFIJO_SEGMENTO, RANGO_SEGMENTOS, SEG_01, SEG_02, SEG_03,
)
from prd_validador.dominio.markdown import error, subsecciones
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, ErrorValidacion, IdPrd, Linea, Modo, Regla, Seccion


def _segmentos(doc: Documento) -> Optional[Tuple[Seccion, ...]]:
    seccion = doc.secciones.get(NUMERO_SECCION_SEGMENTOS)
    return None if seccion is None else subsecciones(seccion)


def segmentos_definidos(doc: Documento) -> Tuple[str, ...]:
    definidos = ids_definidos(doc)
    nombres = (_nombre(s) for s in (_segmentos(doc) or ()))
    return tuple(
        n for n in nombres
        if n in definidos and IdPrd.desde_texto(n).prefijo == PREFIJO_SEGMENTO
    )


def _nombre(segmento: Seccion) -> str:
    palabras = segmento.titulo.split()
    return palabras[0] if palabras else CADENA_VACIA


def _tiene_etiqueta(cuerpo: Sequence[Linea], etiqueta: str) -> bool:
    patron = PATRON_ETIQUETA_NEGRITA.format(etiqueta=re.escape(etiqueta))
    return any(re.match(patron, l.texto) for l in cuerpo)


def regla_cantidad_de_segmentos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    segmentos = _segmentos(doc)
    if segmentos is None:
        return ()
    minimo, maximo = RANGO_SEGMENTOS
    if minimo <= len(segmentos) <= maximo:
        return ()
    return (error(SEG_01, doc.secciones[NUMERO_SECCION_SEGMENTOS].linea, cantidad=len(segmentos)),)


def regla_partes_del_segmento(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEG_02, segmento.linea, segmento=_nombre(segmento), parte=parte)
        for segmento in (_segmentos(doc) or ())
        for parte in PARTES_SEGMENTO
        if not _tiene_etiqueta(segmento.cuerpo, parte)
    )


def regla_propuesta_de_valor(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEG_03, segmento.linea, segmento=_nombre(segmento))
        for segmento in (_segmentos(doc) or ())
        if not _tiene_etiqueta(segmento.cuerpo, ETIQUETA_PROPUESTA_VALOR)
    )


REGLAS_SEGMENTOS: Tuple[Regla, ...] = (
    regla_cantidad_de_segmentos,
    regla_partes_del_segmento,
    regla_propuesta_de_valor,
)

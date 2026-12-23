"""Comentarios HTML y código en línea de un texto, en tiempo lineal.

El código en línea se cierra con tantas ` como abrió y no pasa de su párrafo; un comentario sí. Gana el que
empieza antes, y lo que queda dentro de él no abre nada."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterator, Match, Optional, Sequence, Tuple

from arquitectura_validador.constantes import LARGO_APERTURA_COMENTARIO, PATRON_MARCA_DE_TRAMO
from prd_validador.constantes import CADENA_VACIA, SEPARADOR_LINEAS


@dataclass(frozen=True)
class _Tramo:
    inicio: int
    fin: int
    es_codigo: bool


def sin_tramos_de_texto(texto: str, de_codigo: bool) -> str:
    """El texto sin los comentarios, o sin el código en línea, conservando sus saltos de línea."""
    piezas, copiado = [], 0
    for tramo in _tramos(texto):
        if tramo.es_codigo is de_codigo:
            saltos = SEPARADOR_LINEAS * texto.count(SEPARADOR_LINEAS, tramo.inicio, tramo.fin)
            piezas += (texto[copiado:tramo.inicio], saltos)
            copiado = tramo.fin
    return CADENA_VACIA.join((*piezas, texto[copiado:]))


def _tramos(texto: str) -> Iterator[_Tramo]:
    """Los que no quedan dentro de otro anterior, en orden."""
    hasta = 0
    for tramo in _posibles(tuple(re.finditer(PATRON_MARCA_DE_TRAMO, texto))):
        if tramo.inicio >= hasta:
            yield tramo
            hasta = tramo.fin


def _posibles(marcas: Sequence[Match[str]]) -> Sequence[_Tramo]:
    """El tramo que abriría cada marca. Se recorre al revés para tener a mano su cierre más cercano."""
    posibles, finales, comillas, fin_de_parrafo = [], (), {}, None
    for marca in reversed(marcas):
        if marca.group("comillas"):
            largo = len(marca.group())
            posibles += _codigo(marca, comillas.get(largo), fin_de_parrafo)
            comillas[largo] = marca
        elif marca.group("abre"):
            posibles += _comentario(marca, finales)
        elif marca.group("cierra"):
            # Con dos basta: antes del fin de una apertura solo cabe un `-->`.
            finales = (marca, *finales[:1])
        else:
            fin_de_parrafo = marca.start()
    return posibles[::-1]


def _comentario(apertura: Match[str], finales: Sequence[Match[str]]) -> Tuple[_Tramo, ...]:
    desde = apertura.start() + LARGO_APERTURA_COMENTARIO
    cierre = next((final for final in finales if final.start() >= desde), None)
    return () if cierre is None else (_Tramo(apertura.start(), cierre.end(), False),)


def _codigo(apertura: Match[str], cierre: Optional[Match[str]], fin_de_parrafo: Optional[int]) -> Tuple[_Tramo, ...]:
    if cierre is None or (fin_de_parrafo is not None and fin_de_parrafo < cierre.start()):
        return ()
    return (_Tramo(apertura.start(), cierre.end(), True),)

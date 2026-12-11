"""Reglas UXE-02 y UXE-04 sobre la fuente que nombra entrada.md."""
from __future__ import annotations

import re
from itertools import accumulate
from typing import Callable, Optional, Tuple

from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.tipos import Documento, ErrorValidacion
from ux_validador.constantes import (
    ARREGLO_FUENTE_FUERA, ARREGLO_FUENTE_INEXISTENTE, BARRA, CARACTER_BARRA_INVERTIDA, MOTIVO_FUENTE_FUERA,
    MOTIVO_FUENTE_INEXISTENTE, PASO_PROFUNDIDAD, PRIMERA_LINEA_ARCHIVO, PATRON_RUTA_CON_UNIDAD, SEGMENTO_PADRE, SEGMENTOS_NEUTROS, SEPARADOR_RUTA, UXE_02, UXE_04,
)
from ux_validador.dominio.cobertura import Entrada
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.tipos import TipoEntrada

ExisteFuente = Callable[[str], bool]


def reglas_entrada(
    entrada: Entrada, prd: Optional[Documento], existe: ExisteFuente
) -> Tuple[ErrorValidacion, ...]:
    """`existe` recibe la fuente relativa al proyecto: el dominio nunca toca el disco."""
    if entrada.tipo is not TipoEntrada.PRD or not entrada.fuente:
        return ()
    errores_de_ruta = _errores_de_ruta(entrada.fuente, entrada.linea_fuente, existe)
    return errores_de_ruta or _sin_historias(entrada.fuente, prd)


def _paso(segmento: str) -> int:
    return -PASO_PROFUNDIDAD if segmento == SEGMENTO_PADRE else PASO_PROFUNDIDAD


def _sale_del_proyecto(fuente: str) -> bool:
    """Pliega los segmentos a mano: sin os.path, para que dé lo mismo en cualquier sistema."""
    unificada = fuente.replace(CARACTER_BARRA_INVERTIDA, BARRA)
    if unificada.startswith(BARRA) or re.match(PATRON_RUTA_CON_UNIDAD, unificada):
        return True
    segmentos = tuple(s for s in unificada.split(SEPARADOR_RUTA) if s not in SEGMENTOS_NEUTROS)
    profundidades = tuple(accumulate(map(_paso, segmentos)))
    return not segmentos or min(profundidades) < 0


def _errores_de_ruta(fuente: str, linea: int, existe: ExisteFuente) -> Tuple[ErrorValidacion, ...]:
    if _sale_del_proyecto(fuente):
        return (error_ux(
            UXE_02, linea, motivo=MOTIVO_FUENTE_FUERA.format(fuente=fuente), arreglo=ARREGLO_FUENTE_FUERA,
        ),)
    if not existe(fuente):
        return (error_ux(
            UXE_02, linea,
            motivo=MOTIVO_FUENTE_INEXISTENTE.format(fuente=fuente), arreglo=ARREGLO_FUENTE_INEXISTENTE,
        ),)
    return ()


def _sin_historias(fuente: str, prd: Optional[Documento]) -> Tuple[ErrorValidacion, ...]:
    if prd is not None and not historias_definidas(prd):
        return (error_ux(UXE_04, PRIMERA_LINEA_ARCHIVO, fuente=fuente),)
    return ()

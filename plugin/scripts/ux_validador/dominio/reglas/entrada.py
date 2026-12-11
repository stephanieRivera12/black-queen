"""Reglas UXE-02 y UXE-04 sobre la fuente que nombra entrada.md."""
from __future__ import annotations

import os
import re
from typing import Callable, Optional, Tuple

from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.tipos import Documento, ErrorValidacion
from ux_validador.constantes import (
    ARREGLO_FUENTE_FUERA, ARREGLO_FUENTE_INEXISTENTE, BARRA, CARACTER_BARRA_INVERTIDA, MOTIVO_FUENTE_FUERA,
    MOTIVO_FUENTE_INEXISTENTE, PATRON_RUTA_CON_UNIDAD, PRIMERA_LINEA_ARCHIVO, SEGMENTO_PADRE, UXE_02, UXE_04,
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
    errores_de_ruta = _errores_de_ruta(entrada.fuente, existe)
    return errores_de_ruta or _sin_historias(entrada.fuente, prd)


def _sale_del_proyecto(fuente: str) -> bool:
    normal = os.path.normpath(fuente.replace(CARACTER_BARRA_INVERTIDA, BARRA))
    es_absoluta = normal.startswith(BARRA) or bool(re.match(PATRON_RUTA_CON_UNIDAD, normal))
    escapa = normal == SEGMENTO_PADRE or normal.startswith(SEGMENTO_PADRE + BARRA)
    return es_absoluta or escapa


def _errores_de_ruta(fuente: str, existe: ExisteFuente) -> Tuple[ErrorValidacion, ...]:
    if _sale_del_proyecto(fuente):
        return (error_ux(
            UXE_02, PRIMERA_LINEA_ARCHIVO, motivo=MOTIVO_FUENTE_FUERA.format(fuente=fuente), arreglo=ARREGLO_FUENTE_FUERA,
        ),)
    if not existe(fuente):
        return (error_ux(
            UXE_02, PRIMERA_LINEA_ARCHIVO,
            motivo=MOTIVO_FUENTE_INEXISTENTE.format(fuente=fuente), arreglo=ARREGLO_FUENTE_INEXISTENTE,
        ),)
    return ()


def _sin_historias(fuente: str, prd: Optional[Documento]) -> Tuple[ErrorValidacion, ...]:
    if prd is not None and not historias_definidas(prd):
        return (error_ux(UXE_04, PRIMERA_LINEA_ARCHIVO, fuente=fuente),)
    return ()

"""Reglas UXP-07 y UXP-08: cada historia tiene pantalla y cada data-cubre nombra IDs que existen."""
from __future__ import annotations

from itertools import chain
from typing import FrozenSet, Iterable, Sequence, Tuple

from prd_validador.dominio.tipos import ErrorValidacion
from ux_validador.constantes import (
    ARREGLO_CUBRE_DESCONOCIDO, ARREGLO_PANTALLA_SIN_CUBRE, MOTIVO_CUBRE_DESCONOCIDO, MOTIVO_PANTALLA_SIN_CUBRE,
    PRIMERA_LINEA_ARCHIVO, UXP_07, UXP_08,
)
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.html import Pagina
from ux_validador.dominio.tipos import IdCobertura


def reglas_cobertura(
    pantallas: Sequence[Pagina], aceptados: FrozenSet[IdCobertura], obligatorios: FrozenSet[IdCobertura]
) -> Tuple[ErrorValidacion, ...]:
    return (
        *_pantallas_sin_cubre(pantallas),
        *_ids_desconocidos(pantallas, aceptados),
        *_sin_pantalla(pantallas, aceptados, obligatorios),
    )


def _nombre(pantalla: Pagina) -> str:
    return pantalla.ruta.name


def _pantallas_sin_cubre(pantallas: Sequence[Pagina]) -> Iterable[ErrorValidacion]:
    return (
        error_ux(
            UXP_08, PRIMERA_LINEA_ARCHIVO,
            motivo=MOTIVO_PANTALLA_SIN_CUBRE.format(pantalla=_nombre(pantalla)), arreglo=ARREGLO_PANTALLA_SIN_CUBRE,
        )
        for pantalla in pantallas if not pantalla.cubre
    )


def _ids_de(pantalla: Pagina) -> Tuple[str, ...]:
    return pantalla.cubre or ()


def _errores_de_ids(pantalla: Pagina, aceptados: FrozenSet[IdCobertura]) -> Tuple[ErrorValidacion, ...]:
    return tuple(
        error_ux(
            UXP_08, PRIMERA_LINEA_ARCHIVO,
            motivo=MOTIVO_CUBRE_DESCONOCIDO.format(pantalla=_nombre(pantalla), id=identificador),
            arreglo=ARREGLO_CUBRE_DESCONOCIDO,
        )
        for identificador in _ids_de(pantalla) if identificador not in aceptados
    )


def _ids_desconocidos(pantallas: Sequence[Pagina], aceptados: FrozenSet[IdCobertura]) -> Iterable[ErrorValidacion]:
    return chain.from_iterable(_errores_de_ids(pantalla, aceptados) for pantalla in pantallas)


def ids_cubiertos(pantallas: Sequence[Pagina], aceptados: FrozenSet[IdCobertura]) -> FrozenSet[str]:
    """Solo un ID válido cuenta como cobertura: `us-001` no cubre US-001."""
    return frozenset(chain.from_iterable(_ids_de(pantalla) for pantalla in pantallas)) & aceptados


def _sin_pantalla(
    pantallas: Sequence[Pagina], aceptados: FrozenSet[IdCobertura], obligatorios: FrozenSet[IdCobertura]
) -> Iterable[ErrorValidacion]:
    cubiertos = ids_cubiertos(pantallas, aceptados)
    return (error_ux(UXP_07, PRIMERA_LINEA_ARCHIVO, id=identificador) for identificador in sorted(obligatorios - cubiertos))

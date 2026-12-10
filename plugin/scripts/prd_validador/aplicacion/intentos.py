"""Conteo puro de intentos de una puerta: sin E/S, sin entorno, sin reloj."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from prd_validador.constantes import (
    CADENA_VACIA, FALLOS_INICIALES, INCREMENTO_FALLO, MAX_INTENTOS_PUERTA, SEPARADOR_LINEAS,
)


@dataclass(frozen=True)
class Intento:
    bloquear: bool
    mensaje: str
    fallos: int
    errores_restantes: Tuple[str, ...]


INTENTO_VALIDO = Intento(False, CADENA_VACIA, FALLOS_INICIALES, ())


def contar_intento(fallos_previos: int, lineas_error: Tuple[str, ...]) -> Intento:
    if not lineas_error:
        return INTENTO_VALIDO
    fallos = fallos_previos + INCREMENTO_FALLO
    quedan_intentos = fallos < MAX_INTENTOS_PUERTA
    if quedan_intentos:
        return Intento(True, SEPARADOR_LINEAS.join(lineas_error), fallos, ())
    return Intento(False, CADENA_VACIA, fallos, lineas_error)

from __future__ import annotations

from prd_validador.dominio.tipos import CodigoError, ErrorValidacion
from ux_validador.constantes import MENSAJES_UX


def error_ux(codigo: str, linea: int, **campos: object) -> ErrorValidacion:
    mensaje, arreglo = MENSAJES_UX[codigo]
    return ErrorValidacion(CodigoError(codigo), linea, mensaje.format(**campos), arreglo.format(**campos))

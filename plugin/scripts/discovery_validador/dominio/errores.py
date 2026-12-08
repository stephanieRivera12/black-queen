from __future__ import annotations

from discovery_validador.constantes import MENSAJES_DISCOVERY
from prd_validador.dominio.tipos import CodigoError, ErrorValidacion


def error_discovery(codigo: str, linea: int, **campos: object) -> ErrorValidacion:
    mensaje, arreglo = MENSAJES_DISCOVERY[codigo]
    return ErrorValidacion(CodigoError(codigo), linea, mensaje.format(**campos), arreglo.format(**campos))

"""Un error de arquitectura: el archivo donde está y el error de validación."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from arquitectura_validador.constantes import MENSAJES_ARQUITECTURA
from prd_validador.dominio.tipos import CodigoError, ErrorValidacion


@dataclass(frozen=True)
class ErrorArq:
    ruta: Path
    error: ErrorValidacion


def error_arq(ruta: Path, codigo: str, linea: int, **campos: object) -> ErrorArq:
    mensaje, arreglo = MENSAJES_ARQUITECTURA[codigo]
    return ErrorArq(
        ruta, ErrorValidacion(CodigoError(codigo), linea, mensaje.format(**campos), arreglo.format(**campos))
    )

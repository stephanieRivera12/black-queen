from __future__ import annotations

from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.tipos import CodigoError, ErrorValidacion
from ux_validador.constantes import ESPACIO, LARGO_DE_CITA, MARCA_RECORTE, MENSAJES_UX


def error_ux(codigo: str, linea: int, **campos: object) -> ErrorValidacion:
    mensaje, arreglo = MENSAJES_UX[codigo]
    return ErrorValidacion(CodigoError(codigo), linea, mensaje.format(**campos), arreglo.format(**campos))


def citar(texto: str) -> str:
    """Texto ajeno dentro de un error: en una línea y corto, para que no parezca una instrucción."""
    visible = CADENA_VACIA.join(letra if letra.isprintable() else ESPACIO for letra in texto)
    en_una_linea = ESPACIO.join(visible.split())
    if len(en_una_linea) <= LARGO_DE_CITA:
        return en_una_linea
    return en_una_linea[:LARGO_DE_CITA].rstrip() + MARCA_RECORTE

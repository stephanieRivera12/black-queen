from __future__ import annotations

import re
import unicodedata
from typing import Optional, Sequence
from urllib.parse import unquote_plus

from discovery_validador.constantes import (
    ESPACIO, FORMA_SIN_TILDES, MAX_RONDAS_DECODIFICACION, PATRON_NO_ALFANUMERICO,
)


def normalizar_busqueda(texto: str) -> str:
    """Forma común para comparar: URL decodificada, sin tildes, sin mayúsculas ni separadores."""
    descompuesto = unicodedata.normalize(FORMA_SIN_TILDES, _decodificar(texto))
    sin_marcas = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(PATRON_NO_ALFANUMERICO, ESPACIO, sin_marcas.casefold()).strip()


def _decodificar(texto: str) -> str:
    """Decodifica la URL hasta que deja de cambiar (cierra `%2520`), con tope de rondas."""
    for _ in range(MAX_RONDAS_DECODIFICACION):
        decodificado = unquote_plus(texto)
        if decodificado == texto:
            break
        texto = decodificado
    return texto


def prohibido_presente(texto: str, prohibidos: Sequence[str]) -> Optional[str]:
    """Primer término prohibido que aparece como palabras completas en `texto`."""
    acolchado = _acolchar(normalizar_busqueda(texto))
    return next((p for p in prohibidos if _aparece(normalizar_busqueda(p), acolchado)), None)


def _aparece(termino_normalizado: str, acolchado: str) -> bool:
    return bool(termino_normalizado) and _acolchar(termino_normalizado) in acolchado


def _acolchar(normalizado: str) -> str:
    return ESPACIO + normalizado + ESPACIO

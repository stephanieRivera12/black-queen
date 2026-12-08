from __future__ import annotations

import re
import unicodedata
from typing import Optional, Sequence
from urllib.parse import unquote_plus

from discovery_validador.constantes import ESPACIO, FORMA_SIN_TILDES, PATRON_NO_ALFANUMERICO


def normalizar_busqueda(texto: str) -> str:
    """Forma común para comparar: URL decodificada, sin tildes, sin mayúsculas ni separadores."""
    descompuesto = unicodedata.normalize(FORMA_SIN_TILDES, unquote_plus(texto))
    sin_marcas = "".join(c for c in descompuesto if not unicodedata.combining(c))
    return re.sub(PATRON_NO_ALFANUMERICO, ESPACIO, sin_marcas.casefold()).strip()


def prohibido_presente(texto: str, prohibidos: Sequence[str]) -> Optional[str]:
    """Primer término prohibido que aparece como palabras completas en `texto`."""
    acolchado = _acolchar(normalizar_busqueda(texto))
    return next((p for p in prohibidos if _aparece(normalizar_busqueda(p), acolchado)), None)


def _aparece(termino_normalizado: str, acolchado: str) -> bool:
    return bool(termino_normalizado) and _acolchar(termino_normalizado) in acolchado


def _acolchar(normalizado: str) -> str:
    return ESPACIO + normalizado + ESPACIO

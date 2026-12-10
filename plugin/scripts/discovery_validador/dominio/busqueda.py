from __future__ import annotations

import re
import unicodedata
from typing import Optional, Sequence
from urllib.parse import unquote_plus

from discovery_validador.constantes import (
    CADENA_VACIA, ESPACIO, FORMA_SIN_TILDES, LARGO_MINIMO_FORMA_COMPACTA, MAX_RONDAS_DECODIFICACION,
    PATRON_NO_ALFANUMERICO,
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
    """Primer término prohibido que aparece en `texto`, como palabras completas o en forma compacta."""
    normalizado = normalizar_busqueda(texto)
    acolchado = _acolchar(normalizado)
    compacto = _compactar(normalizado)
    return next(
        (p for p in prohibidos if _aparece(normalizar_busqueda(p), acolchado, compacto)), None
    )


def _aparece(termino_normalizado: str, acolchado: str, compacto: str) -> bool:
    if not termino_normalizado:
        return False
    forma_compacta = _compactar(termino_normalizado)
    compacta_aplica = len(forma_compacta) >= LARGO_MINIMO_FORMA_COMPACTA and forma_compacta in compacto
    return _acolchar(termino_normalizado) in acolchado or compacta_aplica


def _compactar(normalizado: str) -> str:
    """Sin separadores: atrapa un término partido (`Taller Ya`, `T.a.l.l.e.r`) o pegado (`LosOlivos`)."""
    return normalizado.replace(ESPACIO, CADENA_VACIA)


def _acolchar(normalizado: str) -> str:
    return ESPACIO + normalizado + ESPACIO

from __future__ import annotations

from pathlib import Path

from prd_validador.constantes import CODIFICACION
from ux_validador.adaptadores.carpeta_ux import confinar
from ux_validador.constantes import SEPARADOR_LF, ARCHIVO_TOKENS
from ux_validador.dominio.tipos import CarpetaUx


class EscritorTokensEnCarpeta:
    """Escribe tokens.css solo dentro de la carpeta de UX: un enlace que sale de ella no se sigue."""

    def __init__(self, proyecto: Path, carpeta: CarpetaUx) -> None:
        self._raiz = (proyecto.resolve() / carpeta).resolve()

    def escribir(self, texto: str) -> None:
        ruta = confinar(self._raiz, ARCHIVO_TOKENS)
        if ruta is not None:
            ruta.write_text(texto, encoding=CODIFICACION, newline=SEPARADOR_LF)

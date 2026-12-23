from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Protocol, Tuple

from ux_validador.dominio.tipos import FaseUx


class LectorCarpetaUx(Protocol):
    """Lee la carpeta de UX; todas las rutas son relativas a ella."""

    def texto(self, relativa: Path) -> str:
        """Devuelve el texto o lanza ArchivoIlegible."""

    def existe(self, relativa: Path) -> bool:
        """Dice si el archivo existe dentro de la carpeta."""

    def paginas(self) -> Tuple[Path, ...]:
        """Devuelve los HTML de prototipo/, ordenados."""


class EscritorTokens(Protocol):
    def escribir(self, texto: str) -> None:
        """Escribe tokens.css en la carpeta de UX."""


# El texto del PRD; None si no existe o sale del proyecto. Lanza ArchivoIlegible si existe y no se puede leer.
LeerPrd = Callable[[str], Optional[str]]


@dataclass(frozen=True)
class LecturaUx:
    """Lo que hace falta para leer una carpeta de UX y el PRD que nombra su entrada."""
    lector: LectorCarpetaUx
    leer_prd: LeerPrd
    fase: FaseUx = FaseUx.PROTOTIPO

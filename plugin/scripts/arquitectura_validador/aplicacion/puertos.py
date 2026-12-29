from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Protocol, Tuple


class LectorArquitectura(Protocol):
    """Lee la carpeta de arquitectura; todas las rutas son relativas a ella y las listas, ordenadas."""

    def texto(self, relativa: Path) -> str:
        """Devuelve el texto o lanza ArchivoIlegible."""

    def existe(self, relativa: Path) -> bool:
        """Dice si la ruta existe dentro de la carpeta."""

    def adrs(self) -> Tuple[Path, ...]:
        """Devuelve los .md de adr/."""

    def fichas(self) -> Tuple[Path, ...]:
        """Devuelve las ficha.md de funcionalidades/."""

    def documentos(self) -> Tuple[Path, ...]:
        """Devuelve todos los .md."""


class ProyectoLegible(Protocol):
    """Lo único que se mira fuera de la carpeta: el PRD y la carpeta de UX que nombra entrada.md."""

    def prd(self, fuente: str) -> Optional[str]:
        """El texto del PRD; None si no existe o sale del proyecto. Lanza ArchivoIlegible si no se puede leer."""

    def entrada_ux(self, carpeta: str) -> Optional[str]:
        """El texto de entrada.md de esa carpeta de UX; None si no se puede leer o sale del proyecto."""

    def existe(self, relativa: str) -> bool:
        """Dice si la ruta existe dentro del proyecto."""

    def es_carpeta(self, relativa: str) -> bool:
        """Dice si es una carpeta dentro del proyecto."""


@dataclass(frozen=True)
class LecturaArq:
    lector: LectorArquitectura
    proyecto: ProyectoLegible

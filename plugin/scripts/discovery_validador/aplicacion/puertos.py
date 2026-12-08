from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Optional, Protocol

from discovery_validador.dominio.tipos import Terminos


class FuenteTerminos(Protocol):
    def leer(self, ruta: Path) -> Optional[Terminos]:
        """Devuelve los términos o None si faltan, están corruptos o no son listas de textos."""


class Reloj(Protocol):
    def hoy(self) -> date:
        """Devuelve la fecha de hoy."""

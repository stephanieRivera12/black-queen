from __future__ import annotations

from typing import Protocol

from prd_validador.constantes import FORMATO_MOTIVO_TAMANO
from prd_validador.dominio.tipos import RutaPrd


class ArchivoIlegible(Exception):
    def __init__(self, motivo: str) -> None:
        super().__init__(motivo)
        self.motivo = motivo


class ArchivoDemasiadoGrande(ArchivoIlegible):
    def __init__(self, tamano: int, maximo: int) -> None:
        super().__init__(FORMATO_MOTIVO_TAMANO.format(tamano=tamano, maximo=maximo))
        self.tamano = tamano
        self.maximo = maximo


class FuenteTexto(Protocol):
    def leer(self, ruta: RutaPrd) -> str:
        """Devuelve el texto del archivo o lanza ArchivoIlegible."""

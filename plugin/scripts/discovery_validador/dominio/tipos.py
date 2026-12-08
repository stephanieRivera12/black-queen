from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import NewType, Optional, Tuple

from discovery_validador.constantes import (
    AGENTE_COMPETENCIA, AGENTE_MERCADO, AGENTE_QUEJAS, ARCHIVO_COMPETENCIA, ARCHIVO_MERCADO,
    ARCHIVO_QUEJAS, COLUMNAS_COMPETENCIA, COLUMNAS_MERCADO, COLUMNAS_QUEJAS, PREFIJO_COMPETENCIA,
    PREFIJO_MERCADO, PREFIJO_QUEJAS, SEPARADOR_AGENTE,
)

RutaHallazgos = NewType("RutaHallazgos", Path)


class Investigador(Enum):
    MERCADO = (AGENTE_MERCADO, ARCHIVO_MERCADO, PREFIJO_MERCADO, COLUMNAS_MERCADO)
    QUEJAS = (AGENTE_QUEJAS, ARCHIVO_QUEJAS, PREFIJO_QUEJAS, COLUMNAS_QUEJAS)
    COMPETENCIA = (AGENTE_COMPETENCIA, ARCHIVO_COMPETENCIA, PREFIJO_COMPETENCIA, COLUMNAS_COMPETENCIA)

    @property
    def agente(self) -> str:
        return self.value[0]

    @property
    def archivo(self) -> str:
        return self.value[1]

    @property
    def prefijo(self) -> str:
        return self.value[2]

    @property
    def columnas(self) -> Tuple[str, ...]:
        return self.value[3]

    @classmethod
    def desde_agente(cls, tipo_agente: str) -> Optional["Investigador"]:
        """Acepta el nombre con espacio de nombres del plugin (`black-queen:<agente>`)."""
        nombre = tipo_agente.rsplit(SEPARADOR_AGENTE, 1)[-1]
        return next((inv for inv in cls if inv.agente == nombre), None)

    @classmethod
    def desde_archivo(cls, nombre: str) -> Optional["Investigador"]:
        return next((inv for inv in cls if inv.archivo == nombre), None)


@dataclass(frozen=True)
class Terminos:
    categoria: Tuple[str, ...]
    prohibidos: Tuple[str, ...]

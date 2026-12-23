"""Tipos del dominio de arquitectura: documentos, bloques de código y estados."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import FrozenSet, Mapping, NewType, Tuple

from arquitectura_validador.constantes import (
    ADR_ACEPTADO, ADR_EN_PRUEBA, ADR_PROPUESTO, ADR_REEMPLAZADO, DECISION_DECIDIDA, DECISION_DESCARTADA,
    DECISION_PENDIENTE, FASE_COMPLETA, FASE_FUNCIONALIDAD, FASE_GENERAL,
)
from prd_validador.dominio.tipos import Linea, Seccion

CarpetaArquitectura = NewType("CarpetaArquitectura", Path)
NombreEntidad = NewType("NombreEntidad", str)
IdPieza = NewType("IdPieza", str)


class FaseArquitectura(Enum):
    """Qué parte de la carpeta ya debe existir."""
    GENERAL = FASE_GENERAL
    FUNCIONALIDAD = FASE_FUNCIONALIDAD
    COMPLETA = FASE_COMPLETA


class EstadoAdr(Enum):
    PROPUESTO = ADR_PROPUESTO
    EN_PRUEBA = ADR_EN_PRUEBA
    ACEPTADO = ADR_ACEPTADO
    REEMPLAZADO = ADR_REEMPLAZADO


class EstadoDecision(Enum):
    PENDIENTE = DECISION_PENDIENTE
    DECIDIDA = DECISION_DECIDIDA
    DESCARTADA = DECISION_DESCARTADA


@dataclass(frozen=True)
class DocumentoArq:
    ruta: Path
    campos: Mapping[str, str]
    # Clave: título normalizado con `normalizar_comparacion`.
    secciones: Mapping[str, Seccion]
    lineas: Tuple[Linea, ...]
    # Las líneas sin código ni comentarios HTML, con su numeración.
    visibles: Tuple[Linea, ...]
    # Números de las líneas que son contenido: ni en blanco, ni título, ni comentario.
    escritas: FrozenSet[int]


@dataclass(frozen=True)
class BloqueCodigo:
    lenguaje: str
    lineas: Tuple[Linea, ...]
    linea: int
    cerrado: bool


@dataclass(frozen=True)
class BloqueMermaid:
    tipo: str
    lineas: Tuple[Linea, ...]
    linea: int
    cerrado: bool

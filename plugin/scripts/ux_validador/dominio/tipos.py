"""Tipos del dominio de UX: entrada, proyecto y lectura de DESIGN.md."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Mapping, NewType, Tuple

from prd_validador.dominio.markdown import FilaTabla
from prd_validador.dominio.tipos import Linea
from ux_validador.constantes import (
    FASE_PROTOTIPO, FASE_SISTEMA, PROYECTO_EXISTENTE, PROYECTO_NUEVO, TIPO_ENTRADA_PRD, TIPO_ENTRADA_SPEC, TIPO_ENTRADA_TAREA,
)

IdCobertura = NewType("IdCobertura", str)
CarpetaUx = NewType("CarpetaUx", Path)
IdLista = NewType("IdLista", str)


class TipoEntrada(Enum):
    PRD = TIPO_ENTRADA_PRD
    SPEC = TIPO_ENTRADA_SPEC
    TAREA = TIPO_ENTRADA_TAREA


class FaseUx(Enum):
    """Qué parte de la carpeta ya debe existir: solo el sistema o también el prototipo."""
    SISTEMA = FASE_SISTEMA
    PROTOTIPO = FASE_PROTOTIPO


class TipoProyecto(Enum):
    NUEVO = PROYECTO_NUEVO
    EXISTENTE = PROYECTO_EXISTENTE


@dataclass(frozen=True)
class Token:
    nombre: str
    valor: str
    variable: str
    linea: int


@dataclass(frozen=True)
class EscalaTipografica:
    rol: str
    tamano: str
    interlineado: str
    espaciado: str
    variable: str
    linea: int


@dataclass(frozen=True)
class Componente:
    nombre: str
    nuevo: bool
    propiedades: Mapping[str, str]
    linea: int


@dataclass(frozen=True)
class Familia:
    nombre: str
    substitute: str
    linea: int


@dataclass(frozen=True)
class Diseno:
    estado: str
    secciones: Mapping[str, Tuple[Linea, ...]]
    tokens: Mapping[str, Tuple[Token, ...]]
    escala: Tuple[EscalaTipografica, ...]
    componentes: Tuple[Componente, ...]
    estados: Tuple[FilaTabla, ...]
    tablas_sin_grupo: Tuple[int, ...]
    tablas_invalidas: Tuple[int, ...]
    familias: Tuple[Familia, ...]

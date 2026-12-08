from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Callable, Iterable, Mapping, Tuple

from discovery_validador.dominio.tipos import Investigador, Terminos
from prd_validador.dominio.tipos import ErrorValidacion, Linea


@dataclass(frozen=True)
class ContextoValidacion:
    investigador: Investigador
    terminos: Terminos
    hoy: date


Secciones = Mapping[str, Tuple[Linea, ...]]
ReglaDiscovery = Callable[[Secciones, ContextoValidacion], Iterable[ErrorValidacion]]

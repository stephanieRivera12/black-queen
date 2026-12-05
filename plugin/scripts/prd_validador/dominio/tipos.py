from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Callable, Iterable, Mapping, NewType, Optional, Tuple

from prd_validador.constantes import FORMATO_ID, PATRON_ID

RutaPrd = NewType("RutaPrd", Path)
CodigoError = NewType("CodigoError", str)


class Modo(Enum):
    NORMAL = "normal"
    ESTRICTO = "estricto"


@dataclass(frozen=True)
class Linea:
    numero: int
    texto: str


@dataclass(frozen=True)
class Seccion:
    numero: int
    titulo: str
    linea: int
    cuerpo: Tuple[Linea, ...]


@dataclass(frozen=True)
class Documento:
    encabezado: Optional[Mapping[str, str]]
    linea_fin_encabezado: int
    secciones: Mapping[int, Seccion]
    lineas: Tuple[Linea, ...]


@dataclass(frozen=True)
class IdPrd:
    prefijo: str
    numero: int

    @classmethod
    def desde_texto(cls, texto: str) -> Optional["IdPrd"]:
        coincidencia = re.match(PATRON_ID, texto)
        if coincidencia is None:
            return None
        return cls(coincidencia.group(1), int(coincidencia.group(2)))

    def __str__(self) -> str:
        return FORMATO_ID.format(prefijo=self.prefijo, numero=self.numero)


@dataclass(frozen=True)
class ErrorValidacion:
    codigo: CodigoError
    linea: int
    mensaje: str
    arreglo: str


@dataclass(frozen=True)
class Resultado:
    errores: Tuple[ErrorValidacion, ...]
    marcas_por_aclarar: int

    @property
    def valido(self) -> bool:
        return not self.errores


Regla = Callable[[Documento, Modo], Iterable[ErrorValidacion]]

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Protocol, Union

from discovery_validador.aplicacion.puertos import FuenteTerminos
from discovery_validador.constantes import (
    FORMATO_BLOQUEO_PROHIBIDO, MENSAJE_BLOQUEO_PUNTERO_INVALIDO, MENSAJE_BLOQUEO_SIN_TERMINOS,
    NOMBRE_TERMINOS, SIN_MENSAJE,
)
from discovery_validador.dominio.busqueda import prohibido_presente
from discovery_validador.dominio.tipos import Terminos


@dataclass(frozen=True)
class EventoBusqueda:
    herramienta: str
    texto: str  # la consulta de WebSearch o la URL de WebFetch


@dataclass(frozen=True)
class Puntero:
    carpeta: Path
    activo: bool


@dataclass(frozen=True)
class PunteroAusente:
    """No hay archivo de puntero: Discovery no está en marcha."""


@dataclass(frozen=True)
class PunteroInvalido:
    """Hay archivo de puntero pero no se puede usar: no se confía en él y se cierra la web."""


LecturaPuntero = Union[Puntero, PunteroAusente, PunteroInvalido]


@dataclass(frozen=True)
class DecisionBusqueda:
    bloquear: bool
    mensaje: str


class FuentePuntero(Protocol):
    def leer(self) -> LecturaPuntero:
        """Devuelve el puntero de Discovery, o si falta o no es válido, su marca."""


_PASAR = DecisionBusqueda(False, SIN_MENSAJE)


def decidir_busqueda(
    evento: EventoBusqueda, puntero: LecturaPuntero, terminos: Optional[Terminos],
) -> DecisionBusqueda:
    if isinstance(puntero, PunteroInvalido):
        return DecisionBusqueda(True, MENSAJE_BLOQUEO_PUNTERO_INVALIDO)
    if isinstance(puntero, PunteroAusente) or not puntero.activo:
        return _PASAR
    if terminos is None:
        return DecisionBusqueda(True, MENSAJE_BLOQUEO_SIN_TERMINOS)
    prohibido = prohibido_presente(evento.texto, terminos.prohibidos)
    if prohibido is None:
        return _PASAR
    return DecisionBusqueda(True, FORMATO_BLOQUEO_PROHIBIDO.format(termino=prohibido))


def evaluar_busqueda(
    evento: EventoBusqueda, fuente_puntero: FuentePuntero, fuente_terminos: FuenteTerminos,
) -> DecisionBusqueda:
    """Lee los términos solo si Discovery está activo, y decide."""
    puntero = fuente_puntero.leer()
    terminos = None
    if isinstance(puntero, Puntero) and puntero.activo:
        terminos = fuente_terminos.leer(puntero.carpeta / NOMBRE_TERMINOS)
    return decidir_busqueda(evento, puntero, terminos)

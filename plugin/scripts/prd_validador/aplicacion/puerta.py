"""Decisión pura de la puerta del redactor: sin E/S, sin entorno, sin reloj."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from prd_validador.aplicacion.informe import formatear
from prd_validador.aplicacion.intentos import contar_intento
from prd_validador.constantes import CADENA_VACIA, SUFIJO_AGENTE_REDACTOR
from prd_validador.dominio.tipos import Resultado, RutaPrd


@dataclass(frozen=True)
class EventoParada:
    tipo_agente: str


@dataclass(frozen=True)
class EstadoPuerta:
    ruta_prd: RutaPrd
    fallos: int
    errores_restantes: Tuple[str, ...]


@dataclass(frozen=True)
class Decision:
    bloquear: bool
    mensaje: str
    estado: Optional[EstadoPuerta]


DEJAR_TERMINAR_SIN_CAMBIOS = Decision(False, CADENA_VACIA, None)


def es_redactor(evento: EventoParada) -> bool:
    return evento.tipo_agente.endswith(SUFIJO_AGENTE_REDACTOR)


def decidir(
    evento: EventoParada, estado: Optional[EstadoPuerta], resultado: Optional[Resultado]
) -> Decision:
    if not es_redactor(evento):
        return DEJAR_TERMINAR_SIN_CAMBIOS
    if estado is None or resultado is None:
        return DEJAR_TERMINAR_SIN_CAMBIOS
    lineas = () if resultado.valido else formatear(resultado)
    intento = contar_intento(estado.fallos, lineas)
    return Decision(
        intento.bloquear, intento.mensaje,
        EstadoPuerta(estado.ruta_prd, intento.fallos, intento.errores_restantes),
    )

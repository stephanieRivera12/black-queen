"""Decisión pura de la puerta de los investigadores: sin E/S, sin entorno, sin reloj."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from discovery_validador.aplicacion.informe import formatear_discovery
from prd_validador.aplicacion.intentos import Intento, contar_intento
from prd_validador.dominio.tipos import Resultado


@dataclass(frozen=True)
class Contador:
    fallos: int
    errores_restantes: Tuple[str, ...]


def decidir_investigador(contador: Optional[Contador], resultado: Optional[Resultado]) -> Optional[Intento]:
    """None = dejar terminar sin guardar nada."""
    if contador is None or resultado is None:
        return None
    lineas = () if resultado.valido else formatear_discovery(resultado)
    return contar_intento(contador.fallos, lineas)

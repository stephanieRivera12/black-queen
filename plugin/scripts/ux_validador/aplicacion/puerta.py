"""Decisión pura de la puerta del diseñador: sin E/S, sin entorno, sin reloj."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from prd_validador.aplicacion.informe import formatear
from prd_validador.aplicacion.intentos import Intento, contar_intento
from prd_validador.dominio.tipos import Resultado
from ux_validador.constantes import SUFIJO_AGENTE_DISENADOR
from ux_validador.dominio.tipos import CarpetaUx, FaseUx


@dataclass(frozen=True)
class EstadoUx:
    carpeta: CarpetaUx
    activo: bool
    fallos: int
    errores_restantes: Tuple[str, ...]
    fase: FaseUx = FaseUx.PROTOTIPO


def es_disenador(tipo_agente: str) -> bool:
    """Acepta el nombre con espacio de nombres del plugin (`black-queen:disenador-ux`)."""
    return tipo_agente.endswith(SUFIJO_AGENTE_DISENADOR)


def decidir_disenador(estado: Optional[EstadoUx], resultado: Optional[Resultado]) -> Optional[Intento]:
    """None = dejar terminar sin guardar nada."""
    if estado is None or not estado.activo or resultado is None:
        return None
    lineas = () if resultado.valido else formatear(resultado)
    return contar_intento(estado.fallos, lineas)

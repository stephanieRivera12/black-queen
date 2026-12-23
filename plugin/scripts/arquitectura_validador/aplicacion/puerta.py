"""Decisión pura de la puerta del arquitecto: sin E/S, sin entorno, sin reloj."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from arquitectura_validador.aplicacion.informe import formatear_arq
from arquitectura_validador.aplicacion.validar import ResultadoArq
from arquitectura_validador.constantes import SUFIJO_AGENTE_ARQUITECTO
from arquitectura_validador.dominio.tipos import CarpetaArquitectura, FaseArquitectura
from prd_validador.aplicacion.intentos import Intento, contar_intento


@dataclass(frozen=True)
class EstadoArq:
    carpeta: CarpetaArquitectura
    activo: bool
    fase: FaseArquitectura
    fallos: int
    errores_restantes: Tuple[str, ...]


def es_arquitecto(tipo_agente: str) -> bool:
    """Acepta el nombre con espacio de nombres del plugin (`black-queen:arquitecto`)."""
    return tipo_agente.endswith(SUFIJO_AGENTE_ARQUITECTO)


def decidir_arquitecto(estado: Optional[EstadoArq], resultado: Optional[ResultadoArq]) -> Optional[Intento]:
    """None = dejar terminar sin guardar nada."""
    if estado is None or not estado.activo or resultado is None:
        return None
    lineas = () if resultado.valido else formatear_arq(resultado)
    return contar_intento(estado.fallos, lineas)

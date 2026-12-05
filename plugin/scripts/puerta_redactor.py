"""Hook SubagentStop: bloquea al redactor mientras su PRD no valide."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.adaptadores.estado_json import AlmacenEstadoJson
from prd_validador.adaptadores.evento_stdin import FuenteEventoStdin
from prd_validador.aplicacion.puerta import decidir
from prd_validador.aplicacion.puertos import AlmacenEstado, FuenteEvento
from prd_validador.aplicacion.validar import validar_ruta
from prd_validador.constantes import (
    CODIFICACION, SALIDA_BLOQUEAR, SALIDA_OK, SUFIJO_AGENTE_REDACTOR, VARIABLE_PROYECTO,
)
from prd_validador.dominio.tipos import Modo, Resultado


def _ejecutar(fuente_evento: FuenteEvento, almacen: AlmacenEstado) -> int:
    evento = fuente_evento.leer()
    if evento is None or not evento.tipo_agente.endswith(SUFIJO_AGENTE_REDACTOR):
        return SALIDA_OK
    estado = almacen.leer()
    resultado: Optional[Resultado] = None
    if estado is not None:
        resultado = validar_ruta(estado.ruta_prd, Modo.NORMAL, FuenteArchivoUtf8())
    decision = decidir(evento, estado, resultado)
    if decision.estado is not None:
        almacen.guardar(decision.estado)
    if decision.bloquear:
        print(decision.mensaje, file=sys.stderr)
        return SALIDA_BLOQUEAR
    return SALIDA_OK


def main() -> int:
    try:
        proyecto = Path(os.environ[VARIABLE_PROYECTO])
        return _ejecutar(FuenteEventoStdin(sys.stdin), AlmacenEstadoJson(proyecto))
    except Exception:  # la puerta nunca debe bloquear en bucle ni mostrar trazas
        return SALIDA_OK


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding=CODIFICACION)
    sys.stderr.reconfigure(encoding=CODIFICACION)
    sys.exit(main())

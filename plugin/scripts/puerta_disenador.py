"""Hook SubagentStop: bloquea al diseñador de UX mientras su carpeta no valide."""
from __future__ import annotations

import os
import sys
from dataclasses import replace
from pathlib import Path
from typing import Optional

from prd_validador.adaptadores.evento_stdin import FuenteEventoStdin
from prd_validador.aplicacion.intentos import Intento
from prd_validador.constantes import CODIFICACION, FORMATO_AVISO_PUERTA, SALIDA_BLOQUEAR, SALIDA_OK, VARIABLE_PROYECTO
from ux_validador.adaptadores.carpeta_ux import CarpetaUxEnDisco, LectorPrdDelProyecto
from ux_validador.adaptadores.escritor_tokens import EscritorTokensEnCarpeta
from ux_validador.adaptadores.puntero_json import AlmacenPunteroUx
from ux_validador.aplicacion.puertos import LecturaUx
from ux_validador.aplicacion.puerta import EstadoUx, decidir_disenador, es_disenador
from ux_validador.aplicacion.validar import ResultadoUx, regenerar_y_validar


def _estado_activo(proyecto: Path, tipo_agente: Optional[str]) -> Optional[EstadoUx]:
    if tipo_agente is None or not es_disenador(tipo_agente):
        return None
    estado = AlmacenPunteroUx(proyecto).leer()
    return estado if estado is not None and estado.activo else None


def _validar(proyecto: Path, estado: EstadoUx) -> ResultadoUx:
    lectura = LecturaUx(CarpetaUxEnDisco(proyecto, estado.carpeta), LectorPrdDelProyecto(proyecto), estado.fase)
    return regenerar_y_validar(estado.carpeta, lectura, EscritorTokensEnCarpeta(proyecto, estado.carpeta))


def _responder(intento: Intento) -> int:
    if not intento.bloquear:
        return SALIDA_OK
    print(intento.mensaje, file=sys.stderr)
    return SALIDA_BLOQUEAR


def _ejecutar(proyecto: Path) -> int:
    evento = FuenteEventoStdin(sys.stdin).leer()
    estado = _estado_activo(proyecto, None if evento is None else evento.tipo_agente)
    if estado is None:
        return SALIDA_OK
    intento = decidir_disenador(estado, _validar(proyecto, estado))
    if intento is None:
        return SALIDA_OK
    AlmacenPunteroUx(proyecto).guardar(replace(estado, fallos=intento.fallos, errores_restantes=intento.errores_restantes))
    return _responder(intento)


def main() -> int:
    try:
        sys.stdin.reconfigure(encoding=CODIFICACION)
        sys.stderr.reconfigure(encoding=CODIFICACION)
        return _ejecutar(Path(os.environ[VARIABLE_PROYECTO]))
    except Exception as problema:  # la puerta nunca debe bloquear en bucle ni mostrar trazas
        print(FORMATO_AVISO_PUERTA.format(tipo=type(problema).__name__), file=sys.stderr)
        return SALIDA_OK


if __name__ == "__main__":
    sys.exit(main())

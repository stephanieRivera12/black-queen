"""Hook SubagentStop: bloquea al arquitecto mientras su carpeta no valide."""
from __future__ import annotations

import os
import sys
from dataclasses import replace
from pathlib import Path
from typing import Optional

from arquitectura_validador.adaptadores.carpeta_arquitectura import CarpetaArquitecturaEnDisco, ProyectoEnDisco
from arquitectura_validador.adaptadores.puntero_json import AlmacenPunteroArq
from arquitectura_validador.aplicacion.puerta import EstadoArq, decidir_arquitecto, es_arquitecto
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.aplicacion.validar import ResultadoArq, validar_arquitectura
from prd_validador.adaptadores.evento_stdin import FuenteEventoStdin
from prd_validador.aplicacion.intentos import Intento
from prd_validador.constantes import CODIFICACION, FORMATO_AVISO_PUERTA, SALIDA_BLOQUEAR, SALIDA_OK, VARIABLE_PROYECTO
from prd_validador.dominio.tipos import Modo


def _estado_activo(proyecto: Path, tipo_agente: Optional[str]) -> Optional[EstadoArq]:
    if tipo_agente is None or not es_arquitecto(tipo_agente):
        return None
    estado = AlmacenPunteroArq(proyecto).leer()
    return estado if estado is not None and estado.activo else None


def _validar(proyecto: Path, estado: EstadoArq) -> ResultadoArq:
    lectura = LecturaArq(CarpetaArquitecturaEnDisco(proyecto, estado.carpeta), ProyectoEnDisco(proyecto))
    return validar_arquitectura(lectura, estado.fase, Modo.NORMAL)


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
    intento = decidir_arquitecto(estado, _validar(proyecto, estado))
    if intento is None:
        return SALIDA_OK
    AlmacenPunteroArq(proyecto).guardar(
        replace(estado, fallos=intento.fallos, errores_restantes=intento.errores_restantes)
    )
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

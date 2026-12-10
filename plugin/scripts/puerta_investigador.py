"""Hook SubagentStop: bloquea a cada investigador de Discovery mientras su archivo no valide."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Optional

from discovery_validador.adaptadores.contador_json import AlmacenContadorJson
from discovery_validador.adaptadores.puntero_json import LectorPunteroJson
from discovery_validador.adaptadores.reloj_sistema import RelojSistema
from discovery_validador.adaptadores.terminos_json import LectorTerminosConfinado
from discovery_validador.aplicacion.bloqueo import Puntero
from discovery_validador.aplicacion.puerta import Contador, decidir_investigador
from discovery_validador.aplicacion.validar import DependenciasValidacion, validar_archivo_hallazgos
from discovery_validador.constantes import NOMBRE_TERMINOS
from discovery_validador.dominio.tipos import Investigador, RutaHallazgos
from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.adaptadores.evento_stdin import FuenteEventoStdin
from prd_validador.constantes import (
    CODIFICACION, FORMATO_AVISO_PUERTA, SALIDA_BLOQUEAR, SALIDA_OK, VARIABLE_PROYECTO,
)
from prd_validador.dominio.tipos import Resultado


def _carpeta_activa(proyecto: Path) -> Optional[Path]:
    puntero = LectorPunteroJson(proyecto).leer()
    return puntero.carpeta if isinstance(puntero, Puntero) and puntero.activo else None


def _validar(carpeta: Path, proyecto: Path, investigador: Investigador) -> Optional[Resultado]:
    terminos = LectorTerminosConfinado(proyecto).leer(carpeta / NOMBRE_TERMINOS)
    if terminos is None:
        return None
    dependencias = DependenciasValidacion(FuenteArchivoUtf8(), RelojSistema())
    return validar_archivo_hallazgos(RutaHallazgos(carpeta / investigador.archivo), terminos, dependencias)


def _ejecutar(proyecto: Path) -> int:
    evento = FuenteEventoStdin(sys.stdin).leer()
    investigador = None if evento is None else Investigador.desde_agente(evento.tipo_agente)
    carpeta = None if investigador is None else _carpeta_activa(proyecto)
    if investigador is None or carpeta is None:
        return SALIDA_OK
    almacen = AlmacenContadorJson(proyecto, investigador)
    contador = almacen.leer()
    resultado = None if contador is None else _validar(carpeta, proyecto, investigador)
    intento = decidir_investigador(contador, resultado)
    if intento is None:
        return SALIDA_OK
    almacen.guardar(Contador(intento.fallos, intento.errores_restantes))
    if intento.bloquear:
        print(intento.mensaje, file=sys.stderr)
        return SALIDA_BLOQUEAR
    return SALIDA_OK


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

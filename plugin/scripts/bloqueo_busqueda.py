"""Hook PreToolUse: cierra WebSearch y WebFetch a los términos que revelan la idea."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from discovery_validador.adaptadores.evento_busqueda_stdin import FuenteEventoBusquedaStdin
from discovery_validador.adaptadores.puntero_json import LectorPunteroJson
from discovery_validador.adaptadores.terminos_json import LectorTerminosConfinado
from discovery_validador.aplicacion.bloqueo import Puntero, PunteroInvalido, evaluar_busqueda
from discovery_validador.constantes import FORMATO_BLOQUEO_ERROR
from prd_validador.constantes import CODIFICACION, SALIDA_BLOQUEAR, SALIDA_OK, VARIABLE_PROYECTO


def _ejecutar(proyecto: Path) -> int:
    evento = FuenteEventoBusquedaStdin(sys.stdin).leer()
    if evento is None:
        return SALIDA_OK
    decision = evaluar_busqueda(evento, LectorPunteroJson(proyecto), LectorTerminosConfinado(proyecto))
    if decision.bloquear:
        print(decision.mensaje, file=sys.stderr)
        return SALIDA_BLOQUEAR
    return SALIDA_OK


def _discovery_activo(lector: LectorPunteroJson) -> bool:
    """Activo, o con un puntero inutilizable: ante la duda la web sigue cerrada."""
    puntero = lector.leer()
    return isinstance(puntero, PunteroInvalido) or (isinstance(puntero, Puntero) and puntero.activo)


def _puntero_existe(lector: LectorPunteroJson) -> bool:
    try:
        return lector.existe()
    except Exception:
        return True


def _ante_fallo(proyecto: Path, problema: Exception) -> int:
    """Con Discovery activo el fallo cierra la web; si no, deja pasar."""
    lector = LectorPunteroJson(proyecto)
    try:
        cerrar = _discovery_activo(lector)
    except Exception:
        cerrar = _puntero_existe(lector)
    if not cerrar:
        return SALIDA_OK
    print(FORMATO_BLOQUEO_ERROR.format(tipo=type(problema).__name__), file=sys.stderr)
    return SALIDA_BLOQUEAR


def main() -> int:
    try:
        proyecto = Path(os.environ[VARIABLE_PROYECTO])
    except KeyError:
        return SALIDA_OK
    try:
        sys.stdin.reconfigure(encoding=CODIFICACION)
        sys.stderr.reconfigure(encoding=CODIFICACION)
        return _ejecutar(proyecto)
    except Exception as problema:
        return _ante_fallo(proyecto, problema)


if __name__ == "__main__":
    sys.exit(main())

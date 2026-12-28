"""CLI del validador de UX: validar_ux.py <carpeta> [--fase sistema]. Solo valida: nunca escribe."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from prd_validador.constantes import CODIFICACION, SALIDA_ERRORES, SALIDA_OK, SEPARADOR_LINEAS
from ux_validador.adaptadores.carpeta_ux import CarpetaUxEnDisco, LectorPrdDelProyecto, carpeta_del_proyecto
from ux_validador.aplicacion.informe import formatear_ux
from ux_validador.aplicacion.puertos import LecturaUx
from ux_validador.aplicacion.validar import validar_carpeta
from ux_validador.constantes import (
    ARGUMENTO_CARPETA, ARGUMENTO_FASE, AYUDA_CARPETA, AYUDA_FASE, MENSAJE_CARPETA_INVALIDA, OPCION_FASE,
)
from ux_validador.dominio.tipos import FaseUx


def _leer_argumentos(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(ARGUMENTO_CARPETA, help=AYUDA_CARPETA)
    parser.add_argument(
        OPCION_FASE, choices=[fase.value for fase in FaseUx], default=FaseUx.PROTOTIPO.value, help=AYUDA_FASE,
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    argumentos = _leer_argumentos(argv)
    texto, fase = getattr(argumentos, ARGUMENTO_CARPETA), FaseUx(getattr(argumentos, ARGUMENTO_FASE))
    proyecto = Path.cwd()
    carpeta = carpeta_del_proyecto(proyecto, texto)
    if carpeta is None:
        print(MENSAJE_CARPETA_INVALIDA.format(carpeta=texto))
        return SALIDA_ERRORES
    lectura = LecturaUx(CarpetaUxEnDisco(proyecto, carpeta), LectorPrdDelProyecto(proyecto), fase)
    resultado = validar_carpeta(carpeta, lectura)
    print(SEPARADOR_LINEAS.join(formatear_ux(resultado)))
    return SALIDA_OK if resultado.valido else SALIDA_ERRORES


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding=CODIFICACION)
    sys.exit(main(sys.argv[1:]))

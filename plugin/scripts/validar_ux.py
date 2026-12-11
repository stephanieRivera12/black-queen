"""CLI del validador de UX: validar_ux.py <carpeta>. Solo valida: nunca escribe."""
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
from ux_validador.constantes import ARGUMENTO_CARPETA, AYUDA_CARPETA, MENSAJE_CARPETA_INVALIDA


def _leer_argumentos(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(ARGUMENTO_CARPETA, help=AYUDA_CARPETA)
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    texto = getattr(_leer_argumentos(argv), ARGUMENTO_CARPETA)
    proyecto = Path.cwd()
    carpeta = carpeta_del_proyecto(proyecto, texto)
    if carpeta is None:
        print(MENSAJE_CARPETA_INVALIDA.format(carpeta=texto))
        return SALIDA_ERRORES
    resultado = validar_carpeta(carpeta, LecturaUx(CarpetaUxEnDisco(proyecto, carpeta), LectorPrdDelProyecto(proyecto)))
    print(SEPARADOR_LINEAS.join(formatear_ux(resultado)))
    return SALIDA_OK if resultado.valido else SALIDA_ERRORES


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding=CODIFICACION)
    sys.exit(main(sys.argv[1:]))

"""CLI del validador de PRD: validar_prd.py <ruta> [--estricto]."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.aplicacion.informe import formatear
from prd_validador.aplicacion.validar import validar_ruta
from prd_validador.constantes import (
    ARGUMENTO_RUTA, AYUDA_ESTRICTO, AYUDA_RUTA, BANDERA_ESTRICTO,
    CODIFICACION, DESTINO_ESTRICTO, SALIDA_ERRORES, SALIDA_OK, SEPARADOR_LINEAS,
)
from prd_validador.dominio.tipos import Modo, RutaPrd


def _leer_argumentos(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(ARGUMENTO_RUTA, help=AYUDA_RUTA)
    parser.add_argument(BANDERA_ESTRICTO, action="store_true", dest=DESTINO_ESTRICTO, help=AYUDA_ESTRICTO)
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    argumentos = _leer_argumentos(argv)
    modo = Modo.ESTRICTO if getattr(argumentos, DESTINO_ESTRICTO) else Modo.NORMAL
    resultado = validar_ruta(RutaPrd(Path(getattr(argumentos, ARGUMENTO_RUTA))), modo, FuenteArchivoUtf8())
    print(SEPARADOR_LINEAS.join(formatear(resultado)))
    return SALIDA_OK if resultado.valido else SALIDA_ERRORES


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding=CODIFICACION)
    sys.exit(main(sys.argv[1:]))

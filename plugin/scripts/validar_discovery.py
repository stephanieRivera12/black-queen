"""CLI del validador de Discovery: validar_discovery.py <ruta> --terminos <ruta-terminos>."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from discovery_validador.adaptadores.reloj_sistema import RelojSistema
from discovery_validador.adaptadores.terminos_json import LectorTerminosJson
from discovery_validador.aplicacion.informe import formatear_discovery
from discovery_validador.aplicacion.validar import (
    DependenciasValidacion, resultado_ilegible, validar_archivo_hallazgos,
)
from discovery_validador.constantes import (
    ARGUMENTO_TERMINOS, AYUDA_RUTA_HALLAZGOS, AYUDA_TERMINOS, DESTINO_TERMINOS, MOTIVO_TERMINOS_ILEGIBLES,
)
from discovery_validador.dominio.tipos import RutaHallazgos
from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.constantes import (
    ARGUMENTO_RUTA, CODIFICACION, SALIDA_ERRORES, SALIDA_OK, SEPARADOR_LINEAS,
)
from prd_validador.dominio.tipos import Resultado


def _leer_argumentos(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(ARGUMENTO_RUTA, help=AYUDA_RUTA_HALLAZGOS)
    parser.add_argument(ARGUMENTO_TERMINOS, dest=DESTINO_TERMINOS, required=True, help=AYUDA_TERMINOS)
    return parser.parse_args(argv)


def _validar(ruta: Path, ruta_terminos: Path) -> Resultado:
    terminos = LectorTerminosJson().leer(ruta_terminos)
    if terminos is None:
        return resultado_ilegible(ruta_terminos, ArchivoIlegible(MOTIVO_TERMINOS_ILEGIBLES))
    dependencias = DependenciasValidacion(FuenteArchivoUtf8(), RelojSistema())
    return validar_archivo_hallazgos(RutaHallazgos(ruta), terminos, dependencias)


def main(argv: Sequence[str]) -> int:
    argumentos = _leer_argumentos(argv)
    resultado = _validar(Path(getattr(argumentos, ARGUMENTO_RUTA)), Path(getattr(argumentos, DESTINO_TERMINOS)))
    print(SEPARADOR_LINEAS.join(formatear_discovery(resultado)))
    return SALIDA_OK if resultado.valido else SALIDA_ERRORES


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding=CODIFICACION)
    sys.exit(main(sys.argv[1:]))

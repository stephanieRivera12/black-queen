"""CLI de impacto: impacto_arquitectura.py <carpeta> (<id o entidad> | --desde-version N). Nunca escribe."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence, Tuple

from arquitectura_validador.adaptadores.carpeta_arquitectura import CarpetaArquitecturaEnDisco, ProyectoEnDisco
from arquitectura_validador.aplicacion.impacto import Impacto, impacto_de, impacto_desde_version
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.constantes import (
    ARGUMENTO_CARPETA_AYUDA, ARGUMENTO_OBJETIVO, AYUDA_DESDE_VERSION, AYUDA_OBJETIVO, MENSAJE_NADA_LO_USA,
    MENSAJE_OBJETIVO_INEXISTENTE, MENSAJE_SIN_PRD, OPCION_DESDE_VERSION, RAIZ_ARQUITECTURA,
)
from prd_validador.constantes import CODIFICACION, SALIDA_ERRORES, SALIDA_OK, SEPARADOR_LINEAS
from ux_validador.adaptadores.carpeta_ux import carpeta_del_proyecto
from ux_validador.constantes import ARGUMENTO_CARPETA, MENSAJE_CARPETA_INVALIDA


def _leer_argumentos(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(ARGUMENTO_CARPETA, help=ARGUMENTO_CARPETA_AYUDA)
    consulta = parser.add_mutually_exclusive_group(required=True)
    consulta.add_argument(ARGUMENTO_OBJETIVO, nargs="?", help=AYUDA_OBJETIVO)
    consulta.add_argument(OPCION_DESDE_VERSION, type=int, dest="desde", help=AYUDA_DESDE_VERSION)
    return parser.parse_args(argv)


def _consultar(argumentos: argparse.Namespace, lectura: LecturaArq) -> int:
    objetivo = getattr(argumentos, ARGUMENTO_OBJETIVO)
    por_objetivo = argumentos.desde is None
    impacto = impacto_de(objetivo, lectura) if por_objetivo else impacto_desde_version(argumentos.desde, lectura)
    sin_rutas = MENSAJE_OBJETIVO_INEXISTENTE.format(objetivo=objetivo) if por_objetivo else MENSAJE_SIN_PRD
    print(SEPARADOR_LINEAS.join(_lineas(impacto, sin_rutas)))
    return SALIDA_ERRORES if impacto.rutas is None or impacto.ilegibles else SALIDA_OK


def _lineas(impacto: Impacto, sin_rutas: str) -> Tuple[str, ...]:
    """Con algo sin leer no se puede afirmar que nada más lo usa."""
    if impacto.rutas is None:
        return (sin_rutas, *impacto.ilegibles)
    halladas = (*(ruta.as_posix() for ruta in impacto.rutas), *impacto.ilegibles)
    return halladas or (MENSAJE_NADA_LO_USA,)


def main(argv: Sequence[str]) -> int:
    argumentos = _leer_argumentos(argv)
    texto = getattr(argumentos, ARGUMENTO_CARPETA)
    proyecto = Path.cwd()
    carpeta = carpeta_del_proyecto(proyecto, texto, RAIZ_ARQUITECTURA)
    if carpeta is None:
        print(MENSAJE_CARPETA_INVALIDA.format(carpeta=texto))
        return SALIDA_ERRORES
    return _consultar(argumentos, LecturaArq(CarpetaArquitecturaEnDisco(proyecto, carpeta), ProyectoEnDisco(proyecto)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding=CODIFICACION)
    sys.exit(main(sys.argv[1:]))

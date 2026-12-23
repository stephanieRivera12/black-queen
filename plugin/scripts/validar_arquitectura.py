"""CLI del validador de arquitectura: validar_arquitectura.py <carpeta> [--estricto]. Solo valida: nunca escribe."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from arquitectura_validador.adaptadores.carpeta_arquitectura import CarpetaArquitecturaEnDisco, ProyectoEnDisco
from arquitectura_validador.aplicacion.informe import formatear_arq
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.aplicacion.validar import validar_arquitectura
from arquitectura_validador.constantes import (
    ARGUMENTO_CARPETA_AYUDA, AYUDA_ESTRICTO, OPCION_ESTRICTO, RAIZ_ARQUITECTURA,
)
from arquitectura_validador.dominio.tipos import FaseArquitectura
from prd_validador.constantes import CODIFICACION, SALIDA_ERRORES, SALIDA_OK, SEPARADOR_LINEAS
from prd_validador.dominio.tipos import Modo
from ux_validador.adaptadores.carpeta_ux import carpeta_del_proyecto
from ux_validador.constantes import ARGUMENTO_CARPETA, MENSAJE_CARPETA_INVALIDA


def _leer_argumentos(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(ARGUMENTO_CARPETA, help=ARGUMENTO_CARPETA_AYUDA)
    parser.add_argument(
        OPCION_ESTRICTO, dest="modo", action="store_const", const=Modo.ESTRICTO, default=Modo.NORMAL,
        help=AYUDA_ESTRICTO,
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str]) -> int:
    argumentos = _leer_argumentos(argv)
    texto = getattr(argumentos, ARGUMENTO_CARPETA)
    proyecto = Path.cwd()
    carpeta = carpeta_del_proyecto(proyecto, texto, RAIZ_ARQUITECTURA)
    if carpeta is None:
        print(MENSAJE_CARPETA_INVALIDA.format(carpeta=texto))
        return SALIDA_ERRORES
    lectura = LecturaArq(CarpetaArquitecturaEnDisco(proyecto, carpeta), ProyectoEnDisco(proyecto))
    resultado = validar_arquitectura(lectura, FaseArquitectura.COMPLETA, argumentos.modo)
    print(SEPARADOR_LINEAS.join(formatear_arq(resultado)))
    return SALIDA_OK if resultado.valido else SALIDA_ERRORES


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding=CODIFICACION)
    sys.exit(main(sys.argv[1:]))

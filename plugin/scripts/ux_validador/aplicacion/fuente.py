"""Lee el PRD que nombra entrada.md y revisa que sirva; lo comparten UX y arquitectura."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.tipos import Documento, ErrorValidacion
from ux_validador.aplicacion.puertos import LeerPrd
from ux_validador.constantes import ARREGLO_FUENTE_ILEGIBLE, MOTIVO_FUENTE_ILEGIBLE, UXE_02
from ux_validador.dominio.cobertura import Entrada
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.reglas.entrada import reglas_entrada, sale_del_proyecto
from ux_validador.dominio.tipos import TipoEntrada


@dataclass(frozen=True)
class FuentePrd:
    prd: Optional[Documento]
    errores: Tuple[ErrorValidacion, ...]


def leer_fuente(entrada: Entrada, leer_prd: LeerPrd) -> FuentePrd:
    try:
        prd = _leer_prd(entrada, leer_prd)
    except ArchivoIlegible as problema:
        return FuentePrd(None, (_ilegible(entrada, problema),))
    return FuentePrd(prd, reglas_entrada(entrada, prd, lambda _fuente: prd is not None))


def _leer_prd(entrada: Entrada, leer_prd: LeerPrd) -> Optional[Documento]:
    if entrada.tipo is not TipoEntrada.PRD or not entrada.fuente or sale_del_proyecto(entrada.fuente):
        return None
    texto = leer_prd(entrada.fuente)
    return None if texto is None else parsear(texto)


def _ilegible(entrada: Entrada, problema: ArchivoIlegible) -> ErrorValidacion:
    motivo = MOTIVO_FUENTE_ILEGIBLE.format(fuente=entrada.fuente, motivo=problema.motivo)
    return error_ux(UXE_02, entrada.linea_fuente, motivo=motivo, arreglo=problema.arreglo(ARREGLO_FUENTE_ILEGIBLE))

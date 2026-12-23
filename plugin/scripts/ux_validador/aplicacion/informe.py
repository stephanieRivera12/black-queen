from __future__ import annotations

from typing import Tuple

from prd_validador.aplicacion.informe import formatear
from ux_validador.aplicacion.validar import ResultadoUx
from ux_validador.constantes import FORMATO_EXITO_UX


def formatear_ux(resultado: ResultadoUx) -> Tuple[str, ...]:
    """Las líneas de error son las de H0; solo cambia la línea de éxito."""
    if not resultado.valido:
        return formatear(resultado)
    return (FORMATO_EXITO_UX.format(
        pantallas=resultado.pantallas, cubiertos=resultado.cubiertos, obligatorios=resultado.obligatorios,
    ),)

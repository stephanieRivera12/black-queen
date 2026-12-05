from __future__ import annotations

from typing import Tuple

from prd_validador.constantes import FORMATO_EXITO, FORMATO_LINEA_ERROR
from prd_validador.dominio.tipos import Resultado


def formatear(resultado: Resultado) -> Tuple[str, ...]:
    if resultado.valido:
        return (FORMATO_EXITO.format(marcas=resultado.marcas_por_aclarar),)
    return tuple(
        FORMATO_LINEA_ERROR.format(
            codigo=fallo.codigo, linea=fallo.linea, mensaje=fallo.mensaje, arreglo=fallo.arreglo
        )
        for fallo in resultado.errores
    )

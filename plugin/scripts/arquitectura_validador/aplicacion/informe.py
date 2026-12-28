from __future__ import annotations

from typing import Tuple

from arquitectura_validador.aplicacion.validar import ResultadoArq
from arquitectura_validador.constantes import FORMATO_EXITO_ARQUITECTURA, FORMATO_LINEA_ARQUITECTURA
from prd_validador.aplicacion.informe import formatear
from prd_validador.constantes import SIN_MARCAS
from prd_validador.dominio.tipos import Resultado


def formatear_arq(resultado: ResultadoArq) -> Tuple[str, ...]:
    """Las líneas de error de H0, precedidas por el archivo; los avisos van bajo la de éxito."""
    if resultado.valido:
        return (FORMATO_EXITO_ARQUITECTURA.format(
            adrs=resultado.adrs, fichas=resultado.fichas,
            cubiertos=resultado.cubiertos, obligatorios=resultado.obligatorios,
        ), *resultado.avisos)
    return tuple(
        FORMATO_LINEA_ARQUITECTURA.format(archivo=fallo.ruta.as_posix(), linea=linea)
        for fallo in resultado.errores
        for linea in formatear(Resultado((fallo.error,), SIN_MARCAS))
    )

from __future__ import annotations

from typing import Iterable, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, COLUMNA_ID, COLUMNAS_MERCADO, MER_01, NUMERO_SECCION_MERCADO,
)
from prd_validador.dominio.markdown import error, tablas_de_ids
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla


def regla_filas_de_mercado_completas(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_MERCADO)
    if seccion is None:
        return ()
    return tuple(
        error(MER_01, fila.linea, competidor=fila.celdas.get(COLUMNA_ID, CADENA_VACIA), columna=columna)
        for tabla in tablas_de_ids(seccion.cuerpo)
        for fila in tabla.filas
        for columna in COLUMNAS_MERCADO
        if not fila.celdas.get(columna, CADENA_VACIA).strip()
    )


REGLAS_MERCADO: Tuple[Regla, ...] = (regla_filas_de_mercado_completas,)

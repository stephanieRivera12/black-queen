"""IDs con su prefijo, correlativos desde 001 y sin repetir (DSC-07)."""
from __future__ import annotations

from typing import Iterable

from discovery_validador.constantes import COLUMNA_ID, DSC_07, FORMATO_ID, NUMERO_INICIAL_ID, TITULO_HALLAZGOS
from discovery_validador.dominio.contexto import ContextoValidacion, Secciones
from discovery_validador.dominio.errores import error_discovery
from discovery_validador.dominio.reglas.secciones import filas_de
from prd_validador.dominio.tipos import ErrorValidacion


def ids_fuera_de_orden(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    filas = filas_de(secciones, TITULO_HALLAZGOS, contexto.investigador.columnas)
    return (
        error_discovery(DSC_07, fila.linea, id=fila.celdas[COLUMNA_ID], esperado=esperado)
        for numero, fila in enumerate(filas, start=NUMERO_INICIAL_ID)
        for esperado in (FORMATO_ID.format(prefijo=contexto.investigador.prefijo, numero=numero),)
        if fila.celdas[COLUMNA_ID] != esperado
    )

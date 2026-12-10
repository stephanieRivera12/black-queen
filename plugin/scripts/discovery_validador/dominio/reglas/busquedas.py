"""Reglas de la tabla de Búsquedas (DSC-08 y DSC-09)."""
from __future__ import annotations

from collections import defaultdict
from itertools import chain
from typing import Iterable

from discovery_validador.constantes import (
    COLUMNA_CONSULTA, COLUMNA_PREGUNTA, COLUMNAS_BUSQUEDAS, DSC_08, DSC_09, MAX_CONSULTAS_POR_PREGUNTA,
    TITULO_BUSQUEDAS,
)
from discovery_validador.dominio.busqueda import normalizar_busqueda, prohibido_presente
from discovery_validador.dominio.contexto import ContextoValidacion, Secciones
from discovery_validador.dominio.errores import error_discovery
from discovery_validador.dominio.reglas.secciones import filas_de
from prd_validador.dominio.markdown import FilaTabla
from prd_validador.dominio.tipos import ErrorValidacion


def _filas(secciones: Secciones) -> Iterable[FilaTabla]:
    return filas_de(secciones, TITULO_BUSQUEDAS, COLUMNAS_BUSQUEDAS)


def consultas_prohibidas(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    encontrados = (
        (fila, prohibido_presente(fila.celdas[COLUMNA_CONSULTA], contexto.terminos.prohibidos))
        for fila in _filas(secciones)
    )
    return (
        error_discovery(DSC_08, fila.linea, consulta=fila.celdas[COLUMNA_CONSULTA], termino=termino)
        for fila, termino in encontrados
        if termino is not None
    )


def consultas_de_mas(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    """Marca cada consulta que sobrepasa el máximo de su pregunta."""
    por_pregunta = defaultdict(list)
    for fila in _filas(secciones):
        por_pregunta[normalizar_busqueda(fila.celdas[COLUMNA_PREGUNTA])].append(fila)
    excedentes = chain.from_iterable(filas[MAX_CONSULTAS_POR_PREGUNTA:] for filas in por_pregunta.values())
    return (
        error_discovery(
            DSC_09, fila.linea, pregunta=fila.celdas[COLUMNA_PREGUNTA], maximo=MAX_CONSULTAS_POR_PREGUNTA
        )
        for fila in excedentes
    )

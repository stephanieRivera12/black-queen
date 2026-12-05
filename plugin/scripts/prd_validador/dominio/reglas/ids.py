from __future__ import annotations

import re
from typing import Iterable, Mapping, Tuple

from prd_validador.constantes import (
    COLUMNA_ID, EJEMPLO_ID, IDS_01, IDS_02, PATRON_CANDIDATO_ID, PREFIJOS_ID,
)
from prd_validador.dominio.markdown import error, subsecciones, tablas
from prd_validador.dominio.tipos import Documento, ErrorValidacion, IdPrd, Modo, Regla

Definicion = Tuple[str, int]


def _es_bien_formado(texto: str) -> bool:
    id_prd = IdPrd.desde_texto(texto)
    return id_prd is not None and id_prd.prefijo in PREFIJOS_ID


def _es_candidato(texto: str) -> bool:
    return bool(re.match(PATRON_CANDIDATO_ID, texto))


def _definiciones_en_titulos(doc: Documento) -> Iterable[Definicion]:
    for seccion in doc.secciones.values():
        for subseccion in subsecciones(seccion):
            palabras = subseccion.titulo.split()
            if palabras:
                yield palabras[0], subseccion.linea


def _definiciones_en_tablas(doc: Documento) -> Iterable[Definicion]:
    for tabla in tablas(doc.lineas):
        if tabla.encabezados and tabla.encabezados[0] == COLUMNA_ID:
            for fila in tabla.filas:
                yield fila.celdas[COLUMNA_ID], fila.linea


def _definiciones(doc: Documento) -> Tuple[Definicion, ...]:
    todas = tuple(_definiciones_en_titulos(doc)) + tuple(_definiciones_en_tablas(doc))
    return tuple(sorted((d for d in todas if _es_candidato(d[0])), key=lambda d: d[1]))


def ids_definidos(doc: Documento) -> Mapping[str, int]:
    bien_formadas = (d for d in _definiciones(doc) if _es_bien_formado(d[0]))
    # Al recorrer al revés, la primera definición de cada ID es la que queda.
    return {id_: linea for id_, linea in reversed(tuple(bien_formadas))}


def regla_ids_bien_formados(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(IDS_01, linea, id=id_, ejemplo=EJEMPLO_ID)
        for id_, linea in _definiciones(doc)
        if not _es_bien_formado(id_)
    )


def regla_ids_unicos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    primera = ids_definidos(doc)
    return tuple(
        error(IDS_02, linea, id=id_)
        for id_, linea in _definiciones(doc)
        if id_ in primera and linea != primera[id_]
    )


REGLAS_IDS: Tuple[Regla, ...] = (regla_ids_bien_formados, regla_ids_unicos)

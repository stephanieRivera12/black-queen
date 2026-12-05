from __future__ import annotations

import re
from typing import Iterable, Mapping, Optional, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, COLUMNA_ID, EJEMPLO_ID, IDS_01, IDS_02, PATRON_CANDIDATO_ID, PREFIJOS_ID,
    PUNTUACION_FINAL_TITULO,
)
from prd_validador.dominio.markdown import error, subsecciones, tablas_de_ids
from prd_validador.dominio.tipos import Documento, ErrorValidacion, IdPrd, Modo, Regla, Seccion

Definicion = Tuple[str, int]


def _es_bien_formado(texto: str) -> bool:
    id_prd = IdPrd.desde_texto(texto)
    return id_prd is not None and id_prd.prefijo in PREFIJOS_ID


def _parece_id(texto: str) -> bool:
    return bool(re.match(PATRON_CANDIDATO_ID, texto))


def id_del_titulo(subseccion: Seccion) -> Optional[str]:
    palabras = subseccion.titulo.split()
    primera = palabras[0].rstrip(PUNTUACION_FINAL_TITULO) if palabras else CADENA_VACIA
    return primera if _parece_id(primera) else None


def etiqueta_de_subseccion(subseccion: Seccion) -> str:
    return id_del_titulo(subseccion) or subseccion.titulo


def ids_con_prefijo(subsecciones_del_titulo: Iterable[Seccion], prefijo: str) -> Tuple[str, ...]:
    """IDs bien formados con ese prefijo en los títulos, sin repetir y en orden."""
    ids = (id_del_titulo(subseccion) for subseccion in subsecciones_del_titulo)
    return tuple(dict.fromkeys(
        identificador for identificador in ids
        if identificador is not None and _es_bien_formado(identificador) and IdPrd.desde_texto(identificador).prefijo == prefijo
    ))


def es_id_bien_formado(texto: str) -> bool:
    return _es_bien_formado(texto)


def _definiciones_en_titulos(doc: Documento) -> Iterable[Definicion]:
    for seccion in doc.secciones.values():
        for subseccion in subsecciones(seccion):
            identificador = id_del_titulo(subseccion)
            if identificador is not None:
                yield identificador, subseccion.linea


def _definiciones_en_tablas(doc: Documento) -> Iterable[Definicion]:
    for tabla in tablas_de_ids(doc.lineas):
        for fila in tabla.filas:
            yield fila.celdas[COLUMNA_ID], fila.linea


def _definiciones(doc: Documento) -> Tuple[Definicion, ...]:
    todas = tuple(_definiciones_en_titulos(doc)) + tuple(_definiciones_en_tablas(doc))
    return tuple(sorted(todas, key=lambda definicion: definicion[1]))


def _primeras_lineas(definiciones: Tuple[Definicion, ...]) -> Mapping[str, int]:
    bien_formadas = tuple(definicion for definicion in definiciones if _es_bien_formado(definicion[0]))
    # Al recorrer al revés, la primera definición de cada ID es la que queda.
    return {identificador: linea for identificador, linea in reversed(bien_formadas)}


def ids_definidos(doc: Documento) -> Mapping[str, int]:
    return _primeras_lineas(_definiciones(doc))


def regla_ids(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    definiciones = _definiciones(doc)
    primeras = _primeras_lineas(definiciones)
    mal_formados = tuple(
        error(IDS_01, linea, id=identificador, ejemplo=EJEMPLO_ID)
        for identificador, linea in definiciones
        if not _es_bien_formado(identificador)
    )
    repetidos = tuple(
        error(IDS_02, linea, id=identificador)
        for identificador, linea in definiciones
        if identificador in primeras and linea != primeras[identificador]
    )
    return mal_formados + repetidos


REGLAS_IDS: Tuple[Regla, ...] = (regla_ids,)

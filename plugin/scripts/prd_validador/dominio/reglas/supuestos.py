from __future__ import annotations

from typing import Iterable, Mapping, Tuple

from prd_validador.constantes import (
    AFECTA_APETITO, CADENA_VACIA, COLUMNA_AFECTA_A, COLUMNA_COMO_SE_VALIDA, COLUMNA_ID,
    COLUMNA_RIESGO, NUMERO_SECCION_SUPUESTOS, SEPARADOR_LISTA, SEPARADOR_VALORES, SUP_01,
    SUP_02, SUP_03, VALORES_RIESGO,
)
from prd_validador.dominio.markdown import FilaTabla, error, tablas
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla


def _supuestos(doc: Documento) -> Tuple[FilaTabla, ...]:
    seccion = doc.secciones.get(NUMERO_SECCION_SUPUESTOS)
    if seccion is None:
        return ()
    return tuple(
        fila
        for tabla in tablas(seccion.cuerpo)
        if tabla.encabezados and tabla.encabezados[0] == COLUMNA_ID
        for fila in tabla.filas
    )


def _elementos(celda: str) -> Tuple[str, ...]:
    partes = (p.strip() for p in celda.split(SEPARADOR_LISTA))
    return tuple(p for p in partes if p)


def afectados(doc: Documento) -> Mapping[str, Tuple[str, ...]]:
    return {
        fila.celdas[COLUMNA_ID]: _elementos(fila.celdas.get(COLUMNA_AFECTA_A, CADENA_VACIA))
        for fila in _supuestos(doc)
    }


def regla_riesgo_valido(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    validos = SEPARADOR_VALORES.join(VALORES_RIESGO)
    return tuple(
        error(SUP_01, fila.linea, supuesto=fila.celdas[COLUMNA_ID],
              riesgo=fila.celdas.get(COLUMNA_RIESGO, CADENA_VACIA), validos=validos)
        for fila in _supuestos(doc)
        if fila.celdas.get(COLUMNA_RIESGO, CADENA_VACIA) not in VALORES_RIESGO
    )


def regla_validacion_presente(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SUP_02, fila.linea, supuesto=fila.celdas[COLUMNA_ID])
        for fila in _supuestos(doc)
        if not fila.celdas.get(COLUMNA_COMO_SE_VALIDA, CADENA_VACIA)
    )


def regla_afecta_a_existente(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    existentes = ids_definidos(doc)
    return tuple(
        error(SUP_03, fila.linea, supuesto=fila.celdas[COLUMNA_ID], id=elemento)
        for fila in _supuestos(doc)
        for elemento in _elementos(fila.celdas.get(COLUMNA_AFECTA_A, CADENA_VACIA))
        if elemento != AFECTA_APETITO and elemento not in existentes
    )


REGLAS_SUPUESTOS: Tuple[Regla, ...] = (
    regla_riesgo_valido,
    regla_validacion_presente,
    regla_afecta_a_existente,
)

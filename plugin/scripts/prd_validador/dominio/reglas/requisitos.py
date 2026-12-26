from __future__ import annotations

import re
from typing import Iterable, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, CATEGORIA_USO_ESPERADO, CATEGORIAS_NFR, COLUMNA_CATEGORIA, COLUMNA_HISTORIA,
    COLUMNA_ID, COLUMNA_REQUISITO, COLUMNAS_RESTRICCION, CONECTOR_SI, FRASE_OBLIGATORIA, INICIO_CONDICIONAL,
    INICIOS_EARS, NUMERO_SECCION_HISTORIAS, NUMERO_SECCION_REQUISITOS, PATRON_CIFRA, REQ_01, REQ_02,
    REQ_03, REQ_04, RST_01, SEPARADOR_VALORES, SUBSECCION_FUNCIONALES, SUBSECCION_NO_FUNCIONALES,
    SUBSECCION_RESTRICCIONES,
)
from prd_validador.dominio.markdown import (
    FilaTabla, error, es_subseccion, filas_de_ids, normalizar_comparacion, subsecciones_de_seccion,
)
from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla


def _filas_de(doc: Documento, titulo: str) -> Tuple[FilaTabla, ...]:
    """Filas de las tablas de la subsección `titulo` (admite "(opcional)")."""
    subsecciones = subsecciones_de_seccion(doc, NUMERO_SECCION_REQUISITOS) or ()
    return tuple(
        fila
        for subseccion in subsecciones
        if es_subseccion(subseccion, titulo)
        for fila in filas_de_ids(subseccion.cuerpo)
    )


def _celda(fila: FilaTabla, columna: str) -> str:
    return fila.celdas.get(columna, CADENA_VACIA).strip()


def _es_ears(requisito: str) -> bool:
    texto = normalizar_comparacion(requisito)
    empieza_bien = texto.startswith(INICIOS_EARS)
    condicional_completo = not texto.startswith(INICIO_CONDICIONAL) or CONECTOR_SI in texto
    return empieza_bien and condicional_completo and FRASE_OBLIGATORIA in texto


def regla_forma_ears(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(REQ_01, fila.linea, requisito=_celda(fila, COLUMNA_ID))
        for fila in _filas_de(doc, SUBSECCION_FUNCIONALES)
        if not _es_ears(_celda(fila, COLUMNA_REQUISITO))
    )


def regla_historia_del_requisito(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    # Si la sección 6 falta, SEC-01 ya lo reporta y no se juzga el ID.
    if NUMERO_SECCION_HISTORIAS not in doc.secciones:
        return ()
    existentes = historias_definidas(doc)
    return tuple(
        error(REQ_02, fila.linea, requisito=_celda(fila, COLUMNA_ID), historia=_celda(fila, COLUMNA_HISTORIA))
        for fila in _filas_de(doc, SUBSECCION_FUNCIONALES)
        if _celda(fila, COLUMNA_HISTORIA) not in existentes
    )


def _categoria(fila: FilaTabla) -> str:
    return normalizar_comparacion(_celda(fila, COLUMNA_CATEGORIA))


def regla_categoria_no_funcional(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(REQ_03, fila.linea, requisito=_celda(fila, COLUMNA_ID),
              categoria=_celda(fila, COLUMNA_CATEGORIA), validas=SEPARADOR_VALORES.join(CATEGORIAS_NFR))
        for fila in _filas_de(doc, SUBSECCION_NO_FUNCIONALES)
        if _categoria(fila) not in CATEGORIAS_NFR
    )


def regla_uso_esperado_con_cifra(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(REQ_04, fila.linea, requisito=_celda(fila, COLUMNA_ID))
        for fila in _filas_de(doc, SUBSECCION_NO_FUNCIONALES)
        if _categoria(fila) == CATEGORIA_USO_ESPERADO
        and not re.search(PATRON_CIFRA, _celda(fila, COLUMNA_REQUISITO))
    )


def regla_restricciones_completas(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(RST_01, fila.linea, restriccion=_celda(fila, COLUMNA_ID), columna=columna)
        for fila in _filas_de(doc, SUBSECCION_RESTRICCIONES)
        for columna in COLUMNAS_RESTRICCION
        if not _celda(fila, columna)
    )


REGLAS_REQUISITOS: Tuple[Regla, ...] = (
    regla_forma_ears,
    regla_historia_del_requisito,
    regla_categoria_no_funcional,
    regla_uso_esperado_con_cifra,
    regla_restricciones_completas,
)

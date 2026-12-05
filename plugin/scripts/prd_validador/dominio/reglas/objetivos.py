from __future__ import annotations

import re
from typing import Iterable, Optional, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, COLUMNA_ID, COLUMNA_LINEA_BASE, COLUMNAS_KPI, GUA_01, KPI_01, KPI_02, KPI_03, NUMERO_SECCION_OBJETIVOS,
    NUMERO_SECCION_SEGMENTOS, NUMERO_SECCION_SUPUESTOS, OBJ_01, OBJ_02, PATRON_LINEA_SEGMENTOS,
    PREFIJO_OBJETIVO, RANGO_KPI_POR_OBJETIVO, RANGO_OBJETIVOS, SEPARADOR_LISTA, SUBSECCION_GUARDA,
    VALOR_SIN_DATO,
)
from prd_validador.dominio.markdown import FilaTabla, error, es_subseccion, subsecciones_de_seccion, tablas_de_ids
from prd_validador.dominio.reglas.ids import etiqueta_de_subseccion, ids_con_prefijo
from prd_validador.dominio.reglas.segmentos import segmentos_definidos
from prd_validador.dominio.reglas.supuestos import afectados
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla, Seccion


def _subsecciones_de_la_seccion_4(doc: Documento) -> Optional[Tuple[Seccion, ...]]:
    return subsecciones_de_seccion(doc, NUMERO_SECCION_OBJETIVOS)


def _es_guarda(subseccion: Seccion) -> bool:
    return es_subseccion(subseccion, SUBSECCION_GUARDA)


def _objetivos(doc: Documento) -> Tuple[Seccion, ...]:
    """Cada `###` de la sección 4 salvo la guarda es un objetivo, aunque su ID esté mal formado."""
    return tuple(
        subseccion for subseccion in (_subsecciones_de_la_seccion_4(doc) or ()) if not _es_guarda(subseccion)
    )


def objetivos_definidos(doc: Documento) -> Tuple[str, ...]:
    """Solo los objetivos de la sección 4 cuyo ID es OBJ-NNN bien formado."""
    return ids_con_prefijo(_objetivos(doc), PREFIJO_OBJETIVO)


def _filas_de_tablas(seccion: Seccion) -> Tuple[FilaTabla, ...]:
    return tuple(fila for tabla in tablas_de_ids(seccion.cuerpo) for fila in tabla.filas)


def _segmentos_citados(objetivo: Seccion) -> Optional[Tuple[str, ...]]:
    """Los IDs de la línea `Segmentos:`; None si la línea no está."""
    for linea in objetivo.cuerpo:
        coincidencia = re.match(PATRON_LINEA_SEGMENTOS, linea.texto)
        if coincidencia:
            partes = (parte.strip() for parte in coincidencia.group(1).split(SEPARADOR_LISTA))
            return tuple(parte for parte in partes if parte)
    return None


def _segmentos_son_validos(doc: Documento, objetivo: Seccion) -> bool:
    citados = _segmentos_citados(objetivo)
    if not citados:
        return False
    if NUMERO_SECCION_SEGMENTOS not in doc.secciones:
        return True
    existentes = segmentos_definidos(doc)
    return all(id_ in existentes for id_ in citados)


def regla_cantidad_de_objetivos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if NUMERO_SECCION_OBJETIVOS not in doc.secciones:
        return ()
    minimo, maximo = RANGO_OBJETIVOS
    cantidad = len(_objetivos(doc))
    if minimo <= cantidad <= maximo:
        return ()
    return (error(OBJ_01, doc.secciones[NUMERO_SECCION_OBJETIVOS].linea, cantidad=cantidad),)


def regla_segmentos_del_objetivo(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(OBJ_02, objetivo.linea, objetivo=etiqueta_de_subseccion(objetivo))
        for objetivo in _objetivos(doc)
        if not _segmentos_son_validos(doc, objetivo)
    )


def _cantidad_de_kpi(objetivo: Seccion) -> int:
    return len(_filas_de_tablas(objetivo))


def regla_cantidad_de_kpi(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    minimo, maximo = RANGO_KPI_POR_OBJETIVO
    return tuple(
        error(KPI_01, objetivo.linea, objetivo=etiqueta_de_subseccion(objetivo),
              cantidad=_cantidad_de_kpi(objetivo))
        for objetivo in _objetivos(doc)
        if not minimo <= _cantidad_de_kpi(objetivo) <= maximo
    )


def _kpi_de_todos_los_objetivos(doc: Documento) -> Tuple[FilaTabla, ...]:
    return tuple(fila for objetivo in _objetivos(doc) for fila in _filas_de_tablas(objetivo))


def regla_columnas_del_kpi(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    columnas_a_completar = tuple(columna for columna in COLUMNAS_KPI if columna != COLUMNA_ID)
    return tuple(
        error(KPI_02, fila.linea, kpi=fila.celdas[COLUMNA_ID], columna=columna)
        for fila in _kpi_de_todos_los_objetivos(doc)
        for columna in columnas_a_completar
        if not fila.celdas.get(columna, CADENA_VACIA)
    )


def _es_sin_dato(fila: FilaTabla) -> bool:
    return fila.celdas.get(COLUMNA_LINEA_BASE, CADENA_VACIA).casefold() == VALOR_SIN_DATO


def regla_sin_dato_con_supuesto(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if NUMERO_SECCION_SUPUESTOS not in doc.secciones:
        return ()
    cubiertos = {id_ for lista in afectados(doc).values() for id_ in lista}
    return tuple(
        error(KPI_03, fila.linea, kpi=fila.celdas[COLUMNA_ID])
        for fila in _kpi_de_todos_los_objetivos(doc)
        if _es_sin_dato(fila) and fila.celdas[COLUMNA_ID] not in cubiertos
    )


def _guardas(doc: Documento) -> Tuple[Seccion, ...]:
    return tuple(subseccion for subseccion in _subsecciones_de_la_seccion_4(doc) or () if _es_guarda(subseccion))


def regla_metricas_de_guarda(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_OBJETIVOS)
    if seccion is None or any(_filas_de_tablas(guarda) for guarda in _guardas(doc)):
        return ()
    return (error(GUA_01, seccion.linea),)


REGLAS_OBJETIVOS: Tuple[Regla, ...] = (
    regla_cantidad_de_objetivos,
    regla_segmentos_del_objetivo,
    regla_cantidad_de_kpi,
    regla_columnas_del_kpi,
    regla_sin_dato_con_supuesto,
    regla_metricas_de_guarda,
)

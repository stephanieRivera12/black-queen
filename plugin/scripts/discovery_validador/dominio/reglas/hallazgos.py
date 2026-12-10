"""Reglas de cada fila de Hallazgos (DSC-03 a DSC-06)."""
from __future__ import annotations

from typing import Iterable
from urllib.parse import urlparse

from discovery_validador.constantes import (
    COLUMNA_CITA, COLUMNA_FECHA, COLUMNA_FUENTE, COLUMNA_TIPO, DSC_03, DSC_04, DSC_05, DSC_06,
    ESQUEMAS_FUENTE, MAX_CARACTERES_CITA, SEPARADOR_COLUMNAS, SIN_FILAS, TIPOS_MERCADO, TITULO_HALLAZGOS,
)
from discovery_validador.dominio.contexto import ContextoValidacion, Secciones
from discovery_validador.dominio.errores import error_discovery
from discovery_validador.dominio.fecha import es_futura, leer_fecha_fuente
from discovery_validador.dominio.reglas.secciones import filas_de
from discovery_validador.dominio.tipos import Investigador
from prd_validador.dominio.markdown import FilaTabla
from prd_validador.dominio.tipos import ErrorValidacion


def _filas(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[FilaTabla]:
    return filas_de(secciones, TITULO_HALLAZGOS, contexto.investigador.columnas)


def fuente_invalida(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    return (
        error_discovery(DSC_03, fila.linea, fuente=fila.celdas[COLUMNA_FUENTE])
        for fila in _filas(secciones, contexto)
        if not _es_url_con_host(fila.celdas[COLUMNA_FUENTE])
    )


def cita_invalida(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    return (
        error_discovery(DSC_04, fila.linea, maximo=MAX_CARACTERES_CITA)
        for fila in _filas(secciones, contexto)
        if not SIN_FILAS < len(fila.celdas[COLUMNA_CITA]) <= MAX_CARACTERES_CITA
    )


def fecha_invalida(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    return (
        error_discovery(DSC_05, fila.linea, fecha=fila.celdas[COLUMNA_FECHA])
        for fila in _filas(secciones, contexto)
        if _fecha_rechazada(fila.celdas[COLUMNA_FECHA], contexto)
    )


def tipo_invalido(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    if contexto.investigador is not Investigador.MERCADO:
        return ()
    return (
        error_discovery(
            DSC_06, fila.linea, tipo=fila.celdas[COLUMNA_TIPO], validos=SEPARADOR_COLUMNAS.join(TIPOS_MERCADO)
        )
        for fila in _filas(secciones, contexto)
        if fila.celdas[COLUMNA_TIPO] not in TIPOS_MERCADO
    )


def _es_url_con_host(texto: str) -> bool:
    try:
        url = urlparse(texto)
        return url.scheme in ESQUEMAS_FUENTE and bool(url.hostname)
    except ValueError:
        return False


def _fecha_rechazada(texto: str, contexto: ContextoValidacion) -> bool:
    return leer_fecha_fuente(texto) is None or es_futura(texto, contexto.hoy)

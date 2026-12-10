"""Estructura del archivo: secciones, columnas y vacío de Hallazgos (DSC-01, 02 y 10)."""
from __future__ import annotations

from typing import Iterable, Optional, Sequence, Tuple

from discovery_validador.constantes import (
    COLUMNAS_BUSQUEDAS, DSC_01, DSC_02, DSC_10, LINEAS_DE_CABECERA, LINEA_DEL_ARCHIVO, SEPARADOR_COLUMNAS, SIN_FILAS,
    TITULO_BUSQUEDAS, TITULO_HALLAZGOS, TITULO_SIN_DATOS,
)
from discovery_validador.dominio.contexto import ContextoValidacion, Secciones
from discovery_validador.dominio.errores import error_discovery
from prd_validador.dominio.markdown import FilaTabla, Tabla, normalizar_comparacion, tablas, vinetas
from prd_validador.dominio.tipos import ErrorValidacion, Linea

TITULOS_REQUERIDOS = (TITULO_HALLAZGOS, TITULO_BUSQUEDAS, TITULO_SIN_DATOS)


def cuerpo_de(secciones: Secciones, titulo: str) -> Optional[Tuple[Linea, ...]]:
    return secciones.get(normalizar_comparacion(titulo))


def tabla_de(secciones: Secciones, titulo: str) -> Optional[Tabla]:
    cuerpo = cuerpo_de(secciones, titulo) or ()
    return next(iter(tablas(cuerpo)), None)


def filas_de(secciones: Secciones, titulo: str, columnas: Sequence[str]) -> Tuple[FilaTabla, ...]:
    """Las filas de la tabla de la sección; vacío si faltan o sobran columnas (eso ya es DSC-02)."""
    tabla = tabla_de(secciones, titulo)
    return tabla.filas if tabla is not None and tabla.encabezados == tuple(columnas) else ()


def secciones_faltantes(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    return (
        error_discovery(DSC_01, LINEA_DEL_ARCHIVO, titulo=titulo)
        for titulo in TITULOS_REQUERIDOS
        if cuerpo_de(secciones, titulo) is None
    )


def columnas_incorrectas(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    esperadas = (
        (TITULO_HALLAZGOS, contexto.investigador.columnas),
        (TITULO_BUSQUEDAS, COLUMNAS_BUSQUEDAS),
    )
    return (
        error_discovery(
            DSC_02, _linea_de_seccion(cuerpo_de(secciones, titulo)),
            titulo=titulo, columnas=SEPARADOR_COLUMNAS.join(columnas),
        )
        for titulo, columnas in esperadas
        if cuerpo_de(secciones, titulo) is not None and _encabezados(secciones, titulo) != tuple(columnas)
    )


def sin_hallazgos_ni_explicacion(secciones: Secciones, contexto: ContextoValidacion) -> Iterable[ErrorValidacion]:
    hallazgos = tabla_de(secciones, TITULO_HALLAZGOS)
    sin_datos = cuerpo_de(secciones, TITULO_SIN_DATOS)
    hay_filas = hallazgos is not None and len(hallazgos.filas) > SIN_FILAS
    if sin_datos is None or hay_filas or vinetas(sin_datos):
        return ()
    return (error_discovery(DSC_10, _linea_de_seccion(cuerpo_de(secciones, TITULO_HALLAZGOS))),)


def _encabezados(secciones: Secciones, titulo: str) -> Optional[Tuple[str, ...]]:
    tabla = tabla_de(secciones, titulo)
    return None if tabla is None else tabla.encabezados


def _linea_de_seccion(cuerpo: Optional[Tuple[Linea, ...]]) -> int:
    """La cabecera está justo antes de la primera línea del cuerpo."""
    return cuerpo[0].numero - LINEAS_DE_CABECERA if cuerpo else LINEA_DEL_ARCHIVO

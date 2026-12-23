from __future__ import annotations

import re
from typing import Callable, Iterable, Mapping, Optional, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, CAMPO_ESTADO, CAMPO_VERSION, COLUMNA_HISTORIAL_FECHA, COLUMNA_HISTORIAL_ORIGEN,
    COLUMNA_HISTORIAL_QUE, COLUMNA_HISTORIAL_QUIEN, COLUMNA_HISTORIAL_REAPROBADO,
    COLUMNA_HISTORIAL_VERSION, COLUMNAS_HISTORIAL, ESPERADO_FECHA, ESPERADO_HISTORIAL_TEXTO,
    ESPERADO_UNO_DE, ESTADO_APROBADO, ESTADO_EN_REVISION, HST_01, HST_02, HST_03, HST_04, HST_05,
    MOTIVO_REAPROBADA_EN_REVISION, MOTIVO_SIN_REAPROBAR_ANTERIOR, MOTIVO_SIN_REAPROBAR_APROBADO,
    ORIGENES_HISTORIAL, PATRON_VERSION, PRIMERA_VERSION, SEPARADOR_VALORES, VERSION_DESDE_LA_QUE_SE_EXIGE,
)
from prd_validador.dominio.markdown import (
    FilaTabla, Tabla, error, es_fecha_valida, lineas_del_historial, tablas,
)
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla

Predicado = Callable[[str], bool]


def _es_texto(valor: str) -> bool:
    return bool(valor)


def _es_fecha_o_vacia(valor: str) -> bool:
    return not valor or es_fecha_valida(valor)


# columna -> (predicado de validez, descripción de lo esperado)
COMPROBACIONES_DE_FILA: Mapping[str, Tuple[Predicado, str]] = {
    COLUMNA_HISTORIAL_FECHA: (es_fecha_valida, ESPERADO_FECHA),
    COLUMNA_HISTORIAL_QUIEN: (_es_texto, ESPERADO_HISTORIAL_TEXTO),
    COLUMNA_HISTORIAL_QUE: (_es_texto, ESPERADO_HISTORIAL_TEXTO),
    COLUMNA_HISTORIAL_ORIGEN: (
        lambda valor: valor in ORIGENES_HISTORIAL,
        ESPERADO_UNO_DE.format(valores=SEPARADOR_VALORES.join(ORIGENES_HISTORIAL)),
    ),
    COLUMNA_HISTORIAL_REAPROBADO: (_es_fecha_o_vacia, ESPERADO_FECHA),
}


def _celda(fila: FilaTabla, columna: str) -> str:
    return fila.celdas.get(columna, CADENA_VACIA).strip()


def _tabla_del_historial(doc: Documento) -> Optional[Tabla]:
    lineas = lineas_del_historial(doc)
    return None if lineas is None else next(iter(tablas(lineas)), None)


def _linea_del_historial(doc: Documento) -> int:
    lineas = lineas_del_historial(doc) or ()
    return lineas[0].numero if lineas else doc.linea_fin_encabezado


def filas_del_historial(doc: Documento) -> Tuple[FilaTabla, ...]:
    tabla = _tabla_del_historial(doc)
    return () if tabla is None else tabla.filas


def _filas_con_columnas_correctas(doc: Documento) -> Tuple[FilaTabla, ...]:
    tabla = _tabla_del_historial(doc)
    return tabla.filas if tabla is not None and tabla.encabezados == COLUMNAS_HISTORIAL else ()


def _version_del_prd(doc: Documento) -> Optional[int]:
    valor = (doc.encabezado or {}).get(CAMPO_VERSION, CADENA_VACIA)
    return int(valor) if re.match(PATRON_VERSION, valor) else None


def _fila_fuera_de_secuencia(filas: Tuple[FilaTabla, ...], version: int) -> Optional[FilaTabla]:
    desviada = next(
        (fila for posicion, fila in enumerate(filas, start=PRIMERA_VERSION)
         if _celda(fila, COLUMNA_HISTORIAL_VERSION) != str(posicion)),
        None,
    )
    ultima = filas[-1]
    return desviada or (ultima if _celda(ultima, COLUMNA_HISTORIAL_VERSION) != str(version) else None)


def _motivo_de_reaprobacion_incoherente(fila: FilaTabla, es_ultima: bool, estado: str) -> Optional[str]:
    reaprobada = bool(_celda(fila, COLUMNA_HISTORIAL_REAPROBADO))
    if not es_ultima:
        return None if reaprobada else MOTIVO_SIN_REAPROBAR_ANTERIOR
    if estado == ESTADO_APROBADO and not reaprobada:
        return MOTIVO_SIN_REAPROBAR_APROBADO
    if estado == ESTADO_EN_REVISION and reaprobada:
        return MOTIVO_REAPROBADA_EN_REVISION
    return None


def regla_historial_exigido(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    version = _version_del_prd(doc)
    if version is not None and version >= VERSION_DESDE_LA_QUE_SE_EXIGE and lineas_del_historial(doc) is None:
        yield error(HST_01, doc.linea_fin_encabezado, version=version)


def regla_columnas_del_historial(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if lineas_del_historial(doc) is None:
        return
    tabla = _tabla_del_historial(doc)
    if tabla is None or tabla.encabezados != COLUMNAS_HISTORIAL:
        yield error(HST_02, _linea_del_historial(doc), columnas=SEPARADOR_VALORES.join(COLUMNAS_HISTORIAL))


def regla_versiones_consecutivas(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    version = _version_del_prd(doc)
    tabla = _tabla_del_historial(doc)
    if version is None or tabla is None or tabla.encabezados != COLUMNAS_HISTORIAL:
        return
    culpable = _fila_fuera_de_secuencia(tabla.filas, version) if tabla.filas else None
    if culpable is not None or not tabla.filas:
        linea = culpable.linea if culpable is not None else _linea_del_historial(doc)
        yield error(HST_03, linea, version=version)


def regla_celdas_validas(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(HST_04, fila.linea, fila=_celda(fila, COLUMNA_HISTORIAL_VERSION),
              columna=columna, valor=_celda(fila, columna), esperado=esperado)
        for fila in _filas_con_columnas_correctas(doc)
        for columna, (es_valida, esperado) in COMPROBACIONES_DE_FILA.items()
        if not es_valida(_celda(fila, columna))
    )


def regla_reaprobacion_coherente(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    filas = _filas_con_columnas_correctas(doc)
    estado = (doc.encabezado or {}).get(CAMPO_ESTADO, CADENA_VACIA)
    revisadas = tuple(
        (fila, _motivo_de_reaprobacion_incoherente(fila, fila is filas[-1], estado)) for fila in filas
    )
    return tuple(
        error(HST_05, fila.linea, fila=_celda(fila, COLUMNA_HISTORIAL_VERSION), motivo=motivo)
        for fila, motivo in revisadas if motivo is not None
    )


REGLAS_HISTORIAL: Tuple[Regla, ...] = (
    regla_historial_exigido,
    regla_columnas_del_historial,
    regla_versiones_consecutivas,
    regla_celdas_validas,
    regla_reaprobacion_coherente,
)

"""Reglas de cómo funciona y qué se mide (AQR-08), y de lo que vence en cada ficha (AQF-05).

Si lo decidido alcanza para este producto, lo juzga el revisor."""
from __future__ import annotations

import re
from typing import FrozenSet, Iterator, Tuple

from arquitectura_validador.constantes import (
    AQF_05, AQR_08, ARREGLO_DONDE, ARREGLO_KPI_AUSENTE, ARREGLO_KPI_INEXISTENTE, ARREGLO_KPI_REPETIDO,
    ARREGLO_KPI_SIN_DETALLE, ARREGLO_TEMA, ARREGLO_VENCIMIENTO_SIN_DECIDIR, COLUMNAS_MEDICION, COLUMNAS_VENCIMIENTOS,
    COLUMNA_DONDE, COLUMNA_KPI, COLUMNA_QUE_SE_REGISTRA, HAY_KPI, MOTIVO_DONDE, MOTIVO_KPI_AUSENTE,
    MOTIVO_KPI_INEXISTENTE, MOTIVO_KPI_REPETIDO, MOTIVO_KPI_SIN_DETALLE, MOTIVO_VENCIMIENTO_SIN_DECIDIR, PATRON_DONDE,
    PATRON_ID_KPI, PREFIJO_KPI, SECCION_FUNCIONAMIENTO, SECCION_MEDICION, SECCION_VENCIMIENTOS,
    TEMAS_DE_FUNCIONAMIENTO,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo
from arquitectura_validador.dominio.partes import decide, esta_pendiente, limpia
from arquitectura_validador.dominio.prd import ids_del_prd
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos
from arquitectura_validador.dominio.reglas.secciones import (
    Forma, TablaLeida, Temas, defectos_de_temas, errores_de, ids_nombrados, leer_tabla,
)
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.markdown import FilaTabla
from ux_validador.dominio.errores import citar

_TEMAS = Temas(SECCION_FUNCIONAMIENTO, tuple((tema, ARREGLO_TEMA) for tema in TEMAS_DE_FUNCIONAMIENTO))
_FORMA_VENCIMIENTOS = Forma(SECCION_VENCIMIENTOS, COLUMNAS_VENCIMIENTOS)


def reglas_funcionamiento(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    return (
        *_del_rfc(documentos),
        *(e for ficha in documentos.fichas for e in errores_de(ficha, AQF_05, _defectos_de_vencimientos(ficha))),
    )


def _del_rfc(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    rfc = documentos.rfc
    if rfc is None:
        return ()
    return errores_de(rfc, AQR_08, (*defectos_de_temas(rfc, _TEMAS), *_defectos_de_medicion(rfc, documentos)))


def _defectos_de_medicion(rfc: DocumentoArq, documentos: DocumentosExigidos) -> Iterator[Hallazgo]:
    del_prd = ids_del_prd(documentos.prd, (PREFIJO_KPI,))
    tabla = leer_tabla(rfc, Forma(SECCION_MEDICION, COLUMNAS_MEDICION, HAY_KPI if del_prd else CADENA_VACIA))
    if tabla is None:
        return
    yield from tabla.defectos
    if not tabla.filas:
        return
    if documentos.prd is not None:
        yield from _defectos_de_ids(tabla, frozenset(del_prd))
    yield from (h for fila in tabla.filas if not esta_pendiente(fila) for h in _defectos_de_kpi(fila))


def _defectos_de_ids(tabla: TablaLeida, del_prd: FrozenSet[str]) -> Iterator[Hallazgo]:
    lineas, veces = ids_nombrados(tabla, COLUMNA_KPI, PATRON_ID_KPI)
    for identificador, linea in lineas.items():
        if identificador not in del_prd:
            yield linea, MOTIVO_KPI_INEXISTENTE.format(id=identificador), ARREGLO_KPI_INEXISTENTE
        elif veces[identificador] > 1:
            yield linea, MOTIVO_KPI_REPETIDO.format(id=identificador), ARREGLO_KPI_REPETIDO
    yield from (
        (tabla.linea, MOTIVO_KPI_AUSENTE.format(id=identificador), ARREGLO_KPI_AUSENTE)
        for identificador in sorted(del_prd.difference(lineas))
    )


def _defectos_de_kpi(fila: FilaTabla) -> Iterator[Hallazgo]:
    donde = limpia(fila.celdas[COLUMNA_DONDE])
    if re.fullmatch(PATRON_DONDE, donde) is None:
        yield fila.linea, MOTIVO_DONDE.format(valor=citar(donde)), ARREGLO_DONDE
    if not decide(fila.celdas[COLUMNA_QUE_SE_REGISTRA]):
        kpi = citar(limpia(fila.celdas[COLUMNA_KPI]))
        yield fila.linea, MOTIVO_KPI_SIN_DETALLE.format(id=kpi), ARREGLO_KPI_SIN_DETALLE


def _defectos_de_vencimientos(ficha: DocumentoArq) -> Iterator[Hallazgo]:
    tabla = leer_tabla(ficha, _FORMA_VENCIMIENTOS)
    if tabla is None:
        return
    yield from tabla.defectos
    yield from (
        (fila.linea, MOTIVO_VENCIMIENTO_SIN_DECIDIR.format(columna=columna), ARREGLO_VENCIMIENTO_SIN_DECIDIR)
        for fila in tabla.filas if not esta_pendiente(fila)
        for columna in COLUMNAS_VENCIMIENTOS if not decide(fila.celdas[columna])
    )

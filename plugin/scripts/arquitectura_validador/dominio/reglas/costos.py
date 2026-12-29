"""Cuánto cuesta cada pieza al mes y desde qué gasto se avisa (AQR-11).

Si el precio es cierto y no falta ninguna pieza, lo juzga el revisor."""
from __future__ import annotations

import re
from typing import Iterator, Tuple

from arquitectura_validador.constantes import (
    AQR_11, ARREGLO_AVISO_DE_GASTO_MAL_ESCRITO, ARREGLO_COSTO, ARREGLO_COSTO_SIN_FUENTE, ARREGLO_PIEZA_SIN_NOMBRE,
    ARREGLO_SIN_AVISO_DE_GASTO, ARREGLO_SIN_CONFIRMAR_SIN_FUENTE, COLUMNAS_COSTOS, COLUMNAS_DE_COSTO,
    COLUMNA_FUENTE, COLUMNA_PIEZA, MOTIVO_AVISO_DE_GASTO_MAL_ESCRITO, MOTIVO_COSTO, MOTIVO_COSTO_SIN_FUENTE,
    MOTIVO_PIEZA_SIN_NOMBRE, MOTIVO_SIN_AVISO_DE_GASTO, MOTIVO_SIN_CONFIRMAR_SIN_FUENTE, PATRON_COSTO,
    PATRON_ENLACE_SEGURO, PATRON_FECHA, PATRON_GASTO_Y_QUIEN, PATRON_LINEA_DE_GASTO, PATRON_URL, SECCION_COSTOS,
    SIN_CONFIRMAR,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo
from arquitectura_validador.dominio.lectura import seccion_de, sin_enfasis
from arquitectura_validador.dominio.partes import decide, esta_pendiente, limpia
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos
from arquitectura_validador.dominio.reglas.secciones import Forma, errores_de, leer_tabla
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA, MARCA_POR_ACLARAR
from prd_validador.dominio.markdown import FilaTabla, es_fecha_valida, normalizar_comparacion
from prd_validador.dominio.tipos import Linea
from ux_validador.dominio.errores import citar

_FORMA = Forma(SECCION_COSTOS, COLUMNAS_COSTOS)


def reglas_costos(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    rfc = documentos.rfc
    return () if rfc is None else errores_de(rfc, AQR_11, _defectos_de_costos(rfc))


def _defectos_de_costos(rfc: DocumentoArq) -> Iterator[Hallazgo]:
    tabla = leer_tabla(rfc, _FORMA)
    if tabla is None:
        return
    yield from tabla.defectos
    if not tabla.filas:
        return
    yield from (h for fila in tabla.filas if not esta_pendiente(fila) for h in _defectos_de_fila(fila))
    yield from _defectos_del_aviso(rfc, tabla.linea)


def _defectos_de_fila(fila: FilaTabla) -> Iterator[Hallazgo]:
    if not decide(fila.celdas[COLUMNA_PIEZA]):
        yield fila.linea, MOTIVO_PIEZA_SIN_NOMBRE, ARREGLO_PIEZA_SIN_NOMBRE
    costos = {columna: limpia(fila.celdas[columna]) for columna in COLUMNAS_DE_COSTO}
    yield from (
        (fila.linea, MOTIVO_COSTO.format(columna=columna, valor=citar(costo)), ARREGLO_COSTO)
        for columna, costo in costos.items() if not (_es_precio(costo) or _esta_sin_confirmar(costo))
    )
    fuente = fila.celdas[COLUMNA_FUENTE]
    if any(map(_es_precio, costos.values())):
        if not _es_consultada(fuente):
            yield fila.linea, MOTIVO_COSTO_SIN_FUENTE, ARREGLO_COSTO_SIN_FUENTE
    elif not decide(fuente):
        yield fila.linea, MOTIVO_SIN_CONFIRMAR_SIN_FUENTE, ARREGLO_SIN_CONFIRMAR_SIN_FUENTE


def _es_precio(costo: str) -> bool:
    return re.fullmatch(PATRON_COSTO, costo) is not None


def _esta_sin_confirmar(costo: str) -> bool:
    return normalizar_comparacion(costo) == SIN_CONFIRMAR


def _es_consultada(fuente: str) -> bool:
    """Una fecha dentro de la dirección no dice cuándo se consultó."""
    fechas = re.findall(PATRON_FECHA, re.sub(PATRON_URL, CADENA_VACIA, fuente))
    return re.search(PATRON_ENLACE_SEGURO, fuente) is not None and any(map(es_fecha_valida, fechas))


def _defectos_del_aviso(rfc: DocumentoArq, linea_de_la_tabla: int) -> Iterator[Hallazgo]:
    leidas = ((linea.numero, re.match(PATRON_LINEA_DE_GASTO, sin_enfasis(linea.texto))) for linea in _cuerpo(rfc))
    avisos = tuple((numero, leida["dicho"]) for numero, leida in leidas if leida)
    if not avisos:
        yield linea_de_la_tabla, MOTIVO_SIN_AVISO_DE_GASTO, ARREGLO_SIN_AVISO_DE_GASTO
    elif not any(_dice_cuanto_y_a_quien(dicho) for _, dicho in avisos):
        numero, dicho = avisos[0]
        motivo = MOTIVO_AVISO_DE_GASTO_MAL_ESCRITO.format(dicho=citar(dicho))
        yield numero, motivo, ARREGLO_AVISO_DE_GASTO_MAL_ESCRITO


def _cuerpo(rfc: DocumentoArq) -> Tuple[Linea, ...]:
    return tuple(seccion_de(rfc, SECCION_COSTOS).cuerpo)


def _dice_cuanto_y_a_quien(dicho: str) -> bool:
    """Una duda marcada la frena `--estricto`."""
    aviso = re.match(PATRON_GASTO_Y_QUIEN, dicho)
    return MARCA_POR_ACLARAR in dicho or (aviso is not None and decide(aviso["quien"]))

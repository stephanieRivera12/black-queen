"""Reglas del mapa de decisiones (AQD-04)."""
from __future__ import annotations

from typing import Iterator, Tuple

from arquitectura_validador.constantes import (
    AQD_04, ARREGLO_ESTADO_DECISION, ARREGLO_SIN_RESULTADO, ARREGLO_SIN_TABLA, COLUMNA_ESTADO_DECISION,
    COLUMNA_RESULTADO, COLUMNAS_DECISIONES, MOTIVO_ESTADO_DECISION, MOTIVO_SIN_RESULTADO, MOTIVO_SIN_TABLA,
    SEPARADOR_COLUMNAS, SEPARADOR_ESTADOS, SIN_RESULTADO,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import sin_codigo
from arquitectura_validador.dominio.tipos import DocumentoArq, EstadoDecision
from prd_validador.constantes import LINEA_INICIAL
from prd_validador.dominio.markdown import FilaTabla, tablas


def reglas_decisiones(documento: DocumentoArq) -> Tuple[ErrorArq, ...]:
    propias = tuple(t for t in tablas(sin_codigo(documento.lineas)) if t.encabezados == COLUMNAS_DECISIONES)
    if not propias:
        arreglo = ARREGLO_SIN_TABLA.format(columnas=SEPARADOR_COLUMNAS.join(COLUMNAS_DECISIONES))
        return (error_arq(documento.ruta, AQD_04, LINEA_INICIAL, motivo=MOTIVO_SIN_TABLA, arreglo=arreglo),)
    return tuple(
        error_arq(documento.ruta, AQD_04, fila.linea, motivo=motivo, arreglo=arreglo)
        for tabla in propias
        for fila in tabla.filas
        for motivo, arreglo in _defectos(fila)
    )


def _defectos(fila: FilaTabla) -> Iterator[Tuple[str, str]]:
    estado = fila.celdas[COLUMNA_ESTADO_DECISION]
    permitidos = tuple(estado.value for estado in EstadoDecision)
    if estado not in permitidos:
        arreglo = ARREGLO_ESTADO_DECISION.format(permitidos=SEPARADOR_ESTADOS.join(permitidos))
        yield MOTIVO_ESTADO_DECISION.format(valor=estado), arreglo
    if estado == EstadoDecision.DECIDIDA.value and fila.celdas[COLUMNA_RESULTADO] in SIN_RESULTADO:
        yield MOTIVO_SIN_RESULTADO, ARREGLO_SIN_RESULTADO

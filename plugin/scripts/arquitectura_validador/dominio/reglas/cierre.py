"""Lo que solo se exige para aprobar: nada a medias (AQX-01)."""
from __future__ import annotations

from typing import Iterator, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQX_01, ARCHIVO_DECISIONES, ARCHIVOS_DE_HISTORIA, ARREGLO_ADR_SIN_CERRAR, ARREGLO_DECISION_PENDIENTE,
    ARREGLO_MARCA,
    ARREGLO_PRD_SIN_APROBAR, CAMPO_ESTADO_ADR, CARPETA_ADR, COLUMNA_ESTADO_DECISION, COLUMNAS_DECISIONES,
    MOTIVO_ADR_SIN_CERRAR, MOTIVO_DECISION_PENDIENTE, MOTIVO_MARCA, MOTIVO_PRD_SIN_APROBAR,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import linea_de_campo, sin_codigo
from arquitectura_validador.dominio.tipos import DocumentoArq, EstadoAdr, EstadoDecision
from prd_validador.constantes import CAMPO_ESTADO, ESTADO_APROBADO, LINEA_INICIAL, MARCA_POR_ACLARAR
from prd_validador.dominio.markdown import tablas
from prd_validador.dominio.tipos import Documento
from ux_validador.constantes import RUTA_ENTRADA

_ADR_ABIERTOS = (EstadoAdr.PROPUESTO.value, EstadoAdr.EN_PRUEBA.value)


def reglas_cierre(documentos: Sequence[DocumentoArq], prd: Optional[Documento]) -> Tuple[ErrorArq, ...]:
    propios = tuple(
        error
        for documento in documentos
        for error in (*_adr_abierto(documento), *_decisiones_pendientes(documento), *_marcas(documento))
    )
    return (*propios, *_prd_sin_aprobar(prd))


def _abierto(documento: DocumentoArq, hallazgo: Hallazgo) -> ErrorArq:
    linea, motivo, arreglo = hallazgo
    return error_arq(documento.ruta, AQX_01, linea, motivo=motivo, arreglo=arreglo)


def _adr_abierto(documento: DocumentoArq) -> Iterator[ErrorArq]:
    estado = documento.campos.get(CAMPO_ESTADO_ADR)
    if documento.ruta.parts[0] == CARPETA_ADR and estado in _ADR_ABIERTOS:
        linea = linea_de_campo(documento, CAMPO_ESTADO_ADR)
        yield _abierto(documento, (linea, MOTIVO_ADR_SIN_CERRAR.format(estado=estado), ARREGLO_ADR_SIN_CERRAR))


def _decisiones_pendientes(documento: DocumentoArq) -> Iterator[ErrorArq]:
    if documento.ruta.as_posix() != ARCHIVO_DECISIONES:
        return
    propias = (t for t in tablas(sin_codigo(documento.lineas)) if t.encabezados == COLUMNAS_DECISIONES)
    for fila in (fila for tabla in propias for fila in tabla.filas):
        if fila.celdas[COLUMNA_ESTADO_DECISION] == EstadoDecision.PENDIENTE.value:
            yield _abierto(documento, (fila.linea, MOTIVO_DECISION_PENDIENTE, ARREGLO_DECISION_PENDIENTE))


def _marcas(documento: DocumentoArq) -> Iterator[ErrorArq]:
    if documento.ruta.as_posix() in ARCHIVOS_DE_HISTORIA:
        return iter(())
    return (
        _abierto(documento, (linea.numero, MOTIVO_MARCA, ARREGLO_MARCA))
        for linea in documento.lineas
        if MARCA_POR_ACLARAR in linea.texto
    )


def _prd_sin_aprobar(prd: Optional[Documento]) -> Iterator[ErrorArq]:
    """El error va en entrada.md: es quien nombra el PRD."""
    if prd is not None and (prd.encabezado or {}).get(CAMPO_ESTADO) != ESTADO_APROBADO:
        yield error_arq(
            RUTA_ENTRADA, AQX_01, LINEA_INICIAL, motivo=MOTIVO_PRD_SIN_APROBAR, arreglo=ARREGLO_PRD_SIN_APROBAR,
        )

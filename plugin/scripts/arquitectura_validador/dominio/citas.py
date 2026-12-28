"""Los IDs que un documento cita y la regla de que existan y sigan vigentes (AQR-05)."""
from __future__ import annotations

import re
from typing import FrozenSet, Iterator, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQR_05, ARCHIVOS_SIN_ADR_REEMPLAZADO, ARREGLO_CITA_INEXISTENTE, ARREGLO_CITA_REEMPLAZADA,
    ARREGLO_CITA_SIN_VIGENTE, CAMPO_ESTADO_ADR, MOTIVO_CITA_INEXISTENTE, MOTIVO_CITA_REEMPLAZADA, PATRON_CITA,
    PATRON_URL,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import id_de, sin_enfasis
from arquitectura_validador.dominio.reglas.adr import vigente
from arquitectura_validador.dominio.tipos import DocumentoArq, EstadoAdr, IdPieza
from prd_validador.constantes import CADENA_VACIA


def citas(documento: DocumentoArq, patron: str = PATRON_CITA) -> Tuple[Tuple[IdPieza, int], ...]:
    """(id, línea) de cada cita; los bloques de código y los comentarios no cuentan."""
    return tuple(
        (IdPieza(identificador), linea.numero)
        for linea in documento.visibles
        for identificador in re.findall(patron, _sin_urls(linea.texto))
    )


def _sin_urls(texto: str) -> str:
    """El texto sin URLs ni énfasis, donde se buscan las citas."""
    return sin_enfasis(re.sub(PATRON_URL, CADENA_VACIA, texto))


def reglas_citas(
    documentos: Sequence[DocumentoArq], ids: FrozenSet[IdPieza], adrs: Sequence[DocumentoArq]
) -> Tuple[ErrorArq, ...]:
    reemplazados = frozenset(
        id_de(adr) for adr in adrs if adr.campos.get(CAMPO_ESTADO_ADR) == EstadoAdr.REEMPLAZADO.value
    )
    return tuple(
        error
        for documento in documentos
        for error in (*_inexistentes(documento, ids), *_apoyadas_en_reemplazados(documento, reemplazados, adrs))
    )


def _citas_distintas(documento: DocumentoArq) -> Tuple[Tuple[IdPieza, int], ...]:
    """Un mismo id dos veces en una línea se informa una vez."""
    return tuple(dict.fromkeys(citas(documento)))


def _inexistentes(documento: DocumentoArq, ids: FrozenSet[IdPieza]) -> Iterator[ErrorArq]:
    return (
        error_arq(
            documento.ruta, AQR_05, linea,
            motivo=MOTIVO_CITA_INEXISTENTE.format(id=identificador), arreglo=ARREGLO_CITA_INEXISTENTE,
        )
        for identificador, linea in _citas_distintas(documento)
        if identificador not in ids
    )


def _apoyadas_en_reemplazados(
    documento: DocumentoArq, reemplazados: FrozenSet[IdPieza], adrs: Sequence[DocumentoArq]
) -> Iterator[ErrorArq]:
    if documento.ruta.name not in ARCHIVOS_SIN_ADR_REEMPLAZADO:
        return
    for identificador, linea in _citas_distintas(documento):
        if identificador in reemplazados:
            motivo = MOTIVO_CITA_REEMPLAZADA.format(id=identificador)
            yield error_arq(documento.ruta, AQR_05, linea, motivo=motivo, arreglo=_como_sustituir(identificador, adrs))


def _como_sustituir(identificador: IdPieza, adrs: Sequence[DocumentoArq]) -> str:
    actual = vigente(identificador, adrs)
    return ARREGLO_CITA_REEMPLAZADA.format(vigente=actual) if actual else ARREGLO_CITA_SIN_VIGENTE

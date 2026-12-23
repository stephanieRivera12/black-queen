"""Reglas de los ADR: campos, secciones, identificador y cadena de reemplazos (AQD-01 a AQD-03)."""
from __future__ import annotations

import re
from typing import Iterator, Mapping, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQD_01, AQD_02, AQD_03, ARREGLO_ADR_ESTADO, ARREGLO_ADR_FECHA, ARREGLO_ADR_SIN_CAMPO,
    ARREGLO_ADR_SIN_SECCION, ARREGLO_SECCION_VACIA, CAMPO_ESTADO_ADR, CAMPO_FECHA_ADR, CAMPO_ID, CAMPO_REEMPLAZA,
    CAMPO_REEMPLAZADO_POR,
    CAMPOS_ADR, MOTIVO_ADR_SIN_CAMPO, MOTIVO_ADR_SIN_SECCION, MOTIVO_ADR_VALOR, MOTIVO_REEMPLAZADO_SIN_DESTINO,
    MOTIVO_REEMPLAZO_CICLO, MOTIVO_REEMPLAZO_INEXISTENTE, MOTIVO_REEMPLAZO_UN_SENTIDO, MOTIVO_SUCESOR_SIN_REEMPLAZO,
    MOTIVO_SECCION_VACIA, PATRON_ARCHIVO_ADR, SECCIONES_ADR, SEPARADOR_ESTADOS,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import linea_de_campo, lista_de, seccion_de, tiene_contenido
from arquitectura_validador.dominio.tipos import DocumentoArq, EstadoAdr, IdPieza
from prd_validador.constantes import CADENA_VACIA, LINEA_INICIAL
from prd_validador.dominio.markdown import es_fecha_valida

Indice = Mapping[IdPieza, DocumentoArq]


def reglas_adr(adrs: Sequence[DocumentoArq]) -> Tuple[ErrorArq, ...]:
    indice = _indice(adrs)
    propios = tuple(
        error
        for adr in adrs
        for error in (*_campos(adr), *_secciones(adr), *_nombre(adr), *_reemplazos(adr, indice))
    )
    return (*propios, *_repetidos(adrs))


def vigente(id_adr: IdPieza, adrs: Sequence[DocumentoArq]) -> Optional[IdPieza]:
    """El ADR que hoy vale en lugar de `id_adr`; None si la cadena es un ciclo o se rompe."""
    indice = _indice(adrs)
    ultimo = _recorrido(id_adr, indice)[-1]
    return ultimo if ultimo in indice and not _sucesor(ultimo, indice) else None


def _identificador(adr: DocumentoArq) -> IdPieza:
    return IdPieza(adr.campos.get(CAMPO_ID, CADENA_VACIA))


def _indice(adrs: Sequence[DocumentoArq]) -> Indice:
    # Al revés: de un id repetido vale el primero.
    return {_identificador(adr): adr for adr in reversed(adrs) if _identificador(adr)}


def _error(adr: DocumentoArq, codigo: str, campo: str, **datos: object) -> ErrorArq:
    return error_arq(adr.ruta, codigo, linea_de_campo(adr, campo), **datos)


def _campos(adr: DocumentoArq) -> Iterator[ErrorArq]:
    for campo in CAMPOS_ADR:
        if not adr.campos.get(campo):
            motivo = MOTIVO_ADR_SIN_CAMPO.format(campo=campo)
            yield _error(adr, AQD_01, campo, motivo=motivo, arreglo=ARREGLO_ADR_SIN_CAMPO.format(campo=campo))
    yield from _valores(adr)


def _valores(adr: DocumentoArq) -> Iterator[ErrorArq]:
    estados = tuple(estado.value for estado in EstadoAdr)
    revisiones = (
        (CAMPO_ESTADO_ADR, estados.__contains__, ARREGLO_ADR_ESTADO.format(permitidos=SEPARADOR_ESTADOS.join(estados))),
        (CAMPO_FECHA_ADR, es_fecha_valida, ARREGLO_ADR_FECHA),
    )
    for campo, es_valido, arreglo in revisiones:
        valor = adr.campos.get(campo)
        if valor and not es_valido(valor):
            yield _error(adr, AQD_01, campo, motivo=MOTIVO_ADR_VALOR.format(campo=campo, valor=valor), arreglo=arreglo)


def _secciones(adr: DocumentoArq) -> Iterator[ErrorArq]:
    for titulo in SECCIONES_ADR:
        seccion = seccion_de(adr, titulo)
        if seccion is None:
            motivo = MOTIVO_ADR_SIN_SECCION.format(seccion=titulo)
            arreglo = ARREGLO_ADR_SIN_SECCION.format(seccion=titulo)
            yield error_arq(adr.ruta, AQD_01, LINEA_INICIAL, motivo=motivo, arreglo=arreglo)
        elif not tiene_contenido(adr, seccion):
            motivo = MOTIVO_SECCION_VACIA.format(seccion=titulo)
            yield error_arq(adr.ruta, AQD_01, seccion.linea, motivo=motivo, arreglo=ARREGLO_SECCION_VACIA)


def _nombre(adr: DocumentoArq) -> Iterator[ErrorArq]:
    identificador = _identificador(adr)
    archivo = re.match(PATRON_ARCHIVO_ADR, adr.ruta.name)
    if identificador and (archivo is None or archivo.group(1) != identificador):
        yield _error(adr, AQD_02, CAMPO_ID, id=identificador)


def _repetidos(adrs: Sequence[DocumentoArq]) -> Iterator[ErrorArq]:
    identificadores = tuple(map(_identificador, adrs))
    return (
        _error(adr, AQD_02, CAMPO_ID, id=identificador)
        for posicion, (adr, identificador) in enumerate(zip(adrs, identificadores))
        if identificador and identificador in identificadores[:posicion]
    )


def _reemplazos(adr: DocumentoArq, indice: Indice) -> Iterator[ErrorArq]:
    yield from _enlaces_sin_vuelta(adr, indice)
    yield from _estado_y_destino(adr)
    yield from _ciclo(adr, indice)


def _enlaces_sin_vuelta(adr: DocumentoArq, indice: Indice) -> Iterator[ErrorArq]:
    for campo, destino, devuelve in _enlaces(adr, indice):
        if not devuelve:
            motivo = MOTIVO_REEMPLAZO_UN_SENTIDO if destino in indice else MOTIVO_REEMPLAZO_INEXISTENTE
            yield _error(adr, AQD_03, campo, motivo=motivo.format(campo=campo, destino=destino))


def _enlaces(adr: DocumentoArq, indice: Indice) -> Iterator[Tuple[str, IdPieza, bool]]:
    """(campo, destino, si el destino enlaza de vuelta)."""
    identificador = _identificador(adr)
    for previo in map(IdPieza, lista_de(adr.campos, CAMPO_REEMPLAZA)):
        devuelve = bool(identificador) and previo in indice and _sucesor(previo, indice) == identificador
        yield CAMPO_REEMPLAZA, previo, devuelve
    siguiente = IdPieza(adr.campos.get(CAMPO_REEMPLAZADO_POR, CADENA_VACIA))
    if siguiente:
        devuelve = siguiente in indice and identificador in lista_de(indice[siguiente].campos, CAMPO_REEMPLAZA)
        yield CAMPO_REEMPLAZADO_POR, siguiente, devuelve


def _estado_y_destino(adr: DocumentoArq) -> Iterator[ErrorArq]:
    """Estar reemplazado y nombrar quién lo reemplaza van siempre juntos."""
    reemplazado = adr.campos.get(CAMPO_ESTADO_ADR) == EstadoAdr.REEMPLAZADO.value
    con_destino = bool(adr.campos.get(CAMPO_REEMPLAZADO_POR))
    if reemplazado and not con_destino:
        yield _error(adr, AQD_03, CAMPO_ESTADO_ADR, motivo=MOTIVO_REEMPLAZADO_SIN_DESTINO)
    if con_destino and not reemplazado:
        yield _error(adr, AQD_03, CAMPO_REEMPLAZADO_POR, motivo=MOTIVO_SUCESOR_SIN_REEMPLAZO)


def _ciclo(adr: DocumentoArq, indice: Indice) -> Iterator[ErrorArq]:
    identificador = _identificador(adr)
    if _en_ciclo(identificador, indice):
        motivo = MOTIVO_REEMPLAZO_CICLO.format(id=identificador)
        yield _error(adr, AQD_03, CAMPO_REEMPLAZADO_POR, motivo=motivo)


def _sucesor(identificador: IdPieza, indice: Indice) -> IdPieza:
    adr = indice.get(identificador)
    return IdPieza(adr.campos.get(CAMPO_REEMPLAZADO_POR, CADENA_VACIA) if adr else CADENA_VACIA)


def _recorrido(inicio: IdPieza, indice: Indice) -> Tuple[IdPieza, ...]:
    """Los ids que se visitan siguiendo reemplazado_por, sin repetir ninguno."""
    visitados = (inicio,)
    while (siguiente := _sucesor(visitados[-1], indice)) and siguiente not in visitados:
        visitados = (*visitados, siguiente)
    return visitados


def _en_ciclo(identificador: IdPieza, indice: Indice) -> bool:
    return bool(identificador) and _sucesor(_recorrido(identificador, indice)[-1], indice) == identificador

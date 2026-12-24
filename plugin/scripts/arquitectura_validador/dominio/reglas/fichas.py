"""Reglas de las fichas: campos, secciones, referencias, flujo y cobertura (AQF-01 a AQF-03 y AQG-01)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, FrozenSet, Iterator, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQF_01, AQF_02, AQF_03, AQG_01, ARREGLO_ESTADO_APROBACION, ARREGLO_FICHA_ID, ARREGLO_FICHA_REPETIDA,
    ARREGLO_FICHA_SIN_CAMPO, CAMPO_CUBRE, CAMPO_ENTIDADES, CAMPO_ESTADO_FICHA, CAMPO_ID, CAMPO_PANTALLAS,
    CAMPOS_FICHA, CAMPOS_FICHA_CON_VALOR, CARPETA_FICHAS, DIAGRAMA_FLUJO, ESTADOS_APROBACION, FORMAS_DE_FICHA,
    MOTIVO_FICHA_ESTADO, MOTIVO_FICHA_ID, MOTIVO_FICHA_REPETIDA, MOTIVO_FICHA_SIN_CAMPO, MOTIVO_FICHA_VALOR,
    PATRON_CARPETA_FICHA, SECCION_DIAGRAMAS, SECCIONES_FICHA, TIPO_ENTIDAD, TIPO_FLOWCHART, TIPO_PANTALLA,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import (
    con_id_repetido, id_de, linea_de_campo, lista_de, secciones_incompletas, seccion_de, tiene_contenido,
)
from arquitectura_validador.dominio.mermaid import bloques_de_tipo
from arquitectura_validador.dominio.tipos import DocumentoArq, IdPieza, NombreEntidad
from prd_validador.constantes import LINEA_INICIAL


# (campo del encabezado, motivo, arreglo)
DefectoDeCampo = Tuple[str, str, str]


@dataclass(frozen=True)
class Contexto:
    """Lo que existe fuera de las fichas y que ellas pueden nombrar."""
    entidades: FrozenSet[NombreEntidad]
    existe_pantalla: Callable[[str], bool]


def reglas_fichas(fichas: Sequence[DocumentoArq], contexto: Contexto) -> Tuple[ErrorArq, ...]:
    propios = tuple(
        error
        for ficha in fichas
        for error in (
            *_campos(ficha), *_formas(ficha), *_secciones(ficha), *_carpeta(ficha),
            *_referencias(ficha, contexto), *_flujo(ficha),
        )
    )
    return (*propios, *_repetidas(fichas))


def reglas_cobertura_arq(
    fichas: Sequence[DocumentoArq], obligatorios: FrozenSet[IdPieza]
) -> Tuple[ErrorArq, ...]:
    cubiertos = frozenset(identificador for ficha in fichas for identificador in lista_de(ficha.campos, CAMPO_CUBRE))
    return tuple(
        error_arq(Path(CARPETA_FICHAS), AQF_02, LINEA_INICIAL, id=identificador)
        for identificador in sorted(obligatorios - cubiertos)
    )


def _defecto(ficha: DocumentoArq, hallazgo: Hallazgo) -> ErrorArq:
    linea, motivo, arreglo = hallazgo
    return error_arq(ficha.ruta, AQF_01, linea, motivo=motivo, arreglo=arreglo)


def _defecto_de_campo(ficha: DocumentoArq, defecto: DefectoDeCampo) -> ErrorArq:
    campo, motivo, arreglo = defecto
    return _defecto(ficha, (linea_de_campo(ficha, campo), motivo, arreglo))


def _campos(ficha: DocumentoArq) -> Iterator[ErrorArq]:
    for campo in CAMPOS_FICHA:
        ausente = campo not in ficha.campos
        if ausente or (campo in CAMPOS_FICHA_CON_VALOR and not ficha.campos[campo]):
            motivo = MOTIVO_FICHA_SIN_CAMPO.format(campo=campo)
            yield _defecto_de_campo(ficha, (campo, motivo, ARREGLO_FICHA_SIN_CAMPO.format(campo=campo)))
    estado = ficha.campos.get(CAMPO_ESTADO_FICHA)
    if estado and estado not in ESTADOS_APROBACION:
        motivo = MOTIVO_FICHA_ESTADO.format(valor=estado)
        yield _defecto_de_campo(ficha, (CAMPO_ESTADO_FICHA, motivo, ARREGLO_ESTADO_APROBACION))


def _formas(ficha: DocumentoArq) -> Iterator[ErrorArq]:
    return (
        _defecto_de_campo(ficha, (campo, MOTIVO_FICHA_VALOR.format(campo=campo, valor=valor), arreglo))
        for campo, forma, arreglo in FORMAS_DE_FICHA
        for valor in lista_de(ficha.campos, campo)
        if not re.fullmatch(forma, valor)
    )


def _secciones(ficha: DocumentoArq) -> Iterator[ErrorArq]:
    return (_defecto(ficha, hallazgo) for hallazgo in secciones_incompletas(ficha, SECCIONES_FICHA))


def _carpeta(ficha: DocumentoArq) -> Iterator[ErrorArq]:
    identificador = id_de(ficha)
    carpeta = re.match(PATRON_CARPETA_FICHA, ficha.ruta.parent.name)
    if identificador and (carpeta is None or carpeta.group(1) != identificador):
        motivo = MOTIVO_FICHA_ID.format(id=identificador)
        yield _defecto_de_campo(ficha, (CAMPO_ID, motivo, ARREGLO_FICHA_ID.format(id=identificador)))


def _repetidas(fichas: Sequence[DocumentoArq]) -> Iterator[ErrorArq]:
    return (
        _defecto_de_campo(ficha, (CAMPO_ID, MOTIVO_FICHA_REPETIDA.format(id=id_de(ficha)), ARREGLO_FICHA_REPETIDA))
        for ficha in con_id_repetido(fichas)
    )


def _referencias(ficha: DocumentoArq, contexto: Contexto) -> Iterator[ErrorArq]:
    """AQF-03: las pantallas y entidades que nombra el encabezado."""
    revisiones = (
        (CAMPO_PANTALLAS, TIPO_PANTALLA, contexto.existe_pantalla),
        (CAMPO_ENTIDADES, TIPO_ENTIDAD, contexto.entidades.__contains__),
    )
    return (
        error_arq(ficha.ruta, AQF_03, linea_de_campo(ficha, campo), tipo=tipo, nombre=nombre)
        for campo, tipo, existe in revisiones
        for nombre in lista_de(ficha.campos, campo)
        if not existe(nombre)
    )


def _flujo(ficha: DocumentoArq) -> Iterator[ErrorArq]:
    seccion = seccion_de(ficha, SECCION_DIAGRAMAS)
    if seccion is None or not tiene_contenido(ficha, seccion):  # Ya es AQF-01.
        return
    # El cuerpo de la sección llega sin código: el bloque se busca en el documento y se ubica por su línea.
    propias = frozenset(linea.numero for linea in seccion.cuerpo)
    if not any(bloque.linea in propias for bloque in bloques_de_tipo(ficha.lineas, TIPO_FLOWCHART)):
        yield error_arq(ficha.ruta, AQG_01, LINEA_INICIAL, diagrama=DIAGRAMA_FLUJO)

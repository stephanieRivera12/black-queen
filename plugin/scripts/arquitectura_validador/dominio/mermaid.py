"""Lectura de los bloques Mermaid de un documento."""
from __future__ import annotations

import re
from itertools import accumulate
from typing import FrozenSet, Sequence, Tuple

from arquitectura_validador.constantes import (
    COMILLA, FIN_DE_SENTENCIA_MERMAID, LENGUAJE_MERMAID, PATRON_BLOQUE_ER, PATRON_ENTIDAD_SOLA,
    PATRON_RELACION_ER, PREFIJO_COMENTARIO_MERMAID, TRAMO_ATRIBUTOS, TRAMO_DESCRIPCION,
)
from arquitectura_validador.dominio.lectura import bloques_de_codigo
from arquitectura_validador.dominio.tipos import BloqueMermaid, NombreEntidad
from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.tipos import Linea


def bloques_mermaid(lineas: Sequence[Linea]) -> Tuple[BloqueMermaid, ...]:
    return tuple(
        BloqueMermaid(_tipo(bloque.lineas), bloque.lineas, bloque.linea, bloque.cerrado)
        for bloque in bloques_de_codigo(lineas)
        if bloque.lenguaje == LENGUAJE_MERMAID
    )


def bloques_de_tipo(lineas: Sequence[Linea], tipo: str) -> Tuple[BloqueMermaid, ...]:
    return tuple(bloque for bloque in bloques_mermaid(lineas) if bloque.tipo == tipo)


def lineas_con_contenido(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Sin las líneas en blanco ni los comentarios de Mermaid."""
    return tuple(
        linea for linea in lineas
        if linea.texto.strip() and not linea.texto.strip().startswith(PREFIJO_COMENTARIO_MERMAID)
    )


def entidades_del_erd(bloque: BloqueMermaid) -> FrozenSet[NombreEntidad]:
    # La primera línea con contenido es la que declara el tipo.
    lineas = sin_tramos(lineas_con_contenido(bloque.lineas)[1:], TRAMO_DESCRIPCION)
    declaradas = tuple(
        nombre
        for patron, candidatas in (
            (PATRON_RELACION_ER, lineas), (PATRON_BLOQUE_ER, lineas), (PATRON_ENTIDAD_SOLA, sin_tramos(lineas, TRAMO_ATRIBUTOS)),
        )
        for linea in candidatas
        for nombre in _nombres_de_entidad(patron, linea)
    )
    return frozenset(NombreEntidad(nombre.strip(COMILLA)) for nombre in declaradas)


def _nombres_de_entidad(patron: str, linea: Linea) -> Tuple[str, ...]:
    coincidencia = re.match(patron, linea.texto)
    return coincidencia.groups() if coincidencia else ()


def sin_tramos(lineas: Sequence[Linea], tramo: Tuple[str, str]) -> Tuple[Linea, ...]:
    """Quita los tramos (apertura, cierre), con las líneas que los abren y los cierran."""
    apertura, cierre = tramo

    def queda_dentro(dentro: bool, linea: Linea) -> bool:
        sigue = dentro or re.search(apertura, linea.texto) is not None
        return sigue and re.search(cierre, linea.texto) is None

    dentro = accumulate(lineas, queda_dentro, initial=False)
    return tuple(
        linea for linea, antes in zip(lineas, dentro) if not (antes or re.search(apertura, linea.texto))
    )


def _tipo(lineas: Sequence[Linea]) -> str:
    """La primera palabra del diagrama; vacía si el bloque no dice nada."""
    contenido = lineas_con_contenido(lineas)
    if not contenido:
        return CADENA_VACIA
    return contenido[0].texto.split()[0].rstrip(FIN_DE_SENTENCIA_MERMAID)

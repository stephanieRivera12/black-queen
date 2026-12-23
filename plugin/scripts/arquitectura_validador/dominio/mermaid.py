"""Lectura de los bloques Mermaid de un documento."""
from __future__ import annotations

import re
from typing import FrozenSet, Iterator, Sequence, Tuple

from arquitectura_validador.constantes import (
    COMILLA, FIN_DE_SENTENCIA_MERMAID, LENGUAJE_MERMAID, PATRON_BLOQUE_ER, PATRON_RELACION_ER,
    PREFIJO_COMENTARIO_MERMAID,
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


def lineas_con_contenido(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Sin las líneas en blanco ni los comentarios de Mermaid."""
    return tuple(
        linea for linea in lineas
        if linea.texto.strip() and not linea.texto.strip().startswith(PREFIJO_COMENTARIO_MERMAID)
    )


def entidades_del_erd(bloque: BloqueMermaid) -> FrozenSet[NombreEntidad]:
    return frozenset(
        NombreEntidad(nombre.strip(COMILLA))
        for linea in bloque.lineas
        for nombre in _nombres_de_entidad(linea)
    )


def _nombres_de_entidad(linea: Linea) -> Iterator[str]:
    for patron in (PATRON_RELACION_ER, PATRON_BLOQUE_ER):
        coincidencia = re.match(patron, linea.texto)
        if coincidencia:
            yield from coincidencia.groups()


def _tipo(lineas: Sequence[Linea]) -> str:
    """La primera palabra del diagrama; vacía si el bloque no dice nada."""
    contenido = lineas_con_contenido(lineas)
    if not contenido:
        return CADENA_VACIA
    return contenido[0].texto.split()[0].rstrip(FIN_DE_SENTENCIA_MERMAID)

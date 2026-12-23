"""Lectura de los bloques Mermaid de un documento."""
from __future__ import annotations

import re
from itertools import accumulate
from typing import FrozenSet, Sequence, Tuple

from arquitectura_validador.constantes import (
    COMILLA, FIN_DE_SENTENCIA_MERMAID, LENGUAJE_MERMAID, LLAVE_ABRE, LLAVE_CIERRA, PATRON_BLOQUE_ER,
    PATRON_ENTIDAD_SOLA, PATRON_RELACION_ER, PREFIJO_COMENTARIO_MERMAID,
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
    # La primera línea con contenido es la que declara el tipo.
    lineas = lineas_con_contenido(bloque.lineas)[1:]
    declaradas = tuple(
        nombre
        for patron, candidatas in (
            (PATRON_RELACION_ER, lineas), (PATRON_BLOQUE_ER, lineas), (PATRON_ENTIDAD_SOLA, _fuera_de_llaves(lineas)),
        )
        for linea in candidatas
        for nombre in _nombres_de_entidad(patron, linea)
    )
    return frozenset(NombreEntidad(nombre.strip(COMILLA)) for nombre in declaradas)


def _nombres_de_entidad(patron: str, linea: Linea) -> Tuple[str, ...]:
    coincidencia = re.match(patron, linea.texto)
    return coincidencia.groups() if coincidencia else ()


def _fuera_de_llaves(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Sin los atributos: las líneas que no empiezan dentro de un bloque `{ }`."""
    dentro = accumulate(lineas, _queda_dentro, initial=False)
    return tuple(linea for linea, en_bloque in zip(lineas, dentro) if not en_bloque)


def _queda_dentro(dentro: bool, linea: Linea) -> bool:
    texto = linea.texto.strip()
    return not texto.endswith(LLAVE_CIERRA) if dentro else texto.endswith(LLAVE_ABRE)


def _tipo(lineas: Sequence[Linea]) -> str:
    """La primera palabra del diagrama; vacía si el bloque no dice nada."""
    contenido = lineas_con_contenido(lineas)
    if not contenido:
        return CADENA_VACIA
    return contenido[0].texto.split()[0].rstrip(FIN_DE_SENTENCIA_MERMAID)

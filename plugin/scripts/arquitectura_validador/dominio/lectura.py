"""Lectura de un documento de arquitectura: encabezado, secciones, listas y bloques de código."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, Iterator, Mapping, Match, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    ANCHO_TABULADOR, LENGUAJE_MERMAID, MARCA_CITA, PATRON_APERTURA_BLOQUE, PATRON_CIERRE_BLOQUE,
    PATRON_MARCA_VINETA, PATRON_PREFIJO_CITA, PATRON_PREFIJO_COMUN, SANGRIA_EXTRA_DE_CIERRE,
)
from arquitectura_validador.dominio.tipos import BloqueCodigo, DocumentoArq
from prd_validador.constantes import CADENA_VACIA, SEPARADOR_LINEAS, SEPARADOR_LISTA
from prd_validador.dominio.markdown import parsear, secciones_tituladas
from prd_validador.dominio.tipos import Linea
from ux_validador.constantes import SEPARADOR_CRLF


def leer_documento(ruta: Path, texto: str) -> DocumentoArq:
    documento = parsear(texto.replace(SEPARADOR_CRLF, SEPARADOR_LINEAS))
    cuerpo = documento.lineas[documento.linea_fin_encabezado:]
    return DocumentoArq(ruta, documento.encabezado or {}, secciones_tituladas(cuerpo), documento.lineas)


def lista_de(campos: Mapping[str, str], campo: str) -> Tuple[str, ...]:
    partes = (parte.strip() for parte in campos.get(campo, CADENA_VACIA).split(SEPARADOR_LISTA))
    return tuple(parte for parte in partes if parte)


# Devuelve la apertura de cerca de una línea, si la hay.
Apertura = Callable[[str], Optional[Match[str]]]


def bloques_de_codigo(lineas: Sequence[Linea]) -> Tuple[BloqueCodigo, ...]:
    """Los bloques mermaid se buscan aparte: ninguna otra cerca puede ocultarlos."""
    mermaid = _recorrer_bloques(lineas, _apertura_mermaid)
    otros = (b for b in _recorrer_bloques(lineas, _apertura) if b.lenguaje != LENGUAJE_MERMAID)
    return tuple(sorted((*mermaid, *otros), key=lambda bloque: bloque.linea))


def _apertura_mermaid(texto: str) -> Optional[Match[str]]:
    apertura = re.match(PATRON_APERTURA_BLOQUE, texto)
    return apertura if apertura and _es_mermaid(apertura) else None


def _apertura(texto: str) -> Optional[Match[str]]:
    apertura = re.match(PATRON_APERTURA_BLOQUE, texto)
    if apertura is None:
        return None
    admitida = _es_mermaid(apertura) or re.match(PATRON_PREFIJO_COMUN, apertura.group("prefijo"))
    return apertura if admitida else None


def _es_mermaid(apertura: Match[str]) -> bool:
    return apertura.group("lenguaje").casefold() == LENGUAJE_MERMAID


def _recorrer_bloques(lineas: Sequence[Linea], abre: Apertura) -> Iterator[BloqueCodigo]:
    posicion = 0
    while posicion < len(lineas):
        apertura = abre(lineas[posicion].texto)
        if apertura is None:
            posicion += 1
            continue
        bloque, posicion = _leer_bloque(lineas, posicion, apertura)
        yield bloque


def _leer_bloque(lineas: Sequence[Linea], inicio: int, apertura: Match[str]) -> Tuple[BloqueCodigo, int]:
    """El bloque que abre en `inicio` y la posición donde sigue la lectura."""
    cuerpo, cerrado = _leer_cuerpo(lineas, inicio, apertura)
    lenguaje = apertura.group("lenguaje").casefold()
    bloque = BloqueCodigo(lenguaje, cuerpo, lineas[inicio].numero, cerrado)
    return bloque, inicio + 1 + len(cuerpo) + int(cerrado)


def _leer_cuerpo(lineas: Sequence[Linea], inicio: int, apertura: Match[str]) -> Tuple[Tuple[Linea, ...], bool]:
    """Las líneas de dentro y si apareció la cerca de cierre."""
    cierre = _patron_de_cierre(apertura)
    en_cita = MARCA_CITA in apertura.group("prefijo")
    cuerpo = []
    for posicion in range(inicio + 1, len(lineas)):
        linea = _contenido(lineas[posicion], en_cita)
        if linea is None:
            break
        if re.match(cierre, linea.texto.expandtabs(ANCHO_TABULADOR)):
            return tuple(cuerpo), True
        cuerpo.append(linea)
    return tuple(cuerpo), False


def _patron_de_cierre(apertura: Match[str]) -> str:
    """Mermaid admite su propia sangría; las demás, solo la que les da una viñeta."""
    cerca = apertura.group("cerca")
    prefijo = re.sub(PATRON_PREFIJO_CITA, CADENA_VACIA, apertura.group("prefijo")).expandtabs(ANCHO_TABULADOR)
    propia = _es_mermaid(apertura) or re.search(PATRON_MARCA_VINETA, prefijo)
    sangria = SANGRIA_EXTRA_DE_CIERRE + (len(prefijo) if propia else 0)
    return PATRON_CIERRE_BLOQUE.format(sangria=sangria, caracter=re.escape(cerca[0]), largo=len(cerca))


def _contenido(linea: Linea, en_cita: bool) -> Optional[Linea]:
    """La línea sin las marcas de cita; None si la cita que contiene el bloque ya terminó."""
    if not en_cita:
        return linea
    marcas = re.match(PATRON_PREFIJO_CITA, linea.texto)
    return None if marcas is None else Linea(linea.numero, linea.texto[marcas.end():])

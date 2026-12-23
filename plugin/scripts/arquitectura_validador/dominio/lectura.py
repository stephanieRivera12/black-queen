"""Lectura de un documento de arquitectura: encabezado, secciones, listas y bloques de código."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterator, Mapping, Match, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    MARCA_CITA, PATRON_APERTURA_BLOQUE, PATRON_CIERRE_BLOQUE, PATRON_PREFIJO_CITA,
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


def bloques_de_codigo(lineas: Sequence[Linea]) -> Tuple[BloqueCodigo, ...]:
    return tuple(_recorrer_bloques(lineas))


def _recorrer_bloques(lineas: Sequence[Linea]) -> Iterator[BloqueCodigo]:
    posicion = 0
    while posicion < len(lineas):
        apertura = re.match(PATRON_APERTURA_BLOQUE, lineas[posicion].texto)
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
    cerca = apertura.group("cerca")
    cierre = PATRON_CIERRE_BLOQUE.format(caracter=re.escape(cerca[0]), largo=len(cerca))
    en_cita = MARCA_CITA in apertura.group("prefijo")
    cuerpo = []
    for posicion in range(inicio + 1, len(lineas)):
        linea = _contenido(lineas[posicion], en_cita)
        if linea is None:
            break
        if re.match(cierre, linea.texto):
            return tuple(cuerpo), True
        cuerpo.append(linea)
    return tuple(cuerpo), False


def _contenido(linea: Linea, en_cita: bool) -> Optional[Linea]:
    """La línea sin las marcas de cita; None si la cita que contiene el bloque ya terminó."""
    if not en_cita:
        return linea
    marcas = re.match(PATRON_PREFIJO_CITA, linea.texto)
    return None if marcas is None else Linea(linea.numero, linea.texto[marcas.end():])

"""Lectura de las páginas del prototipo: cobertura, recursos, enlaces y estilos."""
from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from prd_validador.constantes import CADENA_VACIA
from ux_validador.constantes import (
    ATRIBUTO_CONTENIDO, ATRIBUTO_CUBRE, ATRIBUTO_ESTILO, ATRIBUTO_HREF, ATRIBUTO_NOMBRE, ATRIBUTO_REL,
    ATRIBUTO_URL_POR_ETIQUETA, ETIQUETA_BODY, ETIQUETA_ESTILO, ETIQUETA_META,
    ETIQUETA_NAVEGACION, META_ESTADO, META_VIEWPORT, PATRON_SEPARADOR_CUBRE,
)


@dataclass(frozen=True)
class Recurso:
    etiqueta: str
    url: str
    linea: int
    rel: str = CADENA_VACIA


@dataclass(frozen=True)
class Enlace:
    url: str
    linea: int


@dataclass(frozen=True)
class BloqueEstilo:
    texto: str
    en_atributo: bool
    linea: int


@dataclass(frozen=True)
class Pagina:
    ruta: Path
    cubre: Optional[Tuple[str, ...]]
    viewport: bool
    estado: Optional[str]
    recursos: Tuple[Recurso, ...]
    enlaces: Tuple[Enlace, ...]
    estilos: Tuple[BloqueEstilo, ...]


def separar_cubre(valor: str) -> Tuple[str, ...]:
    identificadores = (parte for parte in re.split(PATRON_SEPARADOR_CUBRE, valor) if parte)
    return tuple(dict.fromkeys(identificadores))


def leer_pagina(ruta: Path, texto: str) -> Pagina:
    lector = _Lector()
    try:
        lector.feed(texto)
        lector.close()
    except Exception:  # HTML roto: se entrega lo que se alcanzó a leer.
        pass
    return lector.a_pagina(ruta)


class _Lector(HTMLParser):
    """Acumula lo que ve; su estado no sale de aquí, solo la Pagina inmutable."""

    def __init__(self) -> None:
        super().__init__()
        self._cubre: Optional[Tuple[str, ...]] = None
        self._viewport = False
        self._estado: Optional[str] = None
        self._recursos: List[Recurso] = []
        self._enlaces: List[Enlace] = []
        self._estilos: List[BloqueEstilo] = []
        self._texto_estilo: Optional[List[str]] = None
        self._linea_estilo = 0

    def a_pagina(self, ruta: Path) -> Pagina:
        self._cerrar_estilo()
        return Pagina(
            ruta, self._cubre, self._viewport, self._estado,
            tuple(self._recursos), tuple(self._enlaces), tuple(self._estilos),
        )

    def handle_starttag(self, tag: str, attrs: Sequence[Tuple[str, Optional[str]]]) -> None:
        atributos = {nombre: valor for nombre, valor in attrs if valor is not None}
        linea = self.getpos()[0]
        self._leer_recurso(tag, atributos, linea)
        self._leer_enlace(tag, atributos, linea)
        self._leer_meta(tag, atributos)
        self._leer_cuerpo(tag, atributos)
        self._leer_estilo_en_atributo(atributos, linea)
        self._abrir_estilo(tag, linea)

    def handle_endtag(self, tag: str) -> None:
        if tag == ETIQUETA_ESTILO:
            self._cerrar_estilo()

    def handle_data(self, data: str) -> None:
        if self._texto_estilo is not None:
            self._texto_estilo.append(data)

    def _leer_recurso(self, tag: str, atributos: Dict[str, str], linea: int) -> None:
        url = atributos.get(ATRIBUTO_URL_POR_ETIQUETA.get(tag, CADENA_VACIA), CADENA_VACIA).strip()
        if url:
            rel = atributos.get(ATRIBUTO_REL, CADENA_VACIA).strip().lower()
            self._recursos.append(Recurso(tag, url, linea, rel))

    def _leer_enlace(self, tag: str, atributos: Dict[str, str], linea: int) -> None:
        if tag == ETIQUETA_NAVEGACION and ATRIBUTO_HREF in atributos:
            self._enlaces.append(Enlace(atributos[ATRIBUTO_HREF].strip(), linea))

    def _leer_meta(self, tag: str, atributos: Dict[str, str]) -> None:
        if tag != ETIQUETA_META:
            return
        nombre = atributos.get(ATRIBUTO_NOMBRE, CADENA_VACIA).strip().lower()
        self._viewport = self._viewport or nombre == META_VIEWPORT
        if nombre == META_ESTADO:
            self._estado = atributos.get(ATRIBUTO_CONTENIDO, CADENA_VACIA).strip()

    def _leer_cuerpo(self, tag: str, atributos: Dict[str, str]) -> None:
        if tag == ETIQUETA_BODY and ATRIBUTO_CUBRE in atributos:
            self._cubre = separar_cubre(atributos[ATRIBUTO_CUBRE])

    def _leer_estilo_en_atributo(self, atributos: Dict[str, str], linea: int) -> None:
        if ATRIBUTO_ESTILO in atributos:
            self._estilos.append(BloqueEstilo(atributos[ATRIBUTO_ESTILO], True, linea))

    def _abrir_estilo(self, tag: str, linea: int) -> None:
        if tag == ETIQUETA_ESTILO:
            self._texto_estilo = []
            self._linea_estilo = linea

    def _cerrar_estilo(self) -> None:
        if self._texto_estilo is None:
            return
        self._estilos.append(BloqueEstilo(CADENA_VACIA.join(self._texto_estilo), False, self._linea_estilo))
        self._texto_estilo = None

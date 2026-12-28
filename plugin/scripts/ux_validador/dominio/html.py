"""Lectura de las páginas del prototipo: cobertura, recursos, enlaces y estilos."""
from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Container, Dict, List, Optional, Sequence, Tuple

from prd_validador.constantes import CADENA_VACIA
from ux_validador.constantes import (
    ATRIBUTO_CONTENIDO, ATRIBUTO_CONTROL_LISTA, ATRIBUTO_CUBRE, ATRIBUTO_DESHABILITADO, ATRIBUTO_ESTADO_LISTA,
    ATRIBUTO_HREF, ATRIBUTO_HTTP_EQUIV, ATRIBUTO_LISTA, ATRIBUTO_NOMBRE, ATRIBUTO_OCULTO, ATRIBUTO_PING,
    ATRIBUTO_REL, ATRIBUTO_SRC, ATRIBUTO_SRCDOC, ATRIBUTOS_CON_CANDIDATOS, ATRIBUTOS_CON_CSS, ATRIBUTOS_DE_ENLACE,
    ATRIBUTOS_URL_POR_ETIQUETA, ETIQUETA_BODY, ETIQUETA_BOTON, ETIQUETA_ESTILO, ETIQUETA_META, ETIQUETA_META_REFRESH,
    ETIQUETA_NAVEGACION, ETIQUETA_SCRIPT,
    ETIQUETAS_NAVEGACION, META_ESTADO, META_REFRESH, META_VIEWPORT, PATRON_SEPARADOR_CUBRE, PATRON_URL_REFRESH,
    PREFIJO_EVENTO, SEPARADOR_CANDIDATOS,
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
class MarcaLista:
    """Un elemento que enseña un estado de una lista o uno de sus controles."""
    lista: str
    estado: str
    control: str
    etiqueta: str
    se_pulsa: bool
    oculta: bool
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
    scripts_en_linea: Tuple[int, ...]
    listas: Tuple[MarcaLista, ...] = ()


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
        self._scripts: List[int] = []
        self._listas: List[MarcaLista] = []
        self._texto_estilo: Optional[List[str]] = None
        self._linea_estilo = 0
        self._texto_script: Optional[List[str]] = None
        self._linea_script = 0
        self._script_con_src = False

    def a_pagina(self, ruta: Path) -> Pagina:
        self._cerrar_estilo()
        self._cerrar_script()
        return Pagina(
            ruta, self._cubre, self._viewport, self._estado,
            tuple(self._recursos), tuple(self._enlaces), tuple(self._estilos), tuple(sorted(self._scripts)),
            tuple(self._listas),
        )

    def handle_starttag(self, tag: str, attrs: Sequence[Tuple[str, Optional[str]]]) -> None:
        atributos = {nombre: valor for nombre, valor in attrs if valor is not None}
        linea = self.getpos()[0]
        self._leer_recurso(tag, atributos, linea)
        self._leer_enlace(tag, atributos, linea)
        self._leer_meta(tag, atributos, linea)
        self._leer_codigo_en_atributo(atributos, linea)
        self._leer_cuerpo(tag, atributos)
        self._leer_lista(tag, attrs, linea)
        self._leer_estilo_en_atributo(atributos, linea)
        self._abrir_estilo(tag, linea)
        self._abrir_script(tag, atributos, linea)

    def handle_endtag(self, tag: str) -> None:
        if tag == ETIQUETA_ESTILO:
            self._cerrar_estilo()
        if tag == ETIQUETA_SCRIPT:
            self._cerrar_script()

    def handle_data(self, data: str) -> None:
        if self._texto_estilo is not None:
            self._texto_estilo.append(data)
        if self._texto_script is not None:
            self._texto_script.append(data)

    def _leer_recurso(self, tag: str, atributos: Dict[str, str], linea: int) -> None:
        if tag not in ATRIBUTOS_URL_POR_ETIQUETA:
            return
        rel = atributos.get(ATRIBUTO_REL, CADENA_VACIA).strip().lower()
        for atributo in ATRIBUTOS_URL_POR_ETIQUETA[tag]:
            urls = _urls_de(atributo, atributos.get(atributo, CADENA_VACIA))
            self._recursos.extend(Recurso(tag, url, linea, rel) for url in urls)

    def _leer_enlace(self, tag: str, atributos: Dict[str, str], linea: int) -> None:
        if tag in ETIQUETAS_NAVEGACION:
            destinos = (atributos[nombre].strip() for nombre in ATRIBUTOS_DE_ENLACE if nombre in atributos)
            self._enlaces.extend(Enlace(destino, linea) for destino in destinos)

    def _leer_meta(self, tag: str, atributos: Dict[str, str], linea: int) -> None:
        if tag != ETIQUETA_META:
            return
        nombre = atributos.get(ATRIBUTO_NOMBRE, CADENA_VACIA).strip().lower()
        self._viewport = self._viewport or nombre == META_VIEWPORT
        if nombre == META_ESTADO:
            self._estado = atributos.get(ATRIBUTO_CONTENIDO, CADENA_VACIA).strip()
        self._leer_refresco(atributos, linea)

    def _leer_refresco(self, atributos: Dict[str, str], linea: int) -> None:
        if atributos.get(ATRIBUTO_HTTP_EQUIV, CADENA_VACIA).strip().lower() != META_REFRESH:
            return
        coincidencia = re.search(PATRON_URL_REFRESH, atributos.get(ATRIBUTO_CONTENIDO, CADENA_VACIA), re.IGNORECASE)
        if coincidencia:
            self._recursos.append(Recurso(ETIQUETA_META_REFRESH, coincidencia.group(1).strip(), linea))

    def _leer_codigo_en_atributo(self, atributos: Dict[str, str], linea: int) -> None:
        self._scripts.extend(linea for nombre in atributos if _lleva_codigo(nombre))

    def _leer_cuerpo(self, tag: str, atributos: Dict[str, str]) -> None:
        # Con dos <body>, el último data-cubre es el que queda.
        if tag == ETIQUETA_BODY and ATRIBUTO_CUBRE in atributos:
            self._cubre = separar_cubre(atributos[ATRIBUTO_CUBRE])

    def _leer_lista(self, tag: str, attrs: Sequence[Tuple[str, Optional[str]]], linea: int) -> None:
        # Aquí cuentan también los atributos sin valor, como `hidden` o `disabled`.
        atributos = {nombre: (valor or CADENA_VACIA).strip() for nombre, valor in attrs}
        if ATRIBUTO_LISTA in atributos:
            self._listas.append(MarcaLista(
                lista=atributos[ATRIBUTO_LISTA],
                estado=atributos.get(ATRIBUTO_ESTADO_LISTA, CADENA_VACIA),
                control=atributos.get(ATRIBUTO_CONTROL_LISTA, CADENA_VACIA),
                etiqueta=tag, se_pulsa=_se_pulsa(tag, atributos), oculta=ATRIBUTO_OCULTO in atributos, linea=linea,
            ))

    def _leer_estilo_en_atributo(self, atributos: Dict[str, str], linea: int) -> None:
        valores = (atributos[nombre] for nombre in ATRIBUTOS_CON_CSS if nombre in atributos)
        self._estilos.extend(BloqueEstilo(valor, True, linea) for valor in valores)

    def _abrir_estilo(self, tag: str, linea: int) -> None:
        if tag == ETIQUETA_ESTILO:
            self._texto_estilo = []
            self._linea_estilo = linea

    def _cerrar_estilo(self) -> None:
        if self._texto_estilo is None:
            return
        self._estilos.append(BloqueEstilo(CADENA_VACIA.join(self._texto_estilo), False, self._linea_estilo))
        self._texto_estilo = None

    def _abrir_script(self, tag: str, atributos: Dict[str, str], linea: int) -> None:
        if tag == ETIQUETA_SCRIPT:
            self._texto_script = []
            self._linea_script = linea
            self._script_con_src = ATRIBUTO_SRC in atributos

    def _cerrar_script(self) -> None:
        if self._texto_script is None:
            return
        if not self._script_con_src or CADENA_VACIA.join(self._texto_script).strip():
            self._scripts.append(self._linea_script)
        self._texto_script = None


def _se_pulsa(tag: str, nombres: Container[str]) -> bool:
    """Un enlace con destino o un botón activo: lo que también se alcanza con el teclado."""
    if tag == ETIQUETA_NAVEGACION:
        return ATRIBUTO_HREF in nombres
    return tag == ETIQUETA_BOTON and ATRIBUTO_DESHABILITADO not in nombres


def _lleva_codigo(atributo: str) -> bool:
    return atributo == ATRIBUTO_SRCDOC or atributo.startswith(PREFIJO_EVENTO)


def _urls_de(atributo: str, valor: str) -> Tuple[str, ...]:
    if atributo == ATRIBUTO_PING:
        return tuple(valor.split())
    if atributo not in ATRIBUTOS_CON_CANDIDATOS:
        return (valor.strip(),) if valor.strip() else ()
    return tuple(candidato.split()[0] for candidato in valor.split(SEPARADOR_CANDIDATOS) if candidato.strip())

"""Reglas UXP-01 a UXP-06 sobre una página del prototipo."""
from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Optional, Tuple
from urllib.parse import unquote, urlsplit

from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.tipos import ErrorValidacion
from ux_validador.constantes import (
    ARCHIVO_TOKENS, ARREGLO_RECURSO_EXTERNO, ARREGLO_SCRIPT_EN_LINEA, BARRA, BASE_HEXADECIMAL,
    CARACTER_BARRA_INVERTIDA, CARACTER_REEMPLAZO, ESQUEMA_JAVASCRIPT, ESQUEMAS_NAVEGACION_PERMITIDOS,
    ETIQUETA_CSS, ETIQUETA_ENLACE_RECURSO, ETIQUETA_SCRIPT, ETIQUETAS_LOCALES_COMPROBADAS, ETIQUETAS_SIN_EXTERNOS,
    HOSTS_FUENTES_PERMITIDOS,
    LINEA_ARCHIVO, MOTIVO_ENLACE_ESQUEMA, MOTIVO_ENLACE_FUERA, MOTIVO_ENLACE_INEXISTENTE, MOTIVO_RECURSO_EXTERNO,
    MOTIVO_SCRIPT_CON_SRC, MOTIVO_SCRIPT_EN_LINEA, PATRON_BLOQUE_RAIZ, PATRON_COLOR_SUELTO, PATRON_COMENTARIO_CSS,
    PATRON_CADENA_CSS, PATRON_CONTROL_Y_ESPACIO, PATRON_CUERPO_DE_REGLA, PATRON_IMAGE_SET, PATRON_ESCAPE_CSS,
    PATRON_ESQUEMA_URL, PATRON_URL_EXTERNA,
    PATRONES_URL_EN_CSS, PREFIJO_SIN_ESQUEMA, SEPARADOR_HOSTS, UXP_01, UXP_02, UXP_03, UXP_04, UXP_05, UXP_06,
)
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.html import BloqueEstilo, Pagina, Recurso
from ux_validador.dominio.tipos import CarpetaUx

Existe = Callable[[Path], bool]


def reglas_pagina(pagina: Pagina, carpeta: CarpetaUx, existe: Existe) -> Tuple[ErrorValidacion, ...]:
    return (
        *_sin_viewport(pagina),
        *_sin_tokens(pagina, carpeta),
        *_colores_sueltos(pagina),
        *_recursos_prohibidos(pagina),
        *_scripts_en_linea(pagina),
        *_javascript(pagina),
        *_enlaces_rotos(pagina, carpeta, existe),
    )


# --- Normalización de URL y de CSS ---------------------------------------------------------------

def _normalizar(url: str) -> str:
    """Deja la URL como la leería un navegador: sin espacios ni controles y con / en vez de \\."""
    return re.sub(PATRON_CONTROL_Y_ESPACIO, CADENA_VACIA, url.replace(CARACTER_BARRA_INVERTIDA, BARRA))


def _es_javascript(url: str) -> bool:
    return _normalizar(url).lower().startswith(ESQUEMA_JAVASCRIPT)


def _es_externa(url: str) -> bool:
    return bool(re.match(PATRON_URL_EXTERNA, url, re.IGNORECASE))


def _host(url: str) -> str:
    try:
        return urlsplit(url).hostname or CADENA_VACIA
    except ValueError:
        return CADENA_VACIA


def _caracter_escapado(coincidencia: "re.Match[str]") -> str:
    hexadecimal, literal = coincidencia.groups()
    if literal is not None:
        return literal
    codigo = int(hexadecimal, BASE_HEXADECIMAL)
    return chr(codigo) if codigo <= sys.maxunicode else CARACTER_REEMPLAZO


def _limpiar_css(texto: str) -> str:
    sin_comentarios = re.sub(PATRON_COMENTARIO_CSS, CADENA_VACIA, texto, flags=re.DOTALL)
    return re.sub(PATRON_ESCAPE_CSS, _caracter_escapado, sin_comentarios, flags=re.DOTALL)


# --- UXP-01 y UXP-02 ----------------------------------------------------------------------------

def _sin_viewport(pagina: Pagina) -> Iterable[ErrorValidacion]:
    return () if pagina.viewport else (error_ux(UXP_01, LINEA_ARCHIVO),)


def _destino(carpeta_de_pagina: Path, url: str) -> Path:
    ruta = unquote(urlsplit(_normalizar(url)).path)
    return Path(os.path.normpath(carpeta_de_pagina / ruta))


def _es_enlace_a_tokens(recurso: Recurso, pagina: Pagina, carpeta: CarpetaUx) -> bool:
    esperado = Path(os.path.normpath(carpeta / ARCHIVO_TOKENS))
    return (
        recurso.etiqueta == ETIQUETA_ENLACE_RECURSO and not _es_externa(_normalizar(recurso.url))
        and _destino(pagina.ruta.parent, recurso.url) == esperado
    )


def _enlaza_tokens(pagina: Pagina, carpeta: CarpetaUx) -> bool:
    return any(_es_enlace_a_tokens(recurso, pagina, carpeta) for recurso in pagina.recursos)


def _sin_tokens(pagina: Pagina, carpeta: CarpetaUx) -> Iterable[ErrorValidacion]:
    if _enlaza_tokens(pagina, carpeta):
        return ()
    href = Path(os.path.relpath(carpeta / ARCHIVO_TOKENS, pagina.ruta.parent)).as_posix()
    return (error_ux(UXP_02, LINEA_ARCHIVO, archivo=ARCHIVO_TOKENS, href=href),)


# --- UXP-03 -------------------------------------------------------------------------------------

def _declaraciones(bloque: BloqueEstilo) -> Tuple[str, ...]:
    texto = _limpiar_css(bloque.texto)
    if bloque.en_atributo:
        return (texto,)
    sin_raiz = re.sub(PATRON_BLOQUE_RAIZ, CADENA_VACIA, texto)
    return tuple(re.findall(PATRON_CUERPO_DE_REGLA, sin_raiz))


def _colores_sueltos(pagina: Pagina) -> Iterable[ErrorValidacion]:
    return (
        error_ux(UXP_03, bloque.linea, color=color.group(0))
        for bloque in pagina.estilos
        for declaracion in _declaraciones(bloque)
        for color in re.finditer(PATRON_COLOR_SUELTO, declaracion, re.IGNORECASE)
    )


# --- UXP-04 y UXP-05 ----------------------------------------------------------------------------

def _urls_de_image_set(css: str) -> Tuple[str, ...]:
    conjuntos = (conjunto.group(0) for conjunto in re.finditer(PATRON_IMAGE_SET, css, re.IGNORECASE))
    return tuple(cadena for conjunto in conjuntos for cadena in re.findall(PATRON_CADENA_CSS, conjunto))


def _urls_de_css(css: str) -> Tuple[str, ...]:
    de_patrones = (url for patron in PATRONES_URL_EN_CSS for url in re.findall(patron, css, re.IGNORECASE))
    return tuple(de_patrones) + _urls_de_image_set(css)


def _recursos_de_css(pagina: Pagina) -> Tuple[Recurso, ...]:
    return tuple(
        Recurso(ETIQUETA_CSS, url.strip(), bloque.linea)
        for bloque in pagina.estilos
        for url in _urls_de_css(_limpiar_css(bloque.texto))
        if url.strip()
    )


def _todos_los_recursos(pagina: Pagina) -> Tuple[Recurso, ...]:
    return pagina.recursos + _recursos_de_css(pagina)


def _motivo_prohibido(recurso: Recurso) -> Optional[str]:
    url = _normalizar(recurso.url)
    if _es_javascript(url):
        return None
    if recurso.etiqueta == ETIQUETA_SCRIPT:
        return MOTIVO_SCRIPT_CON_SRC.format(url=recurso.url)
    if not _es_externa(url):
        return None
    if recurso.etiqueta not in ETIQUETAS_SIN_EXTERNOS and _host(url).lower() in HOSTS_FUENTES_PERMITIDOS:
        return None
    return MOTIVO_RECURSO_EXTERNO.format(url=recurso.url, etiqueta=recurso.etiqueta)


def _recursos_prohibidos(pagina: Pagina) -> Iterable[ErrorValidacion]:
    arreglo = ARREGLO_RECURSO_EXTERNO.format(hosts=SEPARADOR_HOSTS.join(HOSTS_FUENTES_PERMITIDOS))
    motivos = ((recurso, _motivo_prohibido(recurso)) for recurso in _todos_los_recursos(pagina))
    return (error_ux(UXP_04, recurso.linea, motivo=motivo, arreglo=arreglo) for recurso, motivo in motivos if motivo)


def _scripts_en_linea(pagina: Pagina) -> Iterable[ErrorValidacion]:
    return (
        error_ux(UXP_04, linea, motivo=MOTIVO_SCRIPT_EN_LINEA, arreglo=ARREGLO_SCRIPT_EN_LINEA)
        for linea in pagina.scripts_en_linea
    )


def _javascript(pagina: Pagina) -> Iterable[ErrorValidacion]:
    urls = _todos_los_recursos(pagina) + pagina.enlaces
    return (error_ux(UXP_05, item.linea, url=item.url) for item in urls if _es_javascript(item.url))


# --- UXP-06 -------------------------------------------------------------------------------------

@dataclass(frozen=True)
class _Navegacion:
    """Dónde está la página, cuál es su carpeta y cómo saber si un archivo existe."""
    base: Path
    raiz: Path
    existe: Existe

    def motivo(self, url: str) -> Optional[str]:
        normal = _normalizar(url)
        esquema = re.match(PATRON_ESQUEMA_URL, normal, re.IGNORECASE)
        if _es_javascript(normal):
            return None
        if esquema:
            return None if esquema.group(1).lower() in ESQUEMAS_NAVEGACION_PERMITIDOS else MOTIVO_ENLACE_ESQUEMA
        if normal.startswith(PREFIJO_SIN_ESQUEMA) or not urlsplit(normal).path:
            return None
        return self._motivo_de_ruta(normal)

    def _motivo_de_ruta(self, normal: str) -> Optional[str]:
        destino = _destino(self.base, normal)
        if normal.startswith(BARRA) or not destino.is_relative_to(self.raiz):
            return MOTIVO_ENLACE_FUERA
        return None if self.existe(destino) else MOTIVO_ENLACE_INEXISTENTE


def _recursos_locales(pagina: Pagina, carpeta: CarpetaUx) -> Tuple[Recurso, ...]:
    return tuple(
        recurso for recurso in pagina.recursos
        if recurso.etiqueta in ETIQUETAS_LOCALES_COMPROBADAS
        and not _es_externa(_normalizar(recurso.url))
        and not _es_enlace_a_tokens(recurso, pagina, carpeta)
    )


def _enlaces_rotos(pagina: Pagina, carpeta: CarpetaUx, existe: Existe) -> Iterable[ErrorValidacion]:
    navegacion = _Navegacion(pagina.ruta.parent, Path(os.path.normpath(carpeta)), existe)
    comprobables = pagina.enlaces + _recursos_locales(pagina, carpeta)
    motivos = ((enlace, navegacion.motivo(enlace.url)) for enlace in comprobables)
    return (
        error_ux(UXP_06, enlace.linea, url=enlace.url, motivo=motivo, carpeta=carpeta.as_posix())
        for enlace, motivo in motivos if motivo
    )

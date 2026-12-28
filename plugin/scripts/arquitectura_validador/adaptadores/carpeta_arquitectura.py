"""Lectura de la carpeta de arquitectura y de lo que nombra fuera: el único código que toca el disco para leer."""
from __future__ import annotations

import unicodedata
from pathlib import Path
from typing import Iterable, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    CARPETA_ADR, CARPETA_FICHAS, PATRON_ADRS, PATRON_DOCUMENTOS, PATRON_FICHAS,
)
from arquitectura_validador.dominio.tipos import CarpetaArquitectura
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.constantes import FORMA_UNICODE
from ux_validador.adaptadores.carpeta_ux import CarpetaUxEnDisco, LectorPrdDelProyecto, confinar
from ux_validador.constantes import RUTA_ENTRADA
from ux_validador.dominio.tipos import CarpetaUx


def localizar(raiz: Path, relativa: str) -> Optional[Path]:
    """La ruta que existe dentro de `raiz`, aunque el disco guarde sus tildes descompuestas (NFD)."""
    ruta = confinar(raiz, relativa)
    if ruta is None:
        return None
    return ruta if _hay(ruta) else _por_nombres_compuestos(raiz, ruta.relative_to(raiz).parts)


def _hay(ruta: Path) -> bool:
    try:
        return ruta.exists()
    except OSError:  # Por ejemplo, un nombre demasiado largo antes de Python 3.12.
        return False


def _por_nombres_compuestos(raiz: Path, partes: Sequence[str]) -> Optional[Path]:
    actual = raiz
    for parte in partes:
        actual = _hijo(actual, parte)
        if actual is None:
            return None
    return confinar(raiz, actual)


def _hijo(carpeta: Path, nombre: str) -> Optional[Path]:
    try:
        return next((h for h in carpeta.iterdir() if _compuesto(h.name) == _compuesto(nombre)), None)
    except OSError:
        return None


def _compuesto(texto: str) -> str:
    return unicodedata.normalize(FORMA_UNICODE, texto)


class CarpetaArquitecturaEnDisco:
    """La carpeta de arquitectura: nunca lee ni sigue un enlace simbólico que salga de ella."""

    def __init__(self, proyecto: Path, carpeta: CarpetaArquitectura) -> None:
        self._raiz = (proyecto.resolve() / carpeta).resolve()
        # La lectura confinada es la misma que la de la carpeta de UX.
        self._confinada = CarpetaUxEnDisco(proyecto, carpeta)

    def texto(self, relativa: Path) -> str:
        return self._confinada.texto(relativa)

    def existe(self, relativa: Path) -> bool:
        return localizar(self._raiz, relativa.as_posix()) is not None

    def adrs(self) -> Tuple[Path, ...]:
        return self._listar(CARPETA_ADR, PATRON_ADRS)

    def fichas(self) -> Tuple[Path, ...]:
        return self._listar(CARPETA_FICHAS, PATRON_FICHAS)

    def documentos(self) -> Tuple[Path, ...]:
        return self._ordenadas(self._raiz.rglob(PATRON_DOCUMENTOS))

    def _listar(self, subcarpeta: str, patron: str) -> Tuple[Path, ...]:
        base = confinar(self._raiz, subcarpeta)
        if base is None:
            return ()
        # Con la subcarpeta escrita como en el proyecto, aunque sea un enlace interno.
        return self._ordenadas(self._raiz / subcarpeta / r.relative_to(base) for r in base.glob(patron))

    def _ordenadas(self, rutas: Iterable[Path]) -> Tuple[Path, ...]:
        relativas = (ruta.relative_to(self._raiz) for ruta in rutas)
        return tuple(sorted(relativas, key=Path.as_posix))


class ProyectoEnDisco:
    """El PRD y la carpeta de UX que nombra entrada.md: solo dentro del proyecto."""

    def __init__(self, proyecto: Path) -> None:
        self._raiz = proyecto.resolve()
        self._leer_prd = LectorPrdDelProyecto(proyecto)

    def prd(self, fuente: str) -> Optional[str]:
        ruta = localizar(self._raiz, fuente)
        return None if ruta is None else self._leer_prd(str(ruta))

    def entrada_ux(self, carpeta: str) -> Optional[str]:
        ruta = localizar(self._raiz, carpeta)
        if ruta is None:
            return None
        try:
            return CarpetaUxEnDisco(self._raiz, CarpetaUx(ruta.relative_to(self._raiz))).texto(RUTA_ENTRADA)
        except ArchivoIlegible:  # De eso informa el validador de la UX.
            return None

    def existe(self, relativa: str) -> bool:
        return localizar(self._raiz, relativa) is not None

    def es_carpeta(self, relativa: str) -> bool:
        ruta = localizar(self._raiz, relativa)
        return ruta is not None and ruta.is_dir()

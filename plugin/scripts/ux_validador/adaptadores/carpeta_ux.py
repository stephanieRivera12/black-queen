"""Lectura de la carpeta de UX y del PRD: el único código de UX que toca el disco para leer."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Tuple, Union

from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.dominio.tipos import RutaPrd
from ux_validador.constantes import (
    CARPETA_PROTOTIPO, MOTIVO_ARCHIVO_AUSENTE, MOTIVO_FUERA_DE_CARPETA, PATRON_PAGINAS, RAIZ_UX,
)
from ux_validador.dominio.tipos import CarpetaUx

Relativa = Union[str, Path]


def confinar(raiz: Path, relativa: Relativa) -> Optional[Path]:
    """La ruta ya resuelta (siguiendo enlaces) si queda dentro de `raiz`; None si sale o no se puede resolver."""
    try:
        ruta = (raiz / relativa).resolve()
    except (OSError, RuntimeError, ValueError):
        return None
    return ruta if ruta.is_relative_to(raiz) else None


def carpeta_del_proyecto(proyecto: Path, texto: str, raiz_de_carpetas: Path = RAIZ_UX) -> Optional[CarpetaUx]:
    """La carpeta relativa al proyecto: un hijo directo de `raiz_de_carpetas` que exista; si no, None."""
    raiz = proyecto.resolve()
    destino = confinar(raiz, texto)
    if destino is None or not destino.is_dir():
        return None
    relativa = destino.relative_to(raiz)
    return CarpetaUx(relativa) if relativa.parent == raiz_de_carpetas else None


class CarpetaUxEnDisco:
    """La carpeta de UX: nunca lee ni sigue un enlace simbólico que salga de ella."""

    def __init__(self, proyecto: Path, carpeta: CarpetaUx) -> None:
        self._raiz = (proyecto.resolve() / carpeta).resolve()
        self._fuente = FuenteArchivoUtf8()

    def texto(self, relativa: Path) -> str:
        ruta = confinar(self._raiz, relativa)
        if ruta is None:
            raise ArchivoIlegible(MOTIVO_FUERA_DE_CARPETA)
        if not ruta.is_file():
            raise ArchivoIlegible(MOTIVO_ARCHIVO_AUSENTE)
        return self._fuente.leer(RutaPrd(ruta))

    def existe(self, relativa: Path) -> bool:
        ruta = confinar(self._raiz, relativa)
        return ruta is not None and ruta.exists()

    def paginas(self) -> Tuple[Path, ...]:
        prototipo = confinar(self._raiz, CARPETA_PROTOTIPO)
        if prototipo is None or not prototipo.is_dir():
            return ()
        relativas = (ruta.relative_to(self._raiz) for ruta in prototipo.rglob(PATRON_PAGINAS))
        return tuple(sorted((r for r in relativas if self.existe(r)), key=Path.as_posix))


class LectorPrdDelProyecto:
    """Lee el PRD que nombra entrada.md, solo dentro del proyecto: None si no existe, ArchivoIlegible si no se lee."""

    def __init__(self, proyecto: Path) -> None:
        self._raiz = proyecto.resolve()
        self._fuente = FuenteArchivoUtf8()

    def __call__(self, fuente: str) -> Optional[str]:
        ruta = confinar(self._raiz, fuente)
        # os.path.isfile no lanza con un nombre imposible, a diferencia de Path.is_file antes de Python 3.12.
        if ruta is None or not os.path.isfile(ruta):
            return None
        return self._fuente.leer(RutaPrd(ruta))

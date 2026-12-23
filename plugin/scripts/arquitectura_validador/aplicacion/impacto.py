"""Caso de uso: qué documentos hay que repasar cuando algo cambia."""
from __future__ import annotations

import unicodedata
from pathlib import Path
from typing import Optional, Tuple

from arquitectura_validador.aplicacion.leer import Carpeta, leer_carpeta, leer_requisitos
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.constantes import ARCHIVO_MODELO
from arquitectura_validador.dominio.impacto import afectados, ids_cambiados
from arquitectura_validador.dominio.lectura import id_de
from arquitectura_validador.dominio.reglas.general import entidades_del_modelo
from prd_validador.constantes import FORMA_UNICODE

Rutas = Tuple[Path, ...]


def impacto_de(objetivo: str, lectura: LecturaArq) -> Optional[Rutas]:
    """None si el objetivo no existe ni lo usa nadie."""
    carpeta = leer_carpeta(lectura)
    hallados = afectados(objetivo, tuple(carpeta.documentos.values()))
    return hallados if hallados or _existe(objetivo, carpeta, lectura) else None


def impacto_desde_version(desde: int, lectura: LecturaArq) -> Optional[Rutas]:
    """None si no hay un PRD que leer."""
    carpeta = leer_carpeta(lectura)
    prd = leer_requisitos(carpeta, lectura).prd
    if prd is None:
        return None
    documentos = tuple(carpeta.documentos.values())
    hallados = {ruta for i in ids_cambiados(prd, desde) for ruta in afectados(i, documentos)}
    return tuple(sorted(hallados, key=Path.as_posix))


def _existe(objetivo: str, carpeta: Carpeta, lectura: LecturaArq) -> bool:
    modelo = carpeta.documentos.get(Path(ARCHIVO_MODELO))
    entidades = frozenset() if modelo is None else entidades_del_modelo(modelo)
    piezas = frozenset(map(id_de, (*carpeta.adrs, *carpeta.fichas)))
    definidos = leer_requisitos(carpeta, lectura).ids | piezas | entidades
    return unicodedata.normalize(FORMA_UNICODE, objetivo) in definidos

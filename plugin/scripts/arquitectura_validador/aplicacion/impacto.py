"""Caso de uso: qué documentos hay que repasar cuando algo cambia."""
from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import FrozenSet, Optional, Tuple

from arquitectura_validador.aplicacion.leer import Carpeta, leer_carpeta, leer_requisitos
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.constantes import ARCHIVO_MODELO
from arquitectura_validador.dominio.impacto import afectados, ids_cambiados
from arquitectura_validador.dominio.lectura import id_de
from arquitectura_validador.dominio.reglas.general import entidades_del_modelo
from arquitectura_validador.dominio.tipos import IdPieza
from prd_validador.constantes import FORMA_UNICODE

Rutas = Tuple[Path, ...]


@dataclass(frozen=True)
class Impacto:
    """`rutas` es None si no hay qué consultar; `ilegibles` dice qué quedó sin mirar."""
    rutas: Optional[Rutas]
    ilegibles: Tuple[str, ...]


def impacto_de(objetivo: str, lectura: LecturaArq) -> Impacto:
    """Sin rutas si el objetivo no existe ni lo usa nadie."""
    carpeta = leer_carpeta(lectura)
    hallados = afectados(objetivo, tuple(carpeta.documentos.values()))
    conocido = hallados or _existe(objetivo, carpeta, lectura)
    return Impacto(hallados if conocido else None, _ilegibles(carpeta, lectura))


def impacto_desde_version(desde: int, lectura: LecturaArq) -> Impacto:
    """Sin rutas si no hay un PRD que leer."""
    carpeta = leer_carpeta(lectura)
    prd = leer_requisitos(carpeta, lectura).prd
    rutas = None if prd is None else _afectados_por(ids_cambiados(prd, desde), carpeta)
    return Impacto(rutas, _ilegibles(carpeta, lectura))


def _afectados_por(ids: FrozenSet[IdPieza], carpeta: Carpeta) -> Rutas:
    documentos = tuple(carpeta.documentos.values())
    hallados = {ruta for identificador in ids for ruta in afectados(identificador, documentos)}
    return tuple(sorted(hallados, key=Path.as_posix))


def _ilegibles(carpeta: Carpeta, lectura: LecturaArq) -> Tuple[str, ...]:
    """Los que están en la carpeta y no se leyeron; uno que no existe no cita nada."""
    lector = lectura.lector
    presentes = frozenset((*lector.documentos(), *lector.adrs(), *lector.fichas()))
    return tuple(fallo.error.mensaje for fallo in carpeta.errores if fallo.ruta in presentes)


def _existe(objetivo: str, carpeta: Carpeta, lectura: LecturaArq) -> bool:
    modelo = carpeta.documentos.get(Path(ARCHIVO_MODELO))
    entidades = frozenset() if modelo is None else entidades_del_modelo(modelo)
    piezas = frozenset(map(id_de, (*carpeta.adrs, *carpeta.fichas)))
    definidos = leer_requisitos(carpeta, lectura).ids | piezas | entidades
    return unicodedata.normalize(FORMA_UNICODE, objetivo) in definidos

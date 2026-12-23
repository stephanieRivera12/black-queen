"""La lectura validada de lo que comparten los punteros de las puertas: un arreglo aquí llega a todas."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional, Tuple, Type, TypeVar

from discovery_validador.constantes import CAMPO_ACTIVO, CAMPO_CARPETA
from prd_validador.adaptadores.campos_json import es_lista_de_textos, son_fallos_validos
from prd_validador.constantes import CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS
from ux_validador.adaptadores.carpeta_ux import carpeta_del_proyecto
from ux_validador.dominio.reglas.entrada import sale_del_proyecto
from ux_validador.dominio.tipos import CarpetaUx

Fase = TypeVar("Fase", bound=Enum)


@dataclass(frozen=True)
class CamposPuntero:
    carpeta: str
    activo: bool
    fallos: int
    errores_restantes: Tuple[str, ...]


def leer_campos(datos: object) -> Optional[CamposPuntero]:
    """None si falta algún campo o no es del tipo esperado."""
    if not isinstance(datos, dict):
        return None
    carpeta, activo = datos.get(CAMPO_CARPETA), datos.get(CAMPO_ACTIVO)
    fallos, errores = datos.get(CAMPO_FALLOS), datos.get(CAMPO_ERRORES_RESTANTES)
    if not isinstance(carpeta, str) or not isinstance(activo, bool):
        return None
    if not son_fallos_validos(fallos) or not es_lista_de_textos(errores):
        return None
    return CamposPuntero(carpeta, activo, fallos, tuple(errores))


def leer_fase(tipo: Type[Fase], valor: object) -> Optional[Fase]:
    return next((fase for fase in tipo if fase.value == valor), None)


def carpeta_del_puntero(proyecto: Path, texto: str, raiz_de_carpetas: Path) -> Optional[CarpetaUx]:
    """Como en la CLI, pero sin admitir rutas absolutas ni que suban del proyecto."""
    return None if sale_del_proyecto(texto) else carpeta_del_proyecto(proyecto, texto, raiz_de_carpetas)

from __future__ import annotations

from typing import Iterable, Optional, Tuple

from prd_validador.constantes import (
    NUMERO_SECCION_PROBLEMA, PRB_01, SUBSECCIONES_PROBLEMA,
)
from prd_validador.dominio.markdown import error, es_subseccion, subsecciones_de_seccion
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla, Seccion


def _primera_con_titulo(candidatas: Iterable[Seccion], nombre: str) -> Optional[Seccion]:
    return next((candidata for candidata in candidatas if es_subseccion(candidata, nombre)), None)


def _tiene_texto(subseccion: Seccion) -> bool:
    return any(linea.texto.strip() for linea in subseccion.cuerpo)


def _errores_de(nombre: str, encontrada: Optional[Seccion], linea_de_seccion: int) -> Tuple[ErrorValidacion, ...]:
    if encontrada is None:
        return (error(PRB_01, linea_de_seccion, subseccion=nombre),)
    if not _tiene_texto(encontrada):
        return (error(PRB_01, encontrada.linea, subseccion=nombre),)
    return ()


def regla_problema(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    candidatas = subsecciones_de_seccion(doc, NUMERO_SECCION_PROBLEMA)
    if candidatas is None:
        return ()
    linea_de_seccion = doc.secciones[NUMERO_SECCION_PROBLEMA].linea
    return tuple(
        problema
        for nombre in SUBSECCIONES_PROBLEMA
        for problema in _errores_de(nombre, _primera_con_titulo(candidatas, nombre), linea_de_seccion)
    )


REGLAS_PROBLEMA: Tuple[Regla, ...] = (regla_problema,)

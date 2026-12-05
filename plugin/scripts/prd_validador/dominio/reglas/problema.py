from __future__ import annotations

from typing import Iterable, Mapping, Tuple

from prd_validador.constantes import (
    NUMERO_SECCION_PROBLEMA, PRB_01, SUBSECCIONES_PROBLEMA,
)
from prd_validador.dominio.markdown import error, subsecciones
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla, Seccion


def _primera_por_titulo(subsecciones_: Tuple[Seccion, ...]) -> Mapping[str, Seccion]:
    # Al recorrer al revés, la primera aparición de cada título es la que queda.
    return {subseccion.titulo: subseccion for subseccion in reversed(subsecciones_)}


def regla_problema(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_PROBLEMA)
    if seccion is None:
        return ()
    por_titulo = _primera_por_titulo(subsecciones(seccion))
    errores = []
    for nombre in SUBSECCIONES_PROBLEMA:
        encontrada = por_titulo.get(nombre)
        if encontrada is None:
            errores.append(error(PRB_01, seccion.linea, subseccion=nombre))
        elif not any(linea.texto.strip() for linea in encontrada.cuerpo):
            errores.append(error(PRB_01, encontrada.linea, subseccion=nombre))
    return tuple(errores)


REGLAS_PROBLEMA: Tuple[Regla, ...] = (regla_problema,)

from __future__ import annotations

from typing import Iterable, Tuple

from prd_validador.constantes import (
    NUMERO_SECCION_PROBLEMA, PRB_01, SUBSECCIONES_PROBLEMA,
)
from prd_validador.dominio.markdown import error, subsecciones
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla


def regla_problema(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_PROBLEMA)
    if seccion is None:
        return ()
    por_titulo = {s.titulo: s for s in reversed(subsecciones(seccion))}
    errores = []
    for nombre in SUBSECCIONES_PROBLEMA:
        encontrada = por_titulo.get(nombre)
        if encontrada is None:
            errores.append(error(PRB_01, seccion.linea, subseccion=nombre))
        elif not any(l.texto.strip() for l in encontrada.cuerpo):
            errores.append(error(PRB_01, encontrada.linea, subseccion=nombre))
    return tuple(errores)


REGLAS_PROBLEMA: Tuple[Regla, ...] = (regla_problema,)

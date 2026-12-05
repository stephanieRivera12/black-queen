from __future__ import annotations

from typing import Sequence

from prd_validador.dominio.markdown import contar_marcas
from prd_validador.dominio.reglas import REGLAS
from prd_validador.dominio.tipos import Documento, Modo, Regla, Resultado


def validar_documento(
    doc: Documento, modo: Modo, reglas: Sequence[Regla] = REGLAS
) -> Resultado:
    errores = sorted(
        (e for regla in reglas for e in regla(doc, modo)),
        key=lambda e: (e.linea, e.codigo),
    )
    return Resultado(tuple(errores), contar_marcas(doc))

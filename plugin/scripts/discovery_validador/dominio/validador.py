from __future__ import annotations

from itertools import chain
from typing import Sequence

from discovery_validador.constantes import SIN_MARCAS_POR_ACLARAR
from discovery_validador.dominio.contexto import ContextoValidacion, ReglaDiscovery
from discovery_validador.dominio.errores import error_discovery  # noqa: F401  (interfaz pública)
from discovery_validador.dominio.reglas import REGLAS_DISCOVERY
from discovery_validador.dominio.secciones import secciones_por_titulo, titulos_repetidos
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.tipos import Resultado


def validar_hallazgos(
    texto: str, contexto: ContextoValidacion, reglas: Sequence[ReglaDiscovery] = REGLAS_DISCOVERY
) -> Resultado:
    doc = parsear(texto)
    secciones = secciones_por_titulo(doc)
    errores = sorted(
        chain(titulos_repetidos(doc), (fallo for regla in reglas for fallo in regla(secciones, contexto))),
        key=lambda fallo: (fallo.linea, fallo.codigo),
    )
    return Resultado(tuple(errores), SIN_MARCAS_POR_ACLARAR)

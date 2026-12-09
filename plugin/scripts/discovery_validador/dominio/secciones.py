from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Tuple

from discovery_validador.constantes import DSC_13
from discovery_validador.dominio.errores import error_discovery
from prd_validador.constantes import PREFIJO_SECCION
from prd_validador.dominio.markdown import normalizar_comparacion
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Linea


def secciones_por_titulo(doc: Documento) -> Mapping[str, Tuple[Linea, ...]]:
    """Cuerpo de cada cabecera `## <título>`, con el título normalizado como clave."""
    secciones: Dict[str, List[Linea]] = {}
    actual = None
    for linea in doc.lineas:
        if linea.texto.startswith(PREFIJO_SECCION):
            actual = normalizar_comparacion(linea.texto[len(PREFIJO_SECCION):])
            secciones[actual] = []
        elif actual is not None:
            secciones[actual].append(linea)
    return {titulo: tuple(cuerpo) for titulo, cuerpo in secciones.items()}


def titulos_repetidos(doc: Documento) -> Iterable[ErrorValidacion]:
    """Un error por cada cabecera `##` cuyo título ya apareció antes (la segunda taparía a la primera)."""
    vistos = set()
    for linea in doc.lineas:
        if not linea.texto.startswith(PREFIJO_SECCION):
            continue
        titulo = linea.texto[len(PREFIJO_SECCION):].strip()
        clave = normalizar_comparacion(titulo)
        if clave in vistos:
            yield error_discovery(DSC_13, linea.numero, titulo=titulo)
        vistos.add(clave)

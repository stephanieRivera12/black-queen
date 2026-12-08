from __future__ import annotations

from typing import Dict, List, Mapping, Tuple

from prd_validador.constantes import PREFIJO_SECCION
from prd_validador.dominio.markdown import normalizar_comparacion
from prd_validador.dominio.tipos import Documento, Linea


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

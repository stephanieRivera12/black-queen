from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from discovery_validador.constantes import CAMPO_CATEGORIA, CAMPO_PROHIBIDOS
from discovery_validador.dominio.tipos import Terminos
from prd_validador.constantes import CODIFICACION_CON_BOM


class LectorTerminosJson:
    def leer(self, ruta: Path) -> Optional[Terminos]:
        try:
            datos = json.loads(ruta.read_text(encoding=CODIFICACION_CON_BOM))
        except (OSError, ValueError):
            return None
        return _a_terminos(datos)


def _a_terminos(datos: object) -> Optional[Terminos]:
    if not isinstance(datos, dict):
        return None
    categoria, prohibidos = datos.get(CAMPO_CATEGORIA), datos.get(CAMPO_PROHIBIDOS)
    if not (_es_lista_de_textos(categoria) and _es_lista_de_textos(prohibidos)):
        return None
    return Terminos(tuple(categoria), tuple(prohibidos))


def _es_lista_de_textos(valor: object) -> bool:
    return isinstance(valor, list) and all(isinstance(elemento, str) for elemento in valor)

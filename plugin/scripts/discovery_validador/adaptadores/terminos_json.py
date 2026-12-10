from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from discovery_validador.constantes import (
    CAMPO_CATEGORIA, CAMPO_PROHIBIDOS, CARPETA_ACTUAL, ERRORES_LECTURA_TERMINOS,
)
from discovery_validador.dominio.tipos import Terminos
from prd_validador.adaptadores.campos_json import es_lista_de_textos
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CODIFICACION_CON_BOM, TAMANO_MAXIMO_BYTES


class LectorTerminosJson:
    def leer(self, ruta: Path) -> Optional[Terminos]:
        try:
            if ruta.stat().st_size > TAMANO_MAXIMO_BYTES:
                return None
            datos = json.loads(ruta.read_text(encoding=CODIFICACION_CON_BOM))
        except ERRORES_LECTURA_TERMINOS:
            return None
        return _a_terminos(datos)


class LectorTerminosConfinado:
    """Lee los términos solo si la ruta, con enlaces resueltos, queda dentro del proyecto."""

    def __init__(self, proyecto: Path) -> None:
        self._proyecto = ArchivoJsonDelProyecto(proyecto, Path(CARPETA_ACTUAL))
        self._lector = LectorTerminosJson()

    def leer(self, ruta: Path) -> Optional[Terminos]:
        confinada = self._proyecto.resolver(str(ruta))
        return None if confinada is None else self._lector.leer(confinada)


def _a_terminos(datos: object) -> Optional[Terminos]:
    if not isinstance(datos, dict):
        return None
    categoria, prohibidos = datos.get(CAMPO_CATEGORIA), datos.get(CAMPO_PROHIBIDOS)
    if not (es_lista_de_textos(categoria) and es_lista_de_textos(prohibidos)):
        return None
    return Terminos(tuple(categoria), tuple(prohibidos))


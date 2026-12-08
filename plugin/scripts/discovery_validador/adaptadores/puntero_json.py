from __future__ import annotations

from pathlib import Path
from typing import Optional

from discovery_validador.aplicacion.bloqueo import Puntero
from discovery_validador.constantes import CAMPO_ACTIVO, CAMPO_CARPETA, RUTA_PUNTERO_DISCOVERY
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto


class LectorPunteroJson:
    def __init__(self, proyecto: Path) -> None:
        self._archivo = ArchivoJsonDelProyecto(proyecto, RUTA_PUNTERO_DISCOVERY)

    def leer(self) -> Optional[Puntero]:
        datos = self._archivo.leer()
        if not isinstance(datos, dict):
            return None
        carpeta, activo = datos.get(CAMPO_CARPETA), datos.get(CAMPO_ACTIVO)
        if not isinstance(carpeta, str) or not isinstance(activo, bool):
            return None
        ruta = self._archivo.resolver(carpeta)
        return None if ruta is None else Puntero(ruta, activo)

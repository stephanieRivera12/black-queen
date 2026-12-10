from __future__ import annotations

from pathlib import Path

from discovery_validador.aplicacion.bloqueo import LecturaPuntero, Puntero, PunteroAusente, PunteroInvalido
from discovery_validador.constantes import CAMPO_ACTIVO, CAMPO_CARPETA, RUTA_PUNTERO_DISCOVERY
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto


class LectorPunteroJson:
    def __init__(self, proyecto: Path) -> None:
        self._archivo = ArchivoJsonDelProyecto(proyecto, RUTA_PUNTERO_DISCOVERY)

    def existe(self) -> bool:
        ruta = self._archivo.resolver(RUTA_PUNTERO_DISCOVERY.as_posix())
        return ruta is None or ruta.exists()

    def leer(self) -> LecturaPuntero:
        if not self.existe():
            return PunteroAusente()
        datos = self._archivo.leer()
        if not isinstance(datos, dict):
            return PunteroInvalido()
        carpeta, activo = datos.get(CAMPO_CARPETA), datos.get(CAMPO_ACTIVO)
        if not isinstance(carpeta, str) or not isinstance(activo, bool):
            return PunteroInvalido()
        ruta = self._archivo.resolver(carpeta)
        return PunteroInvalido() if ruta is None else Puntero(ruta, activo)

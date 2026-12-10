from __future__ import annotations

from pathlib import Path
from typing import Optional

from prd_validador.adaptadores.campos_json import es_lista_de_textos, son_fallos_validos
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.aplicacion.puerta import EstadoPuerta
from prd_validador.constantes import (
    CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS, CAMPO_RUTA_PRD, NOMBRE_ARCHIVO_PRD, RUTA_ESTADO_PUERTA,
)
from prd_validador.dominio.tipos import RutaPrd


class AlmacenEstadoJson:
    def __init__(self, proyecto: Path) -> None:
        self._proyecto = proyecto.resolve()
        self._archivo = ArchivoJsonDelProyecto(self._proyecto, RUTA_ESTADO_PUERTA)

    def leer(self) -> Optional[EstadoPuerta]:
        return self._interpretar(self._archivo.leer())

    def guardar(self, estado: EstadoPuerta) -> None:
        self._archivo.guardar({
            CAMPO_RUTA_PRD: estado.ruta_prd.relative_to(self._proyecto).as_posix(),
            CAMPO_FALLOS: estado.fallos,
            CAMPO_ERRORES_RESTANTES: list(estado.errores_restantes),
        })

    def _interpretar(self, datos: object) -> Optional[EstadoPuerta]:
        if not isinstance(datos, dict):
            return None
        ruta_texto = datos.get(CAMPO_RUTA_PRD)
        fallos = datos.get(CAMPO_FALLOS)
        errores = datos.get(CAMPO_ERRORES_RESTANTES)
        if not isinstance(ruta_texto, str) or not son_fallos_validos(fallos):
            return None
        if not es_lista_de_textos(errores):
            return None
        ruta = self._resolver_ruta(ruta_texto)
        if ruta is None:
            return None
        return EstadoPuerta(RutaPrd(ruta), fallos, tuple(errores))

    def _resolver_ruta(self, ruta_texto: str) -> Optional[Path]:
        ruta = self._archivo.resolver(ruta_texto)
        if ruta is None or ruta.name != NOMBRE_ARCHIVO_PRD:
            return None
        return ruta


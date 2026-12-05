from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from prd_validador.aplicacion.puerta import EstadoPuerta
from prd_validador.constantes import (
    CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS, CAMPO_RUTA_PRD, CODIFICACION,
    FALLOS_MINIMOS, INDENTACION_JSON, NOMBRE_ARCHIVO_PRD, RUTA_ESTADO_PUERTA,
)
from prd_validador.dominio.tipos import RutaPrd


class AlmacenEstadoJson:
    def __init__(self, proyecto: Path) -> None:
        self._proyecto = proyecto.resolve()
        self._archivo = self._proyecto / RUTA_ESTADO_PUERTA

    def leer(self) -> Optional[EstadoPuerta]:
        try:
            if not self._esta_en_proyecto(self._archivo.resolve()):
                return None
            datos = json.loads(self._archivo.read_text(encoding=CODIFICACION))
        except (OSError, RuntimeError, ValueError):
            return None
        return self._interpretar(datos)

    def guardar(self, estado: EstadoPuerta) -> None:
        if not self._esta_en_proyecto(self._archivo.resolve()):
            return
        datos = {
            CAMPO_RUTA_PRD: estado.ruta_prd.relative_to(self._proyecto).as_posix(),
            CAMPO_FALLOS: estado.fallos,
            CAMPO_ERRORES_RESTANTES: list(estado.errores_restantes),
        }
        texto = json.dumps(datos, ensure_ascii=False, indent=INDENTACION_JSON)
        self._archivo.write_text(texto, encoding=CODIFICACION)

    def _interpretar(self, datos: object) -> Optional[EstadoPuerta]:
        if not isinstance(datos, dict):
            return None
        ruta_texto = datos.get(CAMPO_RUTA_PRD)
        fallos = datos.get(CAMPO_FALLOS)
        errores = datos.get(CAMPO_ERRORES_RESTANTES)
        if not isinstance(ruta_texto, str) or not self._es_fallos_validos(fallos):
            return None
        if not isinstance(errores, list) or not all(isinstance(linea, str) for linea in errores):
            return None
        ruta = self._resolver_ruta(ruta_texto)
        if ruta is None:
            return None
        return EstadoPuerta(RutaPrd(ruta), fallos, tuple(errores))

    def _resolver_ruta(self, ruta_texto: str) -> Optional[Path]:
        try:
            ruta = (self._proyecto / ruta_texto).resolve()
        except (OSError, RuntimeError, ValueError):
            return None
        if ruta.name != NOMBRE_ARCHIVO_PRD or not self._esta_en_proyecto(ruta):
            return None
        return ruta

    def _esta_en_proyecto(self, ruta: Path) -> bool:
        return self._proyecto == ruta or self._proyecto in ruta.parents

    @staticmethod
    def _es_fallos_validos(valor: object) -> bool:
        return isinstance(valor, int) and not isinstance(valor, bool) and valor >= FALLOS_MINIMOS

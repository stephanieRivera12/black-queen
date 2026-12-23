from __future__ import annotations

from pathlib import Path
from typing import Optional

from discovery_validador.constantes import CAMPO_ACTIVO, CAMPO_CARPETA
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS
from ux_validador.adaptadores.puntero_comun import carpeta_del_puntero, leer_campos, leer_fase
from ux_validador.aplicacion.puerta import EstadoUx
from ux_validador.constantes import CAMPO_FASE, FASE_PROTOTIPO, RAIZ_UX, RUTA_PUNTERO_UX
from ux_validador.dominio.tipos import FaseUx


class AlmacenPunteroUx:
    """El puntero de la puerta del diseñador: guarda también el contador de intentos."""

    def __init__(self, proyecto: Path) -> None:
        self._proyecto = proyecto
        self._archivo = ArchivoJsonDelProyecto(proyecto, RUTA_PUNTERO_UX)

    def leer(self) -> Optional[EstadoUx]:
        datos = self._archivo.leer()
        campos = leer_campos(datos)
        if campos is None:
            return None
        fase = leer_fase(FaseUx, datos.get(CAMPO_FASE, FASE_PROTOTIPO))
        ruta = None if fase is None else carpeta_del_puntero(self._proyecto, campos.carpeta, RAIZ_UX)
        return None if ruta is None else EstadoUx(ruta, campos.activo, campos.fallos, campos.errores_restantes, fase)

    def guardar(self, estado: EstadoUx) -> None:
        self._archivo.guardar({
            CAMPO_CARPETA: estado.carpeta.as_posix(),
            CAMPO_ACTIVO: estado.activo,
            CAMPO_FALLOS: estado.fallos,
            CAMPO_ERRORES_RESTANTES: list(estado.errores_restantes),
            CAMPO_FASE: estado.fase.value,
        })

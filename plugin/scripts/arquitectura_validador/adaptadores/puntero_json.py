from __future__ import annotations

from pathlib import Path
from typing import Optional

from arquitectura_validador.aplicacion.puerta import EstadoArq
from arquitectura_validador.constantes import RAIZ_ARQUITECTURA, RUTA_PUNTERO_ARQUITECTURA
from arquitectura_validador.dominio.tipos import CarpetaArquitectura, FaseArquitectura
from discovery_validador.constantes import CAMPO_ACTIVO, CAMPO_CARPETA
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS
from ux_validador.adaptadores.puntero_comun import carpeta_del_puntero, leer_campos, leer_fase
from ux_validador.constantes import CAMPO_FASE


class AlmacenPunteroArq:
    """El puntero de la puerta del arquitecto: guarda también el contador de intentos."""

    def __init__(self, proyecto: Path) -> None:
        self._proyecto = proyecto
        self._archivo = ArchivoJsonDelProyecto(proyecto, RUTA_PUNTERO_ARQUITECTURA)

    def leer(self) -> Optional[EstadoArq]:
        datos = self._archivo.leer()
        campos = leer_campos(datos)
        if campos is None:
            return None
        fase = leer_fase(FaseArquitectura, datos.get(CAMPO_FASE))
        ruta = None if fase is None else carpeta_del_puntero(self._proyecto, campos.carpeta, RAIZ_ARQUITECTURA)
        if ruta is None:
            return None
        carpeta = CarpetaArquitectura(ruta)
        return EstadoArq(carpeta, campos.activo, fase, campos.fallos, campos.errores_restantes)

    def guardar(self, estado: EstadoArq) -> None:
        self._archivo.guardar({
            CAMPO_CARPETA: estado.carpeta.as_posix(),
            CAMPO_ACTIVO: estado.activo,
            CAMPO_FASE: estado.fase.value,
            CAMPO_FALLOS: estado.fallos,
            CAMPO_ERRORES_RESTANTES: list(estado.errores_restantes),
        })

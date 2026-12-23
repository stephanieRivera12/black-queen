from __future__ import annotations

from pathlib import Path
from typing import Optional

from arquitectura_validador.aplicacion.puerta import EstadoArq
from arquitectura_validador.constantes import RAIZ_ARQUITECTURA, RUTA_PUNTERO_ARQUITECTURA
from arquitectura_validador.dominio.tipos import CarpetaArquitectura, FaseArquitectura
from discovery_validador.constantes import CAMPO_ACTIVO, CAMPO_CARPETA
from prd_validador.adaptadores.campos_json import es_lista_de_textos, son_fallos_validos
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS
from ux_validador.adaptadores.carpeta_ux import carpeta_del_proyecto
from ux_validador.constantes import CAMPO_FASE
from ux_validador.dominio.reglas.entrada import sale_del_proyecto


def _leer_fase(valor: object) -> Optional[FaseArquitectura]:
    return next((fase for fase in FaseArquitectura if fase.value == valor), None)


class AlmacenPunteroArq:
    """El puntero de la puerta del arquitecto: guarda también el contador de intentos."""

    def __init__(self, proyecto: Path) -> None:
        self._proyecto = proyecto
        self._archivo = ArchivoJsonDelProyecto(proyecto, RUTA_PUNTERO_ARQUITECTURA)

    def leer(self) -> Optional[EstadoArq]:
        datos = self._archivo.leer()
        if not isinstance(datos, dict):
            return None
        carpeta, activo = datos.get(CAMPO_CARPETA), datos.get(CAMPO_ACTIVO)
        fallos, errores = datos.get(CAMPO_FALLOS), datos.get(CAMPO_ERRORES_RESTANTES)
        if not isinstance(carpeta, str) or not isinstance(activo, bool):
            return None
        if not son_fallos_validos(fallos) or not es_lista_de_textos(errores):
            return None
        fase, ruta = _leer_fase(datos.get(CAMPO_FASE)), self._carpeta(carpeta)
        if fase is None or ruta is None:
            return None
        return EstadoArq(ruta, activo, fase, fallos, tuple(errores))

    def guardar(self, estado: EstadoArq) -> None:
        self._archivo.guardar({
            CAMPO_CARPETA: estado.carpeta.as_posix(),
            CAMPO_ACTIVO: estado.activo,
            CAMPO_FASE: estado.fase.value,
            CAMPO_FALLOS: estado.fallos,
            CAMPO_ERRORES_RESTANTES: list(estado.errores_restantes),
        })

    def _carpeta(self, texto: str) -> Optional[CarpetaArquitectura]:
        if sale_del_proyecto(texto):
            return None
        ruta = carpeta_del_proyecto(self._proyecto, texto, RAIZ_ARQUITECTURA)
        return None if ruta is None else CarpetaArquitectura(ruta)

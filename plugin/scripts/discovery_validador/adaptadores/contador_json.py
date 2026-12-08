from __future__ import annotations

from pathlib import Path
from typing import Optional

from discovery_validador.aplicacion.puerta import Contador
from discovery_validador.constantes import FORMATO_RUTA_CONTADOR
from discovery_validador.dominio.tipos import Investigador
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS, FALLOS_MINIMOS


class AlmacenContadorJson:
    """El contador de un investigador: cada uno tiene su archivo porque corren en paralelo."""

    def __init__(self, proyecto: Path, investigador: Investigador) -> None:
        relativa = Path(FORMATO_RUTA_CONTADOR.format(agente=investigador.agente))
        self._archivo = ArchivoJsonDelProyecto(proyecto, relativa)

    def leer(self) -> Optional[Contador]:
        datos = self._archivo.leer()
        if not isinstance(datos, dict):
            return None
        fallos, errores = datos.get(CAMPO_FALLOS), datos.get(CAMPO_ERRORES_RESTANTES)
        if not _son_fallos_validos(fallos) or not _es_lista_de_textos(errores):
            return None
        return Contador(fallos, tuple(errores))

    def guardar(self, contador: Contador) -> None:
        self._archivo.guardar({
            CAMPO_FALLOS: contador.fallos,
            CAMPO_ERRORES_RESTANTES: list(contador.errores_restantes),
        })


def _son_fallos_validos(valor: object) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= FALLOS_MINIMOS


def _es_lista_de_textos(valor: object) -> bool:
    return isinstance(valor, list) and all(isinstance(linea, str) for linea in valor)

from __future__ import annotations

from pathlib import Path
from typing import Optional

from discovery_validador.aplicacion.puerta import Contador
from discovery_validador.constantes import FORMATO_RUTA_CONTADOR
from discovery_validador.dominio.tipos import Investigador
from prd_validador.adaptadores.campos_json import es_lista_de_textos, son_fallos_validos
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CAMPO_ERRORES_RESTANTES, CAMPO_FALLOS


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
        if not son_fallos_validos(fallos) or not es_lista_de_textos(errores):
            return None
        return Contador(fallos, tuple(errores))

    def guardar(self, contador: Contador) -> None:
        self._archivo.guardar({
            CAMPO_FALLOS: contador.fallos,
            CAMPO_ERRORES_RESTANTES: list(contador.errores_restantes),
        })


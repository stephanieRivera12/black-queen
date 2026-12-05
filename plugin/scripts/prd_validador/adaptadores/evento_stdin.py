from __future__ import annotations

import json
from typing import Optional, TextIO

from prd_validador.aplicacion.puerta import EventoParada
from prd_validador.constantes import CAMPO_TIPO_AGENTE


class FuenteEventoStdin:
    def __init__(self, entrada: TextIO) -> None:
        self._entrada = entrada

    def leer(self) -> Optional[EventoParada]:
        try:
            datos = json.loads(self._entrada.read())
        except (ValueError, OSError):
            return None
        if not isinstance(datos, dict):
            return None
        tipo_agente = datos.get(CAMPO_TIPO_AGENTE)
        if not isinstance(tipo_agente, str):
            return None
        return EventoParada(tipo_agente)

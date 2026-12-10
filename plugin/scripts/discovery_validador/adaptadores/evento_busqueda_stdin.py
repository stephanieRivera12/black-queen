from __future__ import annotations

import json
from typing import Optional, TextIO

from discovery_validador.aplicacion.bloqueo import EventoBusqueda
from discovery_validador.constantes import (
    CAMPO_ENTRADA_HERRAMIENTA, CAMPO_HERRAMIENTA, CAMPO_POR_HERRAMIENTA_WEB,
)


class FuenteEventoBusquedaStdin:
    def __init__(self, entrada: TextIO) -> None:
        self._entrada = entrada

    def leer(self) -> Optional[EventoBusqueda]:
        try:
            datos = json.loads(self._entrada.read())
        except (ValueError, OSError, RecursionError):
            return None
        if not isinstance(datos, dict):
            return None
        herramienta = datos.get(CAMPO_HERRAMIENTA)
        campo = CAMPO_POR_HERRAMIENTA_WEB.get(herramienta) if isinstance(herramienta, str) else None
        entrada = datos.get(CAMPO_ENTRADA_HERRAMIENTA)
        if campo is None or not isinstance(entrada, dict):
            return None
        texto = entrada.get(campo)
        return EventoBusqueda(herramienta, texto) if isinstance(texto, str) else None

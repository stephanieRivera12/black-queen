from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping, Optional

from prd_validador.constantes import CODIFICACION, INDENTACION_JSON


class ArchivoJsonDelProyecto:
    """Un JSON dentro del proyecto: nunca lee ni escribe fuera de él."""

    def __init__(self, proyecto: Path, relativa: Path) -> None:
        self._proyecto = proyecto.resolve()
        self._archivo = self._proyecto / relativa

    def leer(self) -> Optional[object]:
        try:
            if not self._esta_en_proyecto(self._archivo.resolve()):
                return None
            return json.loads(self._archivo.read_text(encoding=CODIFICACION))
        except (OSError, RuntimeError, ValueError):
            return None

    def guardar(self, datos: Mapping[str, object]) -> None:
        if not self._esta_en_proyecto(self._archivo.resolve()):
            return
        texto = json.dumps(datos, ensure_ascii=False, indent=INDENTACION_JSON)
        self._archivo.write_text(texto, encoding=CODIFICACION)

    def resolver(self, texto: str) -> Optional[Path]:
        try:
            ruta = (self._proyecto / texto).resolve()
        except (OSError, RuntimeError, ValueError):
            return None
        return ruta if self._esta_en_proyecto(ruta) else None

    def _esta_en_proyecto(self, ruta: Path) -> bool:
        return self._proyecto == ruta or self._proyecto in ruta.parents

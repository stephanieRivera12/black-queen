from __future__ import annotations

import re
from datetime import date
from typing import Optional

from discovery_validador.constantes import DIA_INICIAL, MES_INICIAL, PATRON_FECHA_FUENTE


def leer_fecha_fuente(texto: str) -> Optional[date]:
    """Primer día del periodo de `AAAA`, `AAAA-MM` o `AAAA-MM-DD`; None si no es válida."""
    coincidencia = re.match(PATRON_FECHA_FUENTE, texto)
    if coincidencia is None:
        return None
    anio, mes, dia = coincidencia.groups()
    try:
        return date(int(anio), int(mes or MES_INICIAL), int(dia or DIA_INICIAL))
    except ValueError:
        return None


def es_futura(texto: str, hoy: date) -> bool:
    fecha = leer_fecha_fuente(texto)
    return fecha is not None and fecha > hoy

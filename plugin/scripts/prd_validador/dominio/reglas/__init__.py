from __future__ import annotations

from typing import Tuple

from prd_validador.dominio.reglas.encabezado import REGLAS_ENCABEZADO
from prd_validador.dominio.reglas.ids import REGLAS_IDS
from prd_validador.dominio.reglas.marcas import REGLAS_MARCAS
from prd_validador.dominio.reglas.secciones import REGLAS_SECCIONES
from prd_validador.dominio.reglas.supuestos import REGLAS_SUPUESTOS
from prd_validador.dominio.tipos import Regla

# Las tareas siguientes agregan aquí sus grupos de reglas.
REGLAS: Tuple[Regla, ...] = (
    REGLAS_ENCABEZADO + REGLAS_SECCIONES + REGLAS_IDS + REGLAS_MARCAS + REGLAS_SUPUESTOS
)

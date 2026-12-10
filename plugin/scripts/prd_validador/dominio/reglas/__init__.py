from __future__ import annotations

from typing import Tuple

from prd_validador.dominio.reglas.alcance import REGLAS_ALCANCE
from prd_validador.dominio.reglas.comunicado import REGLAS_COMUNICADO
from prd_validador.dominio.reglas.encabezado import REGLAS_ENCABEZADO
from prd_validador.dominio.reglas.historial import REGLAS_HISTORIAL
from prd_validador.dominio.reglas.historias import REGLAS_HISTORIAS
from prd_validador.dominio.reglas.ids import REGLAS_IDS
from prd_validador.dominio.reglas.marcas import REGLAS_MARCAS
from prd_validador.dominio.reglas.mercado import REGLAS_MERCADO
from prd_validador.dominio.reglas.objetivos import REGLAS_OBJETIVOS
from prd_validador.dominio.reglas.problema import REGLAS_PROBLEMA
from prd_validador.dominio.reglas.requisitos import REGLAS_REQUISITOS
from prd_validador.dominio.reglas.resumen import REGLAS_RESUMEN
from prd_validador.dominio.reglas.secciones import REGLAS_SECCIONES
from prd_validador.dominio.reglas.segmentos import REGLAS_SEGMENTOS
from prd_validador.dominio.reglas.supuestos import REGLAS_SUPUESTOS
from prd_validador.dominio.tipos import Regla

REGLAS: Tuple[Regla, ...] = (
    REGLAS_ENCABEZADO + REGLAS_SECCIONES + REGLAS_IDS + REGLAS_MARCAS + REGLAS_SUPUESTOS
    + REGLAS_RESUMEN + REGLAS_PROBLEMA + REGLAS_SEGMENTOS
    + REGLAS_OBJETIVOS + REGLAS_ALCANCE + REGLAS_HISTORIAS + REGLAS_REQUISITOS
    + REGLAS_COMUNICADO + REGLAS_MERCADO + REGLAS_HISTORIAL
)

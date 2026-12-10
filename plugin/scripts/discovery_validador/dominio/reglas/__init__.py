from __future__ import annotations

from typing import Tuple

from discovery_validador.dominio.contexto import ReglaDiscovery
from discovery_validador.dominio.reglas.busquedas import consultas_de_mas, consultas_prohibidas
from discovery_validador.dominio.reglas.hallazgos import cita_invalida, fecha_invalida, fuente_invalida, tipo_invalido
from discovery_validador.dominio.reglas.ids import ids_fuera_de_orden
from discovery_validador.dominio.reglas.secciones import (
    columnas_incorrectas, secciones_faltantes, sin_hallazgos_ni_explicacion,
)

REGLAS_DISCOVERY: Tuple[ReglaDiscovery, ...] = (
    secciones_faltantes,
    columnas_incorrectas,
    fuente_invalida,
    cita_invalida,
    fecha_invalida,
    tipo_invalido,
    ids_fuera_de_orden,
    consultas_prohibidas,
    consultas_de_mas,
    sin_hallazgos_ni_explicacion,
)

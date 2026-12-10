from __future__ import annotations

from typing import Tuple

from discovery_validador.constantes import FORMATO_EXITO_DISCOVERY
from prd_validador.aplicacion.informe import formatear
from prd_validador.dominio.tipos import Resultado


def formatear_discovery(resultado: Resultado) -> Tuple[str, ...]:
    """Las líneas de error son las de H0; solo cambia la línea de éxito."""
    return (FORMATO_EXITO_DISCOVERY,) if resultado.valido else formatear(resultado)

"""Lo que la arquitectura lee del PRD."""
from __future__ import annotations

from typing import Optional, Sequence, Tuple

from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, IdPrd


def ids_del_prd(prd: Optional[Documento], prefijos: Tuple[str, ...]) -> Sequence[str]:
    """Los ids del PRD con esos prefijos, ordenados; ninguno sin PRD."""
    definidos = ids_definidos(prd) if prd else ()
    ids = ((identificador, IdPrd.desde_texto(identificador)) for identificador in definidos)
    return sorted(identificador for identificador, leido in ids if leido and leido.prefijo in prefijos)

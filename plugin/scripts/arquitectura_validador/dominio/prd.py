"""Lo que la arquitectura lee del PRD."""
from __future__ import annotations

from typing import FrozenSet, Optional, Sequence, Tuple

from arquitectura_validador.constantes import PREFIJOS_QUE_RESPONDE_EL_RFC
from prd_validador.constantes import DATOS_DE_USO
from prd_validador.dominio.markdown import normalizar_comparacion
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.reglas.supuestos import afectados
from prd_validador.dominio.tipos import Documento, IdPrd


def supuestos_de_uso(prd: Optional[Documento]) -> Tuple[str, ...]:
    """Los que ocupan el lugar de un dato: uso esperado, compatibilidad, rendimiento o accesibilidad."""
    return tuple(
        identificador for identificador, elementos in (afectados(prd) if prd else {}).items()
        if any(normalizar_comparacion(elemento) in DATOS_DE_USO for elemento in elementos)
    )


def ids_que_responde_el_rfc(prd: Optional[Documento]) -> FrozenSet[str]:
    return frozenset((*ids_del_prd(prd, PREFIJOS_QUE_RESPONDE_EL_RFC), *supuestos_de_uso(prd)))


def ids_del_prd(prd: Optional[Documento], prefijos: Tuple[str, ...]) -> Sequence[str]:
    """Los ids del PRD con esos prefijos, ordenados; ninguno sin PRD."""
    definidos = ids_definidos(prd) if prd else ()
    ids = ((identificador, IdPrd.desde_texto(identificador)) for identificador in definidos)
    return sorted(identificador for identificador, leido in ids if leido and leido.prefijo in prefijos)

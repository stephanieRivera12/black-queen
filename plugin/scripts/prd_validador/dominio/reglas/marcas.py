from __future__ import annotations

from typing import Iterable, Tuple

from prd_validador.constantes import ACL_01, CAMPO_ESTADO, ESTADO_APROBADO, MARCA_POR_ACLARAR
from prd_validador.dominio.markdown import contar_marcas, error
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla

__all__ = ("contar_marcas", "REGLAS_MARCAS")


def _exige_cierre(doc: Documento, modo: Modo) -> bool:
    estado = (doc.encabezado or {}).get(CAMPO_ESTADO)
    return modo is Modo.ESTRICTO or estado == ESTADO_APROBADO


def regla_sin_marcas_pendientes(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if not _exige_cierre(doc, modo):
        return ()
    return tuple(
        error(ACL_01, linea.numero) for linea in doc.lineas if MARCA_POR_ACLARAR in linea.texto
    )


REGLAS_MARCAS: Tuple[Regla, ...] = (regla_sin_marcas_pendientes,)

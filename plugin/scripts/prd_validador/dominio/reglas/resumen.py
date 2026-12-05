from __future__ import annotations

from typing import Iterable, Tuple

from prd_validador.constantes import (
    CADENA_VACIA, MAX_PALABRAS_RESUMEN, NUMERO_SECCION_RESUMEN, RSM_01, RSM_02, RSM_03,
    SEPARADOR_LINEAS,
)
from prd_validador.dominio.markdown import contar_palabras, error, vinetas
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla


def _texto(doc: Documento) -> str:
    seccion = doc.secciones[NUMERO_SECCION_RESUMEN]
    return SEPARADOR_LINEAS.join(l.texto for l in seccion.cuerpo).strip()


def regla_resumen(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_RESUMEN)
    if seccion is None:
        return ()
    if not _texto(doc):
        return (error(RSM_01, seccion.linea),)
    con_vinetas = vinetas(seccion.cuerpo)
    if con_vinetas:
        return (error(RSM_03, con_vinetas[0].numero),)
    palabras = contar_palabras(_texto(doc))
    if palabras > MAX_PALABRAS_RESUMEN:
        return (error(RSM_02, seccion.linea, palabras=palabras, maximo=MAX_PALABRAS_RESUMEN),)
    return ()


REGLAS_RESUMEN: Tuple[Regla, ...] = (regla_resumen,)

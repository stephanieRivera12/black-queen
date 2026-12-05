from __future__ import annotations

from typing import Iterable, Tuple

from prd_validador.constantes import (
    FORMATO_TITULO_SECCION, LINEA_INICIAL, MOTIVO_SECCION_DESCONOCIDA,
    MOTIVO_SECCION_REPETIDA, SEC_01, SEC_02, SEC_03, PREFIJO_SECCION, SECCIONES_OBLIGATORIAS,
    TITULOS_SECCION,
)
from prd_validador.dominio.markdown import cabeceras_de_seccion, error
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla


def _titulo_esperado(numero: int) -> str:
    return FORMATO_TITULO_SECCION.format(numero=numero, titulo=TITULOS_SECCION[numero])


def _encabezado_esperado(numero: int) -> str:
    return PREFIJO_SECCION + _titulo_esperado(numero)


def regla_secciones_obligatorias(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEC_01, LINEA_INICIAL, numero=numero, encabezado=_encabezado_esperado(numero))
        for numero in SECCIONES_OBLIGATORIAS
        if numero not in doc.secciones
    )


def regla_titulos_exactos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    return tuple(
        error(SEC_02, seccion.linea, numero=numero, esperado=_encabezado_esperado(numero))
        for numero, seccion in doc.secciones.items()
        if numero in TITULOS_SECCION and seccion.titulo != _titulo_esperado(numero)
    )


def regla_numeros_validos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    cabeceras = cabeceras_de_seccion(doc)
    desconocidas = tuple(
        error(SEC_03, cabecera.linea, numero=cabecera.numero, motivo=MOTIVO_SECCION_DESCONOCIDA)
        for cabecera in cabeceras if cabecera.numero not in TITULOS_SECCION
    )
    primera_linea = {cabecera.numero: cabecera.linea for cabecera in reversed(cabeceras)}
    repetidas = tuple(
        error(SEC_03, cabecera.linea, numero=cabecera.numero, motivo=MOTIVO_SECCION_REPETIDA)
        for cabecera in cabeceras
        if cabecera.linea != primera_linea[cabecera.numero]
    )
    return desconocidas + repetidas


REGLAS_SECCIONES: Tuple[Regla, ...] = (
    regla_secciones_obligatorias,
    regla_titulos_exactos,
    regla_numeros_validos,
)

from __future__ import annotations

import re
from datetime import date
from typing import Callable, Iterable, Mapping, Tuple

from prd_validador.constantes import (
    CAMPO_ENTRADA, CAMPO_ESTADO, CAMPO_FECHA, CAMPO_MODO, CAMPO_VERSION,
    CAMPOS_ENCABEZADO, ENC_01, ENC_02, ENC_03, ESPERADO_FECHA, ESPERADO_UNO_DE, ESPERADO_VERSION,
    LINEA_INICIAL, PATRON_FECHA, PATRON_VERSION, SEPARADOR_CLAVE_VALOR,
    SEPARADOR_VALORES, VALORES_ENTRADA,
    VALORES_ESTADO, VALORES_MODO, VERSION_MINIMA,
)
from prd_validador.dominio.markdown import error
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla

Predicado = Callable[[str], bool]


def _pertenece(valores: Tuple[str, ...]) -> Predicado:
    return lambda valor: valor in valores


def _uno_de(valores: Tuple[str, ...]) -> str:
    return ESPERADO_UNO_DE.format(valores=SEPARADOR_VALORES.join(valores))


def _es_version(valor: str) -> bool:
    return bool(re.match(PATRON_VERSION, valor)) and int(valor) >= VERSION_MINIMA


def _es_fecha(valor: str) -> bool:
    if not re.match(PATRON_FECHA, valor):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


# campo -> (predicado de validez, descripción de lo esperado)
COMPROBACIONES: Mapping[str, Tuple[Predicado, str]] = {
    CAMPO_ESTADO: (_pertenece(VALORES_ESTADO), _uno_de(VALORES_ESTADO)),
    CAMPO_MODO: (_pertenece(VALORES_MODO), _uno_de(VALORES_MODO)),
    CAMPO_ENTRADA: (_pertenece(VALORES_ENTRADA), _uno_de(VALORES_ENTRADA)),
    CAMPO_VERSION: (_es_version, ESPERADO_VERSION.format(minimo=VERSION_MINIMA)),
    CAMPO_FECHA: (_es_fecha, ESPERADO_FECHA),
}


def _linea_del_campo(doc: Documento, campo: str) -> int:
    return next(
        (linea.numero for linea in doc.lineas[:doc.linea_fin_encabezado]
         if linea.texto.lstrip().startswith(campo + SEPARADOR_CLAVE_VALOR)),
        LINEA_INICIAL,
    )


def regla_encabezado_presente(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if doc.encabezado is None:
        yield error(ENC_01, LINEA_INICIAL)


def regla_campos_completos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if doc.encabezado is None:
        return
    for campo in CAMPOS_ENCABEZADO:
        if campo not in doc.encabezado:
            yield error(ENC_02, LINEA_INICIAL, campo=campo)


def regla_valores_validos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if doc.encabezado is None:
        return
    for campo, (es_valido, esperado) in COMPROBACIONES.items():
        valor = doc.encabezado.get(campo)
        if valor is not None and not es_valido(valor):
            yield error(ENC_03, _linea_del_campo(doc, campo),
                        campo=campo, valor=valor, esperado=esperado)


REGLAS_ENCABEZADO: Tuple[Regla, ...] = (
    regla_encabezado_presente,
    regla_campos_completos,
    regla_valores_validos,
)

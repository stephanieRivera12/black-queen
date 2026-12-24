"""Lectura de entrada.md y reglas sobre la versión del PRD y la carpeta de UX (AQE)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional, Tuple

from arquitectura_validador.constantes import (
    AQE_01, AQE_02, AQE_03, ARREGLO_UX_AUSENTE, ARREGLO_VERSION_INVALIDA, CAMPO_UX, CAMPO_VERSION_PRD,
    MOTIVO_UX_AUSENTE, MOTIVO_VERSION_INVALIDA, PATRON_VERSION_PRD,
    UX_SIN_INTERFAZ,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import con_saltos_unificados, linea_de_campo
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA, CAMPO_VERSION, LINEA_INICIAL
from prd_validador.dominio.reglas.encabezado import COMPROBACIONES
from prd_validador.dominio.tipos import Documento
from ux_validador.constantes import RUTA_ENTRADA
from ux_validador.dominio.cobertura import Entrada, leer_entrada
from ux_validador.dominio.reglas.entrada import sale_del_proyecto
from ux_validador.dominio.tipos import TipoEntrada


@dataclass(frozen=True)
class EntradaArq:
    base: Entrada
    ux: Optional[str]  # None: el producto no tiene interfaz
    version_prd: Optional[int]  # None: la entrada no es un PRD
    ruta: Path = RUTA_ENTRADA
    linea_ux: int = LINEA_INICIAL
    linea_version: int = LINEA_INICIAL


def leer_entrada_arq(documento: DocumentoArq, texto: str) -> Tuple[Optional[EntradaArq], Tuple[ErrorArq, ...]]:
    base, errores_de_ux = leer_entrada(con_saltos_unificados(texto))
    conservados = tuple(ErrorArq(documento.ruta, error) for error in errores_de_ux)
    if base is None:
        return None, conservados
    propios = _errores_de_campos(documento, base.tipo)
    if propios:
        return None, (*conservados, *propios)
    return _armar(documento, base), conservados


def reglas_entrada_arq(
    entrada: EntradaArq, prd: Optional[Documento], es_carpeta: Callable[[str], bool]
) -> Tuple[ErrorArq, ...]:
    """`es_carpeta` recibe la ruta relativa al proyecto: el dominio nunca toca el disco."""
    return (*_version_atrasada(entrada, prd), *_ux_inalcanzable(entrada, es_carpeta))


def _errores_de_campos(documento: DocumentoArq, tipo: TipoEntrada) -> Tuple[ErrorArq, ...]:
    version_valida = tipo is not TipoEntrada.PRD or _es_version(documento.campos.get(CAMPO_VERSION_PRD, CADENA_VACIA))
    revisiones = (
        (CAMPO_UX, bool(documento.campos.get(CAMPO_UX)), MOTIVO_UX_AUSENTE, ARREGLO_UX_AUSENTE),
        (CAMPO_VERSION_PRD, version_valida, MOTIVO_VERSION_INVALIDA, ARREGLO_VERSION_INVALIDA),
    )
    return tuple(
        error_arq(documento.ruta, AQE_01, linea_de_campo(documento, campo), motivo=motivo, arreglo=arreglo)
        for campo, valido, motivo, arreglo in revisiones
        if not valido
    )


def _es_version(valor: str) -> bool:
    """Las reglas de la versión del PRD, con el largo acotado antes de convertirla."""
    es_version_de_prd, _ = COMPROBACIONES[CAMPO_VERSION]
    return bool(re.match(PATRON_VERSION_PRD, valor)) and es_version_de_prd(valor)


def _armar(documento: DocumentoArq, base: Entrada) -> EntradaArq:
    ux = documento.campos[CAMPO_UX]
    es_prd = base.tipo is TipoEntrada.PRD
    return EntradaArq(
        base=base,
        ux=None if ux == UX_SIN_INTERFAZ else ux,
        version_prd=int(documento.campos[CAMPO_VERSION_PRD]) if es_prd else None,
        ruta=documento.ruta,
        linea_ux=linea_de_campo(documento, CAMPO_UX),
        linea_version=linea_de_campo(documento, CAMPO_VERSION_PRD),
    )


def _version_atrasada(entrada: EntradaArq, prd: Optional[Documento]) -> Tuple[ErrorArq, ...]:
    actual = (prd.encabezado or {}).get(CAMPO_VERSION) if prd else None
    if entrada.version_prd is None or actual is None or actual == str(entrada.version_prd):
        return ()
    return (error_arq(entrada.ruta, AQE_02, entrada.linea_version, declarada=entrada.version_prd, actual=actual),)


def _ux_inalcanzable(entrada: EntradaArq, es_carpeta: Callable[[str], bool]) -> Tuple[ErrorArq, ...]:
    if entrada.ux is None or (not sale_del_proyecto(entrada.ux) and es_carpeta(entrada.ux)):
        return ()
    return (error_arq(entrada.ruta, AQE_03, entrada.linea_ux, ux=entrada.ux),)

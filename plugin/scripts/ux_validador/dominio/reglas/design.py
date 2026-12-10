"""Reglas UXD-01 a UXD-06 sobre DESIGN.md."""
from __future__ import annotations

import re
from collections import Counter
from typing import Callable, Iterable, Tuple

from prd_validador.dominio.markdown import normalizar_comparacion
from prd_validador.constantes import PREFIJO_SUBSECCION
from prd_validador.dominio.tipos import ErrorValidacion
from ux_validador.constantes import (
    ARREGLO_COMPONENTE_FALTA, ARREGLO_ESTADO_FALTA, ARREGLO_TABLA_COLUMNAS, ARREGLO_TABLA_SIN_GRUPO,
    ARREGLO_TOKEN_INVALIDO, ARREGLO_TOKEN_REPETIDO, ARREGLO_VALOR_PELIGROSO, CARACTERES_PELIGROSOS_EN_VALOR,
    CELDA_COMPONENTE, CELDA_ESTADO, COLUMNAS_ESCALA_TIPOGRAFICA, COLUMNAS_TOKEN, COMPONENTES_OBLIGATORIOS,
    ESTADOS_POR_COMPONENTE, FORMATO_SUBSECCION, FORMATO_REFERENCIA, GRUPO_ELEVATION, GRUPO_TYPOGRAPHY, GUION, LINEA_ARCHIVO,
    MINIMO_TOKENS_ELEVACION, MOTIVO_COMPONENTE_FALTA, NOMBRE_ALGUN_TOKEN, SEPARADOR_VALORES_ESCALA, MOTIVO_ESTADO_FALTA, MOTIVO_TABLA_COLUMNAS,
    MOTIVO_TABLA_SIN_GRUPO, MOTIVO_TOKEN_INVALIDO, MOTIVO_TOKEN_REPETIDO, MOTIVO_VALOR_PELIGROSO,
    PATRON_TOKEN, SECCIONES_OBLIGATORIAS, SEPARADOR_COLUMNAS, SEPARADOR_NOMBRE_COMPONENTE,
    SUBSECCIONES_OBLIGATORIAS, TOKENS_OBLIGATORIOS, UXD_01, UXD_02, UXD_03, UXD_04, UXD_05, UXD_06,
)
from ux_validador.dominio.design import referencias_de
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.tipos import Componente, Diseno, TipoProyecto, Token

Regla = Callable[[Diseno], Iterable[ErrorValidacion]]


def reglas_design(diseno: Diseno, proyecto: TipoProyecto) -> Tuple[ErrorValidacion, ...]:
    reglas = _REGLAS_SIEMPRE + (_REGLAS_DE_PROYECTO_NUEVO if proyecto is TipoProyecto.NUEVO else ())
    return tuple(error for regla in reglas for error in regla(diseno))


def _clave(titulo: str) -> str:
    return normalizar_comparacion(titulo)


def _linea_de_seccion(diseno: Diseno, titulo: str) -> int:
    cuerpo = diseno.secciones.get(_clave(titulo), ())
    return cuerpo[0].numero - 1 if cuerpo else LINEA_ARCHIVO


def _subsecciones_presentes(diseno: Diseno, titulo: str) -> frozenset:
    cuerpo = diseno.secciones.get(_clave(titulo), ())
    return frozenset(
        _clave(linea.texto[len(PREFIJO_SUBSECCION):])
        for linea in cuerpo if linea.texto.startswith(PREFIJO_SUBSECCION)
    )


def _secciones_faltantes(diseno: Diseno) -> Iterable[ErrorValidacion]:
    for titulo in SECCIONES_OBLIGATORIAS:
        if _clave(titulo) not in diseno.secciones:
            yield error_ux(UXD_01, LINEA_ARCHIVO, seccion=titulo)


def _subsecciones_esperadas(diseno: Diseno) -> Iterable[Tuple[str, str]]:
    return (
        (titulo, sub)
        for titulo, obligatorias in SUBSECCIONES_OBLIGATORIAS.items() if _clave(titulo) in diseno.secciones
        for sub in obligatorias
    )


def _subsecciones_faltantes(diseno: Diseno) -> Iterable[ErrorValidacion]:
    return (
        error_ux(UXD_01, _linea_de_seccion(diseno, titulo), seccion=FORMATO_SUBSECCION.format(titulo=titulo, sub=sub))
        for titulo, sub in _subsecciones_esperadas(diseno)
        if _clave(sub) not in _subsecciones_presentes(diseno, titulo)
    )


def _estructura_de_tablas(diseno: Diseno) -> Iterable[ErrorValidacion]:
    for linea in diseno.tablas_sin_grupo:
        yield error_ux(UXD_02, linea, motivo=MOTIVO_TABLA_SIN_GRUPO, arreglo=ARREGLO_TABLA_SIN_GRUPO)
    for linea in diseno.tablas_invalidas:
        yield error_ux(UXD_02, linea, motivo=MOTIVO_TABLA_COLUMNAS, arreglo=_arreglo_de_columnas())


def _arreglo_de_columnas() -> str:
    return ARREGLO_TABLA_COLUMNAS.format(
        token=SEPARADOR_COLUMNAS.join(COLUMNAS_TOKEN),
        escala=SEPARADOR_COLUMNAS.join(COLUMNAS_ESCALA_TIPOGRAFICA),
    )


def _variables(diseno: Diseno) -> Tuple[Tuple[str, int], ...]:
    de_tokens = tuple((t.variable, t.linea) for tokens in diseno.tokens.values() for t in tokens)
    return de_tokens + tuple((fila.variable, fila.linea) for fila in diseno.escala)


def _variables_invalidas(diseno: Diseno) -> Iterable[ErrorValidacion]:
    for variable, linea in _variables(diseno):
        if not re.match(PATRON_TOKEN, variable):
            yield error_ux(UXD_02, linea, motivo=MOTIVO_TOKEN_INVALIDO.format(variable=variable),
                           arreglo=ARREGLO_TOKEN_INVALIDO)


def _variables_repetidas(diseno: Diseno) -> Iterable[ErrorValidacion]:
    vistas: Counter = Counter()
    for variable, linea in _variables(diseno):
        vistas[variable] += 1
        if vistas[variable] > 1:
            yield error_ux(UXD_02, linea, motivo=MOTIVO_TOKEN_REPETIDO.format(variable=variable),
                           arreglo=ARREGLO_TOKEN_REPETIDO)


def _es_peligroso(valor: str) -> bool:
    return any(caracter in valor for caracter in CARACTERES_PELIGROSOS_EN_VALOR)


def _valores_peligrosos(diseno: Diseno) -> Iterable[ErrorValidacion]:
    valores = tuple((t.variable, t.valor, t.linea) for tokens in diseno.tokens.values() for t in tokens)
    valores += tuple(
        (fila.variable, SEPARADOR_VALORES_ESCALA.join((fila.tamano, fila.interlineado, fila.espaciado)), fila.linea)
        for fila in diseno.escala
    )
    for variable, valor, linea in valores:
        if _es_peligroso(valor):
            yield error_ux(UXD_02, linea, motivo=MOTIVO_VALOR_PELIGROSO.format(variable=variable),
                           arreglo=ARREGLO_VALOR_PELIGROSO)


def _linea_del_grupo(diseno: Diseno, grupo: str) -> int:
    tokens = diseno.tokens.get(grupo, ())
    return tokens[0].linea if tokens else LINEA_ARCHIVO


def _nombres(diseno: Diseno, grupo: str) -> frozenset:
    return frozenset(token.nombre for token in diseno.tokens.get(grupo, ()))


def _tokens_faltantes(diseno: Diseno) -> Iterable[ErrorValidacion]:
    for grupo, nombres in TOKENS_OBLIGATORIOS.items():
        presentes = _nombres(diseno, grupo)
        for nombre in nombres:
            if nombre not in presentes:
                yield error_ux(UXD_03, _linea_del_grupo(diseno, grupo), grupo=grupo, nombre=nombre)


def _elevacion_faltante(diseno: Diseno) -> Iterable[ErrorValidacion]:
    if len(diseno.tokens.get(GRUPO_ELEVATION, ())) < MINIMO_TOKENS_ELEVACION:
        yield error_ux(UXD_03, LINEA_ARCHIVO, grupo=GRUPO_ELEVATION, nombre=NOMBRE_ALGUN_TOKEN)


def _nombre_de_componente(nombre: str) -> str:
    return _clave(nombre.replace(GUION, SEPARADOR_NOMBRE_COMPONENTE))


def _componentes_faltantes(diseno: Diseno) -> Iterable[ErrorValidacion]:
    presentes = {_nombre_de_componente(c.nombre) for c in diseno.componentes}
    for componente in COMPONENTES_OBLIGATORIOS:
        if _nombre_de_componente(componente) not in presentes:
            yield error_ux(
                UXD_04, LINEA_ARCHIVO,
                motivo=MOTIVO_COMPONENTE_FALTA.format(componente=componente),
                arreglo=ARREGLO_COMPONENTE_FALTA.format(componente=componente),
            )


def _estados_esperados() -> Iterable[Tuple[str, str]]:
    return ((componente, estado) for componente, estados in ESTADOS_POR_COMPONENTE.items() for estado in estados)


def _estados_faltantes(diseno: Diseno) -> Iterable[ErrorValidacion]:
    presentes = {
        (_nombre_de_componente(fila.celdas[CELDA_COMPONENTE]), _clave(fila.celdas[CELDA_ESTADO]))
        for fila in diseno.estados
    }
    lineas = {_nombre_de_componente(c.nombre): c.linea for c in diseno.componentes}
    return (
        error_ux(
            UXD_04, lineas.get(_nombre_de_componente(componente), LINEA_ARCHIVO),
            motivo=MOTIVO_ESTADO_FALTA.format(componente=componente, estado=estado),
            arreglo=ARREGLO_ESTADO_FALTA.format(componente=componente, estado=estado),
        )
        for componente, estado in _estados_esperados()
        if (_nombre_de_componente(componente), estado) not in presentes
    )


def _referencias_existentes(diseno: Diseno) -> frozenset:
    de_tokens = {(grupo, token.nombre) for grupo, tokens in diseno.tokens.items() for token in tokens}
    return frozenset(de_tokens | {(GRUPO_TYPOGRAPHY, fila.rol) for fila in diseno.escala})


def _referencias_de_componentes(diseno: Diseno) -> Iterable[Tuple[Componente, str, str]]:
    return (
        (componente, grupo, nombre)
        for componente in diseno.componentes
        for valor in componente.propiedades.values()
        for grupo, nombre in referencias_de(valor)
    )


def _referencias_rotas(diseno: Diseno) -> Iterable[ErrorValidacion]:
    existentes = _referencias_existentes(diseno)
    return (
        error_ux(UXD_05, componente.linea, componente=componente.nombre,
                 referencia=FORMATO_REFERENCIA.format(grupo=grupo, nombre=nombre))
        for componente, grupo, nombre in _referencias_de_componentes(diseno)
        if (grupo, nombre) not in existentes
    )


def _familias_sin_substitute(diseno: Diseno) -> Iterable[ErrorValidacion]:
    for familia in diseno.familias:
        if not familia.substitute:
            yield error_ux(UXD_06, familia.linea, familia=familia.nombre)


_REGLAS_SIEMPRE: Tuple[Regla, ...] = (
    _secciones_faltantes, _subsecciones_faltantes, _estructura_de_tablas, _variables_invalidas,
    _variables_repetidas, _valores_peligrosos, _referencias_rotas, _familias_sin_substitute,
)
_REGLAS_DE_PROYECTO_NUEVO: Tuple[Regla, ...] = (
    _tokens_faltantes, _elevacion_faltante, _componentes_faltantes, _estados_faltantes,
)

"""Lectura de `## Listas que crecen` de entrada.md: qué lista crece y cómo se pide más."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, replace
from typing import Iterable, Mapping, Tuple

from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.markdown import (
    FilaTabla, Tabla, normalizar_comparacion, parsear, secciones_tituladas, tablas,
)
from prd_validador.dominio.tipos import ErrorValidacion, Linea, Seccion
from ux_validador.constantes import (
    ARREGLO_LISTA_CELDA_VACIA, ARREGLO_LISTA_FORMA_INVALIDA, ARREGLO_LISTA_ID_INVALIDO, ARREGLO_LISTA_ID_REPETIDO,
    ARREGLO_LISTAS_COLUMNAS, ARREGLO_LISTAS_CONTRADICTORIAS, ARREGLO_LISTAS_SIN_DECIDIR, COLUMNA_FORMA,
    COLUMNA_ID_LISTA, COLUMNA_PANTALLA, COLUMNAS_LISTAS, FORMAS_DE_PEDIR_MAS, MARCA_VALOR, MOTIVO_LISTA_CELDA_VACIA,
    MOTIVO_LISTA_FORMA_INVALIDA, MOTIVO_LISTA_ID_INVALIDO, MOTIVO_LISTA_ID_REPETIDO, MOTIVO_LISTAS_COLUMNAS,
    MOTIVO_LISTAS_CONTRADICTORIAS, MOTIVO_LISTAS_SIN_DECIDIR, PATRON_BLOQUE_CERRADO, PATRON_BLOQUE_SIN_CERRAR,
    PATRON_ID_LISTA, PATRON_NO_ES_SALTO, PATRON_SIN_LISTAS, SEPARADOR_COLUMNAS, SEPARADOR_CRLF, SEPARADOR_LF,
    SEPARADOR_LISTADO, TITULO_LISTAS, UXE_05,
)
from ux_validador.dominio.errores import citar, error_ux
from ux_validador.dominio.tipos import IdLista

Errores = Tuple[ErrorValidacion, ...]


@dataclass(frozen=True)
class ListaQueCrece:
    id: IdLista
    pantalla: str
    forma: str
    linea: int


@dataclass(frozen=True)
class DeclaracionListas:
    """`declarada` es falso si entrada.md no trae la sección; `listas` trae solo las filas sin errores."""
    declarada: bool
    listas: Tuple[ListaQueCrece, ...] = ()
    bien_escrita: bool = True


def leer_listas(texto: str) -> Tuple[DeclaracionListas, Errores]:
    documento = parsear(_vaciar(PATRON_BLOQUE_CERRADO, texto.replace(SEPARADOR_CRLF, SEPARADOR_LF)))
    seccion = secciones_tituladas(documento.lineas).get(normalizar_comparacion(TITULO_LISTAS))
    if seccion is None:
        return DeclaracionListas(False), ()
    seccion = replace(seccion, cuerpo=_sin_lo_que_quedo_abierto(seccion.cuerpo))
    halladas = tablas(seccion.cuerpo)
    filas = tuple(map(_sin_marcas, _filas(halladas)))
    errores = _errores(seccion, halladas, filas)
    return DeclaracionListas(True, tuple(map(_lista, _sanas(filas, errores))), not errores), errores


def _sin_lo_que_quedo_abierto(cuerpo: Tuple[Linea, ...]) -> Tuple[Linea, ...]:
    textos = _vaciar(PATRON_BLOQUE_SIN_CERRAR, SEPARADOR_LF.join(linea.texto for linea in cuerpo)).split(SEPARADOR_LF)
    return tuple(Linea(linea.numero, texto) for linea, texto in zip(cuerpo, textos))


def _vaciar(patron: str, texto: str) -> str:
    """Quita lo que coincide sin mover las líneas."""
    return re.sub(patron, _en_blanco, texto, flags=re.DOTALL | re.MULTILINE)


def _en_blanco(tramo: "re.Match[str]") -> str:
    return re.sub(PATRON_NO_ES_SALTO, CADENA_VACIA, tramo.group())


def _sanas(filas: Tuple[FilaTabla, ...], errores: Errores) -> Iterable[FilaTabla]:
    con_error, veces = {error.linea for error in errores}, _veces_por_id(filas)
    return (fila for fila in filas if fila.linea not in con_error and veces[fila.celdas[COLUMNA_ID_LISTA]] == 1)


def _filas(halladas: Tuple[Tabla, ...]) -> Iterable[FilaTabla]:
    return (fila for tabla in halladas if tabla.encabezados == COLUMNAS_LISTAS for fila in tabla.filas)


def _sin_marcas(fila: FilaTabla) -> FilaTabla:
    return FilaTabla(fila.linea, {columna: celda.strip(MARCA_VALOR).strip() for columna, celda in fila.celdas.items()})


def _lista(fila: FilaTabla) -> ListaQueCrece:
    celdas = fila.celdas
    return ListaQueCrece(IdLista(celdas[COLUMNA_ID_LISTA]), celdas[COLUMNA_PANTALLA], celdas[COLUMNA_FORMA], fila.linea)


# --- UXE-05 -------------------------------------------------------------------------------------

def _errores(seccion: Seccion, halladas: Tuple[Tabla, ...], filas: Tuple[FilaTabla, ...]) -> Errores:
    dice_ninguna = any(re.match(PATRON_SIN_LISTAS, linea.texto) for linea in seccion.cuerpo)
    if dice_ninguna and halladas:
        return (_error(seccion.linea, MOTIVO_LISTAS_CONTRADICTORIAS, ARREGLO_LISTAS_CONTRADICTORIAS),)
    if any(tabla.encabezados != COLUMNAS_LISTAS for tabla in halladas):
        columnas = SEPARADOR_COLUMNAS.join(COLUMNAS_LISTAS)
        return (_error(seccion.linea, MOTIVO_LISTAS_COLUMNAS, ARREGLO_LISTAS_COLUMNAS.format(columnas=columnas)),)
    if not dice_ninguna and not filas:
        return (_error(seccion.linea, MOTIVO_LISTAS_SIN_DECIDIR, ARREGLO_LISTAS_SIN_DECIDIR),)
    return (*(error for fila in filas for error in _errores_de_fila(fila)), *_repetidos(filas))


def _error(linea: int, motivo: str, arreglo: str) -> ErrorValidacion:
    return error_ux(UXE_05, linea, motivo=motivo, arreglo=arreglo)


def _errores_de_fila(fila: FilaTabla) -> Iterable[ErrorValidacion]:
    vacias = tuple(columna for columna in COLUMNAS_LISTAS if not fila.celdas[columna])
    for columna in vacias:
        yield _error(fila.linea, MOTIVO_LISTA_CELDA_VACIA.format(columna=columna), ARREGLO_LISTA_CELDA_VACIA)
    if COLUMNA_ID_LISTA not in vacias:
        yield from _id_invalido(fila.celdas, fila.linea)
    if COLUMNA_FORMA not in vacias:
        yield from _forma_invalida(fila.celdas, fila.linea)


def _id_invalido(celdas: Mapping[str, str], linea: int) -> Iterable[ErrorValidacion]:
    identificador = celdas[COLUMNA_ID_LISTA]
    if not re.fullmatch(PATRON_ID_LISTA, identificador):
        yield _error(linea, MOTIVO_LISTA_ID_INVALIDO.format(id=citar(identificador)), ARREGLO_LISTA_ID_INVALIDO)


def _forma_invalida(celdas: Mapping[str, str], linea: int) -> Iterable[ErrorValidacion]:
    forma = celdas[COLUMNA_FORMA]
    if forma not in FORMAS_DE_PEDIR_MAS:
        formas = SEPARADOR_LISTADO.join(FORMAS_DE_PEDIR_MAS)
        yield _error(
            linea, MOTIVO_LISTA_FORMA_INVALIDA.format(forma=citar(forma)),
            ARREGLO_LISTA_FORMA_INVALIDA.format(formas=formas),
        )


def _veces_por_id(filas: Tuple[FilaTabla, ...]) -> Mapping[str, int]:
    return Counter(fila.celdas[COLUMNA_ID_LISTA] for fila in filas)


def _repetidos(filas: Tuple[FilaTabla, ...]) -> Iterable[ErrorValidacion]:
    ultima_linea = {fila.celdas[COLUMNA_ID_LISTA]: fila.linea for fila in filas}
    return (
        _error(
            ultima_linea[identificador], MOTIVO_LISTA_ID_REPETIDO.format(id=citar(identificador)),
            ARREGLO_LISTA_ID_REPETIDO,
        )
        for identificador, total in _veces_por_id(filas).items() if identificador and total > 1
    )

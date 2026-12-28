"""Reglas de las listas que crecen: los tamaños de contratos.md y la fila de cada lista en su ficha (AQR-06 y AQF-05).

Si el orden sirve o el índice existe, lo juzga el revisor."""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Iterator, Mapping, Optional, Tuple

from arquitectura_validador.constantes import (
    AQF_05, AQR_06, ARREGLO_CONTINUA_PAGINAS, ARREGLO_CONTINUA_ULTIMO, ARREGLO_LISTA_AJENA, ARREGLO_LISTA_AUSENTE,
    ARREGLO_LISTA_DE_OTRA_PANTALLA, ARREGLO_LISTA_FORMA, ARREGLO_LISTA_REPETIDA, ARREGLO_LISTA_SIN_CAMPO,
    ARREGLO_LISTA_SIN_DECIDIR, ARREGLO_LISTA_SIN_DESEMPATE, ARREGLO_TAMANO, ARREGLO_TAMANOS_AL_REVES,
    ARREGLO_TAMANO_SIN_MOTIVO, ARREGLO_TEMA, CARPETA_FICHAS, COLUMNAS_LISTAS, COLUMNA_CONTINUA, COLUMNA_DESEMPATE,
    COLUMNA_FILTROS, COLUMNA_FORMA, COLUMNA_LISTA, COLUMNA_ORDEN, COLUMNA_REGLA, CONTINUA_ULTIMO_VISTO,
    FORMA_SIN_PANTALLA, HAY_LISTAS, MOTIVO_LISTA_AJENA, MOTIVO_LISTA_AUSENTE, MOTIVO_LISTA_CONTINUA,
    MOTIVO_LISTA_DE_OTRA_PANTALLA, MOTIVO_LISTA_FORMA, MOTIVO_LISTA_REPETIDA, MOTIVO_LISTA_SIN_DECIDIR, MOTIVO_TAMANO,
    MOTIVO_TAMANOS_AL_REVES, MOTIVO_TAMANO_SIN_MOTIVO, PATRON_CAMPO, PATRON_CONTINUA_PAGINAS, PATRON_MOTIVO,
    PATRON_TAMANO, SECCION_LISTAS, SEPARADOR_ALTERNATIVAS, TAMANOS_INICIALES, TEMAS_DE_LISTAS,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import sin_enfasis
from arquitectura_validador.dominio.llamadas import pantallas_de
from arquitectura_validador.dominio.partes import decide, esta_pendiente, limpia
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos
from arquitectura_validador.dominio.reglas.secciones import (
    Forma, Temas, defectos_de_temas, errores_de, leer_tabla, reglas_por_tema,
)
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA, LINEA_INICIAL
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion
from ux_validador.constantes import FORMA_PAGINAS, FORMAS_DE_PEDIR_MAS
from ux_validador.dominio.errores import citar
from ux_validador.dominio.listas import ListaQueCrece

_FORMA_FICHA = Forma(SECCION_LISTAS, COLUMNAS_LISTAS)
_ARREGLOS_DE_TEMA = tuple((tema, ARREGLO_TEMA) for tema in TEMAS_DE_LISTAS)
# Una fila y la ficha donde está.
_FilaDeFicha = Tuple[DocumentoArq, FilaTabla]


def reglas_listas(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    filas = tuple((ficha, fila) for ficha in documentos.fichas for fila in _filas(ficha))
    return (
        *_de_contratos(documentos, hay_listas=bool(documentos.listas or filas)),
        *(error for ficha in documentos.fichas for error in _de_ficha(ficha, documentos.listas)),
        *_repetidas(filas),
        *_ausentes(documentos, filas),
    )


# --- contratos.md ---


def _de_contratos(documentos: DocumentosExigidos, hay_listas: bool) -> Tuple[ErrorArq, ...]:
    contratos = documentos.contratos
    if contratos is None:
        return ()
    temas = Temas(SECCION_LISTAS, _ARREGLOS_DE_TEMA, HAY_LISTAS if hay_listas else CADENA_VACIA)
    hallazgos = tuple(defectos_de_temas(contratos, temas)) or _defectos_de_tamanos(contratos, temas)
    return errores_de(contratos, AQR_06, hallazgos)


def _defectos_de_tamanos(contratos: DocumentoArq, temas: Temas) -> Iterator[Hallazgo]:
    tabla = leer_tabla(contratos, temas.forma)
    if tabla is None or not tabla.filas:
        return
    reglas = reglas_por_tema(tabla)
    filas = {tema: reglas[normalizar_comparacion(tema)] for tema in TAMANOS_INICIALES}
    defectos = tuple(hallazgo for tema, fila in filas.items() for hallazgo in _defectos_de_tamano(tema, fila))
    yield from defectos
    tamanos = tuple(map(_tamano, filas.values()))
    if not defectos and None not in tamanos and tamanos != tuple(sorted(tamanos)):
        yield tabla.linea, MOTIVO_TAMANOS_AL_REVES, ARREGLO_TAMANOS_AL_REVES


def _defectos_de_tamano(tema: str, fila: FilaTabla) -> Iterator[Hallazgo]:
    if esta_pendiente(fila):
        return
    inicial, tamano, regla = TAMANOS_INICIALES[tema], _tamano(fila), sin_enfasis(fila.celdas[COLUMNA_REGLA])
    if not tamano:
        motivo = MOTIVO_TAMANO.format(tema=tema, valor=citar(regla))
        yield fila.linea, motivo, ARREGLO_TAMANO.format(inicial=inicial)
    elif tamano != inicial and not any(map(decide, re.findall(PATRON_MOTIVO, regla))):
        motivo = MOTIVO_TAMANO_SIN_MOTIVO.format(tema=tema, inicial=inicial)
        yield fila.linea, motivo, ARREGLO_TAMANO_SIN_MOTIVO.format(inicial=inicial)


def _tamano(fila: FilaTabla) -> Optional[int]:
    numero = re.match(PATRON_TAMANO, sin_enfasis(fila.celdas[COLUMNA_REGLA]).strip())
    return int(numero.group(1)) if numero else None


# --- Cada ficha ---


def _filas(ficha: DocumentoArq) -> Tuple[FilaTabla, ...]:
    tabla = leer_tabla(ficha, _FORMA_FICHA)
    return tabla.filas if tabla else ()


def _de_ficha(ficha: DocumentoArq, declaradas: Optional[Tuple[ListaQueCrece, ...]]) -> Tuple[ErrorArq, ...]:
    tabla = leer_tabla(ficha, _FORMA_FICHA)
    defectos = tabla.defectos if tabla else ()
    por_id = None if declaradas is None else {lista.id: lista for lista in declaradas}
    de_filas = (
        hallazgo
        for fila in _filas(ficha)
        if not esta_pendiente(fila)
        for hallazgo in (*_defectos_de_origen(ficha, fila, por_id), *_defectos_de_celdas(fila))
    )
    return errores_de(ficha, AQF_05, (*defectos, *de_filas))


def _defectos_de_origen(
    ficha: DocumentoArq, fila: FilaTabla, por_id: Optional[Mapping[str, ListaQueCrece]]
) -> Iterator[Hallazgo]:
    """Qué lista es y cómo se pide más, según la UX si las declara."""
    nombre, forma = limpia(fila.celdas[COLUMNA_LISTA]), _forma(fila)
    declarada = (por_id or {}).get(nombre)
    admitidas = (declarada.forma,) if declarada else (*FORMAS_DE_PEDIR_MAS, FORMA_SIN_PANTALLA)
    if not decide(nombre):
        yield _sin_decidir(fila, COLUMNA_LISTA)
    elif forma not in admitidas:
        esperada = SEPARADOR_ALTERNATIVAS.join(admitidas)
        motivo = MOTIVO_LISTA_FORMA.format(lista=citar(nombre), forma=citar(forma), esperada=esperada)
        yield fila.linea, motivo, ARREGLO_LISTA_FORMA
    elif por_id is not None and declarada is None and forma != FORMA_SIN_PANTALLA:
        yield fila.linea, MOTIVO_LISTA_AJENA.format(lista=citar(nombre)), ARREGLO_LISTA_AJENA
    if declarada and declarada.pantalla not in pantallas_de(ficha):
        motivo = MOTIVO_LISTA_DE_OTRA_PANTALLA.format(id=declarada.id, pantalla=citar(declarada.pantalla))
        yield fila.linea, motivo, ARREGLO_LISTA_DE_OTRA_PANTALLA


def _defectos_de_celdas(fila: FilaTabla) -> Iterator[Hallazgo]:
    celdas = fila.celdas
    con_campo = ((COLUMNA_ORDEN, ARREGLO_LISTA_SIN_CAMPO), (COLUMNA_DESEMPATE, ARREGLO_LISTA_SIN_DESEMPATE))
    for columna, arreglo in con_campo:
        if re.search(PATRON_CAMPO, celdas[columna]) is None:
            yield fila.linea, MOTIVO_LISTA_SIN_DECIDIR.format(columna=columna), arreglo
    if not decide(celdas[COLUMNA_FILTROS]):
        yield _sin_decidir(fila, COLUMNA_FILTROS)
    patrones, arreglo = _como_continua(_forma(fila))
    continua = limpia(celdas[COLUMNA_CONTINUA]).casefold()
    if not any(re.fullmatch(patron, continua) for patron in patrones):
        yield fila.linea, MOTIVO_LISTA_CONTINUA.format(valor=citar(celdas[COLUMNA_CONTINUA])), arreglo


def _sin_decidir(fila: FilaTabla, columna: str) -> Hallazgo:
    return fila.linea, MOTIVO_LISTA_SIN_DECIDIR.format(columna=columna), ARREGLO_LISTA_SIN_DECIDIR


def _forma(fila: FilaTabla) -> str:
    return limpia(fila.celdas[COLUMNA_FORMA])


def _como_continua(forma: str) -> Tuple[Tuple[str, ...], str]:
    """Los patrones que admite cada forma y cómo arreglarlo."""
    if forma == FORMA_PAGINAS:
        return (PATRON_CONTINUA_PAGINAS,), ARREGLO_CONTINUA_PAGINAS
    if forma == FORMA_SIN_PANTALLA:
        return (CONTINUA_ULTIMO_VISTO, PATRON_CONTINUA_PAGINAS), ARREGLO_CONTINUA_PAGINAS
    return (CONTINUA_ULTIMO_VISTO,), ARREGLO_CONTINUA_ULTIMO


# --- Todas las fichas a la vez ---


def _repetidas(filas: Tuple[_FilaDeFicha, ...]) -> Iterator[ErrorArq]:
    veces: Counter = Counter()
    for ficha, fila in filas:
        nombre = limpia(fila.celdas[COLUMNA_LISTA])
        veces[nombre] += 1
        if veces[nombre] > 1 and decide(nombre):
            motivo = MOTIVO_LISTA_REPETIDA.format(lista=citar(nombre))
            yield error_arq(ficha.ruta, AQF_05, fila.linea, motivo=motivo, arreglo=ARREGLO_LISTA_REPETIDA)


def _no_dice_sus_listas(ficha: DocumentoArq) -> bool:
    tabla = leer_tabla(ficha, _FORMA_FICHA)
    return tabla is None or tabla.abierta


def _ausentes(documentos: DocumentosExigidos, filas: Tuple[_FilaDeFicha, ...]) -> Iterator[ErrorArq]:
    """Si una ficha de esa pantalla aún no dice sus listas, puede ser suya: de eso ya se informa."""
    if not documentos.completa:
        return iter(())
    escritas = frozenset(limpia(fila.celdas[COLUMNA_LISTA]) for _, fila in filas)
    calladas = tuple(filter(_no_dice_sus_listas, documentos.fichas))
    return (
        error_arq(
            Path(CARPETA_FICHAS), AQF_05, LINEA_INICIAL,
            motivo=MOTIVO_LISTA_AUSENTE.format(id=lista.id, pantalla=citar(lista.pantalla)),
            arreglo=ARREGLO_LISTA_AUSENTE,
        )
        for lista in documentos.listas or ()
        if lista.id not in escritas and not any(lista.pantalla in pantallas_de(ficha) for ficha in calladas)
    )

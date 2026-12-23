"""Lectura de un documento de arquitectura: encabezado, secciones, listas y bloques de código."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, FrozenSet, Iterator, Mapping, Match, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    ANCHO_TABULADOR, ARREGLO_SECCION_VACIA, ARREGLO_SIN_SECCION, CAMPO_ID, LENGUAJE_MERMAID, MARCA_CITA,
    MOTIVO_SECCION_VACIA, MOTIVO_SIN_SECCION, PATRON_APERTURA_BLOQUE, PATRON_CIERRE_BLOQUE,
    PATRON_COMENTARIO_O_CODIGO, PATRON_ENFASIS, PATRON_PREFIJO_CITA, PATRON_PREFIJO_COMUN, PATRON_TITULO,
)
from arquitectura_validador.dominio.errores import Hallazgo
from arquitectura_validador.dominio.tipos import BloqueCodigo, DocumentoArq, IdPieza
from prd_validador.constantes import CADENA_VACIA, LINEA_INICIAL, SEPARADOR_CLAVE_VALOR, SEPARADOR_LINEAS, SEPARADOR_LISTA
from prd_validador.dominio.markdown import Tabla, normalizar_comparacion, parsear, secciones_tituladas, tablas
from prd_validador.dominio.tipos import Linea, Seccion
from ux_validador.constantes import SEPARADOR_CRLF


def leer_documento(ruta: Path, texto: str) -> DocumentoArq:
    documento = parsear(texto.replace(SEPARADOR_CRLF, SEPARADOR_LINEAS))
    visibles = _sin_comentarios(sin_codigo(documento.lineas))
    # Un `##` dentro de código o de un comentario no abre una sección.
    secciones = secciones_tituladas(visibles[documento.linea_fin_encabezado:])
    return DocumentoArq(
        ruta, documento.encabezado or {}, secciones, documento.lineas, visibles,
        _escritas(documento.lineas, visibles),
    )


def seccion_de(documento: DocumentoArq, titulo: str) -> Optional[Seccion]:
    return documento.secciones.get(normalizar_comparacion(titulo))


def tiene_contenido(documento: DocumentoArq, seccion: Seccion) -> bool:
    """Un diagrama o un bloque de código cuentan; un subtítulo o un comentario solos, no."""
    return any(linea.numero in documento.escritas for linea in seccion.cuerpo)


def tabla_de(documento: DocumentoArq, titulo: str, columnas: Tuple[str, ...]) -> Optional[Tabla]:
    """La tabla con esas columnas dentro de la sección `titulo`."""
    seccion = seccion_de(documento, titulo)
    propias = tablas(seccion.cuerpo) if seccion else ()
    return next((tabla for tabla in propias if tabla.encabezados == columnas), None)


def secciones_incompletas(documento: DocumentoArq, titulos: Sequence[str]) -> Iterator[Hallazgo]:
    """Las secciones de `titulos` que faltan o están vacías."""
    for titulo in titulos:
        seccion = seccion_de(documento, titulo)
        if seccion is None:
            motivo = MOTIVO_SIN_SECCION.format(seccion=titulo)
            yield LINEA_INICIAL, motivo, ARREGLO_SIN_SECCION.format(seccion=titulo)
        elif not tiene_contenido(documento, seccion):
            yield seccion.linea, MOTIVO_SECCION_VACIA.format(seccion=titulo), ARREGLO_SECCION_VACIA


def id_de(documento: DocumentoArq) -> IdPieza:
    return IdPieza(documento.campos.get(CAMPO_ID, CADENA_VACIA))


def con_id_repetido(documentos: Sequence[DocumentoArq]) -> Iterator[DocumentoArq]:
    """Los que repiten el id de uno anterior."""
    ids = tuple(map(id_de, documentos))
    return (
        documento
        for posicion, (documento, identificador) in enumerate(zip(documentos, ids))
        if identificador and identificador in ids[:posicion]
    )


def sin_enfasis(texto: str) -> str:
    """Sin los `*` y `_` de negrita o cursiva; los que van dentro de una palabra se quedan."""
    return re.sub(PATRON_ENFASIS, CADENA_VACIA, texto)


def _sin_comentarios(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Los comentarios HTML cerrados en blanco, sin mover ninguna línea."""
    return _reemplazar_tramos(lineas, _en_blanco_si_es_comentario)


def _reemplazar_tramos(lineas: Sequence[Linea], reemplazo: Callable[[Match[str]], str]) -> Tuple[Linea, ...]:
    """Aplica `reemplazo` a cada comentario o código en línea; este no debe quitar saltos."""
    texto = SEPARADOR_LINEAS.join(linea.texto for linea in lineas)
    limpio = re.sub(PATRON_COMENTARIO_O_CODIGO, reemplazo, texto)
    return tuple(Linea(linea.numero, resto) for linea, resto in zip(lineas, limpio.split(SEPARADOR_LINEAS)))


def sin_codigo_en_linea(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Las líneas sin los tramos entre `, sin mover ninguna."""
    return _reemplazar_tramos(lineas, _en_blanco_si_es_codigo)


def _en_blanco_si_es_codigo(hallado: Match[str]) -> str:
    return _solo_saltos(hallado) if hallado.group("marca") else hallado.group()


def _solo_saltos(hallado: Match[str]) -> str:
    return SEPARADOR_LINEAS * hallado.group().count(SEPARADOR_LINEAS)


def _en_blanco_si_es_comentario(hallado: Match[str]) -> str:
    if hallado.group("marca"):
        return hallado.group()
    return _solo_saltos(hallado)


def _escritas(lineas: Sequence[Linea], visibles: Sequence[Linea]) -> FrozenSet[int]:
    prosa = (linea for linea in visibles if not re.match(PATRON_TITULO, linea.texto))
    codigo = (linea for bloque in bloques_de_codigo(lineas) for linea in bloque.lineas)
    return frozenset(linea.numero for linea in (*prosa, *codigo) if linea.texto.strip())


def lista_de(campos: Mapping[str, str], campo: str) -> Tuple[str, ...]:
    partes = (parte.strip() for parte in campos.get(campo, CADENA_VACIA).split(SEPARADOR_LISTA))
    return tuple(parte for parte in partes if parte)


def linea_de_campo(documento: DocumentoArq, campo: str) -> int:
    """La línea del encabezado donde está `campo`; la primera si no está."""
    if campo not in documento.campos:
        return LINEA_INICIAL
    # El encabezado va primero: la primera coincidencia es la suya.
    return next(linea.numero for linea in documento.lineas if _clave(linea) == campo)


def _clave(linea: Linea) -> str:
    """Como la lee el encabezado: lo que va antes de los dos puntos, sin espacios."""
    return linea.texto.partition(SEPARADOR_CLAVE_VALOR)[0].strip()


# Devuelve la apertura de cerca de una línea, si la hay.
Apertura = Callable[[str], Optional[Match[str]]]


def bloques_de_codigo(lineas: Sequence[Linea]) -> Tuple[BloqueCodigo, ...]:
    """Los bloques mermaid se buscan aparte: ninguna otra cerca puede ocultarlos."""
    mermaid = _recorrer_bloques(lineas, _apertura_mermaid)
    otros = (b for b in _recorrer_bloques(lineas, _apertura) if b.lenguaje != LENGUAJE_MERMAID)
    return tuple(sorted((*mermaid, *otros), key=lambda bloque: bloque.linea))


def sin_codigo(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Las líneas con los bloques de código en blanco: ni se mueven ni juntan lo que separaban."""
    de_codigo = frozenset(
        numero
        for bloque in bloques_de_codigo(lineas)
        for numero in range(bloque.linea, bloque.linea + len(bloque.lineas) + int(bloque.cerrado) + 1)
    )
    return tuple(Linea(linea.numero, CADENA_VACIA) if linea.numero in de_codigo else linea for linea in lineas)


def _apertura_mermaid(texto: str) -> Optional[Match[str]]:
    apertura = re.match(PATRON_APERTURA_BLOQUE, texto)
    return apertura if apertura and _es_mermaid(apertura) else None


def _apertura(texto: str) -> Optional[Match[str]]:
    apertura = re.match(PATRON_APERTURA_BLOQUE, texto)
    if apertura is None:
        return None
    admitida = _es_mermaid(apertura) or re.match(PATRON_PREFIJO_COMUN, apertura.group("prefijo"))
    return apertura if admitida else None


def _es_mermaid(apertura: Match[str]) -> bool:
    return apertura.group("lenguaje").casefold() == LENGUAJE_MERMAID


def _recorrer_bloques(lineas: Sequence[Linea], abre: Apertura) -> Iterator[BloqueCodigo]:
    posicion = 0
    while posicion < len(lineas):
        apertura = abre(lineas[posicion].texto)
        if apertura is None:
            posicion += 1
            continue
        bloque, posicion = _leer_bloque(lineas, posicion, apertura)
        yield bloque


def _leer_bloque(lineas: Sequence[Linea], inicio: int, apertura: Match[str]) -> Tuple[BloqueCodigo, int]:
    """El bloque que abre en `inicio` y la posición donde sigue la lectura."""
    cuerpo, cerrado = _leer_cuerpo(lineas, inicio, apertura)
    lenguaje = apertura.group("lenguaje").casefold()
    bloque = BloqueCodigo(lenguaje, cuerpo, lineas[inicio].numero, cerrado)
    return bloque, inicio + 1 + len(cuerpo) + int(cerrado)


def _leer_cuerpo(lineas: Sequence[Linea], inicio: int, apertura: Match[str]) -> Tuple[Tuple[Linea, ...], bool]:
    """Las líneas de dentro y si apareció la cerca de cierre."""
    cerca = apertura.group("cerca")
    cierre = PATRON_CIERRE_BLOQUE.format(caracter=re.escape(cerca[0]), largo=len(cerca))
    en_cita = MARCA_CITA in apertura.group("prefijo")
    cuerpo = []
    for posicion in range(inicio + 1, len(lineas)):
        linea = _contenido(lineas[posicion], en_cita)
        if linea is None:
            break
        if re.match(cierre, linea.texto.expandtabs(ANCHO_TABULADOR)):
            return tuple(cuerpo), True
        cuerpo.append(linea)
    return tuple(cuerpo), False


def _contenido(linea: Linea, en_cita: bool) -> Optional[Linea]:
    """La línea sin las marcas de cita; None si la cita que contiene el bloque ya terminó."""
    if not en_cita:
        return linea
    marcas = re.match(PATRON_PREFIJO_CITA, linea.texto)
    return None if marcas is None else Linea(linea.numero, linea.texto[marcas.end():])

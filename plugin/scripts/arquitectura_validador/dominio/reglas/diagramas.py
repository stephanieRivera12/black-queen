"""Reglas de los diagramas: solo tipos permitidos, sin contenido activo y sin sintaxis rota (AQG-02)."""
from __future__ import annotations

import re
from functools import reduce
from typing import Iterator, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQG_02, ARREGLO_DELIMITADORES, ARREGLO_END, ARREGLO_FLECHA, ARREGLO_LLAVES, ARREGLO_PROHIBIDO,
    ARREGLO_SIN_CERRAR, ARREGLO_TIPO, ARREGLO_VACIO, COMILLA, FIN_DE_SENTENCIA_MERMAID, LLAVE_ABRE, LLAVE_CIERRA,
    MOTIVO_CLICK, MOTIVO_DELIMITADORES, MOTIVO_END, MOTIVO_FLECHA, MOTIVO_IMG, MOTIVO_LINK, MOTIVO_LLAVES,
    MOTIVO_PROHIBIDO, PATRON_CLAVE_IMG, PATRON_DATOS_DE_NODO, PATRON_LINK_SECUENCIA,
    MOTIVO_SIN_CERRAR, MOTIVO_TIPO, MOTIVO_VACIO, PARES_DE_DELIMITADORES, PATRON_APERTURA_SECUENCIA,
    PATRON_CLICK_MERMAID, PATRON_END, PATRON_ESTEREOTIPO_MERMAID, PATRON_FLECHA_AL_FINAL, PATRON_FORMA_ASIMETRICA,
    PATRON_NO_DELIMITADOR, PATRON_SUBGRAPH, PATRON_TEXTO_ENTRE_COMILLAS, PATRONES_PROHIBIDOS_MERMAID,
    SEPARADOR_MENSAJE_MERMAID, SEPARADOR_TIPOS, TIPO_ER, TIPO_ESTADOS, TIPO_FLOWCHART, TIPO_SECUENCIA, TIPOS_MERMAID,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.mermaid import bloques_mermaid, lineas_con_contenido
from arquitectura_validador.dominio.tipos import BloqueMermaid, DocumentoArq
from prd_validador.constantes import CADENA_VACIA, SEPARADOR_LINEAS
from prd_validador.dominio.tipos import Linea

# (línea, motivo, arreglo)
Hallazgo = Tuple[int, str, str]


def reglas_mermaid(documento: DocumentoArq) -> Tuple[ErrorArq, ...]:
    return tuple(
        error_arq(documento.ruta, AQG_02, linea, motivo=motivo, arreglo=arreglo)
        for bloque in bloques_mermaid(documento.lineas)
        for linea, motivo, arreglo in _hallazgos(bloque)
    )


def _hallazgos(bloque: BloqueMermaid) -> Iterator[Hallazgo]:
    if not bloque.cerrado:
        yield bloque.linea, MOTIVO_SIN_CERRAR, ARREGLO_SIN_CERRAR
    yield from _prohibidos(bloque)
    if bloque.cerrado:
        yield from _dibujo(bloque)


def _prohibidos(bloque: BloqueMermaid) -> Iterator[Hallazgo]:
    yield from _texto_prohibido(bloque.lineas)
    yield from _instrucciones(bloque.lineas, PATRON_CLICK_MERMAID, MOTIVO_CLICK)
    if bloque.tipo == TIPO_SECUENCIA:
        yield from _instrucciones(bloque.lineas, PATRON_LINK_SECUENCIA, MOTIVO_LINK)
    if bloque.tipo == TIPO_FLOWCHART:
        yield from _imagenes(lineas_con_contenido(bloque.lineas))


def _texto_prohibido(lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    for linea in lineas:
        texto = re.sub(PATRON_ESTEREOTIPO_MERMAID, CADENA_VACIA, linea.texto)
        hallados = (nombre for patron, nombre in PATRONES_PROHIBIDOS_MERMAID if re.search(patron, texto))
        for hallazgo in hallados:
            yield _prohibido(linea.numero, hallazgo)


def _instrucciones(lineas: Sequence[Linea], patron: str, nombre: str) -> Iterator[Hallazgo]:
    """Instrucciones prohibidas al inicio de una sentencia, fuera del texto entre comillas."""
    for linea in _sin_comillas(lineas):
        if any(re.match(patron, sentencia) for sentencia in _sentencias(linea)):
            yield _prohibido(linea.numero, nombre)


def _imagenes(lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    """La clave `img` en los datos `@{ }` de un nodo, que pueden ocupar varias líneas."""
    texto = SEPARADOR_LINEAS.join(linea.texto for linea in lineas)
    for datos in re.finditer(PATRON_DATOS_DE_NODO, texto):
        for clave in re.finditer(PATRON_CLAVE_IMG, datos.group()):
            if clave.group("clave"):
                posicion = texto.count(SEPARADOR_LINEAS, 0, datos.start() + clave.start())
                yield _prohibido(lineas[posicion].numero, MOTIVO_IMG)


def _prohibido(linea: int, hallazgo: str) -> Hallazgo:
    return linea, MOTIVO_PROHIBIDO.format(hallazgo=hallazgo), ARREGLO_PROHIBIDO


def _dibujo(bloque: BloqueMermaid) -> Iterator[Hallazgo]:
    """El tipo y, si es un diagrama permitido con contenido, su sintaxis."""
    contenido = lineas_con_contenido(bloque.lineas)
    if bloque.tipo and bloque.tipo not in TIPOS_MERMAID:
        permitidos = SEPARADOR_TIPOS.join(TIPOS_MERMAID)
        yield bloque.linea, MOTIVO_TIPO.format(tipo=bloque.tipo), ARREGLO_TIPO.format(permitidos=permitidos)
    elif not _tiene_dibujo(contenido):
        yield bloque.linea, MOTIVO_VACIO, ARREGLO_VACIO
    else:
        yield from _sintaxis(bloque, _sin_comillas(contenido))


def _tiene_dibujo(contenido: Sequence[Linea]) -> bool:
    """Dice algo además de declarar el tipo, en otra línea o tras un `;`."""
    tras_el_tipo = _sentencias(contenido[0])[1:] if contenido else ()
    return bool(contenido[1:]) or any(sentencia.strip() for sentencia in tras_el_tipo)


def _sintaxis(bloque: BloqueMermaid, lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    if _termina_en_flecha(bloque.tipo, lineas[-1]):
        yield lineas[-1].numero, MOTIVO_FLECHA, ARREGLO_FLECHA
    if bloque.tipo == TIPO_FLOWCHART:
        yield from _sintaxis_flowchart(bloque.linea, lineas)
    if bloque.tipo == TIPO_SECUENCIA and _faltan_end(lineas, PATRON_APERTURA_SECUENCIA):
        yield bloque.linea, MOTIVO_END, ARREGLO_END
    if bloque.tipo in (TIPO_ER, TIPO_ESTADOS) and _llaves_descuadradas(lineas):
        yield bloque.linea, MOTIVO_LLAVES, ARREGLO_LLAVES


def _sintaxis_flowchart(inicio: int, lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    if _faltan_end(lineas, PATRON_SUBGRAPH):
        yield inicio, MOTIVO_END, ARREGLO_END
    for linea in lineas:
        if not _delimitadores_balanceados(linea.texto):
            yield linea.numero, MOTIVO_DELIMITADORES, ARREGLO_DELIMITADORES


def _sin_comillas(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Las líneas sin el texto entre comillas; una etiqueta de varias líneas queda en la primera."""
    unidas = []
    for linea in lineas:
        abierta = bool(unidas) and unidas[-1].texto.count(COMILLA) % 2 == 1
        previa = unidas.pop() if abierta else None
        unida = Linea(previa.numero, previa.texto + SEPARADOR_LINEAS + linea.texto) if previa else linea
        unidas.append(unida)
    return tuple(
        Linea(linea.numero, re.sub(PATRON_TEXTO_ENTRE_COMILLAS, CADENA_VACIA, linea.texto)) for linea in unidas
    )


def _sentencias(linea: Linea) -> Sequence[str]:
    return linea.texto.split(FIN_DE_SENTENCIA_MERMAID)


def _termina_en_flecha(tipo: str, ultima: Linea) -> bool:
    es_texto_libre = tipo != TIPO_FLOWCHART and SEPARADOR_MENSAJE_MERMAID in ultima.texto
    return not es_texto_libre and re.search(PATRON_FLECHA_AL_FINAL, ultima.texto) is not None


def _faltan_end(lineas: Sequence[Linea], patron_apertura: str) -> bool:
    """Las aperturas y los `end` no cuadran."""
    sentencias = tuple(sentencia for linea in lineas for sentencia in _sentencias(linea))
    aperturas = sum(1 for sentencia in sentencias if re.match(patron_apertura, sentencia))
    return aperturas != sum(1 for sentencia in sentencias if re.match(PATRON_END, sentencia))


def _delimitadores_balanceados(texto: str) -> bool:
    # La forma `id>texto]` cierra sin abrir: se prueba también sin ella.
    return _balanceado(texto) or _balanceado(re.sub(PATRON_FORMA_ASIMETRICA, CADENA_VACIA, texto))


def _balanceado(texto: str) -> bool:
    return not reduce(_apilar, re.sub(PATRON_NO_DELIMITADOR, CADENA_VACIA, texto), CADENA_VACIA)


def _apilar(pila: str, delimitador: str) -> str:
    """Un cierre quita su pareja de la cima; lo demás se acumula y delata el desbalance."""
    cierra_la_cima = pila[-1:] + delimitador in PARES_DE_DELIMITADORES
    return pila[:-1] if cierra_la_cima else pila + delimitador


def _llaves_descuadradas(lineas: Sequence[Linea]) -> bool:
    textos = tuple(linea.texto.strip() for linea in lineas)
    # Con `:` es la etiqueta de una transición, y puede terminar en `{`.
    abren = sum(1 for texto in textos if texto.endswith(LLAVE_ABRE) and SEPARADOR_MENSAJE_MERMAID not in texto)
    cierran = sum(1 for texto in textos if texto.endswith(LLAVE_CIERRA) and LLAVE_ABRE not in texto)
    return abren != cierran

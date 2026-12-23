"""Lectura de un PRD en Markdown: encabezado, secciones, tablas y viñetas."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from itertools import groupby
from typing import Mapping, Optional, Sequence, Tuple

from prd_validador.constantes import (
    BARRA_ESCAPADA, BARRA_TABLA, CADENA_VACIA, COLUMNA_ID, DELIMITADOR_ENCABEZADO, MARCA_POR_ACLARAR,
    ENCABEZADO_HISTORIAL, FORMA_UNICODE, MENSAJES, NUMERO_SIN_SECCION, NUMERO_SUBSECCION, PATRON_BARRA_SIN_ESCAPAR,
    PATRON_CABECERA_SECCION, PATRON_COMENTARIO, PATRON_ETIQUETA_NEGRITA, PATRON_FECHA, PATRON_PALABRA,
    PATRON_SEPARADOR_TABLA, PATRON_VINETA, PREFIJO_SECCION,
    PREFIJO_SUBSECCION, SEPARADOR_CLAVE_VALOR, SEPARADOR_LINEAS, SUFIJO_OPCIONAL,
)
from prd_validador.dominio.tipos import (
    CodigoError, Documento, ErrorValidacion, Linea, Seccion,
)


@dataclass(frozen=True)
class FilaTabla:
    linea: int
    celdas: Mapping[str, str]


@dataclass(frozen=True)
class Tabla:
    encabezados: Tuple[str, ...]
    filas: Tuple[FilaTabla, ...]


@dataclass(frozen=True)
class Cabecera:
    numero: int
    linea: int
    titulo: str


def parsear(texto: str) -> Documento:
    # Único punto de normalización: un acento descompuesto (macOS) debe coincidir con el compuesto.
    normalizado = unicodedata.normalize(FORMA_UNICODE, texto)
    lineas = tuple(
        Linea(numero, contenido)
        for numero, contenido in enumerate(normalizado.split(SEPARADOR_LINEAS), start=1)
    )
    fin = _linea_fin_encabezado(lineas)
    encabezado = _leer_encabezado(lineas[1:fin - 1]) if fin else None
    secciones = _agrupar_secciones(lineas[fin:])
    return Documento(encabezado, fin, secciones, lineas)


def cabeceras_de_seccion(doc: Documento) -> Tuple[Cabecera, ...]:
    return _cabeceras(doc.lineas[doc.linea_fin_encabezado:])


def secciones_tituladas(lineas: Sequence[Linea]) -> Mapping[str, Seccion]:
    """Las `##` de un documento sin numerar, por título; de una repetida queda la última."""
    inicios = [posicion for posicion, linea in enumerate(lineas) if _es_titulo(linea)]
    fines = inicios[1:] + [len(lineas)]
    secciones = (
        Seccion(NUMERO_SIN_SECCION, _titulo(lineas[inicio]), lineas[inicio].numero, tuple(lineas[inicio + 1:fin]))
        for inicio, fin in zip(inicios, fines)
    )
    return {normalizar_comparacion(seccion.titulo): seccion for seccion in secciones}


def subsecciones(seccion: Seccion) -> Tuple[Seccion, ...]:
    cuerpo = seccion.cuerpo
    inicios = [posicion for posicion, linea in enumerate(cuerpo) if linea.texto.startswith(PREFIJO_SUBSECCION)]
    fines = inicios[1:] + [len(cuerpo)]
    return tuple(
        Seccion(
            NUMERO_SUBSECCION,
            cuerpo[inicio].texto[len(PREFIJO_SUBSECCION):].strip(),
            cuerpo[inicio].numero,
            cuerpo[inicio + 1:fin],
        )
        for inicio, fin in zip(inicios, fines)
    )


def subsecciones_de_seccion(doc: Documento, numero: int) -> Optional[Tuple[Seccion, ...]]:
    """Las `###` de la sección `numero`; None si la sección no existe."""
    seccion = doc.secciones.get(numero)
    return None if seccion is None else subsecciones(seccion)


def normalizar_comparacion(texto: str) -> str:
    """Forma común para comparar títulos y capacidades: sin espacios extremos ni mayúsculas."""
    return texto.strip().casefold()


def es_subseccion(subseccion: Seccion, titulo: str) -> bool:
    """El título de la subsección es `titulo`, con o sin el sufijo " (opcional)"."""
    buscado = normalizar_comparacion(titulo)
    return normalizar_comparacion(subseccion.titulo) in (buscado, buscado + SUFIJO_OPCIONAL)


def valor_de_etiqueta(linea: Linea, etiqueta: str) -> Optional[str]:
    """El texto tras `**Etiqueta:**` en la línea; None si la línea no tiene esa etiqueta o está vacía."""
    patron = PATRON_ETIQUETA_NEGRITA.format(etiqueta=re.escape(etiqueta))
    coincidencia = re.match(patron, linea.texto)
    return coincidencia.group(1).strip() if coincidencia else None


def texto_de_vineta(linea: Linea) -> str:
    return re.sub(PATRON_VINETA, CADENA_VACIA, linea.texto, count=1).strip()


def tablas(lineas: Sequence[Linea]) -> Tuple[Tabla, ...]:
    bloques = (tuple(grupo) for es_fila, grupo in groupby(lineas, _es_fila_tabla) if es_fila)
    return tuple(_armar_tabla(bloque) for bloque in bloques if _tiene_separador(bloque))


def tablas_de_ids(lineas: Sequence[Linea]) -> Tuple[Tabla, ...]:
    return tuple(tabla for tabla in tablas(lineas) if tabla.encabezados and tabla.encabezados[0] == COLUMNA_ID)


def filas_de_ids(lineas: Sequence[Linea]) -> Tuple[FilaTabla, ...]:
    """Las filas de todas las tablas de IDs de `lineas`."""
    return tuple(fila for tabla in tablas_de_ids(lineas) for fila in tabla.filas)


def vinetas(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    return tuple(linea for linea in lineas if re.match(PATRON_VINETA, linea.texto))


def contar_palabras(texto: str) -> int:
    return sum(1 for token in texto.split() if re.search(PATRON_PALABRA, token))


def lineas_con_marca(doc: Documento) -> Tuple[Linea, ...]:
    return tuple(linea for linea in doc.lineas if MARCA_POR_ACLARAR in linea.texto)


def contar_marcas(doc: Documento) -> int:
    return len(lineas_con_marca(doc))


def lineas_del_historial(doc: Documento) -> Optional[Tuple[Linea, ...]]:
    """Las líneas de `## Historial de cambios` (incluida la cabecera); None si no existe."""
    inicio = _posicion_del_historial(doc.lineas)
    return None if inicio is None else doc.lineas[inicio:]


def es_fecha_valida(valor: str) -> bool:
    if not re.match(PATRON_FECHA, valor):
        return False
    try:
        date.fromisoformat(valor)
    except ValueError:
        return False
    return True


def error(codigo: str, linea: int, **campos: object) -> ErrorValidacion:
    mensaje, arreglo = MENSAJES[codigo]
    return ErrorValidacion(
        CodigoError(codigo), linea, mensaje.format(**campos), arreglo.format(**campos)
    )


def _linea_fin_encabezado(lineas: Sequence[Linea]) -> int:
    if lineas[0].texto.strip() != DELIMITADOR_ENCABEZADO:
        return 0
    cierre = next(
        (linea.numero for linea in lineas[1:] if linea.texto.strip() == DELIMITADOR_ENCABEZADO), 0
    )
    return cierre


def _leer_encabezado(lineas: Sequence[Linea]) -> Mapping[str, str]:
    pares = (_par_clave_valor(linea.texto) for linea in lineas)
    return {clave: valor for clave, valor in (par for par in pares if par is not None)}


def _par_clave_valor(texto: str) -> Optional[Tuple[str, str]]:
    sin_comentario = re.sub(PATRON_COMENTARIO, CADENA_VACIA, texto)
    clave, separador, valor = sin_comentario.partition(SEPARADOR_CLAVE_VALOR)
    if not separador or not clave.strip():
        return None
    return clave.strip(), valor.strip()


def _es_titulo(linea: Linea) -> bool:
    return linea.texto.startswith(PREFIJO_SECCION)


def _titulo(linea: Linea) -> str:
    return linea.texto[len(PREFIJO_SECCION):].strip()


def _cabecera_de(linea: Linea) -> Optional[Cabecera]:
    coincidencia = re.match(PATRON_CABECERA_SECCION, linea.texto)
    if coincidencia is None:
        return None
    return Cabecera(int(coincidencia.group(1)), linea.numero, linea.texto.rstrip()[len(PREFIJO_SECCION):])


def _cabeceras(lineas: Sequence[Linea]) -> Tuple[Cabecera, ...]:
    return tuple(cabecera for cabecera in map(_cabecera_de, lineas) if cabecera is not None)


def _posicion_del_historial(lineas: Sequence[Linea]) -> Optional[int]:
    return next(
        (posicion for posicion, linea in enumerate(lineas) if linea.texto.strip() == ENCABEZADO_HISTORIAL),
        None,
    )


def _fin_de_la_ultima_seccion(lineas: Sequence[Linea], inicios: Sequence[int]) -> int:
    """El historial corta la última sección solo si viene después de su cabecera."""
    historial = _posicion_del_historial(lineas)
    es_posterior = historial is not None and bool(inicios) and historial > inicios[-1]
    return historial if es_posterior else len(lineas)


def _agrupar_secciones(lineas: Sequence[Linea]) -> Mapping[int, Seccion]:
    cabeceras = _cabeceras(lineas)
    primera_linea = lineas[0].numero if lineas else 0
    inicios = tuple(cabecera.linea - primera_linea for cabecera in cabeceras)
    # `## Historial de cambios` no lleva número: cierra la última sección numerada.
    fines = inicios[1:] + (_fin_de_la_ultima_seccion(lineas, inicios),)
    secciones = tuple(
        Seccion(cabecera.numero, cabecera.titulo, cabecera.linea, lineas[inicio + 1:fin])
        for cabecera, inicio, fin in zip(cabeceras, inicios, fines)
    )
    # Al recorrer al revés, la primera aparición de cada número es la que queda.
    return {seccion.numero: seccion for seccion in reversed(secciones)}


def _es_fila_tabla(linea: Linea) -> bool:
    return linea.texto.strip().startswith(BARRA_TABLA)


def _celdas(texto: str) -> Tuple[str, ...]:
    interior = texto.strip()[len(BARRA_TABLA):]
    if interior.endswith(BARRA_TABLA) and not interior.endswith(BARRA_ESCAPADA):
        interior = interior[:-len(BARRA_TABLA)]
    partes = re.split(PATRON_BARRA_SIN_ESCAPAR, interior)
    return tuple(parte.strip().replace(BARRA_ESCAPADA, BARRA_TABLA) for parte in partes)


def _tiene_separador(bloque: Sequence[Linea]) -> bool:
    return len(bloque) >= 2 and all(
        re.match(PATRON_SEPARADOR_TABLA, celda) for celda in _celdas(bloque[1].texto)
    )


def _armar_tabla(bloque: Sequence[Linea]) -> Tabla:
    encabezados = _celdas(bloque[0].texto)
    return Tabla(
        encabezados,
        tuple(FilaTabla(linea.numero, _celdas_por_columna(encabezados, linea.texto)) for linea in bloque[2:]),
    )


def _celdas_por_columna(encabezados: Sequence[str], texto: str) -> Mapping[str, str]:
    celdas = _celdas(texto)
    return {
        nombre: celdas[posicion] if posicion < len(celdas) else CADENA_VACIA
        for posicion, nombre in enumerate(encabezados)
    }

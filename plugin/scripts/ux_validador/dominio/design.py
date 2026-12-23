"""Lectura de DESIGN.md: secciones, tokens, escala tipográfica, componentes y estados."""
from __future__ import annotations

import re
from typing import Mapping, NamedTuple, Optional, Sequence, Tuple

from prd_validador.constantes import CADENA_VACIA, PREFIJO_SECCION, PREFIJO_SUBSECCION
from prd_validador.dominio.markdown import (
    FilaTabla, Tabla, normalizar_comparacion, parsear, subsecciones, tablas,
)
from prd_validador.dominio.tipos import Linea, Seccion
from ux_validador.constantes import (
    CABECERA_TABLA_INICIO, CLAVE_ESTADO, COLUMNA_ESPACIADO, COLUMNA_INTERLINEADO, COLUMNA_NOMBRE, COLUMNA_ROL,
    COLUMNA_TAMANO, COLUMNA_TOKEN, COLUMNA_VALOR, COLUMNAS_ESCALA_TIPOGRAFICA, COLUMNAS_ESTADOS, COLUMNAS_TOKEN,
    COLUMNAS_POR_GRUPO, DESPLAZAMIENTO_CABECERA, GRUPO_TYPOGRAPHY, MARCA_NUEVO, MARCA_VALOR, NUMERO_SIN_SECCION,
    PATRON_PROPIEDAD, PATRON_REFERENCIA, SEPARADOR_CRLF, SEPARADOR_LF, TABLAS_POR_GRUPO,
    PROPIEDAD_SUBSTITUTE, SUBTITULO_TYPE_SCALE, TITULO_COMPONENTS, TITULO_STATES, TITULO_TYPOGRAPHY,
)
from ux_validador.dominio.tipos import Componente, Diseno, EscalaTipografica, Familia, Token

_GRUPO_POR_TITULO = {
    normalizar_comparacion(titulo): grupo for grupo, titulos in TABLAS_POR_GRUPO.items() for titulo in titulos
}


class _Segmento(NamedTuple):
    """Un tramo de una sección y el grupo de referencia que le toca (None si no tiene)."""
    grupo: Optional[str]
    lineas: Tuple[Linea, ...]


def leer_diseno(texto: str) -> Diseno:
    documento = parsear(texto.replace(SEPARADOR_CRLF, SEPARADOR_LF))
    secciones = _secciones(documento.lineas[documento.linea_fin_encabezado:])
    segmentos = tuple(segmento for seccion in secciones.values() for segmento in _segmentos(seccion))
    return Diseno(
        estado=(documento.encabezado or {}).get(CLAVE_ESTADO, CADENA_VACIA),
        secciones={clave: seccion.cuerpo for clave, seccion in secciones.items()},
        tokens=_tokens(segmentos),
        escala=_escala(segmentos),
        componentes=_componentes(secciones),
        estados=_estados(secciones),
        tablas_sin_grupo=_tablas_sin_grupo(segmentos),
        tablas_invalidas=_tablas_invalidas(segmentos),
        familias=_familias(secciones),
    )


def referencias_de(valor: str) -> Tuple[Tuple[str, str], ...]:
    return tuple(re.findall(PATRON_REFERENCIA, valor))


def _secciones(lineas: Sequence[Linea]) -> Mapping[str, Seccion]:
    inicios = [posicion for posicion, linea in enumerate(lineas) if _es_titulo(linea)]
    fines = inicios[1:] + [len(lineas)]
    secciones = (
        Seccion(NUMERO_SIN_SECCION, _titulo(lineas[inicio]), lineas[inicio].numero, tuple(lineas[inicio + 1:fin]))
        for inicio, fin in zip(inicios, fines)
    )
    return {normalizar_comparacion(seccion.titulo): seccion for seccion in secciones}


def _es_titulo(linea: Linea) -> bool:
    return linea.texto.startswith(PREFIJO_SECCION)


def _titulo(linea: Linea) -> str:
    return linea.texto[len(PREFIJO_SECCION):].strip()


def _segmentos(seccion: Seccion) -> Tuple[_Segmento, ...]:
    grupo_seccion = _GRUPO_POR_TITULO.get(normalizar_comparacion(seccion.titulo))
    preambulo = _Segmento(grupo_seccion, tuple(_antes_de_subsecciones(seccion.cuerpo)))
    por_subseccion = tuple(
        _Segmento(_GRUPO_POR_TITULO.get(normalizar_comparacion(sub.titulo), grupo_seccion), sub.cuerpo)
        for sub in subsecciones(seccion)
    )
    return (preambulo,) + por_subseccion


def _antes_de_subsecciones(cuerpo: Sequence[Linea]) -> Sequence[Linea]:
    primera = next(
        (posicion for posicion, linea in enumerate(cuerpo) if linea.texto.startswith(PREFIJO_SUBSECCION)),
        len(cuerpo),
    )
    return cuerpo[:primera]


def _tablas_con_columnas(segmentos: Sequence[_Segmento], columnas: Tuple[str, ...], grupo: Optional[str]
) -> Tuple[Tabla, ...]:
    return tuple(
        tabla
        for segmento in segmentos if segmento.grupo == grupo
        for tabla in tablas(segmento.lineas) if tabla.encabezados == columnas
    )


def _tokens(segmentos: Sequence[_Segmento]) -> Mapping[str, Tuple[Token, ...]]:
    grupos = dict.fromkeys(s.grupo for s in segmentos if s.grupo not in (None, GRUPO_TYPOGRAPHY))
    por_grupo = {grupo: _tablas_con_columnas(segmentos, COLUMNAS_TOKEN, grupo) for grupo in grupos}
    return {
        grupo: tuple(_token(fila) for tabla in lista for fila in tabla.filas)
        for grupo, lista in por_grupo.items() if lista
    }


def _token(fila: FilaTabla) -> Token:
    celdas = fila.celdas
    return Token(celdas[COLUMNA_NOMBRE], celdas[COLUMNA_VALOR], celdas[COLUMNA_TOKEN], fila.linea)


def _escala(segmentos: Sequence[_Segmento]) -> Tuple[EscalaTipografica, ...]:
    return tuple(
        EscalaTipografica(
            c[COLUMNA_ROL], c[COLUMNA_TAMANO], c[COLUMNA_INTERLINEADO], c[COLUMNA_ESPACIADO], c[COLUMNA_TOKEN],
            fila.linea,
        )
        for tabla in _tablas_con_columnas(segmentos, COLUMNAS_ESCALA_TIPOGRAFICA, GRUPO_TYPOGRAPHY)
        for fila in tabla.filas
        for c in (fila.celdas,)
    )


def _tablas_sin_grupo(segmentos: Sequence[_Segmento]) -> Tuple[int, ...]:
    return tuple(
        _linea_de_cabecera(segmento.lineas, tabla)
        for segmento in segmentos
        for tabla in tablas(segmento.lineas) if _esta_fuera_de_su_grupo(segmento.grupo, tabla)
    )


def _esta_fuera_de_su_grupo(grupo: Optional[str], tabla: Tabla) -> bool:
    if grupo is None:
        return tabla.encabezados in (COLUMNAS_TOKEN, COLUMNAS_ESCALA_TIPOGRAFICA)
    return grupo == GRUPO_TYPOGRAPHY and tabla.encabezados == COLUMNAS_TOKEN


def _tablas_invalidas(segmentos: Sequence[_Segmento]) -> Tuple[int, ...]:
    return tuple(
        _linea_de_cabecera(segmento.lineas, tabla)
        for segmento in segmentos if segmento.grupo in COLUMNAS_POR_GRUPO
        for tabla in tablas(segmento.lineas)
        if tabla.encabezados != COLUMNAS_POR_GRUPO[segmento.grupo] and not _esta_fuera_de_su_grupo(segmento.grupo, tabla)
    )


def _linea_de_cabecera(lineas: Sequence[Linea], tabla: Tabla) -> int:
    if tabla.filas:
        return tabla.filas[0].linea - DESPLAZAMIENTO_CABECERA
    return next(linea.numero for linea in lineas if linea.texto.strip().startswith(CABECERA_TABLA_INICIO))


def _estados(secciones: Mapping[str, Seccion]) -> Tuple[FilaTabla, ...]:
    seccion = secciones.get(normalizar_comparacion(TITULO_STATES))
    if seccion is None:
        return ()
    return tuple(
        fila for tabla in tablas(seccion.cuerpo) if tabla.encabezados == COLUMNAS_ESTADOS for fila in tabla.filas
    )


def _componentes(secciones: Mapping[str, Seccion]) -> Tuple[Componente, ...]:
    seccion = secciones.get(normalizar_comparacion(TITULO_COMPONENTS))
    return () if seccion is None else tuple(_componente(sub) for sub in subsecciones(seccion))


def _componente(sub: Seccion) -> Componente:
    titulo = sub.titulo.strip()
    nuevo = normalizar_comparacion(titulo).endswith(MARCA_NUEVO)
    nombre = titulo[:-len(MARCA_NUEVO)].strip() if nuevo else titulo
    return Componente(nombre, nuevo, _propiedades(sub.cuerpo), sub.linea)


def _propiedades(lineas: Sequence[Linea]) -> Mapping[str, str]:
    coincidencias = (re.match(PATRON_PROPIEDAD, linea.texto) for linea in lineas)
    return {
        c.group(1).strip(): c.group(2).strip().strip(MARCA_VALOR) for c in coincidencias if c is not None
    }


def _familias(secciones: Mapping[str, Seccion]) -> Tuple[Familia, ...]:
    seccion = secciones.get(normalizar_comparacion(TITULO_TYPOGRAPHY))
    if seccion is None:
        return ()
    familias = (
        sub for sub in subsecciones(seccion)
        if normalizar_comparacion(sub.titulo) != normalizar_comparacion(SUBTITULO_TYPE_SCALE)
    )
    return tuple(
        Familia(sub.titulo.strip(), _propiedades(sub.cuerpo).get(PROPIEDAD_SUBSTITUTE, CADENA_VACIA), sub.linea)
        for sub in familias
    )

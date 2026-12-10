"""Lectura de DESIGN.md: secciones, tokens, escala tipográfica, componentes y estados."""
from __future__ import annotations

import re
from typing import Iterable, Mapping, Optional, Sequence, Tuple

from prd_validador.constantes import CADENA_VACIA, PREFIJO_SECCION
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion, parsear, subsecciones, tablas
from prd_validador.dominio.tipos import Linea, Seccion
from ux_validador.constantes import (
    CLAVE_ESTADO, COLUMNAS_ESCALA_TIPOGRAFICA, COLUMNAS_ESTADOS, COLUMNAS_TOKEN, MARCA_NUEVO,
    MARCA_VALOR, PATRON_PROPIEDAD, PATRON_REFERENCIA, SEPARADOR_CRLF, SEPARADOR_LF, TABLAS_POR_GRUPO,
    TITULO_COMPONENTS, TITULO_STATES, TITULO_TYPOGRAPHY,
)
from ux_validador.dominio.tipos import Componente, Diseno, EscalaTipografica, Token

_GRUPO_POR_TITULO = {
    normalizar_comparacion(titulo): grupo for grupo, titulos in TABLAS_POR_GRUPO.items() for titulo in titulos
}


def leer_diseno(texto: str) -> Diseno:
    documento = parsear(texto.replace(SEPARADOR_CRLF, SEPARADOR_LF))
    secciones = _secciones(documento.lineas[documento.linea_fin_encabezado:])
    return Diseno(
        estado=(documento.encabezado or {}).get(CLAVE_ESTADO, CADENA_VACIA),
        secciones={clave: cuerpo for clave, (_, cuerpo) in secciones.items()},
        tokens=_tokens(secciones),
        escala=_escala(_cuerpo(secciones, TITULO_TYPOGRAPHY)),
        componentes=_componentes(secciones),
        estados=_estados(_cuerpo(secciones, TITULO_STATES)),
    )


def referencias_de(valor: str) -> Tuple[Tuple[str, str], ...]:
    return tuple(re.findall(PATRON_REFERENCIA, valor))


def _secciones(lineas: Sequence[Linea]) -> Mapping[str, Tuple[Seccion, Tuple[Linea, ...]]]:
    inicios = [posicion for posicion, linea in enumerate(lineas) if _es_titulo(linea)]
    fines = inicios[1:] + [len(lineas)]
    return {
        normalizar_comparacion(_titulo(lineas[inicio])): _par(lineas[inicio], lineas[inicio + 1:fin])
        for inicio, fin in zip(inicios, fines)
    }


def _par(cabecera: Linea, cuerpo: Tuple[Linea, ...]) -> Tuple[Seccion, Tuple[Linea, ...]]:
    return Seccion(0, _titulo(cabecera), cabecera.numero, cuerpo), cuerpo


def _es_titulo(linea: Linea) -> bool:
    return linea.texto.startswith(PREFIJO_SECCION)


def _titulo(linea: Linea) -> str:
    return linea.texto[len(PREFIJO_SECCION):].strip()


def _cuerpo(secciones: Mapping[str, Tuple[Seccion, Tuple[Linea, ...]]], titulo: str) -> Tuple[Linea, ...]:
    return secciones.get(normalizar_comparacion(titulo), (None, ()))[1]


def _tokens(secciones: Mapping[str, Tuple[Seccion, Tuple[Linea, ...]]]) -> Mapping[str, Tuple[Token, ...]]:
    pares = tuple(
        (grupo, _token(fila))
        for clave, (seccion, _) in secciones.items()
        for grupo, lineas in _segmentos(clave, seccion)
        for fila in _filas_con_columnas(lineas, COLUMNAS_TOKEN)
        if grupo is not None
    )
    return {
        grupo: tuple(token for otro, token in pares if otro == grupo)
        for grupo in dict.fromkeys(grupo for grupo, _ in pares)
    }


def _segmentos(clave: str, seccion: Seccion) -> Iterable[Tuple[Optional[str], Tuple[Linea, ...]]]:
    """Cada tramo de la sección con el grupo de referencia que le toca."""
    grupo_seccion = _GRUPO_POR_TITULO.get(clave)
    subs = subsecciones(seccion)
    return ((grupo_seccion, seccion.cuerpo),) if not subs else tuple(
        (_GRUPO_POR_TITULO.get(normalizar_comparacion(sub.titulo), grupo_seccion), sub.cuerpo) for sub in subs
    )


def _filas_con_columnas(lineas: Sequence[Linea], columnas: Tuple[str, ...]) -> Tuple[FilaTabla, ...]:
    return tuple(
        fila for tabla in tablas(lineas) if tabla.encabezados == columnas for fila in tabla.filas
    )


def _token(fila: FilaTabla) -> Token:
    celdas = fila.celdas
    return Token(celdas["Name"], celdas["Value"], celdas["Token"], fila.linea)


def _escala(lineas: Sequence[Linea]) -> Tuple[EscalaTipografica, ...]:
    return tuple(
        EscalaTipografica(
            c["Role"], c["Size"], c["Line Height"], c["Letter Spacing"], c["Token"], fila.linea
        )
        for fila in _filas_con_columnas(lineas, COLUMNAS_ESCALA_TIPOGRAFICA)
        for c in (fila.celdas,)
    )


def _estados(lineas: Sequence[Linea]) -> Tuple[FilaTabla, ...]:
    return _filas_con_columnas(lineas, COLUMNAS_ESTADOS)


def _componentes(secciones: Mapping[str, Tuple[Seccion, Tuple[Linea, ...]]]) -> Tuple[Componente, ...]:
    seccion = secciones.get(normalizar_comparacion(TITULO_COMPONENTS))
    return () if seccion is None else tuple(_componente(sub) for sub in subsecciones(seccion[0]))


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

from __future__ import annotations

from typing import Collection, Iterable, Optional, Tuple

from prd_validador.constantes import (
    AFECTA_APETITO, ALC_01, ALC_02, APE_01, APE_02, CADENA_VACIA, COLUMNA_ID, COLUMNA_POR_QUE,
    ETIQUETA_APETITO, ETIQUETAS_RECORTE, NUMERO_SECCION_ALCANCE, NUMERO_SECCION_SUPUESTOS,
    REC_01, SEPARADOR_APETITO, SEPARADOR_LISTA, SEPARADOR_VERSION_REDUCIDA, SIN_NO_OBJETIVOS,
    SUBSECCION_DENTRO, SUBSECCION_NO_OBJETIVOS, SUBSECCION_RECORTE, VALOR_SIN_DEFINIR,
)
from prd_validador.dominio.markdown import (
    FilaTabla, error, es_subseccion, normalizar_comparacion, subsecciones_de_seccion,
    tablas_de_ids, texto_de_vineta, valor_de_etiqueta, vinetas,
)
from prd_validador.dominio.reglas.supuestos import afectados
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Linea, Modo, Regla, Seccion


def _subseccion(doc: Documento, titulo: str) -> Optional[Seccion]:
    subsecciones = subsecciones_de_seccion(doc, NUMERO_SECCION_ALCANCE) or ()
    return next((subseccion for subseccion in subsecciones if es_subseccion(subseccion, titulo)), None)


def _vinetas_de(subseccion: Optional[Seccion]) -> Tuple[Linea, ...]:
    return () if subseccion is None else vinetas(subseccion.cuerpo)


def capacidades_dentro(doc: Documento) -> Tuple[str, ...]:
    """Una capacidad por viñeta de "Dentro de la primera versión"."""
    return tuple(texto_de_vineta(vineta) for vineta in _vinetas_de(_subseccion(doc, SUBSECCION_DENTRO)))


def regla_lista_dentro(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None or capacidades_dentro(doc):
        return ()
    return (error(ALC_01, seccion.linea),)


def _no_objetivos(doc: Documento) -> Tuple[FilaTabla, ...]:
    subseccion = _subseccion(doc, SUBSECCION_NO_OBJETIVOS)
    if subseccion is None:
        return ()
    return tuple(fila for tabla in tablas_de_ids(subseccion.cuerpo) for fila in tabla.filas)


def regla_no_objetivos(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None:
        return ()
    filas = _no_objetivos(doc)
    if not filas:
        return (error(ALC_02, seccion.linea, id=SIN_NO_OBJETIVOS),)
    return tuple(
        error(ALC_02, fila.linea, id=fila.celdas[COLUMNA_ID])
        for fila in filas
        if not fila.celdas.get(COLUMNA_POR_QUE, CADENA_VACIA)
    )


def _apetito(doc: Documento) -> Optional[Tuple[Linea, str]]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None:
        return None
    valores = ((linea, valor_de_etiqueta(linea, ETIQUETA_APETITO)) for linea in seccion.cuerpo)
    return next(((linea, valor) for linea, valor in valores if valor is not None), None)


def regla_apetito_presente(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_ALCANCE)
    if seccion is None or _apetito(doc) is not None:
        return ()
    return (error(APE_01, seccion.linea),)


def _esta_sin_definir(valor: str) -> bool:
    plazo = valor.split(SEPARADOR_APETITO)[0]
    return normalizar_comparacion(plazo) == VALOR_SIN_DEFINIR


def _apetito_cubierto(doc: Documento) -> bool:
    return any(AFECTA_APETITO in lista for lista in afectados(doc).values())


def regla_apetito_sin_definir_con_supuesto(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    if NUMERO_SECCION_ALCANCE not in doc.secciones or NUMERO_SECCION_SUPUESTOS not in doc.secciones:
        return ()
    apetito = _apetito(doc)
    if apetito is None or not _esta_sin_definir(apetito[1]) or _apetito_cubierto(doc):
        return ()
    return (error(APE_02, apetito[0].numero),)


def _valor_del_recorte(vineta: Linea) -> Optional[str]:
    """El valor de la primera etiqueta de recorte que tenga la viñeta, sin la versión reducida tras `→`."""
    valores = (valor_de_etiqueta(vineta, etiqueta) for etiqueta in ETIQUETAS_RECORTE)
    valor = next((valor for valor in valores if valor is not None), None)
    return None if valor is None else valor.split(SEPARADOR_VERSION_REDUCIDA)[0].strip()


def _capacidades_recortadas(vineta: Linea, conocidas: Collection[str]) -> Tuple[str, ...]:
    """Las capacidades nombradas; el valor entero cuenta como una si una capacidad de "Dentro" lleva comas."""
    valor = _valor_del_recorte(vineta)
    if valor is None:
        return ()
    if normalizar_comparacion(valor) in conocidas:
        return (valor,)
    elementos = (elemento.strip() for elemento in valor.split(SEPARADOR_LISTA))
    return tuple(elemento for elemento in elementos if elemento)


def regla_recorte_nombra_capacidades_dentro(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    conocidas = {normalizar_comparacion(capacidad) for capacidad in capacidades_dentro(doc)}
    if not conocidas:
        return ()
    return tuple(
        error(REC_01, vineta.numero, capacidad=capacidad)
        for vineta in _vinetas_de(_subseccion(doc, SUBSECCION_RECORTE))
        for capacidad in _capacidades_recortadas(vineta, conocidas)
        if normalizar_comparacion(capacidad) not in conocidas
    )


REGLAS_ALCANCE: Tuple[Regla, ...] = (
    regla_lista_dentro,
    regla_no_objetivos,
    regla_apetito_presente,
    regla_apetito_sin_definir_con_supuesto,
    regla_recorte_nombra_capacidades_dentro,
)

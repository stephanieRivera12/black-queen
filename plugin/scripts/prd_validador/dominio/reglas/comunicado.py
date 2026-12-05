from __future__ import annotations

from typing import Iterable, Optional, Tuple

from prd_validador.constantes import (
    CPR_01, CPR_02, CPR_03, MAX_PALABRAS_COMUNICADO, NUMERO_SECCION_COMUNICADO,
    PARTES_COMUNICADO, PREFIJO_PREGUNTA_FAQ, RANGO_PREGUNTAS_FAQ, SEPARADOR_LINEAS,
)
from prd_validador.dominio.markdown import (
    contar_palabras, error, es_subseccion, subsecciones_de_seccion, texto_de_vineta, vinetas,
)
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Modo, Regla, Seccion

PARTE_COMUNICADO, PARTE_FAQ_EXTERNA, PARTE_FAQ_INTERNA = PARTES_COMUNICADO
MINIMO_PREGUNTAS, MAXIMO_PREGUNTAS = RANGO_PREGUNTAS_FAQ


def _parte(doc: Documento, nombre: str) -> Optional[Seccion]:
    partes = subsecciones_de_seccion(doc, NUMERO_SECCION_COMUNICADO) or ()
    return next((parte for parte in partes if es_subseccion(parte, nombre)), None)


def _preguntas(parte: Seccion) -> int:
    """Una pregunta es una viñeta que empieza por `**¿`."""
    return sum(1 for vineta in vinetas(parte.cuerpo) if texto_de_vineta(vineta).startswith(PREFIJO_PREGUNTA_FAQ))


def regla_partes_completas(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    seccion = doc.secciones.get(NUMERO_SECCION_COMUNICADO)
    if seccion is None:
        return ()
    return tuple(
        error(CPR_01, seccion.linea, parte=nombre)
        for nombre in PARTES_COMUNICADO
        if _parte(doc, nombre) is None
    )


def regla_largo_del_comunicado(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    parte = _parte(doc, PARTE_COMUNICADO)
    if parte is None:
        return ()
    palabras = contar_palabras(SEPARADOR_LINEAS.join(linea.texto for linea in parte.cuerpo))
    if palabras <= MAX_PALABRAS_COMUNICADO:
        return ()
    return (error(CPR_02, parte.linea, palabras=palabras, maximo=MAX_PALABRAS_COMUNICADO),)


def _fuera_de_rango(cantidad: int) -> bool:
    return not MINIMO_PREGUNTAS <= cantidad <= MAXIMO_PREGUNTAS


def regla_preguntas_de_las_faq(doc: Documento, modo: Modo) -> Iterable[ErrorValidacion]:
    existentes = tuple(
        (nombre, parte)
        for nombre, parte in ((nombre, _parte(doc, nombre)) for nombre in (PARTE_FAQ_EXTERNA, PARTE_FAQ_INTERNA))
        if parte is not None
    )
    conteos = tuple((nombre, parte, _preguntas(parte)) for nombre, parte in existentes)
    return tuple(
        error(CPR_03, parte.linea, faq=nombre, cantidad=cantidad)
        for nombre, parte, cantidad in conteos
        if _fuera_de_rango(cantidad)
    )


REGLAS_COMUNICADO: Tuple[Regla, ...] = (
    regla_partes_completas,
    regla_largo_del_comunicado,
    regla_preguntas_de_las_faq,
)

"""Genera tokens.css desde DESIGN.md: un bloque :root con una variable por token."""
from __future__ import annotations

from typing import FrozenSet, Tuple

from ux_validador.constantes import (
    CIERRE_BLOQUE_CSS, FORMATO_APERTURA_BLOQUE, FORMATO_VARIABLE_CSS, FRAGMENTOS_PELIGROSOS_EN_VALOR, GRUPO_COLORS,
    INDENTACION_CSS, SELECTOR_RAIZ, SEPARADOR_LF, SUFIJO_ESPACIADO, SUFIJO_INTERLINEADO, SUFIJO_TAMANO,
)
from ux_validador.dominio.tipos import Diseno, EscalaTipografica, Token

Declaracion = Tuple[int, str, str]


def es_valor_peligroso(valor: str) -> bool:
    """Un valor con estos fragmentos podría salirse de su declaración CSS o cargar un recurso."""
    en_minusculas = valor.lower()
    return any(fragmento in en_minusculas for fragmento in FRAGMENTOS_PELIGROSOS_EN_VALOR)


def generar_tokens_css(diseno: Diseno) -> str:
    seguras = (d for d in _declaraciones(diseno) if not es_valor_peligroso(d[2]))
    declaraciones = sorted(seguras, key=lambda declaracion: declaracion[0])
    lineas = [
        FORMATO_VARIABLE_CSS.format(sangria=INDENTACION_CSS, variable=variable, valor=valor)
        for _, variable, valor in declaraciones
    ]
    apertura = FORMATO_APERTURA_BLOQUE.format(selector=SELECTOR_RAIZ)
    return SEPARADOR_LF.join((apertura, *lineas, CIERRE_BLOQUE_CSS)) + SEPARADOR_LF


def colores_de_tokens(diseno: Diseno) -> FrozenSet[str]:
    return frozenset(token.valor.strip().lower() for token in diseno.tokens.get(GRUPO_COLORS, ()))


def _declaraciones(diseno: Diseno) -> Tuple[Declaracion, ...]:
    de_tokens = tuple(_de_token(token) for tokens in diseno.tokens.values() for token in tokens)
    de_escala = tuple(d for fila in diseno.escala for d in _de_escala(fila))
    return de_tokens + de_escala


def _de_token(token: Token) -> Declaracion:
    return token.linea, token.variable, token.valor


def _de_escala(fila: EscalaTipografica) -> Tuple[Declaracion, ...]:
    return (
        (fila.linea, fila.variable + SUFIJO_TAMANO, fila.tamano),
        (fila.linea, fila.variable + SUFIJO_INTERLINEADO, fila.interlineado),
        (fila.linea, fila.variable + SUFIJO_ESPACIADO, fila.espaciado),
    )

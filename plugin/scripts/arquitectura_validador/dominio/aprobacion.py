"""El sí de la usuaria a la arquitectura completa, guardado en `## Respuestas` de entrada.md."""
from __future__ import annotations

import re
from typing import Optional

from arquitectura_validador.constantes import (
    PATRON_ENTRE_APUNTES, PATRON_PALABRA_DE_RESPUESTA, PATRON_PREGUNTA_FINAL, PATRON_SI, SECCION_RESPUESTAS,
)
from arquitectura_validador.dominio.lectura import seccion_de, sin_enfasis
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA, SEPARADOR_LINEAS
from ux_validador.constantes import ESPACIO


def aprobo_todo(entrada: Optional[DocumentoArq]) -> bool:
    """Vale la última respuesta. La pregunta sin "completa" solo cuenta si nunca se hizo la completa."""
    seccion = seccion_de(entrada, SECCION_RESPUESTAS) if entrada else None
    texto = SEPARADOR_LINEAS.join(linea.texto.rstrip() for linea in seccion.cuerpo) if seccion else CADENA_VACIA
    apuntes = tuple(map(sin_enfasis, re.split(PATRON_ENTRE_APUNTES, texto)))
    preguntas = tuple(filter(None, (re.match(PATRON_PREGUNTA_FINAL, apunte) for apunte in apuntes)))
    completas = tuple(pregunta for pregunta in preguntas if pregunta.group("completa"))
    return any(_es_un_si(pregunta.string[pregunta.end():]) for pregunta in (completas or preguntas)[-1:])


def _es_un_si(respuesta: str) -> bool:
    palabras = ESPACIO.join(re.findall(PATRON_PALABRA_DE_RESPUESTA, respuesta.casefold()))
    return re.fullmatch(PATRON_SI, palabras) is not None

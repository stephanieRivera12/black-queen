"""El sí de la usuaria a la arquitectura completa, guardado en `## Respuestas` de entrada.md."""
from __future__ import annotations

import re
from typing import Iterator, Optional, Sequence

from arquitectura_validador.constantes import (
    PATRON_NO_INOFENSIVO, PATRON_PREGUNTA_FINAL, PATRON_RESERVA, PATRON_RESPUESTA_EN_OTRA_LINEA, PATRON_SI,
    PATRON_SIN_SANGRIA, PATRON_TITULO_O_VINETA, SECCION_RESPUESTAS,
)
from arquitectura_validador.dominio.lectura import seccion_de, sin_enfasis
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA, SEPARADOR_LINEAS
from prd_validador.dominio.tipos import Linea


def aprobo_todo(entrada: Optional[DocumentoArq]) -> bool:
    """Vale la última respuesta. Ante la duda es que no: un sí de más aprobaría sin ella."""
    seccion = seccion_de(entrada, SECCION_RESPUESTAS) if entrada else None
    respuestas = tuple(filter(None, map(_respuesta, _apuntes(seccion.cuerpo if seccion else ()))))
    return bool(respuestas) and _es_un_si(respuestas[-1])


def _apuntes(cuerpo: Sequence[Linea]) -> Iterator[str]:
    """Cada viñeta, fila o párrafo de la sección, con sus líneas sangradas."""
    apunte, tras_blanco = [], True
    for texto in (linea.texto for linea in cuerpo):
        empieza = re.match(PATRON_TITULO_O_VINETA, texto) or (tras_blanco and re.match(PATRON_SIN_SANGRIA, texto))
        if empieza and apunte:
            yield SEPARADOR_LINEAS.join(apunte)
            apunte = []
        apunte.append(texto)
        tras_blanco = not texto.strip()
    yield SEPARADOR_LINEAS.join(apunte)


def _respuesta(apunte: str) -> Optional[str]:
    """Lo que sigue a la pregunta, con la excepción que ella misma nombre; None si es otra pregunta."""
    texto = sin_enfasis(apunte)
    pregunta = re.search(PATRON_PREGUNTA_FINAL, texto)
    if pregunta is None:
        return None
    respuesta = texto[pregunta.end():]
    # Sin sangría puede ser otro apunte: no se toma como su respuesta.
    if re.match(PATRON_RESPUESTA_EN_OTRA_LINEA, respuesta):
        respuesta = CADENA_VACIA
    return f"{pregunta.group('alcance') or CADENA_VACIA} {respuesta}"


def _es_un_si(respuesta: str) -> bool:
    """Dice que sí y no lleva ninguna reserva, condición ni pregunta."""
    sin_inofensivos = re.sub(PATRON_NO_INOFENSIVO, CADENA_VACIA, respuesta)
    return re.search(PATRON_RESERVA, sin_inofensivos) is None and re.search(PATRON_SI, sin_inofensivos) is not None

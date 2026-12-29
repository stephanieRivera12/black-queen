"""Qué se hace cuando algo falla: recuperación, versión mala, avisos e incidente (AQR-10).

Si el plan se puede cumplir, lo juzga el revisor."""
from __future__ import annotations

import re
from datetime import timedelta
from typing import Iterator, Mapping, Match, Optional, Tuple

from arquitectura_validador.constantes import (
    AQR_10, ARREGLO_AVISO_A_MEDIAS, ARREGLO_COPIAS_INSUFICIENTES, ARREGLO_FRECUENCIA, ARREGLO_PLAZO,
    ARREGLO_TEMA_DE_OPERACION, COLUMNA_REGLA, COMA_DECIMAL, ETIQUETAS_DE_OPERACION, ETIQUETA_CAIDO, ETIQUETA_COPIAS,
    ETIQUETA_HACE, ETIQUETA_PERDIDA, ETIQUETA_RECIBE, MOTIVO_AVISO_A_MEDIAS, MOTIVO_COPIAS_INSUFICIENTES,
    MOTIVO_FRECUENCIA, MOTIVO_PLAZO, MOTIVO_SIN_ETIQUETA, PATRON_ETIQUETA_DE_OPERACION, PATRON_FRECUENCIA,
    PATRON_PLAZO, PATRON_RAZON_NO_APLICA, PUNTO_DECIMAL, SECCION_OPERACION, SEGUNDOS_POR_UNIDAD, SEPARADOR_NOMBRES,
    TEMA_AVISOS, TEMA_RECUPERACION,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo
from arquitectura_validador.dominio.lectura import sin_enfasis
from arquitectura_validador.dominio.partes import decide, esta_pendiente
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos
from arquitectura_validador.dominio.reglas.secciones import (
    Temas, defectos_de_temas, errores_de, leer_tabla, reglas_por_tema,
)
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion
from ux_validador.dominio.errores import citar

# Lo que dice una regla tras cada una de sus etiquetas.
_Respuestas = Mapping[str, Tuple[str, ...]]


def _arreglo(etiquetas: Tuple[str, ...]) -> str:
    return ARREGLO_TEMA_DE_OPERACION.format(etiquetas=SEPARADOR_NOMBRES.join(f"\"{e}:\"" for e in etiquetas))


_TEMAS = Temas(SECCION_OPERACION, tuple((tema, _arreglo(propias)) for tema, propias in ETIQUETAS_DE_OPERACION.items()))


def reglas_operacion(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    rfc = documentos.rfc
    if rfc is None:
        return ()
    return errores_de(rfc, AQR_10, (*defectos_de_temas(rfc, _TEMAS), *_defectos_de_respuestas(rfc)))


def _defectos_de_respuestas(rfc: DocumentoArq) -> Iterator[Hallazgo]:
    """De un tema ausente o sin decidir ya se informó."""
    tabla = leer_tabla(rfc, _TEMAS.forma)
    filas = reglas_por_tema(tabla) if tabla else {}
    for tema in ETIQUETAS_DE_OPERACION:
        fila = filas.get(normalizar_comparacion(tema))
        if fila and decide(fila.celdas[COLUMNA_REGLA]) and not esta_pendiente(fila):
            yield from _defectos_de_tema(tema, fila)


def _defectos_de_tema(tema: str, fila: FilaTabla) -> Iterator[Hallazgo]:
    regla, etiquetas = sin_enfasis(fila.celdas[COLUMNA_REGLA]), ETIQUETAS_DE_OPERACION[tema]
    if tema != TEMA_RECUPERACION and _no_aplica(regla):
        return
    respuestas = _respuestas(regla, etiquetas)
    ausentes = tuple(e for e in etiquetas if not respuestas[e] or not all(map(decide, respuestas[e])))
    yield from (
        (fila.linea, MOTIVO_SIN_ETIQUETA.format(tema=tema, etiqueta=etiqueta), _arreglo(etiquetas))
        for etiqueta in ausentes
    )
    if ausentes:
        return
    comprobar = _COMPROBACIONES.get(tema)
    if comprobar:
        yield from ((fila.linea, motivo, arreglo) for motivo, arreglo in comprobar(respuestas))


def _no_aplica(texto: str) -> bool:
    razon = re.match(PATRON_RAZON_NO_APLICA, texto.strip())
    return razon is not None and decide(razon.group(1))


def _respuestas(regla: str, etiquetas: Tuple[str, ...]) -> _Respuestas:
    patron = PATRON_ETIQUETA_DE_OPERACION.format(etiquetas="|".join(etiquetas))
    _, *trozos = re.split(patron, regla)
    dichas = tuple(zip(map(normalizar_comparacion, trozos[::2]), trozos[1::2]))
    return {e: tuple(texto for dicha, texto in dichas if dicha == normalizar_comparacion(e)) for e in etiquetas}


def _defectos_de_avisos(respuestas: _Respuestas) -> Iterator[Tuple[str, str]]:
    recibe, hace = len(respuestas[ETIQUETA_RECIBE]), len(respuestas[ETIQUETA_HACE])
    if recibe != hace:
        yield MOTIVO_AVISO_A_MEDIAS.format(recibe=recibe, hace=hace), ARREGLO_AVISO_A_MEDIAS


def _defectos_de_recuperacion(respuestas: _Respuestas) -> Iterator[Tuple[str, str]]:
    (caido, *_), (perdida, *_), (copias, *_) = (
        respuestas[etiqueta] for etiqueta in (ETIQUETA_CAIDO, ETIQUETA_PERDIDA, ETIQUETA_COPIAS)
    )
    plazo_caido, aceptada = re.match(PATRON_PLAZO, caido), re.match(PATRON_PLAZO, perdida)
    if plazo_caido is None or not _duracion(plazo_caido):
        yield _mal_plazo(ETIQUETA_CAIDO, caido)
    if aceptada is None:
        yield _mal_plazo(ETIQUETA_PERDIDA, perdida)
    if not _no_aplica(copias):
        yield from _defectos_de_copias(copias, aceptada)


def _mal_plazo(etiqueta: str, valor: str) -> Tuple[str, str]:
    return MOTIVO_PLAZO.format(etiqueta=etiqueta, valor=citar(valor)), ARREGLO_PLAZO.format(etiqueta=etiqueta)


def _defectos_de_copias(copias: str, aceptada: Optional[Match[str]]) -> Iterator[Tuple[str, str]]:
    frecuencia = re.match(PATRON_FRECUENCIA, copias)
    if frecuencia is None or not _duracion(frecuencia):
        yield MOTIVO_FRECUENCIA.format(valor=citar(copias)), ARREGLO_FRECUENCIA
    elif aceptada and _duracion(frecuencia) > _duracion(aceptada):
        motivo = MOTIVO_COPIAS_INSUFICIENTES.format(copias=_como_se_lee(frecuencia), perdida=_como_se_lee(aceptada))
        yield motivo, ARREGLO_COPIAS_INSUFICIENTES


def _duracion(tiempo: Match[str]) -> timedelta:
    cantidad = float(tiempo["cantidad"].replace(COMA_DECIMAL, PUNTO_DECIMAL))
    # `timedelta` redondea: 1,1 horas y 66 minutos son lo mismo.
    return timedelta(seconds=cantidad * SEGUNDOS_POR_UNIDAD[tiempo["unidad"][0].lower()])


def _como_se_lee(tiempo: Match[str]) -> str:
    return f"{tiempo['cantidad']} {tiempo['unidad']}"


_COMPROBACIONES = {TEMA_RECUPERACION: _defectos_de_recuperacion, TEMA_AVISOS: _defectos_de_avisos}

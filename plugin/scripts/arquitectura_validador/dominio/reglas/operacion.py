"""Qué se hace cuando algo falla: recuperación, versión mala, avisos e incidente (AQR-10).

Si el plan se puede cumplir, lo juzga el revisor."""
from __future__ import annotations

import re
from datetime import timedelta
from typing import Iterator, Mapping, Match, Optional, Tuple

from arquitectura_validador.constantes import (
    AQR_10, ARREGLOS_DE_META_REPETIDA, ARREGLOS_DE_OPERACION, ARREGLO_AVISO_A_MEDIAS, ARREGLO_COPIAS_INSUFICIENTES,
    ARREGLO_FRECUENCIA, ARREGLO_PERDIDA_SIN_COPIAS, ARREGLO_PLAZO, ARREGLO_PLAZO_PERDIDA, CANTIDAD_SIN_DECIR,
    COLUMNA_REGLA, COMA_DECIMAL, ETIQUETAS_DE_OPERACION, ETIQUETA_CAIDO, ETIQUETA_COPIAS, ETIQUETA_HACE,
    ETIQUETA_PERDIDA, ETIQUETA_RECIBE, MOTIVO_AVISO_A_MEDIAS, MOTIVO_COPIAS_INSUFICIENTES, MOTIVO_FRECUENCIA,
    MOTIVO_META_REPETIDA, MOTIVO_PERDIDA_SIN_COPIAS, MOTIVO_PLAZO, MOTIVO_SIN_ETIQUETA, PATRON_COPIA_CONTINUA,
    PATRON_ETIQUETA_DE_OPERACION, PATRON_FRECUENCIA, PATRON_PLAZO, PATRON_RAZON_NO_APLICA, PUNTO_DECIMAL,
    SECCION_OPERACION, SEGUNDOS_POR_UNIDAD, TEMA_AVISOS, TEMA_RECUPERACION,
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

_TEMAS = Temas(SECCION_OPERACION, tuple(ARREGLOS_DE_OPERACION.items()))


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
        (fila.linea, MOTIVO_SIN_ETIQUETA.format(tema=tema, etiqueta=etiqueta), ARREGLOS_DE_OPERACION[tema])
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
    repetidas = tuple(etiqueta for etiqueta, dichas in respuestas.items() if len(dichas) > 1)
    if repetidas:
        yield from ((MOTIVO_META_REPETIDA.format(etiqueta=e), ARREGLOS_DE_META_REPETIDA[e]) for e in repetidas)
        return
    (caido,), (perdida,), (copias,) = (
        respuestas[etiqueta] for etiqueta in (ETIQUETA_CAIDO, ETIQUETA_PERDIDA, ETIQUETA_COPIAS)
    )
    yield from _defectos_de_caida(caido)
    yield from _defectos_de_perdida(perdida, copias)


def _defectos_de_caida(caido: str) -> Iterator[Tuple[str, str]]:
    plazo = re.match(PATRON_PLAZO, caido)
    if plazo is None or not _duracion(plazo):
        motivo = MOTIVO_PLAZO.format(etiqueta=ETIQUETA_CAIDO, valor=citar(caido))
        yield motivo, ARREGLO_PLAZO.format(etiqueta=ETIQUETA_CAIDO)


def _defectos_de_perdida(perdida: str, copias: str) -> Iterator[Tuple[str, str]]:
    sin_copias = _no_aplica(copias)
    if _no_aplica(perdida):
        if not sin_copias:
            yield MOTIVO_PERDIDA_SIN_COPIAS, ARREGLO_PERDIDA_SIN_COPIAS
        return
    aceptada = re.match(PATRON_PLAZO, perdida)
    if aceptada is None:
        motivo = MOTIVO_PLAZO.format(etiqueta=ETIQUETA_PERDIDA, valor=citar(perdida))
        yield motivo, ARREGLO_PLAZO_PERDIDA.format(etiqueta=ETIQUETA_PERDIDA)
    if not sin_copias and not re.match(PATRON_COPIA_CONTINUA, copias):
        yield from _defectos_de_copias(copias, aceptada)


def _defectos_de_copias(copias: str, aceptada: Optional[Match[str]]) -> Iterator[Tuple[str, str]]:
    frecuencia = re.match(PATRON_FRECUENCIA, copias)
    if frecuencia is None or not _duracion(frecuencia):
        yield MOTIVO_FRECUENCIA.format(valor=citar(copias)), ARREGLO_FRECUENCIA
    elif aceptada and _duracion(frecuencia) > _duracion(aceptada):
        motivo = MOTIVO_COPIAS_INSUFICIENTES.format(copias=_como_se_lee(frecuencia), perdida=_como_se_lee(aceptada))
        yield motivo, ARREGLO_COPIAS_INSUFICIENTES


def _duracion(tiempo: Match[str]) -> timedelta:
    cantidad = float(_cantidad(tiempo).replace(COMA_DECIMAL, PUNTO_DECIMAL))
    unidad = tiempo["unidad"].lower()
    segundos = next(valor for inicio, valor in SEGUNDOS_POR_UNIDAD.items() if unidad.startswith(inicio))
    # `timedelta` redondea: 1,1 horas y 66 minutos son lo mismo.
    return timedelta(seconds=cantidad * segundos)


def _cantidad(tiempo: Match[str]) -> str:
    return tiempo["cantidad"] or CANTIDAD_SIN_DECIR


def _como_se_lee(tiempo: Match[str]) -> str:
    return f"{_cantidad(tiempo)} {tiempo['unidad']}"


_COMPROBACIONES = {TEMA_RECUPERACION: _defectos_de_recuperacion, TEMA_AVISOS: _defectos_de_avisos}

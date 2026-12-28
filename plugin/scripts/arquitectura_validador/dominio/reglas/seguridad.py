"""Reglas de seguridad.md: los 20 riesgos de OWASP y los controles que siempre se deciden (AQR-07).

Si el control sirve para ese riesgo, lo juzga el revisor."""
from __future__ import annotations

import re
from collections import Counter
from typing import Iterator, Tuple

from arquitectura_validador.constantes import (
    AQR_07, ARREGLO_RIESGOS_AUSENTES, ARREGLO_RIESGO_APLICA, ARREGLO_RIESGO_INEXISTENTE, ARREGLO_RIESGO_REPETIDO,
    ARREGLO_RIESGO_SIN_CONTROL, ARREGLO_RIESGO_SIN_RAZON, ARREGLO_TEMA, COLUMNAS_RIESGOS, COLUMNA_APLICA,
    COLUMNA_CONTROL, COLUMNA_POR_QUE, COLUMNA_RIESGO, FORMATO_RIESGO, MOTIVO_RIESGOS_AUSENTES, MOTIVO_RIESGO_APLICA,
    MOTIVO_RIESGO_INEXISTENTE, MOTIVO_RIESGO_REPETIDO, MOTIVO_RIESGO_SIN_DECIDIR, PATRON_APLICA, PATRON_APLICA_O_NO,
    PATRON_ID_RIESGO, PATRON_SIN_CONTROL, RIESGOS_OWASP, SECCION_CONTROLES, SECCION_RIESGOS, SEPARADOR_NOMBRES,
    SIEMPRE_HAY_RIESGOS, TEMAS_DE_CONTROLES,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo
from arquitectura_validador.dominio.partes import decide, esta_pendiente, limpia
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos
from arquitectura_validador.dominio.reglas.secciones import (
    Forma, TablaLeida, Temas, defectos_de_temas, errores_de, leer_tabla,
)
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.dominio.markdown import FilaTabla
from ux_validador.dominio.errores import citar

_FORMA_RIESGOS = Forma(SECCION_RIESGOS, COLUMNAS_RIESGOS, SIEMPRE_HAY_RIESGOS)
_TEMAS = Temas(SECCION_CONTROLES, tuple((tema, ARREGLO_TEMA) for tema in TEMAS_DE_CONTROLES))


def reglas_seguridad(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    seguridad = documentos.seguridad
    if seguridad is None:
        return ()
    return errores_de(seguridad, AQR_07, (*_defectos_de_riesgos(seguridad), *defectos_de_temas(seguridad, _TEMAS)))


def _defectos_de_riesgos(seguridad: DocumentoArq) -> Iterator[Hallazgo]:
    tabla = leer_tabla(seguridad, _FORMA_RIESGOS)
    if tabla is None:
        return
    yield from tabla.defectos
    if tabla.filas:
        yield from _defectos_de_ids(tabla)
        yield from (h for fila in tabla.filas if not esta_pendiente(fila) for h in _defectos_de_fila(fila))


def _defectos_de_ids(tabla: TablaLeida) -> Iterator[Hallazgo]:
    nombrados = tuple(
        (identificador, fila.linea)
        for fila in tabla.filas for identificador in re.findall(PATRON_ID_RIESGO, fila.celdas[COLUMNA_RIESGO])
    )
    veces, lineas = Counter(identificador for identificador, _ in nombrados), dict(nombrados)
    for identificador, linea in lineas.items():
        if identificador not in RIESGOS_OWASP:
            yield linea, MOTIVO_RIESGO_INEXISTENTE.format(id=identificador), ARREGLO_RIESGO_INEXISTENTE
        elif veces[identificador] > 1:
            yield linea, MOTIVO_RIESGO_REPETIDO.format(id=identificador), ARREGLO_RIESGO_REPETIDO
    ausentes = SEPARADOR_NOMBRES.join(
        FORMATO_RIESGO.format(id=identificador, nombre=nombre)
        for identificador, nombre in RIESGOS_OWASP.items() if identificador not in veces
    )
    if ausentes:
        yield tabla.linea, MOTIVO_RIESGOS_AUSENTES.format(riesgos=ausentes), ARREGLO_RIESGOS_AUSENTES


def _defectos_de_fila(fila: FilaTabla) -> Iterator[Hallazgo]:
    aplica = limpia(fila.celdas[COLUMNA_APLICA])
    if re.fullmatch(PATRON_APLICA_O_NO, aplica) is None:
        yield fila.linea, MOTIVO_RIESGO_APLICA.format(valor=citar(aplica)), ARREGLO_RIESGO_APLICA
    if not decide(fila.celdas[COLUMNA_POR_QUE]):
        yield fila.linea, MOTIVO_RIESGO_SIN_DECIDIR.format(columna=COLUMNA_POR_QUE), ARREGLO_RIESGO_SIN_RAZON
    if re.fullmatch(PATRON_APLICA, aplica) and not _controla(fila.celdas[COLUMNA_CONTROL]):
        yield fila.linea, MOTIVO_RIESGO_SIN_DECIDIR.format(columna=COLUMNA_CONTROL), ARREGLO_RIESGO_SIN_CONTROL


def _controla(celda: str) -> bool:
    return decide(celda) and re.match(PATRON_SIN_CONTROL, limpia(celda)) is None

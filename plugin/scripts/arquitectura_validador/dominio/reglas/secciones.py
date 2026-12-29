"""Lo que comparten las secciones que se deciden con una tabla: su forma y sus temas."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Iterator, Mapping, Optional, Tuple

from arquitectura_validador.constantes import (
    ARREGLO_COLUMNAS, ARREGLO_NO_APLICA_EXIGIDA, ARREGLO_NO_APLICA_Y_TABLA, ARREGLO_PARTE, ARREGLO_TABLA_SIN_FILAS,
    ARREGLO_TEMA_REPETIDO, COLUMNAS_LISTAS, COLUMNAS_REGLAS, COLUMNA_REGLA, COLUMNA_TEMA,
    DECIDE_ARQUITECTO, FUENTES_DE_SECCION, MOTIVO_COLUMNAS,
    MOTIVO_NO_APLICA_EXIGIDA, MOTIVO_NO_APLICA_Y_TABLA, MOTIVO_PARTE_SIN_DECIDIR, MOTIVO_PARTE_SIN_FILAS,
    MOTIVO_SIN_PARTE, MOTIVO_TEMA, MOTIVO_TEMA_REPETIDO, SECCION_LISTAS, SEPARADOR_COLUMNAS,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import seccion_de
from arquitectura_validador.dominio.partes import Parte, decide, leer_parte, limpia
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion


@dataclass(frozen=True)
class Forma:
    """Cómo se escribe una parte y dónde se avisa si falta."""
    titulo: str
    columnas: Tuple[str, ...]
    # Por qué "No aplica" no puede ser cierto; vacío si puede serlo.
    exigida_por: str = CADENA_VACIA

    @property
    def fuente(self) -> str:
        """Quién sabe lo que falta."""
        return FUENTES_DE_SECCION.get(self.titulo, DECIDE_ARQUITECTO)


_FORMA_LISTAS = Forma(SECCION_LISTAS, COLUMNAS_LISTAS)


@dataclass(frozen=True)
class TablaLeida:
    """Las filas de una sección bien escrita; con defectos de forma no hay filas que juzgar."""
    linea: int
    filas: Tuple[FilaTabla, ...] = ()
    defectos: Tuple[Hallazgo, ...] = ()
    # Todavía no se sabe qué dirá: tiene defectos de forma o una duda marcada.
    abierta: bool = False


def errores_de(documento: DocumentoArq, codigo: str, hallazgos: Iterable[Hallazgo]) -> Tuple[ErrorArq, ...]:
    return tuple(
        error_arq(documento.ruta, codigo, linea, motivo=motivo, arreglo=arreglo) for linea, motivo, arreglo in hallazgos
    )


def leer_tabla(documento: DocumentoArq, forma: Forma) -> Optional[TablaLeida]:
    """None si la sección no está: de eso informa `exigencias`."""
    seccion = seccion_de(documento, forma.titulo)
    if seccion is None:
        return None
    parte = leer_parte(seccion.linea, seccion.cuerpo)
    defectos = tuple(defectos_de_forma(parte, forma))
    filas = () if defectos else tuple(parte.filas(forma.columnas))
    return TablaLeida(seccion.linea, filas, defectos, abierta=bool(defectos) or parte.pendiente)


def tabla_de_listas(ficha: DocumentoArq) -> Optional[TablaLeida]:
    return leer_tabla(ficha, _FORMA_LISTAS)


def filas_de_listas(ficha: DocumentoArq) -> Tuple[FilaTabla, ...]:
    tabla = tabla_de_listas(ficha)
    return tabla.filas if tabla else ()


def sin_parte(linea: int, seccion: str, forma: Forma) -> Hallazgo:
    motivo = MOTIVO_SIN_PARTE.format(seccion=seccion, parte=forma.titulo)
    return linea, motivo, ARREGLO_PARTE.format(columnas=SEPARADOR_COLUMNAS.join(forma.columnas), fuente=forma.fuente)


def defectos_de_forma(parte: Parte, forma: Forma) -> Iterator[Hallazgo]:
    columnas = SEPARADOR_COLUMNAS.join(forma.columnas)
    if parte.no_aplica and parte.tablas:
        yield parte.linea, MOTIVO_NO_APLICA_Y_TABLA.format(parte=forma.titulo), ARREGLO_NO_APLICA_Y_TABLA
    elif parte.no_aplica and forma.exigida_por:
        motivo = MOTIVO_NO_APLICA_EXIGIDA.format(parte=forma.titulo, porque=forma.exigida_por)
        yield parte.linea, motivo, ARREGLO_NO_APLICA_EXIGIDA.format(columnas=columnas)
    elif parte.no_aplica or parte.pendiente:
        return
    elif not parte.tablas:
        motivo = MOTIVO_PARTE_SIN_DECIDIR.format(parte=forma.titulo)
        yield parte.linea, motivo, ARREGLO_PARTE.format(columnas=columnas, fuente=forma.fuente)
    elif any(tabla.encabezados != forma.columnas for tabla in parte.tablas):
        yield parte.linea, MOTIVO_COLUMNAS.format(parte=forma.titulo), ARREGLO_COLUMNAS.format(columnas=columnas)
    elif not any(parte.filas(forma.columnas)):
        yield parte.linea, MOTIVO_PARTE_SIN_FILAS.format(parte=forma.titulo), ARREGLO_TABLA_SIN_FILAS


@dataclass(frozen=True)
class Temas:
    """Los temas que una sección `Tema | Regla` debe responder, cada uno con su arreglo."""
    seccion: str
    arreglos: Tuple[Tuple[str, str], ...]
    exigida_por: str = CADENA_VACIA
    # Solo donde ya se aprobaron documentos antes de rechazarlos: vale la última fila.
    admite_repetidos: bool = False

    @property
    def forma(self) -> Forma:
        return Forma(self.seccion, COLUMNAS_REGLAS, self.exigida_por)


def ids_nombrados(tabla: TablaLeida, columna: str, patron: str) -> Tuple[Mapping[str, int], Mapping[str, int]]:
    """Dónde aparece por última vez cada id de una columna, y cuántas veces."""
    nombrados = tuple(
        (identificador, fila.linea)
        for fila in tabla.filas for identificador in re.findall(patron, fila.celdas[columna])
    )
    return dict(nombrados), Counter(identificador for identificador, _ in nombrados)


def reglas_por_tema(tabla: TablaLeida) -> Mapping[str, FilaTabla]:
    return {_tema(fila): fila for fila in tabla.filas}


def _tema(fila: FilaTabla) -> str:
    return normalizar_comparacion(limpia(fila.celdas[COLUMNA_TEMA]))


def defectos_de_temas(documento: DocumentoArq, temas: Temas) -> Iterator[Hallazgo]:
    tabla = leer_tabla(documento, temas.forma)
    if tabla is None:
        return
    yield from tabla.defectos
    if not tabla.filas:
        return
    if not temas.admite_repetidos:
        yield from _temas_repetidos(tabla, temas)
    filas = reglas_por_tema(tabla)
    for tema, arreglo in temas.arreglos:
        fila = filas.get(normalizar_comparacion(tema))
        if fila is None or not decide(fila.celdas[COLUMNA_REGLA]):
            linea = fila.linea if fila else tabla.linea
            yield linea, MOTIVO_TEMA.format(seccion=temas.seccion, tema=tema), arreglo


def _temas_repetidos(tabla: TablaLeida, temas: Temas) -> Iterator[Hallazgo]:
    """Con dos filas no se sabe qué regla vale."""
    veces = Counter(map(_tema, tabla.filas))
    for tema, _ in temas.arreglos:
        clave = normalizar_comparacion(tema)
        if veces[clave] > 1:
            linea = reglas_por_tema(tabla)[clave].linea
            yield linea, MOTIVO_TEMA_REPETIDO.format(seccion=temas.seccion, tema=tema), ARREGLO_TEMA_REPETIDO

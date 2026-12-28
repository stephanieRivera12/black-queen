"""Lectura de una sección que se decide con tablas: sus partes, sus filas y si una celda decide algo."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterator, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    ADORNOS_DE_CELDA, APERTURA_COMENTARIO, PATRON_CANTIDAD, PATRON_RAZON_NO_APLICA, PATRON_SIN_DECIDIR,
)
from arquitectura_validador.dominio.lectura import sin_codigo_en_linea, sin_enfasis
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA, MARCA_POR_ACLARAR
from prd_validador.dominio.markdown import FilaTabla, Tabla, normalizar_comparacion, subsecciones, tablas
from prd_validador.dominio.tipos import Linea, Seccion


@dataclass(frozen=True)
class Parte:
    """Un tramo que debe llevar su tabla o decir por qué no aplica."""
    linea: int
    no_aplica: bool
    # Lleva una duda marcada en lugar de su tabla: la frena `--estricto`, no el borrador.
    pendiente: bool
    tablas: Tuple[Tabla, ...]

    def filas(self, columnas: Tuple[str, ...]) -> Iterator[FilaTabla]:
        return (fila for tabla in self.tablas if tabla.encabezados == columnas for fila in tabla.filas)


def leer_parte(linea: int, cuerpo: Sequence[Linea]) -> Parte:
    primera = next((renglon.texto.strip() for renglon in cuerpo if renglon.texto.strip()), CADENA_VACIA)
    razon = re.match(PATRON_RAZON_NO_APLICA, sin_enfasis(primera))
    propias = tablas(cuerpo)
    marcada = any(MARCA_POR_ACLARAR in renglon.texto for renglon in cuerpo)
    return Parte(linea, razon is not None and decide(razon.group(1)), marcada and not propias, propias)


def parte_de(seccion: Seccion, titulo: str) -> Optional[Parte]:
    """Si el subtítulo se repite, cuenta todo lo que hay bajo cada uno."""
    buscado = normalizar_comparacion(titulo)
    propias = tuple(s for s in subsecciones(seccion) if normalizar_comparacion(s.titulo) == buscado)
    if not propias:
        return None
    return leer_parte(propias[0].linea, tuple(linea for propia in propias for linea in propia.cuerpo))


def esta_pendiente(fila: FilaTabla) -> bool:
    return any(MARCA_POR_ACLARAR in celda for celda in fila.celdas.values())


def limpia(celda: str) -> str:
    """Sin negrita ni comillas de código alrededor."""
    return celda.strip(ADORNOS_DE_CELDA)


def numero_de(celda: str) -> Optional[int]:
    return int(celda) if re.fullmatch(PATRON_CANTIDAD, celda) else None


def decide(texto: str) -> bool:
    """Dice algo: ni vacío, ni "por definir", ni la plantilla sin rellenar."""
    return re.match(PATRON_SIN_DECIDIR, sin_enfasis(texto).strip()) is None


def linea_de_comentario_abierto(documento: DocumentoArq) -> Optional[int]:
    """Donde empieza un comentario sin cerrar: GitHub no muestra nada de lo que sigue."""
    # Los comentarios cerrados ya no están en `visibles`.
    return next(
        (linea.numero for linea in sin_codigo_en_linea(documento.visibles) if APERTURA_COMENTARIO in linea.texto), None
    )

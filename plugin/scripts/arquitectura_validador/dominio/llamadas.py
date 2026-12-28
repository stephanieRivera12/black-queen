"""Lectura de la sección Llamadas: lo que cada pantalla le pide al servidor."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple

from arquitectura_validador.constantes import (
    CAMPO_PANTALLAS, COLUMNA_CUALES, COLUMNA_DETALLE, COLUMNA_LLAMADAS, COLUMNA_MOMENTO, COLUMNA_PANTALLA,
    COLUMNAS_PANTALLAS, MOMENTO_ACTUAR, MOMENTOS, PARTE_PANTALLAS, PATRON_LLAMADA, SECCION_LLAMADAS, SEPARADOR_DE_ACCION,
)
from arquitectura_validador.dominio.lectura import lista_de, seccion_de, sin_enfasis
from arquitectura_validador.dominio.partes import esta_pendiente, limpia, parte_de
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion


@dataclass(frozen=True)
class LlamadasDePantalla:
    """Una fila de "Desde las pantallas"."""
    linea: int
    pantalla: str
    momento: str
    cantidad: str
    nombradas: Tuple[str, ...]
    detalle: str
    pendiente: bool

    @property
    def tipo(self) -> Optional[str]:
        """Uno de MOMENTOS; None si no lo es. Solo "al actuar" lleva detrás su acción."""
        base = self.momento.partition(SEPARADOR_DE_ACCION)[0].strip()
        tipo = base if base == MOMENTO_ACTUAR else self.momento
        return tipo if tipo in MOMENTOS else None


def llamadas_de_pantallas(ficha: DocumentoArq) -> Tuple[LlamadasDePantalla, ...]:
    seccion = seccion_de(ficha, SECCION_LLAMADAS)
    parte = parte_de(seccion, PARTE_PANTALLAS) if seccion else None
    return tuple(map(_leer_fila, parte.filas(COLUMNAS_PANTALLAS))) if parte else ()


def _leer_fila(fila: FilaTabla) -> LlamadasDePantalla:
    celdas = fila.celdas
    return LlamadasDePantalla(
        fila.linea, limpia(celdas[COLUMNA_PANTALLA]), normalizar_comparacion(limpia(celdas[COLUMNA_MOMENTO])),
        limpia(celdas[COLUMNA_LLAMADAS]), tuple(re.findall(PATRON_LLAMADA, celdas[COLUMNA_CUALES])),
        sin_enfasis(celdas[COLUMNA_DETALLE]), esta_pendiente(fila),
    )


def pantallas_de(ficha: DocumentoArq) -> Tuple[str, ...]:
    return lista_de(ficha.campos, CAMPO_PANTALLAS)

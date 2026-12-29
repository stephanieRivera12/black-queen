"""Quién depende directamente de una pieza, y qué piezas tocó el historial del PRD."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import FrozenSet, Sequence, Tuple

from arquitectura_validador.constantes import (
    ARCHIVOS_DE_BITACORA, ARCHIVO_FICHA, CAMPO_ENTIDADES, CARPETA_ADR, CARPETA_FICHAS, PATRON_CITA_AMPLIA,
    PATRON_VERSION_PRD,
)
from arquitectura_validador.dominio.citas import citas
from arquitectura_validador.dominio.enlaces import destino_en_la_carpeta, enlaces
from arquitectura_validador.dominio.lectura import id_de, lista_de
from arquitectura_validador.dominio.tipos import DocumentoArq, IdPieza
from prd_validador.constantes import (
    CADENA_VACIA, COLUMNA_HISTORIAL_VERSION, COLUMNAS_HISTORIAL, FORMA_UNICODE,
)
from prd_validador.dominio.markdown import FilaTabla
from prd_validador.dominio.reglas.historial import filas_del_historial
from prd_validador.dominio.tipos import Documento

_, _, _, _, _COLUMNA_IDS, _, _ = COLUMNAS_HISTORIAL


def afectados(objetivo: str, documentos: Sequence[DocumentoArq]) -> Tuple[Path, ...]:
    """Para un ID, quienes lo citan o enlazan; para una entidad, las fichas que la nombran."""
    buscado = _compuesto(objetivo)
    usa = _que_usan_el_id if re.fullmatch(PATRON_CITA_AMPLIA, buscado) else _que_nombran_la_entidad
    propios = (d for d in documentos if d.ruta.as_posix() not in ARCHIVOS_DE_BITACORA)
    return tuple(sorted(usa(IdPieza(buscado), tuple(propios)), key=Path.as_posix))


def ids_cambiados(prd: Documento, desde: int) -> FrozenSet[IdPieza]:
    """Los IDs que el historial nombra en versiones posteriores a `desde`."""
    return frozenset(
        IdPieza(identificador)
        for fila in filas_del_historial(prd)
        if _es_posterior(fila, desde)
        for identificador in re.findall(PATRON_CITA_AMPLIA, fila.celdas.get(_COLUMNA_IDS, CADENA_VACIA))
    )


def _es_posterior(fila: FilaTabla, desde: int) -> bool:
    version = fila.celdas.get(COLUMNA_HISTORIAL_VERSION, CADENA_VACIA)
    return re.match(PATRON_VERSION_PRD, version) is not None and int(version) > desde


def _que_usan_el_id(objetivo: IdPieza, documentos: Sequence[DocumentoArq]) -> Tuple[Path, ...]:
    definidoras = tuple(d for d in documentos if _define(d, objetivo))
    propias = frozenset(d.ruta for d in definidoras)
    destinos = frozenset(_compuesto(ruta.as_posix()) for d in definidoras for ruta in _como_se_enlaza(d))
    return tuple(
        d.ruta for d in documentos
        if d.ruta not in propias and (_cita(d, objetivo) or _enlaza(d, destinos))
    )


def _que_nombran_la_entidad(nombre: str, documentos: Sequence[DocumentoArq]) -> Tuple[Path, ...]:
    return tuple(
        d.ruta for d in documentos if _es_ficha(d) and nombre in lista_de(d.campos, CAMPO_ENTIDADES)
    )


def _define(documento: DocumentoArq, identificador: IdPieza) -> bool:
    es_pieza = documento.ruta.parts[0] == CARPETA_ADR or _es_ficha(documento)
    return es_pieza and id_de(documento) == identificador


def _es_ficha(documento: DocumentoArq) -> bool:
    return documento.ruta.parts[0] == CARPETA_FICHAS and documento.ruta.name == ARCHIVO_FICHA


def _cita(documento: DocumentoArq, identificador: IdPieza) -> bool:
    return any(citado == identificador for citado, _ in citas(documento, PATRON_CITA_AMPLIA))


def _como_se_enlaza(pieza: DocumentoArq) -> Tuple[Path, ...]:
    """Una ficha se enlaza también por su carpeta."""
    return (pieza.ruta, pieza.ruta.parent) if _es_ficha(pieza) else (pieza.ruta,)


def _enlaza(documento: DocumentoArq, destinos: FrozenSet[str]) -> bool:
    return any(_compuesto(destino_en_la_carpeta(documento, d)) in destinos for d, _ in enlaces(documento))


def _compuesto(texto: str) -> str:
    return unicodedata.normalize(FORMA_UNICODE, texto)

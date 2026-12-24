"""Los enlaces relativos de un documento y la regla de que lleven a algo (AQR-05)."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Callable, Iterator, Sequence, Tuple
from urllib.parse import unquote

from arquitectura_validador.constantes import (
    AQR_05, ARREGLO_ENLACE_FUERA, ARREGLO_ENLACE_ROTO, MOTIVO_ENLACE_FUERA, MOTIVO_ENLACE_ROTO,
    PATRON_ANCLA_Y_CONSULTA, PATRON_DESTINO, PATRON_DESTINO_EXTERNO, RAIZ_ARQUITECTURA,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import sin_codigo_en_linea
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA
from ux_validador.constantes import BARRA, SEGMENTO_PADRE, SEGMENTOS_NEUTROS
from ux_validador.dominio.reglas.entrada import sale_del_proyecto

# Recibe la ruta relativa a la carpeta de arquitectura.
Existe = Callable[[Path], bool]

# La carpeta dentro del proyecto, con un nombre cualquiera: solo cuenta su profundidad.
_CARPETA_TIPO = RAIZ_ARQUITECTURA / "nombre"


def enlaces(documento: DocumentoArq) -> Iterator[Tuple[str, int]]:
    """(destino tal como está escrito, línea) de cada enlace a un archivo."""
    for linea in sin_codigo_en_linea(documento.visibles):
        for hallado in re.finditer(PATRON_DESTINO, linea.texto):
            destino = hallado.group("angulos") or hallado.group("simple") or CADENA_VACIA
            if _ruta_escrita(destino) and not re.match(PATRON_DESTINO_EXTERNO, destino):
                yield destino, linea.numero


def destino_en_la_carpeta(documento: DocumentoArq, destino: str) -> str:
    """El destino relativo a la carpeta; empieza por `..` si sale de ella."""
    escrita = _ruta_escrita(destino)
    if escrita.startswith(BARRA):
        return escrita
    return _plegar((*documento.ruta.parent.parts, *escrita.split(BARRA)))


def _plegar(segmentos: Sequence[str]) -> str:
    """Resuelve `.` y `..` sin tocar el disco. Acumula en una lista: copiarla en cada paso sería cuadrático."""
    pila = []
    for segmento in segmentos:
        if segmento in SEGMENTOS_NEUTROS:
            continue
        if segmento == SEGMENTO_PADRE and pila and pila[-1] != SEGMENTO_PADRE:
            pila.pop()
        else:
            pila.append(segmento)
    return BARRA.join(pila)


def reglas_enlaces(documentos: Sequence[DocumentoArq], existe: Existe) -> Tuple[ErrorArq, ...]:
    return tuple(
        error_arq(documento.ruta, AQR_05, linea, motivo=motivo.format(destino=destino), arreglo=arreglo)
        for documento in documentos
        for destino, linea in dict.fromkeys(enlaces(documento))
        for motivo, arreglo in _defectos(destino_en_la_carpeta(documento, destino), existe)
    )


def _ruta_escrita(destino: str) -> str:
    """Sin ancla ni consulta y con los %20 decodificados."""
    return unquote(re.sub(PATRON_ANCLA_Y_CONSULTA, CADENA_VACIA, destino))


def _defectos(relativa: str, existe: Existe) -> Iterator[Tuple[str, str]]:
    """Lo que sale de la carpeta pero sigue en el proyecto no se mira."""
    if relativa.split(BARRA)[0] != SEGMENTO_PADRE and not relativa.startswith(BARRA):
        if not existe(Path(relativa)):
            yield MOTIVO_ENLACE_ROTO, ARREGLO_ENLACE_ROTO
    elif sale_del_proyecto((_CARPETA_TIPO / relativa).as_posix()):
        yield MOTIVO_ENLACE_FUERA, ARREGLO_ENLACE_FUERA

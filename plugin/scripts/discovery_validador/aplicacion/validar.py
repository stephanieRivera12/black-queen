from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from discovery_validador.aplicacion.puertos import Reloj
from discovery_validador.constantes import (
    ARREGLO_HALLAZGOS_ILEGIBLES, DSC_11, DSC_12, LINEA_DEL_ARCHIVO, SEPARADOR_COLUMNAS,
)
from discovery_validador.dominio.contexto import ContextoValidacion
from discovery_validador.dominio.errores import error_discovery
from discovery_validador.dominio.tipos import Investigador, RutaHallazgos, Terminos
from discovery_validador.dominio.validador import validar_hallazgos
from prd_validador.aplicacion.puertos import ArchivoIlegible, FuenteTexto
from prd_validador.constantes import SIN_MARCAS
from prd_validador.dominio.tipos import ErrorValidacion, Resultado


@dataclass(frozen=True)
class DependenciasValidacion:
    fuente_texto: FuenteTexto
    reloj: Reloj


def validar_archivo_hallazgos(
    ruta: RutaHallazgos, terminos: Terminos, dependencias: DependenciasValidacion
) -> Resultado:
    investigador = Investigador.desde_archivo(ruta.name)
    if investigador is None:
        return _fallo(_error_nombre_desconocido(ruta.name))
    try:
        texto = dependencias.fuente_texto.leer(ruta)
    except ArchivoIlegible as problema:
        return resultado_ilegible(ruta, problema)
    return validar_hallazgos(texto, ContextoValidacion(investigador, terminos, dependencias.reloj.hoy()))


def resultado_ilegible(ruta: Path, problema: ArchivoIlegible) -> Resultado:
    arreglo = problema.arreglo(ARREGLO_HALLAZGOS_ILEGIBLES)
    return _fallo(error_discovery(DSC_11, LINEA_DEL_ARCHIVO, ruta=ruta, motivo=problema.motivo, arreglo=arreglo))


def _error_nombre_desconocido(nombre: str) -> ErrorValidacion:
    validos = SEPARADOR_COLUMNAS.join(investigador.archivo for investigador in Investigador)
    return error_discovery(DSC_12, LINEA_DEL_ARCHIVO, nombre=nombre, validos=validos)


def _fallo(unico_error: ErrorValidacion) -> Resultado:
    return Resultado((unico_error,), SIN_MARCAS)

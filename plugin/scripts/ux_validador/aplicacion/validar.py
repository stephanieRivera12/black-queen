"""Caso de uso: valida una carpeta de UX completa a través de los puertos."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import chain
from pathlib import Path
from typing import Callable, Optional, Tuple

from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.constantes import SIN_MARCAS
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.tipos import Documento, ErrorValidacion, Resultado
from ux_validador.aplicacion.puertos import EscritorTokens, LectorCarpetaUx, LecturaUx
from ux_validador.constantes import (
    ARREGLO_ARCHIVO_ILEGIBLE, CARPETA_PROTOTIPO, LINEA_ARCHIVO, MOTIVO_ARCHIVO_ILEGIBLE, RUTA_CATALOGO, RUTA_DESIGN,
    RUTA_ENTRADA, RUTA_INDICE, RUTA_TOKENS, SIN_CONTEO, UXD_02, UXD_07, UXE_01, UXP_08,
)
from ux_validador.dominio.cobertura import Entrada, ids_disponibles, leer_entrada
from ux_validador.dominio.design import leer_diseno
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.html import Pagina, leer_pagina
from ux_validador.dominio.reglas.cobertura import ids_cubiertos, reglas_cobertura
from ux_validador.dominio.reglas.design import reglas_design
from ux_validador.dominio.reglas.entrada import reglas_entrada, sale_del_proyecto
from ux_validador.dominio.reglas.html import reglas_pagina
from ux_validador.dominio.tipos import CarpetaUx, FaseUx, TipoEntrada, TipoProyecto
from ux_validador.dominio.tokens_css import generar_tokens_css

LeerPrd = Callable[[str], Optional[str]]
Errores = Tuple[ErrorValidacion, ...]
Lectura = Tuple[Optional[str], Errores]


@dataclass(frozen=True)
class ResultadoUx(Resultado):
    """Un Resultado que además lleva lo que cuenta la línea de éxito."""
    pantallas: int = SIN_CONTEO
    cubiertos: int = SIN_CONTEO
    obligatorios: int = SIN_CONTEO


@dataclass(frozen=True)
class _LecturaEntrada:
    entrada: Optional[Entrada]
    prd: Optional[Documento]
    errores: Errores


@dataclass(frozen=True)
class _Cobertura:
    errores: Errores
    cubiertos: int = SIN_CONTEO
    obligatorios: int = SIN_CONTEO


def validar_carpeta(carpeta: CarpetaUx, lectura_ux: LecturaUx) -> ResultadoUx:
    lector = _lector_de_la_fase(lectura_ux)
    lectura = _leer_entrada(lector, lectura_ux.leer_prd)
    paginas, errores_de_lectura = _leer_paginas(carpeta, lector, lectura_ux.fase)
    pantallas = tuple(pagina for pagina in paginas if _es_pantalla(carpeta, pagina))
    cobertura = _Cobertura(()) if lectura_ux.fase is FaseUx.SISTEMA else _cobertura(lectura, pantallas)
    errores = (
        *lectura.errores,
        *_errores_de_diseno(lector, _tipo_de_proyecto(lectura.entrada)),
        *errores_de_lectura,
        *_errores_de_paginas(carpeta, lector, paginas),
        *cobertura.errores,
    )
    return ResultadoUx(errores, SIN_MARCAS, len(pantallas), cobertura.cubiertos, cobertura.obligatorios)


class _LectorDeSistema:
    """En la fase sistema el prototipo aún no se pide: los enlaces del catálogo hacia él no se rompen."""

    def __init__(self, lector: LectorCarpetaUx) -> None:
        self._lector = lector

    def texto(self, relativa: Path) -> str:
        return self._lector.texto(relativa)

    def existe(self, relativa: Path) -> bool:
        return relativa.parts[:1] == (CARPETA_PROTOTIPO,) or self._lector.existe(relativa)

    def paginas(self) -> Tuple[Path, ...]:
        return ()


def _lector_de_la_fase(lectura_ux: LecturaUx) -> LectorCarpetaUx:
    return _LectorDeSistema(lectura_ux.lector) if lectura_ux.fase is FaseUx.SISTEMA else lectura_ux.lector


def regenerar_y_validar(carpeta: CarpetaUx, lectura: LecturaUx, escritor: EscritorTokens) -> ResultadoUx:
    """Escribe tokens.css solo si DESIGN.md se puede leer; después valida."""
    texto, _ = _leer(lectura.lector, RUTA_DESIGN, UXD_02)
    if texto is not None:
        escritor.escribir(generar_tokens_css(leer_diseno(texto)))
    return validar_carpeta(carpeta, lectura)


def _leer(lector: LectorCarpetaUx, relativa: Path, codigo: str) -> Lectura:
    try:
        return lector.texto(relativa), ()
    except ArchivoIlegible as problema:
        archivo = relativa.as_posix()
        return None, (error_ux(
            codigo, LINEA_ARCHIVO,
            motivo=MOTIVO_ARCHIVO_ILEGIBLE.format(archivo=archivo, motivo=problema.motivo),
            arreglo=ARREGLO_ARCHIVO_ILEGIBLE.format(archivo=archivo),
        ),)


# --- entrada.md y PRD ---------------------------------------------------------------------------

def _leer_entrada(lector: LectorCarpetaUx, leer_prd: LeerPrd) -> _LecturaEntrada:
    texto, fallo = _leer(lector, RUTA_ENTRADA, UXE_01)
    if texto is None:
        return _LecturaEntrada(None, None, fallo)
    entrada, errores = leer_entrada(texto)
    if entrada is None:
        return _LecturaEntrada(None, None, errores)
    prd = _leer_prd(entrada, leer_prd)
    return _LecturaEntrada(entrada, prd, (*errores, *reglas_entrada(entrada, prd, _existe(prd))))


def _leer_prd(entrada: Entrada, leer_prd: LeerPrd) -> Optional[Documento]:
    if entrada.tipo is not TipoEntrada.PRD or not entrada.fuente or sale_del_proyecto(entrada.fuente):
        return None
    texto = leer_prd(entrada.fuente)
    return None if texto is None else parsear(texto)


def _existe(prd: Optional[Documento]) -> Callable[[str], bool]:
    return lambda _fuente: prd is not None


def _tipo_de_proyecto(entrada: Optional[Entrada]) -> TipoProyecto:
    return TipoProyecto.NUEVO if entrada is None else entrada.proyecto


# --- DESIGN.md y tokens.css ---------------------------------------------------------------------

def _errores_de_diseno(lector: LectorCarpetaUx, proyecto: TipoProyecto) -> Errores:
    texto, fallo = _leer(lector, RUTA_DESIGN, UXD_02)
    if texto is None:
        return fallo
    diseno = leer_diseno(texto)
    return (*reglas_design(diseno, proyecto), *_errores_de_tokens(lector, generar_tokens_css(diseno)))


def _errores_de_tokens(lector: LectorCarpetaUx, esperado: str) -> Errores:
    texto, _ = _leer(lector, RUTA_TOKENS, UXD_07)
    return () if texto == esperado else (error_ux(UXD_07, LINEA_ARCHIVO),)


# --- HTML y cobertura ---------------------------------------------------------------------------

def _rutas_de_paginas(lector: LectorCarpetaUx, fase: FaseUx) -> Tuple[Path, ...]:
    """En la fase sistema solo existe el catálogo: el prototipo aún no se pide."""
    if fase is FaseUx.SISTEMA:
        return (RUTA_CATALOGO,)
    return tuple(dict.fromkeys((RUTA_CATALOGO, RUTA_INDICE, *lector.paginas())))


def _leer_paginas(carpeta: CarpetaUx, lector: LectorCarpetaUx, fase: FaseUx) -> Tuple[Tuple[Pagina, ...], Errores]:
    rutas = _rutas_de_paginas(lector, fase)
    lecturas = tuple((ruta, _leer(lector, ruta, UXP_08)) for ruta in rutas)
    paginas = tuple(leer_pagina(carpeta / ruta, texto) for ruta, (texto, _) in lecturas if texto is not None)
    return paginas, tuple(chain.from_iterable(fallo for _, (_, fallo) in lecturas))


def _es_pantalla(carpeta: CarpetaUx, pagina: Pagina) -> bool:
    return pagina.ruta.relative_to(carpeta) not in (RUTA_CATALOGO, RUTA_INDICE)


def _existe_en_carpeta(carpeta: CarpetaUx, lector: LectorCarpetaUx) -> Callable[[Path], bool]:
    return lambda ruta: ruta.is_relative_to(carpeta) and lector.existe(ruta.relative_to(carpeta))


def _errores_de_paginas(carpeta: CarpetaUx, lector: LectorCarpetaUx, paginas: Tuple[Pagina, ...]) -> Errores:
    existe = _existe_en_carpeta(carpeta, lector)
    return tuple(chain.from_iterable(reglas_pagina(pagina, carpeta, existe) for pagina in paginas))


def _hay_ids(lectura: _LecturaEntrada) -> bool:
    """Sin un conjunto de IDs calculable, la cobertura solo daría ruido."""
    entrada = lectura.entrada
    if entrada is None:
        return False
    if entrada.tipo is not TipoEntrada.PRD:
        return bool(entrada.pedido)
    return lectura.prd is not None and bool(historias_definidas(lectura.prd))


def _cobertura(lectura: _LecturaEntrada, pantallas: Tuple[Pagina, ...]) -> _Cobertura:
    if not _hay_ids(lectura):
        return _Cobertura(())
    aceptados, obligatorios = ids_disponibles(lectura.entrada, lectura.prd)
    cubiertos = ids_cubiertos(pantallas, aceptados) & obligatorios
    return _Cobertura(reglas_cobertura(pantallas, aceptados, obligatorios), len(cubiertos), len(obligatorios))

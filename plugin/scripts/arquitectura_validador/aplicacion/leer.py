"""Lee una sola vez la carpeta de arquitectura y los requisitos que nombra su entrada."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import FrozenSet, Mapping, Optional, Tuple

from arquitectura_validador.aplicacion.puertos import LecturaArq, LectorArquitectura, ProyectoLegible
from arquitectura_validador.constantes import (
    AQD_01, AQD_04, AQE_01, AQF_01, AQR_01, ARCHIVO_DECISIONES, ARCHIVO_FICHA, ARCHIVOS_GENERALES,
    ARREGLO_NO_SE_LEE, CARPETA_ADR, CARPETA_FICHAS, MOTIVO_NO_SE_LEE, PREFIJO_CUBIERTO_ADEMAS,
)
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import leer_documento
from arquitectura_validador.dominio.reglas.entrada import EntradaArq, leer_entrada_arq
from arquitectura_validador.dominio.tipos import DocumentoArq, IdPieza
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.constantes import LINEA_INICIAL
from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, IdPrd
from ux_validador.aplicacion.fuente import leer_fuente
from ux_validador.constantes import RUTA_ENTRADA
from ux_validador.dominio.listas import ListaQueCrece, leer_listas
from ux_validador.dominio.tipos import TipoEntrada

# Los archivos sin los que no hay carpeta, además de los generales.
_SIEMPRE = (RUTA_ENTRADA, Path(ARCHIVO_DECISIONES), *map(Path, ARCHIVOS_GENERALES))


@dataclass(frozen=True)
class Carpeta:
    """Los documentos que se pudieron leer, con su texto, y por qué faltan los demás."""
    textos: Mapping[Path, str]
    documentos: Mapping[Path, DocumentoArq]
    errores: Tuple[ErrorArq, ...]
    adrs: Tuple[DocumentoArq, ...]
    fichas: Tuple[DocumentoArq, ...]


@dataclass(frozen=True)
class Requisitos:
    """Lo que dice entrada.md y el PRD que nombra."""
    entrada: Optional[EntradaArq]
    prd: Optional[Documento]
    errores: Tuple[ErrorArq, ...]

    @property
    def conocidos(self) -> bool:
        """Sin saber qué IDs hay, las citas y la cobertura solo darían ruido."""
        if self.entrada is None:
            return False
        if self.entrada.base.tipo is TipoEntrada.PRD:
            return self.prd is not None
        return bool(self.entrada.base.pedido)

    @property
    def ids(self) -> FrozenSet[IdPieza]:
        definidos = ids_definidos(self.prd) if self.prd else ()
        pedido = self.entrada.base.pedido if self.entrada else ()
        return frozenset(map(IdPieza, (*definidos, *pedido)))

    @property
    def obligatorios(self) -> FrozenSet[IdPieza]:
        """Las tareas del pedido; con PRD, las historias y los requisitos funcionales."""
        if self.prd is None:
            return frozenset(map(IdPieza, self.entrada.base.pedido if self.entrada else ()))
        funcionales = (i for i in ids_definidos(self.prd) if _es_funcional(i))
        return frozenset(map(IdPieza, (*historias_definidas(self.prd), *funcionales)))


def _es_funcional(identificador: str) -> bool:
    leido = IdPrd.desde_texto(identificador)
    return leido is not None and leido.prefijo == PREFIJO_CUBIERTO_ADEMAS


def leer_carpeta(lectura: LecturaArq) -> Carpeta:
    lector = lectura.lector
    rutas = tuple(dict.fromkeys((*_SIEMPRE, *lector.documentos(), *lector.adrs(), *lector.fichas())))
    lecturas = tuple((ruta, *_leer(lector, ruta)) for ruta in rutas)
    textos = {ruta: texto for ruta, texto, _ in lecturas if texto is not None}
    fallos = tuple(fallo for _, _, fallo in lecturas if fallo is not None)
    documentos = {ruta: leer_documento(ruta, texto) for ruta, texto in textos.items()}
    adrs, fichas = (_presentes(documentos, rutas) for rutas in (lector.adrs(), lector.fichas()))
    return Carpeta(textos, documentos, fallos, adrs, fichas)


def _leer(lector: LectorArquitectura, ruta: Path) -> Tuple[Optional[str], Optional[ErrorArq]]:
    try:
        return lector.texto(ruta), None
    except ArchivoIlegible as problema:
        return None, _ilegible(ruta, problema)


def leer_requisitos(carpeta: Carpeta, lectura: LecturaArq) -> Requisitos:
    documento = carpeta.documentos.get(RUTA_ENTRADA)
    if documento is None:
        return Requisitos(None, None, ())
    entrada, errores = leer_entrada_arq(documento, carpeta.textos[RUTA_ENTRADA])
    if entrada is None:
        return Requisitos(None, None, errores)
    fuente = leer_fuente(entrada.base, lectura.proyecto.prd)
    propios = tuple(ErrorArq(documento.ruta, error) for error in fuente.errores)
    return Requisitos(entrada, fuente.prd, (*errores, *propios))


def listas_de_la_ux(entrada: Optional[EntradaArq], proyecto: ProyectoLegible) -> Optional[Tuple[ListaQueCrece, ...]]:
    """None si la UX es anterior a declararlas o está mal escrita: no hay con qué cruzar."""
    texto = proyecto.entrada_ux(entrada.ux) if entrada and entrada.ux else None
    declaracion = None if texto is None else leer_listas(texto)[0]
    return declaracion.listas if declaracion and declaracion.declarada and declaracion.bien_escrita else None


def _presentes(documentos: Mapping[Path, DocumentoArq], rutas: Tuple[Path, ...]) -> Tuple[DocumentoArq, ...]:
    return tuple(documentos[ruta] for ruta in rutas if ruta in documentos)


def _ilegible(ruta: Path, problema: ArchivoIlegible) -> ErrorArq:
    archivo = ruta.as_posix()
    return error_arq(
        ruta, _codigo_de(ruta), LINEA_INICIAL,
        motivo=MOTIVO_NO_SE_LEE.format(archivo=archivo, motivo=problema.motivo),
        arreglo=problema.arreglo(ARREGLO_NO_SE_LEE.format(archivo=archivo)),
    )


def _codigo_de(ruta: Path) -> str:
    """El código de la pieza a la que pertenece el archivo."""
    if ruta == RUTA_ENTRADA:
        return AQE_01
    if ruta == Path(ARCHIVO_DECISIONES):
        return AQD_04
    if ruta.parts[0] == CARPETA_ADR:
        return AQD_01
    es_ficha = ruta.parts[0] == CARPETA_FICHAS and ruta.name == ARCHIVO_FICHA
    return AQF_01 if es_ficha else AQR_01

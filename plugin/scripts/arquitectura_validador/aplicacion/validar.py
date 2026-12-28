"""Caso de uso: valida una carpeta de arquitectura a través de los puertos."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import chain
from pathlib import Path
from typing import Callable, Iterator, Optional, Sequence, Tuple

from arquitectura_validador.aplicacion.leer import Carpeta, Requisitos, leer_carpeta, leer_requisitos
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.constantes import (
    ARCHIVO_CONTRATOS, ARCHIVO_DECISIONES, ARCHIVO_MODELO, ARCHIVO_RFC, ARCHIVOS_DE_HISTORIA, ARCHIVOS_GENERALES,
    ARCHIVO_SEGURIDAD, CAMPO_CUBRE, CARPETA_FICHAS, PREFIJO_FUNCIONALIDAD,
)
from arquitectura_validador.dominio.citas import citas, reglas_citas
from arquitectura_validador.dominio.enlaces import reglas_enlaces
from arquitectura_validador.dominio.errores import ErrorArq
from arquitectura_validador.dominio.lectura import id_de, leer_documento, lista_de
from arquitectura_validador.dominio.reglas.adr import reglas_adr
from arquitectura_validador.dominio.reglas.cierre import reglas_cierre
from arquitectura_validador.dominio.reglas.decisiones import reglas_decisiones
from arquitectura_validador.dominio.reglas.diagramas import reglas_diagramas_generales, reglas_mermaid
from arquitectura_validador.dominio.reglas.entrada import reglas_entrada_arq
from arquitectura_validador.dominio.reglas.exigencias import (
    DocumentosExigidos, avisos_de_exigencias, reglas_exigencias,
)
from arquitectura_validador.dominio.reglas.fichas import Contexto, reglas_cobertura_arq, reglas_fichas
from arquitectura_validador.dominio.reglas.funcionamiento import reglas_funcionamiento
from arquitectura_validador.dominio.reglas.general import Generales, entidades_del_modelo, reglas_generales
from arquitectura_validador.dominio.reglas.llamadas import reglas_llamadas
from arquitectura_validador.dominio.reglas.listas import reglas_listas
from arquitectura_validador.dominio.reglas.seguridad import reglas_seguridad
from arquitectura_validador.dominio.tipos import DocumentoArq, FaseArquitectura, IdPieza
from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.tipos import Modo
from ux_validador.constantes import CARPETA_PROTOTIPO, PATRON_PAGINAS, RUTA_ENTRADA, SIN_CONTEO
from ux_validador.dominio.listas import ListaQueCrece, leer_listas
from ux_validador.dominio.reglas.entrada import sale_del_proyecto

Errores = Tuple[ErrorArq, ...]


@dataclass(frozen=True)
class ResultadoArq:
    """Los errores, lo que cuenta la línea de éxito y los avisos que no impiden seguir."""
    errores: Errores
    adrs: int = SIN_CONTEO
    fichas: int = SIN_CONTEO
    cubiertos: int = SIN_CONTEO
    obligatorios: int = SIN_CONTEO
    avisos: Tuple[str, ...] = ()

    @property
    def valido(self) -> bool:
        return not self.errores


@dataclass(frozen=True)
class _Revision:
    carpeta: Carpeta
    requisitos: Requisitos
    lectura: LecturaArq
    fase: FaseArquitectura


def validar_arquitectura(lectura: LecturaArq, fase: FaseArquitectura, modo: Modo) -> ResultadoArq:
    carpeta = leer_carpeta(lectura)
    revision = _Revision(carpeta, leer_requisitos(carpeta, lectura), lectura, fase)
    documentos = tuple(carpeta.documentos.values())
    cierre = reglas_cierre(documentos, revision.requisitos.prd) if modo is Modo.ESTRICTO else ()
    errores = (
        *carpeta.errores,
        *revision.requisitos.errores,
        *_errores_de_entrada(revision),
        *_errores_de_decisiones(revision),
        *_errores_generales(revision),
        *_errores_de_fichas(revision),
        *_errores_de_lo_exigido(_exigidos(revision)),
        *_errores_de_referencias(revision),
        *chain.from_iterable(map(reglas_mermaid, documentos)),
        *cierre,
    )
    return _resultado(errores, revision)


def _resultado(errores: Errores, revision: _Revision) -> ResultadoArq:
    requisitos, fichas = revision.requisitos, revision.carpeta.fichas
    obligatorios = requisitos.obligatorios if requisitos.conocidos else frozenset()
    cubiertos = frozenset(i for ficha in fichas for i in lista_de(ficha.campos, CAMPO_CUBRE))
    return ResultadoArq(
        errores, len(revision.carpeta.adrs), len(fichas), len(cubiertos & obligatorios), len(obligatorios),
        avisos_de_exigencias(_exigidos(revision)),
    )


def _errores_de_entrada(revision: _Revision) -> Errores:
    requisitos = revision.requisitos
    if requisitos.entrada is None:
        return ()
    return reglas_entrada_arq(requisitos.entrada, requisitos.prd, revision.lectura.proyecto.es_carpeta)


def _errores_de_decisiones(revision: _Revision) -> Errores:
    documento = revision.carpeta.documentos.get(Path(ARCHIVO_DECISIONES))
    propias = () if documento is None else reglas_decisiones(documento)
    return (*reglas_adr(revision.carpeta.adrs), *propias)


def _errores_generales(revision: _Revision) -> Errores:
    """Un archivo ausente se revisa como vacío y de él solo queda el error de que falta."""
    presentes = revision.carpeta.documentos
    generales = Generales(*(
        presentes.get(Path(nombre)) or leer_documento(Path(nombre), CADENA_VACIA) for nombre in ARCHIVOS_GENERALES
    ))
    ausentes = frozenset(Path(n) for n in ARCHIVOS_GENERALES if Path(n) not in presentes)
    ids_adr = frozenset(map(id_de, revision.carpeta.adrs))
    errores = (
        *reglas_generales(generales, revision.requisitos.prd, ids_adr),
        *reglas_diagramas_generales(generales),
    )
    return tuple(error for error in errores if error.ruta not in ausentes)


def _errores_de_fichas(revision: _Revision) -> Errores:
    if revision.fase is FaseArquitectura.GENERAL:
        return ()
    fichas = revision.carpeta.fichas
    modelo = revision.carpeta.documentos.get(Path(ARCHIVO_MODELO))
    entidades = frozenset() if modelo is None else entidades_del_modelo(modelo)
    propios = reglas_fichas(fichas, Contexto(entidades, _existe_pantalla(revision)))
    requisitos = revision.requisitos
    exige_todo = revision.fase is FaseArquitectura.COMPLETA and requisitos.conocidos
    return (*propios, *(reglas_cobertura_arq(fichas, requisitos.obligatorios) if exige_todo else ()))


def _errores_de_lo_exigido(documentos: DocumentosExigidos) -> Errores:
    reglas = (reglas_exigencias, reglas_llamadas, reglas_listas, reglas_seguridad, reglas_funcionamiento)
    return tuple(error for regla in reglas for error in regla(documentos))


def _exigidos(revision: _Revision) -> DocumentosExigidos:
    documentos, entrada = revision.carpeta.documentos, revision.requisitos.entrada
    return DocumentosExigidos(
        entrada=documentos.get(RUTA_ENTRADA),
        rfc=documentos.get(Path(ARCHIVO_RFC)),
        contratos=documentos.get(Path(ARCHIVO_CONTRATOS)),
        seguridad=documentos.get(Path(ARCHIVO_SEGURIDAD)),
        fichas=() if revision.fase is FaseArquitectura.GENERAL else revision.carpeta.fichas,
        prd=revision.requisitos.prd,
        # Sin entrada legible no se puede juzgar.
        sin_interfaz=entrada is None or entrada.ux is None,
        listas=_listas_de_la_ux(revision),
        completa=revision.fase is FaseArquitectura.COMPLETA,
    )


def _listas_de_la_ux(revision: _Revision) -> Optional[Tuple[ListaQueCrece, ...]]:
    """None si la UX es anterior a declararlas o está mal escrita: no hay con qué cruzar."""
    entrada = revision.requisitos.entrada
    texto = revision.lectura.proyecto.entrada_ux(entrada.ux) if entrada and entrada.ux else None
    declaracion = None if texto is None else leer_listas(texto)[0]
    return declaracion.listas if declaracion and declaracion.declarada and declaracion.bien_escrita else None


def _existe_pantalla(revision: _Revision) -> Callable[[str], bool]:
    """Un .html dentro de <ux>/prototipo/; sin entrada legible no se puede juzgar."""
    entrada = revision.requisitos.entrada
    if entrada is None:
        return lambda _nombre: True

    def existe(nombre: str) -> bool:
        if entrada.ux is None or sale_del_proyecto(nombre) or not Path(nombre).match(PATRON_PAGINAS):
            return False
        return revision.lectura.proyecto.existe((Path(entrada.ux) / CARPETA_PROTOTIPO / nombre).as_posix())

    return existe


def _errores_de_referencias(revision: _Revision) -> Errores:
    """IDs y enlaces que no llevan a nada."""
    documentos = tuple(
        d for d in revision.carpeta.documentos.values() if d.ruta.as_posix() not in ARCHIVOS_DE_HISTORIA
    )
    enlaces_rotos = reglas_enlaces(documentos, _existe_enlazado(revision))
    if not revision.requisitos.conocidos:
        return enlaces_rotos
    piezas = map(id_de, (*revision.carpeta.adrs, *revision.carpeta.fichas))
    ids = frozenset((*revision.requisitos.ids, *filter(None, piezas), *_fichas_por_escribir(revision, documentos)))
    return (*reglas_citas(documentos, ids, revision.carpeta.adrs), *enlaces_rotos)


def _fichas_por_escribir(revision: _Revision, documentos: Sequence[DocumentoArq]) -> Iterator[IdPieza]:
    """Antes de la fase completa, una funcionalidad citada puede no tener ficha todavía."""
    if revision.fase is FaseArquitectura.COMPLETA:
        return iter(())
    return (i for d in documentos for i, _ in citas(d) if i.startswith(PREFIJO_FUNCIONALIDAD))


def _existe_enlazado(revision: _Revision) -> Callable[[Path], bool]:
    def existe(relativa: Path) -> bool:
        pendiente = revision.fase is not FaseArquitectura.COMPLETA and relativa.parts[:1] == (CARPETA_FICHAS,)
        return pendiente or revision.lectura.lector.existe(relativa)

    return existe

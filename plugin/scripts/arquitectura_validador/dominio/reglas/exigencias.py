"""Las secciones que se exigen desde una regla nueva: qué se tolera en lo ya aprobado y qué se rechaza."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, FrozenSet, Iterator, Optional, Tuple

from arquitectura_validador.constantes import (
    ARREGLO_APROBADO_SIN_SU_SI, ARREGLO_COMENTARIO_ABIERTO, ARREGLO_SIN_SECCION_NUEVA, AVISO_REGLAS_NUEVAS,
    FORMATO_DOCUMENTO_CALLADO, MOTIVO_COMENTARIO_ABIERTO, MOTIVO_SIN_SECCION, SECCIONES_DEL_RFC,
    SECCIONES_DE_CONTRATOS, SECCIONES_DE_SEGURIDAD, SECCIONES_NUEVAS_DE_FICHA, SEPARADOR_MOTIVOS, SEPARADOR_NOMBRES,
)
from arquitectura_validador.dominio.aprobacion import aprobo_todo
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import id_de, seccion_de
from arquitectura_validador.dominio.partes import leer_parte, linea_de_comentario_abierto
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CAMPO_ESTADO, ESTADO_APROBADO, LINEA_INICIAL
from prd_validador.dominio.tipos import Documento
from ux_validador.dominio.errores import citar
from ux_validador.dominio.listas import ListaQueCrece


@dataclass(frozen=True)
class DocumentosExigidos:
    """Los que deben decidir algo y lo que hace falta para exigírselo."""
    entrada: Optional[DocumentoArq]
    rfc: Optional[DocumentoArq]
    contratos: Optional[DocumentoArq]
    seguridad: Optional[DocumentoArq]
    fichas: Tuple[DocumentoArq, ...]
    # None sin PRD, o si no se puede leer.
    prd: Optional[Documento]
    sin_interfaz: bool
    # Las que declara la UX; None si no se puede saber.
    listas: Optional[Tuple[ListaQueCrece, ...]]
    # Con todas las fichas escritas.
    completa: bool


@dataclass(frozen=True)
class Exigencia:
    documento: DocumentoArq
    # Quien lleva el estado: contratos.md y seguridad.md se aprueban con el RFC.
    aprobador: Optional[DocumentoArq]
    seccion: str
    codigo: str

    @property
    def falta(self) -> bool:
        return seccion_de(self.documento, self.seccion) is None

    @property
    def aprobada(self) -> bool:
        return self.aprobador is not None and self.aprobador.campos.get(CAMPO_ESTADO) == ESTADO_APROBADO


def reglas_exigencias(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    toleradas = _toleradas(documentos)
    pendientes = (e for e in _exigencias(documentos) if e.falta and e not in toleradas)
    return (*map(_sin_seccion, pendientes), *_ocultas(documentos))


def avisos_de_exigencias(documentos: DocumentosExigidos) -> Tuple[str, ...]:
    """Un solo aviso para todo lo aprobado antes de que existiera alguna regla."""
    por_documento: Dict[str, Tuple[str, ...]] = {}
    for exigencia in _toleradas(documentos):
        nombre = citar(id_de(exigencia.documento) or exigencia.documento.ruta.name)
        por_documento[nombre] = (*por_documento.get(nombre, ()), exigencia.seccion)
    callados = tuple(
        FORMATO_DOCUMENTO_CALLADO.format(documento=nombre, faltas=SEPARADOR_NOMBRES.join(faltas))
        for nombre, faltas in por_documento.items()
    )
    return (AVISO_REGLAS_NUEVAS.format(documentos=SEPARADOR_MOTIVOS.join(callados)),) if callados else ()


def anteriores(documentos: DocumentosExigidos) -> FrozenSet[Path]:
    """Los aprobados antes de alguna regla."""
    return frozenset(exigencia.documento.ruta for exigencia in _toleradas(documentos))


def _toleradas(documentos: DocumentosExigidos) -> Tuple[Exigencia, ...]:
    """Una muestra aprobada antes de la arquitectura completa no se salta la decisión: hace falta el sí a todo."""
    if not aprobo_todo(documentos.entrada):
        return ()
    return tuple(e for e in _exigencias(documentos) if e.falta and e.aprobada)


def _exigencias(documentos: DocumentosExigidos) -> Tuple[Exigencia, ...]:
    rfc, contratos, seguridad = documentos.rfc, documentos.contratos, documentos.seguridad
    generales = (
        # De un archivo vacío ya se informó.
        (rfc, SECCIONES_DEL_RFC, rfc and rfc.escritas),
        (contratos, SECCIONES_DE_CONTRATOS, contratos and _debe_decidir(contratos, documentos.sin_interfaz)),
        (seguridad, SECCIONES_DE_SEGURIDAD, seguridad and seguridad.escritas),
    )
    return (
        *(Exigencia(doc, rfc, s, codigo) for doc, propias, debe in generales if debe for s, codigo in propias),
        *(Exigencia(ficha, ficha, s, codigo) for ficha in documentos.fichas for s, codigo in SECCIONES_NUEVAS_DE_FICHA),
    )


def _debe_decidir(contratos: DocumentoArq, sin_interfaz: bool) -> bool:
    """De un archivo vacío ya se informó, y sin pantallas el documento entero puede no aplicar."""
    return bool(contratos.escritas) and not (sin_interfaz and _todo_no_aplica(contratos))


def _todo_no_aplica(contratos: DocumentoArq) -> bool:
    cuerpo = tuple(linea for linea in contratos.visibles if linea.numero in contratos.escritas)
    return leer_parte(LINEA_INICIAL, cuerpo).no_aplica


def _sin_seccion(exigencia: Exigencia) -> ErrorArq:
    arreglo = ARREGLO_APROBADO_SIN_SU_SI if exigencia.aprobada else ARREGLO_SIN_SECCION_NUEVA
    return error_arq(
        exigencia.documento.ruta, exigencia.codigo, LINEA_INICIAL,
        motivo=MOTIVO_SIN_SECCION.format(seccion=exigencia.seccion), arreglo=arreglo.format(seccion=exigencia.seccion),
    )


def _ocultas(documentos: DocumentosExigidos) -> Iterator[ErrorArq]:
    """Una vez por documento: el mismo comentario sin cerrar oculta todas las que siguen."""
    ocultas = {e.documento.ruta: e for e in reversed(_exigencias(documentos)) if _esta_oculta(e)}
    return (
        error_arq(
            ruta, exigencia.codigo, linea_de_comentario_abierto(exigencia.documento),
            motivo=MOTIVO_COMENTARIO_ABIERTO.format(seccion=exigencia.seccion), arreglo=ARREGLO_COMENTARIO_ABIERTO,
        )
        for ruta, exigencia in ocultas.items()
    )


def _esta_oculta(exigencia: Exigencia) -> bool:
    seccion = seccion_de(exigencia.documento, exigencia.seccion)
    abierto = linea_de_comentario_abierto(exigencia.documento) if seccion else None
    return abierto is not None and abierto <= seccion.linea + len(seccion.cuerpo)

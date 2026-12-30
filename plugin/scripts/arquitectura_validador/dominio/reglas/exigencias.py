"""Las secciones que se exigen desde una regla nueva: qué se tolera en lo ya aprobado y qué se rechaza."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, FrozenSet, Iterator, Optional, Tuple

from arquitectura_validador.constantes import (
    AQR_08, ARREGLO_APROBADO_SIN_SU_SI, ARREGLO_COMENTARIO_ABIERTO, ARREGLO_SIN_SECCION_NUEVA,
    ARREGLO_SUPUESTO_EXIGIDO, ARREGLO_SUPUESTO_SIN_SU_SI, ARREGLO_SUPUESTO_SIN_TRATAR, AVISO_REGLAS_NUEVAS,
    DECIDE_ARQUITECTO, DECIDE_ARQUITECTO_CON_LO_ESCRITO, FORMATO_DOCUMENTO_CALLADO, FUENTES_DE_SECCION,
    MOTIVO_COMENTARIO_ABIERTO, MOTIVO_SIN_SECCION, MOTIVO_SUPUESTO_SIN_TRATAR, PATRON_SUPUESTO_TRATADO,
    SECCIONES_DEL_RFC, SECCIONES_DE_CONTRATOS, SECCIONES_DE_SEGURIDAD, SECCIONES_NUEVAS_DE_FICHA,
    SECCION_FUNCIONAMIENTO, SECCION_SUPUESTOS, SEPARADOR_MOTIVOS, SEPARADOR_NOMBRES,
)
from arquitectura_validador.dominio.aprobacion import aprobo_todo
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import id_de, seccion_de, sin_enfasis
from arquitectura_validador.dominio.partes import decide, leer_parte, linea_de_comentario_abierto
from arquitectura_validador.dominio.prd import supuestos_de_uso
from arquitectura_validador.dominio.reglas.secciones import filas_de_listas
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
    # El título de la sección, o el id que esa sección debe responder.
    pedido: str
    codigo: str

    @property
    def falta(self) -> bool:
        return seccion_de(self.documento, self.pedido) is None

    @property
    def motivo(self) -> str:
        return MOTIVO_SIN_SECCION.format(seccion=self.pedido)

    @property
    def arreglo(self) -> str:
        plantilla, habitual = (
            (ARREGLO_APROBADO_SIN_SU_SI, DECIDE_ARQUITECTO) if self.aprobada
            else (ARREGLO_SIN_SECCION_NUEVA, DECIDE_ARQUITECTO_CON_LO_ESCRITO)
        )
        return plantilla.format(pedido=self.pedido, fuente=FUENTES_DE_SECCION.get(self.pedido, habitual))

    @property
    def aprobada(self) -> bool:
        return self.aprobador is not None and self.aprobador.campos.get(CAMPO_ESTADO) == ESTADO_APROBADO

    @property
    def tolerable(self) -> bool:
        return self.falta and self.aprobada


@dataclass(frozen=True)
class ExigenciaDeSupuesto(Exigencia):
    """Un supuesto del PRD que el RFC debe decir cómo trata."""

    @property
    def falta(self) -> bool:
        return self.pedido not in _supuestos_tratados(self.documento)

    @property
    def tolerable(self) -> bool:
        return super().tolerable and not self._rfc_conoce_la_regla

    @property
    def _rfc_conoce_la_regla(self) -> bool:
        """Funcionamiento nació con esta regla: un RFC que lo trae ya debía tratar sus supuestos."""
        return seccion_de(self.documento, SECCION_FUNCIONAMIENTO) is not None

    @property
    def motivo(self) -> str:
        return MOTIVO_SUPUESTO_SIN_TRATAR.format(pedido=self.pedido)

    @property
    def arreglo(self) -> str:
        if self._rfc_conoce_la_regla:
            return ARREGLO_SUPUESTO_EXIGIDO.format(pedido=self.pedido)
        return (ARREGLO_SUPUESTO_SIN_SU_SI if self.aprobada else ARREGLO_SUPUESTO_SIN_TRATAR).format(pedido=self.pedido)


def reglas_exigencias(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    toleradas = _toleradas(documentos)
    pendientes = (e for e in _exigencias(documentos) if e.falta and e not in toleradas)
    return (*map(_error_de, pendientes), *_ocultas(documentos))


def avisos_de_exigencias(documentos: DocumentosExigidos) -> Tuple[str, ...]:
    """Un solo aviso para todo lo aprobado antes de que existiera alguna regla."""
    por_documento: Dict[str, Tuple[str, ...]] = {}
    for exigencia in _toleradas(documentos):
        nombre = citar(id_de(exigencia.documento) or exigencia.documento.ruta.name)
        por_documento[nombre] = (*por_documento.get(nombre, ()), exigencia.pedido)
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
    return tuple(e for e in _exigencias(documentos) if e.tolerable)


def _exigencias(documentos: DocumentosExigidos) -> Tuple[Exigencia, ...]:
    rfc, contratos, seguridad = documentos.rfc, documentos.contratos, documentos.seguridad
    generales = (
        # De un archivo vacío ya se informó.
        (rfc, SECCIONES_DEL_RFC, rfc and rfc.escritas),
        (contratos, SECCIONES_DE_CONTRATOS, contratos and _debe_decidir(contratos, documentos)),
        (seguridad, SECCIONES_DE_SEGURIDAD, seguridad and seguridad.escritas),
    )
    return (
        *(Exigencia(doc, rfc, s, codigo) for doc, propias, debe in generales if debe for s, codigo in propias),
        *(ExigenciaDeSupuesto(rfc, rfc, s, AQR_08) for s in supuestos_de_uso(documentos.prd) if rfc and rfc.escritas),
        *(Exigencia(ficha, ficha, s, codigo) for ficha in documentos.fichas for s, codigo in SECCIONES_NUEVAS_DE_FICHA),
    )


def _debe_decidir(contratos: DocumentoArq, documentos: DocumentosExigidos) -> bool:
    """De un archivo vacío ya se informó. Sin pantallas ni listas, el documento entero puede no aplicar."""
    puede_no_aplicar = documentos.sin_interfaz and not any(map(filas_de_listas, documentos.fichas))
    return bool(contratos.escritas) and not (puede_no_aplicar and _todo_no_aplica(contratos))


def _todo_no_aplica(contratos: DocumentoArq) -> bool:
    cuerpo = tuple(linea for linea in contratos.visibles if linea.numero in contratos.escritas)
    return leer_parte(LINEA_INICIAL, cuerpo).no_aplica


def _supuestos_tratados(rfc: DocumentoArq) -> FrozenSet[str]:
    """Los que Supuestos nombra al empezar una línea, seguidos de lo que se hace con ellos."""
    seccion = seccion_de(rfc, SECCION_SUPUESTOS)
    cuerpo = seccion.cuerpo if seccion else ()
    leidas = (re.match(PATRON_SUPUESTO_TRATADO, sin_enfasis(linea.texto)) for linea in cuerpo)
    return frozenset(leida.group(1) for leida in leidas if leida and decide(leida.group(2)))


def _error_de(exigencia: Exigencia) -> ErrorArq:
    return error_arq(
        exigencia.documento.ruta, exigencia.codigo, LINEA_INICIAL, motivo=exigencia.motivo, arreglo=exigencia.arreglo)


def _ocultas(documentos: DocumentosExigidos) -> Iterator[ErrorArq]:
    """Una vez por documento: el mismo comentario sin cerrar oculta todas las que siguen."""
    ocultas = {e.documento.ruta: e for e in reversed(_exigencias(documentos)) if _esta_oculta(e)}
    return (
        error_arq(
            ruta, exigencia.codigo, linea_de_comentario_abierto(exigencia.documento),
            motivo=MOTIVO_COMENTARIO_ABIERTO.format(seccion=exigencia.pedido), arreglo=ARREGLO_COMENTARIO_ABIERTO,
        )
        for ruta, exigencia in ocultas.items()
    )


def _esta_oculta(exigencia: Exigencia) -> bool:
    seccion = seccion_de(exigencia.documento, exigencia.pedido)
    abierto = linea_de_comentario_abierto(exigencia.documento) if seccion else None
    return abierto is not None and abierto <= seccion.linea + len(seccion.cuerpo)

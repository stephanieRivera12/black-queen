"""Reglas de las llamadas entre pantalla, servidor y otros servicios (AQF-04 y AQR-06).

Aquí se comprueba que la decisión está escrita y cuadra; si es buena, lo juzga el revisor."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import FrozenSet, Iterator, Optional, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQF_04, AQR_06, ARREGLO_APROBADO_SIN_SU_SI, ARREGLO_A_LA_VEZ, ARREGLO_CANTIDAD, ARREGLO_COLUMNAS,
    ARREGLO_COMENTARIO_ABIERTO, ARREGLO_CUALES, ARREGLO_MOMENTO, ARREGLO_MOMENTO_REPETIDO,
    ARREGLO_NO_APLICA_CON_PANTALLAS, ARREGLO_NO_APLICA_Y_TABLA, ARREGLO_PANTALLA_AJENA, ARREGLO_PARTE,
    ARREGLO_PRESUPUESTO, ARREGLO_REINTENTOS, ARREGLO_SERVICIO_SIN_DECIDIR, ARREGLO_SIN_LLAMADAS, ARREGLO_SIN_MOMENTO,
    ARREGLO_SONDEO, ARREGLO_TABLA_SIN_FILAS, ARREGLO_TEMA, ARREGLO_TEMA_REINTENTOS, AVISO_SIN_LLAMADAS, A_LA_VEZ_MINIMO,
    COLUMNAS_PANTALLAS, COLUMNAS_REGLAS, COLUMNAS_SERVICIOS, COLUMNA_A_LA_VEZ, COLUMNA_REGLA, COLUMNA_REINTENTOS,
    COLUMNA_TEMA, LLAMADAS_AL_ABRIR_SIN_MOTIVO, MOMENTOS, MOMENTO_ABRIR, MOMENTO_QUIETA, MOTIVO_A_LA_VEZ,
    MOTIVO_CANTIDAD, MOTIVO_COLUMNAS, MOTIVO_COMENTARIO_ABIERTO, MOTIVO_CUALES, MOTIVO_MOMENTO, MOTIVO_MOMENTO_REPETIDO,
    MOTIVO_NO_APLICA_CON_PANTALLAS, MOTIVO_NO_APLICA_Y_TABLA, MOTIVO_PANTALLA_AJENA, MOTIVO_PARTE_SIN_DECIDIR,
    MOTIVO_PARTE_SIN_FILAS, MOTIVO_PRESUPUESTO, MOTIVO_REINTENTOS, MOTIVO_SERVICIO_SIN_DECIDIR, MOTIVO_SIN_INTERVALO,
    MOTIVO_SIN_MOMENTO, MOTIVO_SIN_PARADA, MOTIVO_SIN_PARTE, MOTIVO_SIN_SECCION, MOTIVO_TEMA, PARTE_PANTALLAS,
    PARTE_SERVICIOS, PATRON_INTERVALO, PATRON_MOTIVO, PATRON_PARADA, REINTENTOS_MAXIMOS, SECCION_LLAMADAS,
    SEPARADOR_COLUMNAS, SEPARADOR_NOMBRES, TEMAS_DE_LLAMADAS, TEMA_REINTENTOS,
)
from arquitectura_validador.dominio.aprobacion import aprobo_todo
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import id_de, seccion_de
from arquitectura_validador.dominio.llamadas import (
    LlamadasDePantalla, Parte, decide, esta_pendiente, leer_parte, limpia, linea_de_comentario_abierto,
    llamadas_de_pantallas, numero_de, pantallas_de, parte_de,
)
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CAMPO_ESTADO, ESTADO_APROBADO, LINEA_INICIAL
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion, subsecciones
from prd_validador.dominio.tipos import Seccion
from ux_validador.dominio.errores import citar


@dataclass(frozen=True)
class DocumentosConLlamadas:
    """Los que deben decir sus llamadas y lo que hace falta para exigírselo."""
    entrada: Optional[DocumentoArq]
    rfc: Optional[DocumentoArq]
    contratos: Optional[DocumentoArq]
    fichas: Tuple[DocumentoArq, ...]
    sin_interfaz: bool


def reglas_llamadas(documentos: DocumentosConLlamadas) -> Tuple[ErrorArq, ...]:
    callados = _aprobados_sin_llamadas(documentos)
    exigidas = (ficha for ficha in documentos.fichas if ficha not in callados)
    return (
        *(() if aprobo_todo(documentos.entrada) else _sin_el_si(documentos, callados)),
        *(() if documentos.contratos in callados else _de_contratos(documentos)),
        *(_error(AQF_04, ficha, hallazgo) for ficha in exigidas for hallazgo in _defectos_de_ficha(ficha)),
        *_pantallas_pasadas(documentos.fichas),
    )


def avisos_de_llamadas(documentos: DocumentosConLlamadas) -> Tuple[str, ...]:
    """De lo aprobado antes de esta regla; sin su sí a todo ya es un error."""
    tolerados = _aprobados_sin_llamadas(documentos) if aprobo_todo(documentos.entrada) else ()
    nombres = tuple(citar(id_de(doc) or doc.ruta.name) for doc in tolerados)
    return (AVISO_SIN_LLAMADAS.format(documentos=SEPARADOR_NOMBRES.join(nombres)),) if nombres else ()


def _sin_el_si(documentos: DocumentosConLlamadas, callados: Sequence[DocumentoArq]) -> Iterator[ErrorArq]:
    """Una muestra aprobada antes de la arquitectura completa no se salta la decisión."""
    motivo = MOTIVO_SIN_SECCION.format(seccion=SECCION_LLAMADAS)
    hallazgo = (LINEA_INICIAL, motivo, ARREGLO_APROBADO_SIN_SU_SI)
    return (
        _error(AQR_06 if doc is documentos.contratos else AQF_04, doc, hallazgo)
        for doc in callados
    )


def _aprobados_sin_llamadas(documentos: DocumentosConLlamadas) -> Tuple[DocumentoArq, ...]:
    # contratos.md no tiene estado propio: se aprueba con el RFC.
    contratos = documentos.contratos if _debe_decidir_contratos(documentos) else None
    con_estado = ((contratos, documentos.rfc), *((ficha, ficha) for ficha in documentos.fichas))
    return tuple(
        documento
        for documento, aprobador in con_estado
        if documento is not None and aprobador is not None
        and aprobador.campos.get(CAMPO_ESTADO) == ESTADO_APROBADO
        and seccion_de(documento, SECCION_LLAMADAS) is None
    )


def _error(codigo: str, documento: DocumentoArq, hallazgo: Hallazgo) -> ErrorArq:
    linea, motivo, arreglo = hallazgo
    return error_arq(documento.ruta, codigo, linea, motivo=motivo, arreglo=arreglo)


# --- contratos.md: las reglas de todo el producto ---


def _de_contratos(documentos: DocumentosConLlamadas) -> Iterator[ErrorArq]:
    contratos = documentos.contratos
    if contratos is None or not _debe_decidir_contratos(documentos):
        return iter(())
    return (_error(AQR_06, contratos, h) for h in _defectos_de_contratos(contratos, documentos.sin_interfaz))


def _debe_decidir_contratos(documentos: DocumentosConLlamadas) -> bool:
    """De un archivo ausente o vacío ya se informó, y sin pantallas el documento entero puede no aplicar."""
    contratos = documentos.contratos
    if contratos is None or not contratos.escritas:
        return False
    return not (documentos.sin_interfaz and _todo_no_aplica(contratos))


def _todo_no_aplica(contratos: DocumentoArq) -> bool:
    cuerpo = tuple(linea for linea in contratos.visibles if linea.numero in contratos.escritas)
    return leer_parte(LINEA_INICIAL, cuerpo).no_aplica


def _defectos_de_contratos(contratos: DocumentoArq, sin_interfaz: bool) -> Iterator[Hallazgo]:
    seccion = seccion_de(contratos, SECCION_LLAMADAS)
    ilegible = tuple(_seccion_ilegible(contratos, seccion))
    if ilegible or seccion is None:
        return iter(ilegible)
    parte = leer_parte(seccion.linea, seccion.cuerpo)
    forma = _Forma(seccion.linea, SECCION_LLAMADAS, COLUMNAS_REGLAS, not sin_interfaz)
    return iter(tuple(_defectos_de_forma(parte, forma)) or tuple(_temas_sin_regla(parte)))


def _temas_sin_regla(parte: Parte) -> Iterator[Hallazgo]:
    if not parte.tablas:
        return iter(())
    filas = {normalizar_comparacion(limpia(fila.celdas[COLUMNA_TEMA])): fila for fila in parte.filas(COLUMNAS_REGLAS)}
    respondidos = frozenset(tema for tema, fila in filas.items() if decide(fila.celdas[COLUMNA_REGLA]))
    return (
        (_linea_de(filas.get(normalizar_comparacion(tema)), parte), MOTIVO_TEMA.format(tema=tema),
         ARREGLO_TEMA_REINTENTOS if tema == TEMA_REINTENTOS else ARREGLO_TEMA)
        for tema in TEMAS_DE_LLAMADAS
        if normalizar_comparacion(tema) not in respondidos
    )


def _linea_de(fila: Optional[FilaTabla], parte: Parte) -> int:
    return fila.linea if fila else parte.linea


# --- Lo que comparten contratos.md y las fichas ---


@dataclass(frozen=True)
class _Forma:
    """Cómo se escribe una parte y dónde se avisa si falta."""
    linea: int
    titulo: str
    columnas: Tuple[str, ...]
    # Hay pantallas: "No aplica" no puede ser cierto.
    exige_tabla: bool = False


def _seccion_ilegible(documento: DocumentoArq, seccion: Optional[Seccion]) -> Iterator[Hallazgo]:
    if seccion is None:
        yield LINEA_INICIAL, MOTIVO_SIN_SECCION.format(seccion=SECCION_LLAMADAS), ARREGLO_SIN_LLAMADAS
        return
    abierto = linea_de_comentario_abierto(documento)
    if abierto is not None and abierto <= seccion.linea + len(seccion.cuerpo):
        yield abierto, MOTIVO_COMENTARIO_ABIERTO, ARREGLO_COMENTARIO_ABIERTO


def _defectos_de_forma(parte: Optional[Parte], forma: _Forma) -> Iterator[Hallazgo]:
    columnas = SEPARADOR_COLUMNAS.join(forma.columnas)
    if parte is None:
        yield forma.linea, MOTIVO_SIN_PARTE.format(parte=forma.titulo), ARREGLO_PARTE.format(columnas=columnas)
    elif parte.no_aplica and parte.tablas:
        yield parte.linea, MOTIVO_NO_APLICA_Y_TABLA.format(parte=forma.titulo), ARREGLO_NO_APLICA_Y_TABLA
    elif parte.no_aplica and forma.exige_tabla:
        motivo = MOTIVO_NO_APLICA_CON_PANTALLAS.format(parte=forma.titulo)
        yield parte.linea, motivo, ARREGLO_NO_APLICA_CON_PANTALLAS.format(columnas=columnas)
    elif parte.no_aplica or parte.pendiente:
        return
    elif not parte.tablas:
        motivo = MOTIVO_PARTE_SIN_DECIDIR.format(parte=forma.titulo)
        yield parte.linea, motivo, ARREGLO_PARTE.format(columnas=columnas)
    elif any(tabla.encabezados != forma.columnas for tabla in parte.tablas):
        yield parte.linea, MOTIVO_COLUMNAS.format(parte=forma.titulo), ARREGLO_COLUMNAS.format(columnas=columnas)
    elif not any(parte.filas(forma.columnas)):
        yield parte.linea, MOTIVO_PARTE_SIN_FILAS.format(parte=forma.titulo), ARREGLO_TABLA_SIN_FILAS


# --- Cada ficha ---


def _defectos_de_ficha(ficha: DocumentoArq) -> Iterator[Hallazgo]:
    seccion = seccion_de(ficha, SECCION_LLAMADAS)
    ilegible = tuple(_seccion_ilegible(ficha, seccion))
    if ilegible or seccion is None:
        yield from ilegible
        return
    if not subsecciones(seccion) and leer_parte(seccion.linea, seccion.cuerpo).pendiente:
        return
    yield from _defectos_de_pantallas(ficha, seccion)
    yield from _defectos_de_servicios(seccion)


def _defectos_de_pantallas(ficha: DocumentoArq, seccion: Seccion) -> Iterator[Hallazgo]:
    parte = parte_de(seccion, PARTE_PANTALLAS)
    pantallas = pantallas_de(ficha)
    forma = _Forma(seccion.linea, PARTE_PANTALLAS, COLUMNAS_PANTALLAS, exige_tabla=bool(pantallas))
    de_forma = tuple(_defectos_de_forma(parte, forma))
    filas = llamadas_de_pantallas(ficha)
    if de_forma or not filas:
        return iter(de_forma)
    conocidas = frozenset(pantallas)
    de_filas = (hallazgo for fila in filas for hallazgo in _defectos_de_fila(fila, conocidas))
    return iter((*de_filas, *_repetidas(filas), *_momentos_ausentes(filas, pantallas)))


def _defectos_de_servicios(seccion: Seccion) -> Iterator[Hallazgo]:
    parte = parte_de(seccion, PARTE_SERVICIOS)
    de_forma = tuple(_defectos_de_forma(parte, _Forma(seccion.linea, PARTE_SERVICIOS, COLUMNAS_SERVICIOS)))
    if de_forma or parte is None:
        return iter(de_forma)
    return (
        hallazgo
        for fila in parte.filas(COLUMNAS_SERVICIOS)
        if not esta_pendiente(fila)
        for hallazgo in _defectos_de_servicio(fila)
    )


def _momentos_ausentes(filas: Sequence[LlamadasDePantalla], pantallas: Sequence[str]) -> Iterator[Hallazgo]:
    escritos = frozenset((fila.pantalla, fila.tipo) for fila in filas)
    for pantalla in pantallas:
        faltan = tuple(momento for momento in MOMENTOS if (pantalla, momento) not in escritos)
        if faltan:
            motivo = MOTIVO_SIN_MOMENTO.format(
                pantalla=citar(pantalla), momentos=SEPARADOR_NOMBRES.join(f"\"{momento}\"" for momento in faltan))
            yield filas[0].linea, motivo, ARREGLO_SIN_MOMENTO


def _repetidas(filas: Sequence[LlamadasDePantalla]) -> Iterator[Hallazgo]:
    veces = Counter((fila.pantalla, fila.momento) for fila in filas)
    ultimas = {(fila.pantalla, fila.momento): fila for fila in filas}
    return (
        (fila.linea, MOTIVO_MOMENTO_REPETIDO.format(momento=citar(fila.momento), pantalla=citar(fila.pantalla)),
         ARREGLO_MOMENTO_REPETIDO)
        for clave, fila in ultimas.items()
        if veces[clave] > 1
    )


def _defectos_de_fila(fila: LlamadasDePantalla, pantallas: FrozenSet[str]) -> Iterator[Hallazgo]:
    if fila.pendiente:
        return
    if fila.pantalla not in pantallas:
        yield fila.linea, MOTIVO_PANTALLA_AJENA.format(pantalla=citar(fila.pantalla)), ARREGLO_PANTALLA_AJENA
    if fila.tipo is None:
        yield fila.linea, MOTIVO_MOMENTO.format(momento=citar(fila.momento)), ARREGLO_MOMENTO
    yield from _defectos_de_cantidad(fila)


def _defectos_de_cantidad(fila: LlamadasDePantalla) -> Iterator[Hallazgo]:
    cantidad = numero_de(fila.cantidad)
    if cantidad is None:
        yield fila.linea, MOTIVO_CANTIDAD.format(valor=citar(fila.cantidad)), ARREGLO_CANTIDAD
    elif cantidad != len(fila.nombradas):
        yield fila.linea, MOTIVO_CUALES.format(cantidad=cantidad, nombradas=len(fila.nombradas)), ARREGLO_CUALES
    elif cantidad and fila.tipo == MOMENTO_QUIETA:
        yield from _sondeo_sin_limites(fila)


def _sondeo_sin_limites(fila: LlamadasDePantalla) -> Iterator[Hallazgo]:
    if re.search(PATRON_INTERVALO, fila.detalle) is None:
        yield fila.linea, MOTIVO_SIN_INTERVALO.format(pantalla=citar(fila.pantalla)), ARREGLO_SONDEO
    if not _explica(PATRON_PARADA, fila.detalle):
        yield fila.linea, MOTIVO_SIN_PARADA.format(pantalla=citar(fila.pantalla)), ARREGLO_SONDEO


def _explica(patron: str, detalle: str) -> bool:
    return any(map(decide, re.findall(patron, detalle)))


def _defectos_de_servicio(fila: FilaTabla) -> Iterator[Hallazgo]:
    numericas = (
        (COLUMNA_A_LA_VEZ, lambda numero: numero >= A_LA_VEZ_MINIMO, MOTIVO_A_LA_VEZ, ARREGLO_A_LA_VEZ),
        (COLUMNA_REINTENTOS, lambda numero: numero <= REINTENTOS_MAXIMOS, MOTIVO_REINTENTOS, ARREGLO_REINTENTOS),
    )
    for columna, es_valido, motivo, arreglo in numericas:
        valor = limpia(fila.celdas[columna])
        numero = numero_de(valor)
        if numero is None or not es_valido(numero):
            yield fila.linea, motivo.format(valor=citar(valor), maximo=REINTENTOS_MAXIMOS), arreglo.format(
                maximo=REINTENTOS_MAXIMOS)
    for columna in COLUMNAS_SERVICIOS:
        if columna not in (COLUMNA_A_LA_VEZ, COLUMNA_REINTENTOS) and not decide(fila.celdas[columna]):
            yield fila.linea, MOTIVO_SERVICIO_SIN_DECIDIR.format(columna=columna), ARREGLO_SERVICIO_SIN_DECIDIR


# --- El presupuesto de cada pantalla, sumando todas sus fichas ---

# Una fila y la ficha donde está.
_FilaDeFicha = Tuple[DocumentoArq, LlamadasDePantalla]


def _pantallas_pasadas(fichas: Sequence[DocumentoArq]) -> Iterator[ErrorArq]:
    por_pantalla = defaultdict(list)
    for ficha in fichas:
        for fila in llamadas_de_pantallas(ficha):
            if fila.tipo == MOMENTO_ABRIR:
                por_pantalla[fila.pantalla].append((ficha, fila))
    for pantalla, propias in por_pantalla.items():
        total = _total(propias)
        if total > LLAMADAS_AL_ABRIR_SIN_MOTIVO and not any(_explica(PATRON_MOTIVO, f.detalle) for _, f in propias):
            ficha, fila = next(par for par in reversed(propias) if par[1].nombradas)
            motivo = MOTIVO_PRESUPUESTO.format(pantalla=citar(pantalla), total=total)
            arreglo = ARREGLO_PRESUPUESTO.format(maximo=LLAMADAS_AL_ABRIR_SIN_MOTIVO)
            yield _error(AQF_04, ficha, (fila.linea, motivo, arreglo))


def _total(propias: Sequence[_FilaDeFicha]) -> int:
    """La misma llamada en varias fichas es una sola: la pantalla se abre una vez."""
    distintas = Counter()
    for _, fila in propias:
        distintas |= Counter(fila.nombradas)
    return sum(distintas.values())

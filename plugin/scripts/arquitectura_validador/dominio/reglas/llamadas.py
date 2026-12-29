"""Reglas de las llamadas entre pantalla, servidor y otros servicios (AQF-04 y AQR-06).

Aquí se comprueba que la decisión está escrita y cuadra; si es buena, lo juzga el revisor."""
from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import FrozenSet, Iterator, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQF_04, AQR_06, ARREGLO_A_LA_VEZ, ARREGLO_CANTIDAD, ARREGLO_CUALES, ARREGLO_MOMENTO, ARREGLO_MOMENTO_REPETIDO,
    ARREGLO_PANTALLA_AJENA, ARREGLO_PRESUPUESTO, ARREGLO_REINTENTOS, ARREGLO_SERVICIO_SIN_DECIDIR,
    ARREGLO_SIN_MOMENTO, ARREGLO_SIN_TIEMPO_LIMITE, ARREGLO_SONDEO, ARREGLO_TEMA, ARREGLO_TEMA_REINTENTOS,
    ARREGLO_TIEMPO_LIMITE, A_LA_VEZ_MINIMO, COLUMNAS_PANTALLAS, COLUMNAS_SERVICIOS, COLUMNAS_SERVICIOS_ANTERIORES,
    COLUMNA_A_LA_VEZ, COLUMNA_REINTENTOS, COLUMNA_TIEMPO_LIMITE, HAY_PANTALLAS, LLAMADAS_AL_ABRIR_SIN_MOTIVO,
    MOMENTOS, MOMENTO_ABRIR, MOMENTO_QUIETA, MOTIVO_A_LA_VEZ, MOTIVO_CANTIDAD, MOTIVO_CUALES, MOTIVO_MOMENTO,
    MOTIVO_MOMENTO_REPETIDO, MOTIVO_PANTALLA_AJENA, MOTIVO_PRESUPUESTO, MOTIVO_REINTENTOS,
    MOTIVO_SERVICIO_SIN_DECIDIR, MOTIVO_SIN_INTERVALO, MOTIVO_SIN_MOMENTO, MOTIVO_SIN_PARADA,
    MOTIVO_SIN_TIEMPO_LIMITE, MOTIVO_TIEMPO_LIMITE, PARTE_PANTALLAS, PARTE_SERVICIOS, PATRON_DURACION,
    PATRON_INTERVALO, PATRON_MOTIVO, PATRON_PARADA, REINTENTOS_MAXIMOS, SECCION_LLAMADAS, SEPARADOR_NOMBRES,
    TEMAS_DE_LLAMADAS, TEMA_REINTENTOS,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import seccion_de
from arquitectura_validador.dominio.llamadas import LlamadasDePantalla, llamadas_de_pantallas, pantallas_de
from arquitectura_validador.dominio.partes import decide, esta_pendiente, leer_parte, limpia, numero_de, parte_de
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos, anteriores
from arquitectura_validador.dominio.reglas.secciones import (
    Forma, Temas, defectos_de_forma, defectos_de_temas, errores_de, sin_parte,
)
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.markdown import FilaTabla, subsecciones
from prd_validador.dominio.tipos import Seccion
from ux_validador.dominio.errores import citar

_ARREGLOS_DE_TEMA = tuple(
    (tema, ARREGLO_TEMA_REINTENTOS if tema == TEMA_REINTENTOS else ARREGLO_TEMA) for tema in TEMAS_DE_LLAMADAS
)


def reglas_llamadas(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    previas = anteriores(documentos)
    de_fichas = ((ficha, _defectos_de_ficha(ficha, ficha.ruta in previas)) for ficha in documentos.fichas)
    return (
        *_de_contratos(documentos),
        *(error for ficha, defectos in de_fichas for error in errores_de(ficha, AQF_04, defectos)),
        *_pantallas_pasadas(documentos.fichas),
    )


def _de_contratos(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    contratos = documentos.contratos
    if contratos is None:
        return ()
    exigida_por = CADENA_VACIA if documentos.sin_interfaz else HAY_PANTALLAS
    temas = Temas(SECCION_LLAMADAS, _ARREGLOS_DE_TEMA, exigida_por, admite_repetidos=True)
    return errores_de(contratos, AQR_06, defectos_de_temas(contratos, temas))


# --- Cada ficha ---


def _defectos_de_ficha(ficha: DocumentoArq, es_anterior: bool) -> Iterator[Hallazgo]:
    seccion = seccion_de(ficha, SECCION_LLAMADAS)
    if seccion is None:
        return
    if not subsecciones(seccion) and leer_parte(seccion.linea, seccion.cuerpo).pendiente:
        return
    yield from _defectos_de_pantallas(ficha, seccion)
    yield from _defectos_de_servicios(seccion, es_anterior)


def _defectos_de_parte(seccion: Seccion, forma: Forma) -> Iterator[Hallazgo]:
    parte = parte_de(seccion, forma.titulo)
    if parte is None:
        return iter((sin_parte(seccion.linea, SECCION_LLAMADAS, forma),))
    return defectos_de_forma(parte, forma)


def _defectos_de_pantallas(ficha: DocumentoArq, seccion: Seccion) -> Iterator[Hallazgo]:
    pantallas = pantallas_de(ficha)
    forma = Forma(PARTE_PANTALLAS, COLUMNAS_PANTALLAS, HAY_PANTALLAS if pantallas else CADENA_VACIA)
    de_forma = tuple(_defectos_de_parte(seccion, forma))
    filas = llamadas_de_pantallas(ficha)
    if de_forma or not filas:
        return iter(de_forma)
    conocidas = frozenset(pantallas)
    de_filas = (hallazgo for fila in filas for hallazgo in _defectos_de_fila(fila, conocidas))
    return iter((*de_filas, *_repetidas(filas), *_momentos_ausentes(filas, pantallas)))


def _defectos_de_servicios(seccion: Seccion, es_anterior: bool) -> Iterator[Hallazgo]:
    parte = parte_de(seccion, PARTE_SERVICIOS)
    sin_tiempo = parte is not None and any(t.encabezados == COLUMNAS_SERVICIOS_ANTERIORES for t in parte.tablas)
    if sin_tiempo and not es_anterior:
        return iter(((parte.linea, MOTIVO_SIN_TIEMPO_LIMITE, ARREGLO_SIN_TIEMPO_LIMITE),))
    columnas = COLUMNAS_SERVICIOS_ANTERIORES if sin_tiempo else COLUMNAS_SERVICIOS
    de_forma = tuple(_defectos_de_parte(seccion, Forma(PARTE_SERVICIOS, columnas)))
    if de_forma or parte is None:
        return iter(de_forma)
    return (
        hallazgo
        for fila in parte.filas(columnas)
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
    # Una ficha anterior no tiene esta columna.
    tiempo = limpia(fila.celdas.get(COLUMNA_TIEMPO_LIMITE, CADENA_VACIA))
    if COLUMNA_TIEMPO_LIMITE in fila.celdas and re.fullmatch(PATRON_DURACION, tiempo) is None:
        yield fila.linea, MOTIVO_TIEMPO_LIMITE.format(valor=citar(tiempo)), ARREGLO_TIEMPO_LIMITE
    for columna in COLUMNAS_SERVICIOS_ANTERIORES:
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
            yield error_arq(ficha.ruta, AQF_04, fila.linea, motivo=motivo, arreglo=arreglo)


def _total(propias: Sequence[_FilaDeFicha]) -> int:
    """La misma llamada en varias fichas es una sola: la pantalla se abre una vez."""
    distintas = Counter()
    for _, fila in propias:
        distintas |= Counter(fila.nombradas)
    return sum(distintas.values())

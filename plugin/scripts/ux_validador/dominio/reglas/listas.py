"""Regla UXP-09: el prototipo enseña cada lista que crece como la declara entrada.md."""
from __future__ import annotations

from typing import FrozenSet, Iterable, Optional, Sequence, Tuple

from prd_validador.dominio.tipos import ErrorValidacion
from ux_validador.constantes import (
    ARREGLO_LISTA_OTRA_FORMA, ARREGLO_LISTA_SIN_DECLARAR, ARREGLO_LISTA_SIN_ESTADOS, ARREGLO_LISTA_SIN_PANTALLA,
    ARREGLO_LISTA_SIN_REINTENTAR, ARREGLO_LISTAS_SIN_DECIDIR, AVISO_LISTAS_SIN_DECLARAR, BARRA, CARPETA_PROTOTIPO,
    CONTROL_REINTENTAR, ESTADOS_DE_LISTA, ETIQUETA_BLOQUE_NAVEGACION, FORMA_PAGINAS, FORMAS_DE_PEDIR_MAS, LINEA_ARCHIVO,
    MOTIVO_LISTA_OTRA_FORMA, MOTIVO_LISTA_SIN_DECLARAR, MOTIVO_LISTA_SIN_ESTADOS, MOTIVO_LISTA_SIN_PANTALLA,
    MOTIVO_LISTA_SIN_REINTENTAR, MOTIVO_LISTAS_SIN_SECCION, NADA_MOSTRADO, SEPARADOR_LISTADO, UXE_05, UXP_09,
)
from ux_validador.dominio.errores import citar, error_ux
from ux_validador.dominio.html import MarcaLista, Pagina
from ux_validador.dominio.listas import DeclaracionListas, ListaQueCrece

Marcas = Tuple[MarcaLista, ...]


def reglas_listas(declaracion: DeclaracionListas, pantallas: Sequence[Pagina]) -> Tuple[ErrorValidacion, ...]:
    return (
        *(error for lista in declaracion.listas for error in _errores_de_lista(lista, pantallas)),
        *(_sin_declarar(declaracion, pantallas) if declaracion.bien_escrita else ()),
    )


def error_sin_decidir() -> ErrorValidacion:
    """Una UX sin aprobar no pasa hasta que la usuaria decida cómo se recorren sus listas."""
    return error_ux(UXE_05, LINEA_ARCHIVO, motivo=MOTIVO_LISTAS_SIN_SECCION, arreglo=ARREGLO_LISTAS_SIN_DECIDIR)


def avisos_de_listas(declaracion: DeclaracionListas) -> Tuple[str, ...]:
    """Una UX aprobada antes de esta regla sigue siendo válida: se avisa, no se bloquea."""
    return () if declaracion.declarada else (AVISO_LISTAS_SIN_DECLARAR,)


def _errores_de_lista(lista: ListaQueCrece, pantallas: Sequence[Pagina]) -> Iterable[ErrorValidacion]:
    pantalla = next((pagina for pagina in pantallas if _nombre(pagina) == lista.pantalla), None)
    if pantalla is None:
        motivo = MOTIVO_LISTA_SIN_PANTALLA.format(id=lista.id, pantalla=citar(lista.pantalla))
        return (error_ux(UXP_09, lista.linea, motivo=motivo, arreglo=ARREGLO_LISTA_SIN_PANTALLA),)
    marcas = tuple(marca for pagina in pantallas for marca in _marcas_de(lista, pagina))
    posibles = (_otra_forma(lista, pantalla, marcas), _sin_estados(lista, marcas), _sin_reintentar(lista, marcas))
    return tuple(error for error in posibles if error is not None)


def _nombre(pagina: Pagina) -> str:
    """La ruta dentro de prototipo/, como se escribe en la tabla."""
    partes = pagina.ruta.parts
    # La última: el nombre de la carpeta de UX también puede ser "prototipo".
    inicio = len(partes) - partes[::-1].index(CARPETA_PROTOTIPO)
    return BARRA.join(partes[inicio:])


def _marcas_de(lista: ListaQueCrece, pagina: Pagina) -> Iterable[MarcaLista]:
    """Solo las que se ven: con `hidden` no se enseña nada."""
    return (marca for marca in pagina.listas if marca.lista == lista.id and not marca.oculta)


def _formas(marcas: Iterable[MarcaLista]) -> FrozenSet[str]:
    """Las páginas con número van en un <nav>; las demás formas, en algo que se pulsa."""
    return frozenset(
        marca.control for marca in marcas
        if marca.control in FORMAS_DE_PEDIR_MAS and _en_su_elemento(marca)
    )


def _en_su_elemento(marca: MarcaLista) -> bool:
    return marca.etiqueta == ETIQUETA_BLOQUE_NAVEGACION if marca.control == FORMA_PAGINAS else marca.se_pulsa


def _otra_forma(lista: ListaQueCrece, pantalla: Pagina, marcas: Marcas) -> Optional[ErrorValidacion]:
    en_su_pantalla, en_todas = _formas(_marcas_de(lista, pantalla)), _formas(marcas)
    if lista.forma in en_su_pantalla and en_todas == {lista.forma}:
        return None
    campos = {"id": lista.id, "forma": lista.forma, "pantalla": citar(lista.pantalla)}
    motivo = MOTIVO_LISTA_OTRA_FORMA.format(en_ella=_enumerar(en_su_pantalla), en_total=_enumerar(en_todas), **campos)
    return error_ux(
        UXP_09, lista.linea, motivo=motivo, arreglo=ARREGLO_LISTA_OTRA_FORMA.format(**campos),
    )


def _enumerar(formas: FrozenSet[str]) -> str:
    return SEPARADOR_LISTADO.join(sorted(formas)) or NADA_MOSTRADO


def _sin_estados(lista: ListaQueCrece, marcas: Marcas) -> Optional[ErrorValidacion]:
    vistos = {marca.estado for marca in marcas}
    faltan = SEPARADOR_LISTADO.join(estado for estado in ESTADOS_DE_LISTA if estado not in vistos)
    if not faltan:
        return None
    return error_ux(
        UXP_09, lista.linea, motivo=MOTIVO_LISTA_SIN_ESTADOS.format(id=lista.id, estados=faltan),
        arreglo=ARREGLO_LISTA_SIN_ESTADOS.format(id=lista.id),
    )


def _sin_reintentar(lista: ListaQueCrece, marcas: Marcas) -> Optional[ErrorValidacion]:
    if any(marca.control == CONTROL_REINTENTAR and marca.se_pulsa for marca in marcas):
        return None
    return error_ux(
        UXP_09, lista.linea, motivo=MOTIVO_LISTA_SIN_REINTENTAR.format(id=lista.id),
        arreglo=ARREGLO_LISTA_SIN_REINTENTAR.format(id=lista.id),
    )


def _sin_declarar(declaracion: DeclaracionListas, pantallas: Sequence[Pagina]) -> Iterable[ErrorValidacion]:
    declaradas = {lista.id for lista in declaracion.listas}
    primeras = {
        (_nombre(pagina), marca.lista): marca.linea
        for pagina in pantallas for marca in reversed(pagina.listas) if marca.lista not in declaradas
    }
    return (
        error_ux(
            UXP_09, linea, motivo=MOTIVO_LISTA_SIN_DECLARAR.format(pantalla=citar(pantalla), id=citar(identificador)),
            arreglo=ARREGLO_LISTA_SIN_DECLARAR,
        )
        for (pantalla, identificador), linea in primeras.items()
    )

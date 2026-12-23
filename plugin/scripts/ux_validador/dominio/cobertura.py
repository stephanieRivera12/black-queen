"""Lectura de entrada.md y cálculo de los IDs que un prototipo puede cubrir."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import FrozenSet, Mapping, Optional, Sequence, Tuple

from prd_validador.constantes import CADENA_VACIA
from prd_validador.dominio.markdown import es_fecha_valida, parsear
from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.tipos import Documento, ErrorValidacion, IdPrd, Linea
from ux_validador.constantes import (
    ARREGLO_ENTRADA_CAMPO, ARREGLO_ENTRADA_FECHA, ARREGLO_ENTRADA_SIN_FRONTMATTER, ARREGLO_ENTRADA_SIN_FUENTE,
    ARREGLO_PEDIDO_SALTO, ARREGLO_PEDIDO_VACIO, CAMPO_FECHA, CAMPO_FUENTE, CAMPO_PROYECTO, CAMPO_TIPO,
    FORMATO_ID_TAREA, MOTIVO_ENTRADA_CAMPO_INVALIDO, MOTIVO_ENTRADA_SIN_FRONTMATTER, MOTIVO_ENTRADA_SIN_FUENTE,
    MOTIVO_PEDIDO_SALTO, MOTIVO_ITEM_MAL_FORMADO, ARREGLO_ITEM_MAL_FORMADO, MOTIVO_PEDIDO_VACIO, PATRON_ID_DE_ITEM,
    PATRON_ITEM_PEDIDO, PREFIJO_ITEM_PEDIDO, PREFIJO_TAREA,
    PREFIJO_TITULO, PREFIJOS_CUBRE_PRD, PRIMER_NUMERO_TAREA, PRIMERA_LINEA_ARCHIVO, SEPARADOR_CRLF,
    SEPARADOR_LF, SEPARADOR_PERMITIDOS, TITULO_PEDIDO, UXE_01, UXE_02, UXE_03,
)
from ux_validador.dominio.errores import error_ux
from ux_validador.dominio.tipos import IdCobertura, TipoEntrada, TipoProyecto


@dataclass(frozen=True)
class Entrada:
    tipo: TipoEntrada
    proyecto: TipoProyecto
    fuente: Optional[str]
    pedido: Tuple[IdCobertura, ...]
    linea_por_id: Mapping[str, int]
    linea_fuente: int = PRIMERA_LINEA_ARCHIVO


def leer_entrada(texto: str) -> Tuple[Optional[Entrada], Tuple[ErrorValidacion, ...]]:
    documento = parsear(texto.replace(SEPARADOR_CRLF, SEPARADOR_LF))
    if documento.encabezado is None:
        return None, (_sin_frontmatter(),)
    campos = _errores_de_campos(documento)
    if not _se_puede_armar(documento):
        return None, campos
    entrada = _armar_entrada(documento)
    malformados = _errores_de_items_mal_formados(documento)
    return entrada, (*campos, *_errores_de_fuente(entrada), *malformados, *_errores_de_pedido(entrada))


def ids_disponibles(
    entrada: Entrada, prd: Optional[Documento]
) -> Tuple[FrozenSet[IdCobertura], FrozenSet[IdCobertura]]:
    """Devuelve (aceptados, obligatorios): lo que un data-cubre puede nombrar y lo que debe quedar cubierto."""
    if entrada.tipo is not TipoEntrada.PRD:
        pedido = frozenset(entrada.pedido)
        return pedido, pedido
    if prd is None:
        return frozenset(), frozenset()
    return _aceptados_del_prd(prd), frozenset(IdCobertura(i) for i in historias_definidas(prd))


# --- Frontmatter --------------------------------------------------------------------------------

def _sin_frontmatter() -> ErrorValidacion:
    return error_ux(
        UXE_01, PRIMERA_LINEA_ARCHIVO, motivo=MOTIVO_ENTRADA_SIN_FRONTMATTER, arreglo=ARREGLO_ENTRADA_SIN_FRONTMATTER,
    )


def _linea_de_campo(documento: Documento, campo: str) -> int:
    marca = f"{campo}:"
    cabecera = documento.lineas[:documento.linea_fin_encabezado]
    return next((linea.numero for linea in cabecera if linea.texto.startswith(marca)), PRIMERA_LINEA_ARCHIVO)


def _campo_invalido(documento: Documento, campo: str, arreglo: str) -> ErrorValidacion:
    valor = (documento.encabezado or {}).get(campo, CADENA_VACIA)
    return error_ux(
        UXE_01, _linea_de_campo(documento, campo),
        motivo=MOTIVO_ENTRADA_CAMPO_INVALIDO.format(campo=campo, valor=valor), arreglo=arreglo,
    )


def _errores_de_campos(documento: Documento) -> Tuple[ErrorValidacion, ...]:
    encabezado = documento.encabezado or {}
    tipos = tuple(tipo.value for tipo in TipoEntrada)
    proyectos = tuple(proyecto.value for proyecto in TipoProyecto)
    revisiones = (
        (CAMPO_TIPO, encabezado.get(CAMPO_TIPO) in tipos, ARREGLO_ENTRADA_CAMPO.format(permitidos=SEPARADOR_PERMITIDOS.join(tipos))),
        (CAMPO_PROYECTO, encabezado.get(CAMPO_PROYECTO) in proyectos,
         ARREGLO_ENTRADA_CAMPO.format(permitidos=SEPARADOR_PERMITIDOS.join(proyectos))),
        (CAMPO_FECHA, es_fecha_valida(encabezado.get(CAMPO_FECHA, CADENA_VACIA)), ARREGLO_ENTRADA_FECHA),
    )
    return tuple(_campo_invalido(documento, campo, arreglo) for campo, valido, arreglo in revisiones if not valido)


def _se_puede_armar(documento: Documento) -> bool:
    """Sin tipo y proyecto válidos no hay entrada; una fecha mala no impide leer el resto."""
    encabezado = documento.encabezado or {}
    return (
        encabezado.get(CAMPO_TIPO) in tuple(tipo.value for tipo in TipoEntrada)
        and encabezado.get(CAMPO_PROYECTO) in tuple(proyecto.value for proyecto in TipoProyecto)
    )


def _armar_entrada(documento: Documento) -> Entrada:
    encabezado = documento.encabezado or {}
    pedido = _items_del_pedido(documento.lineas[documento.linea_fin_encabezado:])
    return Entrada(
        tipo=TipoEntrada(encabezado[CAMPO_TIPO]),
        proyecto=TipoProyecto(encabezado[CAMPO_PROYECTO]),
        fuente=encabezado.get(CAMPO_FUENTE) or None,
        linea_fuente=_linea_de_campo(documento, CAMPO_FUENTE),
        pedido=tuple(IdCobertura(linea[0]) for linea in pedido),
        linea_por_id={identificador: numero for identificador, numero in reversed(pedido)},
    )


# --- Pedido -------------------------------------------------------------------------------------

def _lineas_del_pedido(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    desde_pedido = tuple(lineas)
    inicio = next((i for i, linea in enumerate(desde_pedido) if linea.texto.strip() == TITULO_PEDIDO), None)
    if inicio is None:
        return ()
    resto = desde_pedido[inicio + 1:]
    fin = next((i for i, linea in enumerate(resto) if linea.texto.startswith(PREFIJO_TITULO)), len(resto))
    return resto[:fin]


def _items_del_pedido(lineas: Sequence[Linea]) -> Tuple[Tuple[str, int], ...]:
    coincidencias = ((re.match(PATRON_ITEM_PEDIDO, linea.texto.rstrip()), linea.numero) for linea in _lineas_del_pedido(lineas))
    return tuple((coincidencia.group(1), numero) for coincidencia, numero in coincidencias if coincidencia)


def _errores_de_items_mal_formados(documento: Documento) -> Tuple[ErrorValidacion, ...]:
    lineas = _lineas_del_pedido(documento.lineas[documento.linea_fin_encabezado:])
    malas = tuple(
        linea for linea in lineas
        if linea.texto.startswith(PREFIJO_ITEM_PEDIDO) and not re.match(PATRON_ITEM_PEDIDO, linea.texto.rstrip())
    )
    return tuple(_error_de_item(linea) for linea in malas)


def _error_de_item(linea: Linea) -> ErrorValidacion:
    identificador = re.match(PATRON_ID_DE_ITEM, linea.texto).group(1)
    return error_ux(
        UXE_03, linea.numero, motivo=MOTIVO_ITEM_MAL_FORMADO.format(id=identificador), arreglo=ARREGLO_ITEM_MAL_FORMADO,
    )


def _id_tarea(numero: int) -> str:
    return FORMATO_ID_TAREA.format(prefijo=PREFIJO_TAREA, numero=numero)


def _primer_salto(entrada: Entrada) -> Optional[Tuple[str, str]]:
    esperados = (_id_tarea(numero) for numero in range(PRIMER_NUMERO_TAREA, PRIMER_NUMERO_TAREA + len(entrada.pedido)))
    pares = zip(esperados, entrada.pedido)
    return next(((esperado, hallado) for esperado, hallado in pares if esperado != hallado), None)


def _linea_del_salto(entrada: Entrada, hallado: str) -> int:
    return entrada.linea_por_id[hallado]


def _errores_de_pedido(entrada: Entrada) -> Tuple[ErrorValidacion, ...]:
    if entrada.tipo is TipoEntrada.PRD:
        return ()
    if not entrada.pedido:
        return (error_ux(UXE_03, PRIMERA_LINEA_ARCHIVO, motivo=MOTIVO_PEDIDO_VACIO, arreglo=ARREGLO_PEDIDO_VACIO),)
    salto = _primer_salto(entrada)
    if salto is None:
        return ()
    esperado, hallado = salto
    return (error_ux(
        UXE_03, _linea_del_salto(entrada, hallado),
        motivo=MOTIVO_PEDIDO_SALTO.format(esperado=esperado, encontrado=hallado), arreglo=ARREGLO_PEDIDO_SALTO,
    ),)


def _errores_de_fuente(entrada: Entrada) -> Tuple[ErrorValidacion, ...]:
    if entrada.tipo is not TipoEntrada.PRD or entrada.fuente:
        return ()
    return (error_ux(UXE_02, entrada.linea_fuente, motivo=MOTIVO_ENTRADA_SIN_FUENTE, arreglo=ARREGLO_ENTRADA_SIN_FUENTE),)


# --- IDs del PRD --------------------------------------------------------------------------------

def _prefijo(identificador: str) -> Optional[str]:
    coincidencia = IdPrd.desde_texto(identificador)
    return coincidencia.prefijo if coincidencia else None


def _aceptados_del_prd(prd: Documento) -> FrozenSet[IdCobertura]:
    return frozenset(
        IdCobertura(identificador) for identificador in ids_definidos(prd) if _prefijo(identificador) in PREFIJOS_CUBRE_PRD
    )

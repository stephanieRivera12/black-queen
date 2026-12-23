"""Reglas de los diagramas: solo tipos permitidos, sin contenido activo y sin sintaxis rota (AQG-02),
y los diagramas generales que no pueden faltar (AQG-01, AQG-03)."""
from __future__ import annotations

import re
from typing import FrozenSet, Iterator, Match, Sequence, Tuple

from arquitectura_validador.constantes import (
    AQG_01, AQG_02, AQG_03, ARREGLO_DELIMITADORES, ARREGLO_END, ARREGLO_FLECHA, ARREGLO_LLAVES, ARREGLO_PRE,
    ARREGLO_PROHIBIDO, ARREGLO_SANGRADO, ARREGLO_SIN_CERRAR, ARREGLO_TIPO, ARREGLO_VACIO, COMILLA, DIAGRAMA_ERD,
    DIAGRAMA_GENERAL, FIN_DE_SENTENCIA_MERMAID, LLAVE_ABRE, LLAVE_CIERRA, MARCA_DATOS_DE_NODO, MOTIVO_CLICK,
    MOTIVO_DELIMITADORES, MOTIVO_END, MOTIVO_ERD_FALTAN, MOTIVO_ERD_SOBRAN, MOTIVO_FLECHA, MOTIVO_IMG,
    MOTIVO_INSTRUCCION_SECUENCIA, MOTIVO_LLAVES, MOTIVO_PRE, MOTIVO_PROHIBIDO, MOTIVO_SANGRADO, MOTIVO_SIN_CERRAR,
    MOTIVO_TIPO, MOTIVO_VACIO, PARES_DE_DELIMITADORES, PATRONES_PROHIBIDOS_MERMAID, PATRON_APERTURA_SECUENCIA,
    PATRON_CLAVE_IMG, PATRON_CLICK_MERMAID, PATRON_END, PATRON_END_SECUENCIA, PATRON_ESTEREOTIPO_MERMAID,
    PATRON_ETIQUETA, PATRON_ETIQUETA_PRE, PATRON_FLECHA_AL_FINAL, PATRON_FORMA_ASIMETRICA,
    PATRON_INSTRUCCION_SECUENCIA, PATRON_NO_DELIMITADOR, PATRON_PRIMERA_COLUMNA, PATRON_SUBGRAPH,
    PATRON_TEXTO_ENTRE_COMILLAS, SEPARADOR_MENSAJE_MERMAID, SECCION_ENTIDADES, SEPARADOR_MOTIVOS, SEPARADOR_NOMBRES,
    SEPARADOR_TIPOS,
    TIPOS_MERMAID, TIPO_ER, TIPO_ESTADOS, TIPO_FLOWCHART, TIPO_SECUENCIA, TRAMO_NOTA,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo, error_arq
from arquitectura_validador.dominio.lectura import seccion_de, tiene_contenido
from arquitectura_validador.dominio.mermaid import (
    bloques_de_tipo, bloques_mermaid, entidades_del_erd, lineas_con_contenido, sin_tramos,
)
from arquitectura_validador.dominio.reglas.general import Generales, entidades_del_modelo, modelo_sin_datos
from arquitectura_validador.dominio.tipos import BloqueMermaid, DocumentoArq, NombreEntidad
from prd_validador.constantes import CADENA_VACIA, LINEA_INICIAL, SEPARADOR_LINEAS
from prd_validador.dominio.tipos import Linea

def reglas_mermaid(documento: DocumentoArq) -> Tuple[ErrorArq, ...]:
    hallazgos = (*_hallazgos_de_bloques(documento.lineas), *_etiquetas_pre(documento.lineas))
    return tuple(
        error_arq(documento.ruta, AQG_02, linea, motivo=motivo, arreglo=arreglo)
        for linea, motivo, arreglo in hallazgos
    )


def reglas_diagramas_generales(generales: Generales) -> Tuple[ErrorArq, ...]:
    """El diagrama general, el ERD (AQG-01) y que este dibuje las mismas entidades que el texto (AQG-03)."""
    return (*_diagrama_general(generales.readme), *_erd_del_modelo(generales.modelo))


def _diagrama_general(readme: DocumentoArq) -> Iterator[ErrorArq]:
    if not bloques_de_tipo(readme.lineas, TIPO_FLOWCHART):
        yield error_arq(readme.ruta, AQG_01, LINEA_INICIAL, diagrama=DIAGRAMA_GENERAL)


def _erd_del_modelo(modelo: DocumentoArq) -> Iterator[ErrorArq]:
    entidades = seccion_de(modelo, SECCION_ENTIDADES)
    if entidades is None or not tiene_contenido(modelo, entidades):  # Ya es AQR-01.
        return
    bloques = bloques_de_tipo(modelo.lineas, TIPO_ER)
    descritas = entidades_del_modelo(modelo)
    if not bloques:
        if not modelo_sin_datos(modelo):
            yield error_arq(modelo.ruta, AQG_01, LINEA_INICIAL, diagrama=DIAGRAMA_ERD)
        return
    dibujadas = frozenset().union(*map(entidades_del_erd, bloques))
    if dibujadas != descritas:
        motivo = _diferencias(dibujadas - descritas, descritas - dibujadas)
        yield error_arq(modelo.ruta, AQG_03, bloques[0].linea, motivo=motivo)


def _diferencias(sobran: FrozenSet[NombreEntidad], faltan: FrozenSet[NombreEntidad]) -> str:
    return SEPARADOR_MOTIVOS.join(
        motivo.format(nombres=SEPARADOR_NOMBRES.join(sorted(nombres)))
        for motivo, nombres in ((MOTIVO_ERD_SOBRAN, sobran), (MOTIVO_ERD_FALTAN, faltan))
        if nombres
    )


def _hallazgos_de_bloques(lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    textos = {linea.numero: linea.texto for linea in lineas}
    for bloque in bloques_mermaid(lineas):
        if not re.match(PATRON_PRIMERA_COLUMNA, textos[bloque.linea]):
            yield bloque.linea, MOTIVO_SANGRADO, ARREGLO_SANGRADO
        yield from _hallazgos(bloque)


def _etiquetas_pre(lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    return (
        (linea.numero, MOTIVO_PRE, ARREGLO_PRE)
        for linea in lineas
        if re.search(PATRON_ETIQUETA_PRE, linea.texto)
    )


def _hallazgos(bloque: BloqueMermaid) -> Iterator[Hallazgo]:
    if not bloque.cerrado:
        yield bloque.linea, MOTIVO_SIN_CERRAR, ARREGLO_SIN_CERRAR
    yield from _prohibidos(bloque)
    if bloque.cerrado:
        yield from _dibujo(bloque)


def _prohibidos(bloque: BloqueMermaid) -> Iterator[Hallazgo]:
    yield from _texto_prohibido(bloque.lineas)
    yield from _instrucciones(bloque.lineas, PATRON_CLICK_MERMAID, MOTIVO_CLICK)
    if bloque.tipo == TIPO_SECUENCIA:
        yield from _instrucciones(bloque.lineas, PATRON_INSTRUCCION_SECUENCIA, MOTIVO_INSTRUCCION_SECUENCIA)
    if bloque.tipo == TIPO_FLOWCHART:
        yield from _imagenes(bloque.lineas)


def _texto_prohibido(lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    for linea in lineas:
        texto = re.sub(PATRON_ESTEREOTIPO_MERMAID, CADENA_VACIA, linea.texto)
        hallados = (nombre for patron, nombre in PATRONES_PROHIBIDOS_MERMAID if re.search(patron, texto))
        for hallazgo in hallados:
            yield _prohibido(linea.numero, hallazgo)


def _instrucciones(lineas: Sequence[Linea], patron: str, nombre: str) -> Iterator[Hallazgo]:
    """Sin mirar comillas: una suelta no puede apagar la detección."""
    return (
        _prohibido(linea.numero, nombre)
        for linea in lineas
        if any(re.match(patron, sentencia) for sentencia in _sentencias(linea))
    )


def _imagenes(lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    """`img:` en cualquier parte de un bloque con datos de nodo `@{ }`, aunque el `:` quede en otra línea."""
    texto = SEPARADOR_LINEAS.join(linea.texto for linea in lineas)
    if MARCA_DATOS_DE_NODO not in texto:
        return iter(())
    return (_prohibido(lineas[i].numero, MOTIVO_IMG) for i in _indices_de_linea(texto, PATRON_CLAVE_IMG))


def _indices_de_linea(texto: str, patron: str) -> Sequence[int]:
    """Las líneas, desde 0, donde empieza una coincidencia; sin repetir y contando los saltos una sola vez."""
    indices, linea, contado = [], 0, 0
    for hallado in re.finditer(patron, texto):
        linea += texto.count(SEPARADOR_LINEAS, contado, hallado.start())
        contado = hallado.start()
        indices.append(linea)
    return tuple(dict.fromkeys(indices))


def _prohibido(linea: int, hallazgo: str) -> Hallazgo:
    return linea, MOTIVO_PROHIBIDO.format(hallazgo=hallazgo), ARREGLO_PROHIBIDO


def _dibujo(bloque: BloqueMermaid) -> Iterator[Hallazgo]:
    """El tipo y, si es un diagrama permitido con contenido, su sintaxis."""
    contenido = lineas_con_contenido(bloque.lineas)
    if bloque.tipo and bloque.tipo not in TIPOS_MERMAID:
        permitidos = SEPARADOR_TIPOS.join(TIPOS_MERMAID)
        yield bloque.linea, MOTIVO_TIPO.format(tipo=bloque.tipo), ARREGLO_TIPO.format(permitidos=permitidos)
    elif not _tiene_dibujo(contenido):
        yield bloque.linea, MOTIVO_VACIO, ARREGLO_VACIO
    else:
        yield from _sintaxis(bloque, _sin_texto_citado(bloque.tipo, contenido))


def _sin_texto_citado(tipo: str, lineas: Sequence[Linea]) -> Sequence[Linea]:
    # En una secuencia la comilla es texto libre del mensaje: unir líneas escondería sus `end`.
    return lineas if tipo == TIPO_SECUENCIA else _sin_comillas(lineas)


def _tiene_dibujo(contenido: Sequence[Linea]) -> bool:
    """Dice algo además de declarar el tipo, en otra línea o tras un `;`."""
    tras_el_tipo = _sentencias(contenido[0])[1:] if contenido else ()
    return bool(contenido[1:]) or any(sentencia.strip() for sentencia in tras_el_tipo)


def _sintaxis(bloque: BloqueMermaid, lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    if _termina_en_flecha(bloque.tipo, lineas[-1]):
        yield lineas[-1].numero, MOTIVO_FLECHA, ARREGLO_FLECHA
    if bloque.tipo == TIPO_FLOWCHART:
        yield from _sintaxis_flowchart(bloque.linea, lineas)
    if bloque.tipo == TIPO_SECUENCIA and _faltan_end(lineas, (PATRON_APERTURA_SECUENCIA, PATRON_END_SECUENCIA)):
        yield bloque.linea, MOTIVO_END, ARREGLO_END
    if bloque.tipo in (TIPO_ER, TIPO_ESTADOS) and _llaves_descuadradas(lineas):
        yield bloque.linea, MOTIVO_LLAVES, ARREGLO_LLAVES


def _sintaxis_flowchart(inicio: int, lineas: Sequence[Linea]) -> Iterator[Hallazgo]:
    if _faltan_end(lineas, (PATRON_SUBGRAPH, PATRON_END)):
        yield inicio, MOTIVO_END, ARREGLO_END
    for linea in lineas:
        if not _delimitadores_balanceados(linea.texto):
            yield linea.numero, MOTIVO_DELIMITADORES, ARREGLO_DELIMITADORES


def _sin_comillas(lineas: Sequence[Linea]) -> Tuple[Linea, ...]:
    """Las líneas sin el texto entre comillas; una etiqueta de varias líneas queda en la primera."""
    return tuple(
        Linea(grupo[0].numero, re.sub(PATRON_TEXTO_ENTRE_COMILLAS, CADENA_VACIA, _unidas(grupo)))
        for grupo in _por_etiqueta(lineas)
    )


def _por_etiqueta(lineas: Sequence[Linea]) -> Sequence[Sequence[Linea]]:
    """Juntas, las líneas que comparten unas comillas. Acumula en listas: concatenar costaría tiempo cuadrático."""
    grupos, abierta = [], False
    for linea in lineas:
        if abierta:
            grupos[-1].append(linea)
        else:
            grupos.append([linea])
        abierta ^= linea.texto.count(COMILLA) % 2 == 1
    return grupos


def _unidas(grupo: Sequence[Linea]) -> str:
    return SEPARADOR_LINEAS.join(linea.texto for linea in grupo)


def _sentencias(linea: Linea) -> Sequence[str]:
    return linea.texto.split(FIN_DE_SENTENCIA_MERMAID)


def _termina_en_flecha(tipo: str, ultima: Linea) -> bool:
    es_texto_libre = tipo != TIPO_FLOWCHART and SEPARADOR_MENSAJE_MERMAID in ultima.texto
    return not es_texto_libre and re.search(PATRON_FLECHA_AL_FINAL, ultima.texto) is not None


def _faltan_end(lineas: Sequence[Linea], patrones: Tuple[str, str]) -> bool:
    """Las aperturas y los `end` no cuadran."""
    sentencias = tuple(sentencia for linea in lineas for sentencia in _sentencias(linea))
    aperturas, cierres = (sum(1 for s in sentencias if re.match(patron, s)) for patron in patrones)
    return aperturas != cierres


def _delimitadores_balanceados(texto: str) -> bool:
    # La forma `id>texto]` cierra sin abrir: se prueba también sin ella.
    return _balanceado(texto) or _balanceado(re.sub(PATRON_FORMA_ASIMETRICA, _sin_forma_cerrada, texto))


def _sin_forma_cerrada(forma: Match[str]) -> str:
    return CADENA_VACIA if forma.group("cierre") else forma.group()


def _balanceado(texto: str) -> bool:
    """Un cierre quita su pareja de la cima; lo demás se acumula y delata el desbalance."""
    pila = []
    for delimitador in re.sub(PATRON_NO_DELIMITADOR, CADENA_VACIA, texto):
        if pila and pila[-1] + delimitador in PARES_DE_DELIMITADORES:
            pila.pop()
        else:
            pila.append(delimitador)
    return not pila


def _llaves_descuadradas(lineas: Sequence[Linea]) -> bool:
    # Con una etiqueta `: texto`, la llave final es parte del texto.
    textos = tuple(
        linea.texto.strip() for linea in sin_tramos(lineas, TRAMO_NOTA)
        if not re.search(PATRON_ETIQUETA, linea.texto)
    )
    abren = sum(1 for texto in textos if texto.endswith(LLAVE_ABRE))
    cierran = sum(1 for texto in textos if texto.endswith(LLAVE_CIERRA) and LLAVE_ABRE not in texto)
    return abren != cierran

"""Qué parte del código puede usar a cuál (AQR-09).

Si la tabla coincide con las carpetas y los ADR, lo juzga el revisor."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterator, Mapping, Set, Tuple

from arquitectura_validador.constantes import (
    AQR_09, ARREGLO_CIRCULO, ARREGLO_PARTE_CON_COMA, ARREGLO_PARTE_REPETIDA, ARREGLO_PARTE_SIN_LUGAR,
    ARREGLO_PARTE_SIN_NOMBRE, ARREGLO_QUITA_EL_USO, ARREGLO_REGLAS_USAN, ARREGLO_SIN_REGLAS_DEL_NEGOCIO,
    ARREGLO_USO, COLUMNAS_DEPENDENCIAS, COLUMNA_PARTE, COLUMNA_PUEDE_USAR, COLUMNA_VIVE, MOTIVO_CIRCULO,
    MOTIVO_PARTE_CON_COMA, MOTIVO_PARTE_REPETIDA, MOTIVO_PARTE_SIN_LUGAR, MOTIVO_PARTE_SIN_NOMBRE,
    MOTIVO_PARTE_SIN_USO, MOTIVO_REGLAS_USAN, MOTIVO_SE_USA_A_SI_MISMA, MOTIVO_SIN_REGLAS_DEL_NEGOCIO,
    MOTIVO_USA_ARRANQUE, MOTIVO_USA_INEXISTENTE, MOTIVO_USA_TODO, PARTE_ARRANQUE, PARTE_REGLAS, PUNTO_FINAL,
    SECCION_DEPENDENCIAS, SEPARADOR_CIRCULO, USA_NADA, USA_TODO,
)
from arquitectura_validador.dominio.errores import ErrorArq, Hallazgo
from arquitectura_validador.dominio.partes import decide, esta_pendiente, limpia
from arquitectura_validador.dominio.reglas.exigencias import DocumentosExigidos
from arquitectura_validador.dominio.reglas.secciones import Forma, errores_de, leer_tabla
from arquitectura_validador.dominio.tipos import DocumentoArq
from prd_validador.constantes import SEPARADOR_LISTA
from prd_validador.dominio.markdown import FilaTabla, normalizar_comparacion
from ux_validador.constantes import ESPACIO
from ux_validador.dominio.errores import citar

_FORMA = Forma(SECCION_DEPENDENCIAS, COLUMNAS_DEPENDENCIAS)
_REGLAS, _ARRANQUE, _NADA, _TODO = map(normalizar_comparacion, (PARTE_REGLAS, PARTE_ARRANQUE, USA_NADA, USA_TODO))


@dataclass(frozen=True)
class _ParteDelCodigo:
    fila: FilaTabla
    nombre: str
    # Lo que dice Puede usar, nombre por nombre.
    usa: Tuple[str, ...]

    @property
    def clave(self) -> str:
        return normalizar_comparacion(self.nombre)

    @property
    def claves_que_usa(self) -> Tuple[str, ...]:
        return tuple(map(normalizar_comparacion, self.usa))


_Partes = Mapping[str, _ParteDelCodigo]


def reglas_dependencias(documentos: DocumentosExigidos) -> Tuple[ErrorArq, ...]:
    rfc = documentos.rfc
    return () if rfc is None else errores_de(rfc, AQR_09, defectos_de_dependencias(rfc))


def defectos_de_dependencias(documento: DocumentoArq) -> Iterator[Hallazgo]:
    tabla = leer_tabla(documento, _FORMA)
    if tabla is None:
        return
    yield from tabla.defectos
    if not tabla.filas:
        return
    leidas = tuple(map(_leer, tabla.filas))
    partes = {parte.clave: parte for parte in leidas}
    if _REGLAS not in partes:
        yield tabla.linea, MOTIVO_SIN_REGLAS_DEL_NEGOCIO, ARREGLO_SIN_REGLAS_DEL_NEGOCIO
    yield from _repetidas(leidas, partes)
    yield from (h for parte in leidas if not esta_pendiente(parte.fila) for h in _defectos_de_parte(parte, partes))
    yield from _circulo(partes)


def _leer(fila: FilaTabla) -> _ParteDelCodigo:
    usadas = map(_nombre, fila.celdas[COLUMNA_PUEDE_USAR].split(SEPARADOR_LISTA))
    return _ParteDelCodigo(fila, _nombre(fila.celdas[COLUMNA_PARTE]), tuple(filter(None, usadas)))


def _nombre(texto: str) -> str:
    """Sin adornos, punto final ni espacios repetidos: no cambian de qué parte se habla."""
    return ESPACIO.join(limpia(limpia(texto).rstrip(PUNTO_FINAL)).split())


def _repetidas(leidas: Tuple[_ParteDelCodigo, ...], partes: _Partes) -> Iterator[Hallazgo]:
    veces = Counter(parte.clave for parte in leidas)
    return (
        (parte.fila.linea, MOTIVO_PARTE_REPETIDA.format(parte=citar(parte.nombre)), ARREGLO_PARTE_REPETIDA)
        for clave, parte in partes.items() if veces[clave] > 1
    )


def _defectos_de_parte(parte: _ParteDelCodigo, partes: _Partes) -> Iterator[Hallazgo]:
    linea, nombre = parte.fila.linea, citar(parte.nombre)
    if parte.clave in (_NADA, _TODO) or not decide(parte.nombre):
        yield linea, MOTIVO_PARTE_SIN_NOMBRE, ARREGLO_PARTE_SIN_NOMBRE
    if SEPARADOR_LISTA in parte.nombre:
        yield linea, MOTIVO_PARTE_CON_COMA.format(parte=nombre), ARREGLO_PARTE_CON_COMA
    if not decide(parte.fila.celdas[COLUMNA_VIVE]):
        yield linea, MOTIVO_PARTE_SIN_LUGAR.format(parte=nombre), ARREGLO_PARTE_SIN_LUGAR
    if parte.clave == _REGLAS:
        yield from _defectos_de_las_reglas(parte)
    elif parte.claves_que_usa == (_TODO,):
        if parte.clave != _ARRANQUE:
            yield linea, MOTIVO_USA_TODO.format(parte=nombre), ARREGLO_USO
    elif not parte.usa:
        yield linea, MOTIVO_PARTE_SIN_USO.format(parte=nombre), ARREGLO_USO
    elif parte.claves_que_usa != (_NADA,):
        yield from _usos_rechazados(parte, partes)


def _defectos_de_las_reglas(reglas: _ParteDelCodigo) -> Iterator[Hallazgo]:
    if reglas.claves_que_usa != (_NADA,):
        valor = citar(limpia(reglas.fila.celdas[COLUMNA_PUEDE_USAR]))
        yield reglas.fila.linea, MOTIVO_REGLAS_USAN.format(valor=valor), ARREGLO_REGLAS_USAN


def _usos_rechazados(parte: _ParteDelCodigo, partes: _Partes) -> Iterator[Hallazgo]:
    linea, nombre = parte.fila.linea, citar(parte.nombre)
    for usada, clave in zip(parte.usa, parte.claves_que_usa):
        if clave == parte.clave:
            yield linea, MOTIVO_SE_USA_A_SI_MISMA.format(parte=nombre), ARREGLO_QUITA_EL_USO
        elif clave == _ARRANQUE:
            yield linea, MOTIVO_USA_ARRANQUE.format(parte=nombre, usada=citar(usada)), ARREGLO_QUITA_EL_USO
        elif clave not in partes:
            yield linea, MOTIVO_USA_INEXISTENTE.format(parte=nombre, usada=citar(usada)), ARREGLO_USO


def _circulo(partes: _Partes) -> Iterator[Hallazgo]:
    """El primero que haya, entero. Un uso que ya se rechazó por otro motivo no cuenta."""
    circulo = _primer_circulo({clave: _usos_validos(parte, partes) for clave, parte in partes.items()})
    if circulo:
        nombres = SEPARADOR_CIRCULO.join(citar(partes[clave].nombre) for clave in circulo)
        yield partes[circulo[0]].fila.linea, MOTIVO_CIRCULO.format(circulo=nombres), ARREGLO_CIRCULO


def _usos_validos(parte: _ParteDelCodigo, partes: _Partes) -> Tuple[str, ...]:
    rechazados = (parte.clave, _ARRANQUE)
    usa = () if parte.clave == _REGLAS else parte.claves_que_usa
    return tuple(clave for clave in usa if clave in partes and clave not in rechazados)


def _primer_circulo(usos: Mapping[str, Tuple[str, ...]]) -> Tuple[str, ...]:
    """Avanza de uso en uso: volver a una parte del camino lo cierra. Sin recursión, que tiene un largo máximo."""
    terminadas: Set[str] = set()
    for inicio in usos:
        # Cada parte del camino, con los usos que le quedan por mirar.
        camino = {} if inicio in terminadas else {inicio: iter(usos[inicio])}
        while camino:
            por_mirar = camino[next(reversed(camino))]
            usada = next((clave for clave in por_mirar if clave not in terminadas), None)
            if usada is None:
                terminada, _ = camino.popitem()
                terminadas.add(terminada)
            elif usada in camino:
                recorrido = tuple(camino)
                return (*recorrido[recorrido.index(usada):], usada)
            else:
                camino[usada] = iter(usos[usada])
    return ()

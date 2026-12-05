"""Ayudas compartidas por las pruebas de las reglas."""
from typing import List

from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento


def codigos(texto: str, modo: Modo = Modo.NORMAL) -> List[str]:
    return [error.codigo for error in validar_documento(parsear(texto), modo).errores]


def sin_seccion(texto: str, numero: int) -> str:
    inicio = texto.index(f"## {numero}. ")
    siguiente = texto.find(f"## {numero + 1}. ")
    return texto[:inicio] + (texto[siguiente:] if siguiente != -1 else "")

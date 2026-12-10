from __future__ import annotations

from prd_validador.constantes import FALLOS_MINIMOS


def es_lista_de_textos(valor: object) -> bool:
    return isinstance(valor, list) and all(isinstance(elemento, str) for elemento in valor)


def son_fallos_validos(valor: object) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= FALLOS_MINIMOS

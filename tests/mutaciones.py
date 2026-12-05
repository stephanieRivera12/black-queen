"""Un defecto por código de error, aplicado sobre ejemplo-prd.md."""
from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class Mutacion:
    buscar: str
    reemplazar: str


def aplicar(texto: str, mutacion: Mutacion) -> str:
    apariciones = texto.count(mutacion.buscar)
    assert apariciones == 1, (
        f"'{mutacion.buscar}' aparece {apariciones} veces en el ejemplo; debe aparecer una"
    )
    return texto.replace(mutacion.buscar, mutacion.reemplazar)


MUTACIONES: Mapping[str, Mutacion] = {
    "ENC-01": Mutacion("---\ntitulo: Recordatorios", "titulo: Recordatorios"),
    "ENC-02": Mutacion("autora: Stephany Rivera\n", ""),
    "ENC-03": Mutacion("estado: borrador", "estado: pendiente"),
    "SEC-01": Mutacion("## 1. Resumen\n", ""),
    "SEC-02": Mutacion("## 3. Usuarios y propuesta de valor", "## 3.  Usuarios y propuesta de valor"),
    "SEC-03": Mutacion("## 11. Mercado y competencia", "## 12. Mercado y competencia"),
}

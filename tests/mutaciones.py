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
    "IDS-01": Mutacion("| NG-002 | Enviar", "| NG-2 | Enviar"),
    "IDS-02": Mutacion("| NG-002 | Enviar", "| NG-001 | Enviar"),
    "ACL-01": Mutacion(
        "Es una muestra pequeña y no una medición.",
        "Es una muestra pequeña y no una medición. [POR ACLARAR: tamaño de la muestra]",
    ),
    "SUP-01": Mutacion("| SUP-002 | usabilidad |", "| SUP-002 | comercial |"),
    "SUP-02": Mutacion("Observar a 5 dueños programando su primer recordatorio", ""),
    "SUP-03": Mutacion("| RES-001, FR-003 |", "| RES-001, FR-099 |"),
}

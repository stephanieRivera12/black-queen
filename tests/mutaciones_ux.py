"""Un defecto por código UXD, aplicado sobre ejemplos/DESIGN.md."""
from dataclasses import dataclass
from typing import Mapping, Optional, Tuple

from tests.mutaciones import Mutacion

PRIMERA_LINEA = None
CUALQUIER_LINEA = "*"
# marcador, desplazamiento: la línea esperada es la del marcador más el desplazamiento.
Marca = Tuple[str, int]


@dataclass(frozen=True)
class CasoUx:
    mutacion: Mutacion
    # código esperado -> dónde (PRIMERA_LINEA, CUALQUIER_LINEA o una marca del texto mutado)
    esperado: Mapping[str, object]


FILA_WARNING_BORDER = "| warning-border | #E8C26B | --color-warning-border | Borde: Aviso que pide atención |\n"

CASOS_UX: Mapping[str, CasoUx] = {
    "UXD-01": CasoUx(
        Mutacion("## Do's and Don'ts", "## Dos and Donts"), {"UXD-01": PRIMERA_LINEA}
    ),
    "UXD-01:subseccion": CasoUx(
        Mutacion("### Border Radius", "### Corners"),
        {
            "UXD-01": ("## Tokens — Spacing & Shapes", 0),
            "UXD-02": ("### Corners", 2),
            "UXD-05": CUALQUIER_LINEA,
        },
    ),
    "UXD-02:columnas": CasoUx(
        Mutacion("### Spacing Scale\n\n| Name | Value |", "### Spacing Scale\n\n| Name | Valor |"),
        {"UXD-02": ("| Name | Valor |", 0), "UXD-05": CUALQUIER_LINEA},
    ),
    "UXD-02:token": CasoUx(
        Mutacion("--color-ink |", "--Color-ink |"), {"UXD-02": ("--Color-ink", 0)}
    ),
    "UXD-02:repetido": CasoUx(
        Mutacion("| body | #4A5240 | --color-body |", "| body | #4A5240 | --color-ink |"),
        {"UXD-02": ("| body | #4A5240 | --color-ink |", 0)},
    ),
    "UXD-02:valor": CasoUx(
        Mutacion("| 0 1px 2px rgba(38, 48, 26, 0.12) |", "| 0 1px; } body { color: red |"),
        {"UXD-02": ("| 0 1px; }", 0)},
    ),
    "UXD-03": CasoUx(
        Mutacion(FILA_WARNING_BORDER, ""), {"UXD-03": ("| primary | #5B6B2F", 0)}
    ),
    "UXD-04:componente": CasoUx(
        Mutacion("### toast\n", "### toasts\n"), {"UXD-04": PRIMERA_LINEA}
    ),
    "UXD-04:estado": CasoUx(
        Mutacion("| button primary | hover | Fondo un paso más oscuro |\n", ""),
        {"UXD-04": ("### button primary", 0)},
    ),
    "UXD-05": CasoUx(
        Mutacion("{colors.info-border}", "{colors.info-edge}"), {"UXD-05": ("### alert inline", 0)}
    ),
    "UXD-06": CasoUx(
        Mutacion("- **Substitute:** Arial\n", ""), {"UXD-06": ("### Inter", 0)}
    ),
}

# Códigos que también se exigen en modo existente.
CODIGOS_EN_MODO_EXISTENTE = ("UXD-01", "UXD-02", "UXD-05", "UXD-06")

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


@dataclass(frozen=True)
class CasoHtml:
    pagina: str
    mutacion: Mutacion
    # código esperado -> marca de la línea en el texto mutado (PRIMERA_LINEA = la 1)
    esperado: Mapping[str, object]


ENLACE_TOKENS = '<link rel="stylesheet" href="../tokens.css">'
VIEWPORT = '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
PAGINA_INICIO = "prototipo/inicio.html"

CASOS_UXP: Mapping[str, CasoHtml] = {
    "UXP-01": CasoHtml(PAGINA_INICIO, Mutacion(VIEWPORT, ""), {"UXP-01": PRIMERA_LINEA}),
    "UXP-02": CasoHtml(
        PAGINA_INICIO,
        Mutacion(ENLACE_TOKENS, '<link rel="stylesheet" href="tokens.css">'),
        {"UXP-02": PRIMERA_LINEA, "UXP-06": ('href="tokens.css"', 0)},
    ),
    "UXP-03:style": CasoHtml(
        PAGINA_INICIO,
        Mutacion("h1, h2 { margin: 0 0 var(--space-md); color: var(--color-ink);",
                 "h1, h2 { margin: 0 0 var(--space-md); color: #26301A;"),
        {"UXP-03": ("<style>", 0)},
    ),
    "UXP-03:atributo": CasoHtml(
        PAGINA_INICIO,
        Mutacion('<input class="campo" id="cliente"', '<input style="color: rgb(0 0 0 / 50%)" id="cliente"'),
        {"UXP-03": ('id="cliente"', 0)},
    ),
    "UXP-04:script": CasoHtml(
        PAGINA_INICIO,
        Mutacion(ENLACE_TOKENS, ENLACE_TOKENS + '<script src="https://cdn.x.com/a.js"></script>'),
        {"UXP-04": ("cdn.x.com", 0)},
    ),
    "UXP-04:imagen": CasoHtml(
        PAGINA_INICIO,
        Mutacion("<h1>Recordatorios de pago</h1>", '<h1>Recordatorios de pago</h1><img src="http://x.com/a.png">'),
        {"UXP-04": ("http://x.com", 0)},
    ),
    "UXP-04:script-en-linea": CasoHtml(
        PAGINA_INICIO,
        Mutacion("<h1>Recordatorios de pago</h1>", "<h1>Recordatorios de pago</h1><script>alert(1)</script>"),
        {"UXP-04": ("alert(1)", 0)},
    ),
    "UXP-05": CasoHtml(
        PAGINA_INICIO,
        Mutacion('href="tel:+34600000000"', 'href="javascript:alert(1)"'),
        {"UXP-05": ("javascript:", 0)},
    ),
    "UXP-06": CasoHtml(
        PAGINA_INICIO,
        Mutacion('<a href="index.html">Mapa de pantallas</a>', '<a href="pantalla-que-no-existe.html">Mapa</a>'),
        {"UXP-06": ("pantalla-que-no-existe", 0)},
    ),
}

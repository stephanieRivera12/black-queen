"""Constantes del paquete ux_validador."""
from __future__ import annotations

TIPO_ENTRADA_PRD = "prd"
TIPO_ENTRADA_SPEC = "spec"
TIPO_ENTRADA_TAREA = "tarea"

PROYECTO_NUEVO = "nuevo"
PROYECTO_EXISTENTE = "existente"

CLAVE_ESTADO = "estado"
MARCA_NUEVO = "(nuevo)"

# Títulos de las secciones `##` de DESIGN.md.
TITULO_COLORS = "Tokens — Colors"
TITULO_SEMANTIC = "Tokens — Semantic"
TITULO_TYPOGRAPHY = "Tokens — Typography"
TITULO_SPACING_SHAPES = "Tokens — Spacing & Shapes"
TITULO_ELEVATION_MOTION = "Tokens — Elevation & Motion"
TITULO_COMPONENTS = "Components"
TITULO_DOS_DONTS = "Do's and Don'ts"
TITULO_LAYOUT = "Layout"
TITULO_STATES = "States"

# Títulos de las subsecciones `###` que fijan el grupo de referencia.
SUBTITULO_TYPE_SCALE = "Type Scale"
SUBTITULO_SPACING_SCALE = "Spacing Scale"
SUBTITULO_BORDER_RADIUS = "Border Radius"
SUBTITULO_ELEVATION = "Elevation"
SUBTITULO_MOTION = "Motion"

COLUMNAS_TOKEN = ("Name", "Value", "Token", "Role")
COLUMNAS_ESCALA_TIPOGRAFICA = ("Role", "Size", "Line Height", "Letter Spacing", "Token")
COLUMNAS_ESTADOS = ("Component", "State", "Changes")

GRUPO_COLORS = "colors"
GRUPO_TYPOGRAPHY = "typography"
GRUPO_SPACING = "spacing"
GRUPO_ROUNDED = "rounded"
GRUPO_ELEVATION = "elevation"
GRUPO_MOTION = "motion"
GRUPO_LAYOUT = "layout"

# Grupo de referencia -> títulos (de sección o subsección) cuyas tablas lo resuelven.
TABLAS_POR_GRUPO = {
    GRUPO_COLORS: (TITULO_COLORS, TITULO_SEMANTIC),
    GRUPO_TYPOGRAPHY: (SUBTITULO_TYPE_SCALE,),
    GRUPO_SPACING: (SUBTITULO_SPACING_SCALE,),
    GRUPO_ROUNDED: (SUBTITULO_BORDER_RADIUS,),
    GRUPO_ELEVATION: (SUBTITULO_ELEVATION,),
    GRUPO_MOTION: (SUBTITULO_MOTION,),
    GRUPO_LAYOUT: (TITULO_LAYOUT,),
}

PATRON_TOKEN = r"^--[a-z0-9]+(-[a-z0-9]+)*$"
PATRON_REFERENCIA = r"\{([a-z]+)\.([a-z0-9-]+)\}"
PATRON_PROPIEDAD = r"^\s*[-*+]\s+\*\*([^*:]+):\*\*\s*(.*)$"
MARCA_VALOR = "`"
SEPARADOR_CRLF = "\r\n"
SEPARADOR_LF = "\n"
NUMERO_SIN_SECCION = 0
CABECERA_TABLA_INICIO = "|"
DESPLAZAMIENTO_CABECERA = 2

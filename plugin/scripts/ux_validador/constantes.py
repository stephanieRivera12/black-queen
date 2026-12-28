"""Constantes del paquete ux_validador."""
from __future__ import annotations

from pathlib import Path

TIPO_ENTRADA_PRD = "prd"
TIPO_ENTRADA_SPEC = "spec"
TIPO_ENTRADA_TAREA = "tarea"

FASE_SISTEMA = "sistema"
FASE_PROTOTIPO = "prototipo"
CAMPO_FASE = "fase"

PROYECTO_NUEVO = "nuevo"
PROYECTO_EXISTENTE = "existente"

CLAVE_ESTADO = "estado"
DISENO_APROBADO = "aprobado"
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

COLUMNA_NOMBRE = "Name"
COLUMNA_VALOR = "Value"
COLUMNA_TOKEN = "Token"
COLUMNA_ROL = "Role"
COLUMNA_TAMANO = "Size"
COLUMNA_INTERLINEADO = "Line Height"
COLUMNA_ESPACIADO = "Letter Spacing"
COLUMNAS_TOKEN = (COLUMNA_NOMBRE, COLUMNA_VALOR, COLUMNA_TOKEN, COLUMNA_ROL)
COLUMNAS_ESCALA_TIPOGRAFICA = (COLUMNA_ROL, COLUMNA_TAMANO, COLUMNA_INTERLINEADO, COLUMNA_ESPACIADO, COLUMNA_TOKEN)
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
CABECERA_TABLA_INICIO = "|"
DESPLAZAMIENTO_CABECERA = 2

# Subsecciones obligatorias de cada sección de tokens.
SUBSECCIONES_OBLIGATORIAS = {
    TITULO_TYPOGRAPHY: (SUBTITULO_TYPE_SCALE,),
    TITULO_SPACING_SHAPES: (SUBTITULO_SPACING_SCALE, SUBTITULO_BORDER_RADIUS),
    TITULO_ELEVATION_MOTION: (SUBTITULO_ELEVATION, SUBTITULO_MOTION),
}
SECCIONES_OBLIGATORIAS = (
    TITULO_COLORS, TITULO_SEMANTIC, TITULO_TYPOGRAPHY, TITULO_SPACING_SHAPES, TITULO_ELEVATION_MOTION,
    TITULO_COMPONENTS, TITULO_DOS_DONTS, TITULO_LAYOUT, TITULO_STATES,
)

# Columnas que debe tener la tabla de cada grupo. Layout queda fuera: lleva texto libre.
COLUMNAS_POR_GRUPO = {
    GRUPO_COLORS: COLUMNAS_TOKEN,
    GRUPO_TYPOGRAPHY: COLUMNAS_ESCALA_TIPOGRAFICA,
    GRUPO_SPACING: COLUMNAS_TOKEN,
    GRUPO_ROUNDED: COLUMNAS_TOKEN,
    GRUPO_ELEVATION: COLUMNAS_TOKEN,
    GRUPO_MOTION: COLUMNAS_TOKEN,
}

COLORES_SEMANTICOS = ("success", "error", "warning", "info")
SUFIJOS_SEMANTICOS = ("", "-bg", "-border")
COLORES_BASE = (
    "primary", "primary-active", "primary-disabled", "secondary", "ink", "body", "muted", "hairline",
    "canvas", "surface-soft", "on-primary",
)
TOKENS_OBLIGATORIOS = {
    GRUPO_COLORS: COLORES_BASE + tuple(
        color + sufijo for color in COLORES_SEMANTICOS for sufijo in SUFIJOS_SEMANTICOS
    ),
    GRUPO_MOTION: ("duration-fast", "duration-base", "easing-standard"),
    GRUPO_LAYOUT: ("breakpoint-mobile", "breakpoint-desktop"),
}
MINIMO_TOKENS_ELEVACION = 1

COMPONENTES_BOTON = (
    "button primary", "button secondary", "button tertiary", "button success", "button danger",
)
COMPONENTE_CAMPO = "text input"
COMPONENTE_PANTALLA = "screen"
COMPONENTES_OBLIGATORIOS = COMPONENTES_BOTON + ("modal", "toast", "alert inline", COMPONENTE_CAMPO)
ESTADOS_DE_BOTON = ("normal", "hover", "active", "focus", "disabled")
ESTADOS_DE_CAMPO = ("focus", "error", "disabled")
ESTADOS_DE_PANTALLA = ("empty", "loading")
ESTADOS_POR_COMPONENTE = {
    **{boton: ESTADOS_DE_BOTON for boton in COMPONENTES_BOTON},
    COMPONENTE_CAMPO: ESTADOS_DE_CAMPO,
    COMPONENTE_PANTALLA: ESTADOS_DE_PANTALLA,
}
CELDA_COMPONENTE = "Component"
CELDA_ESTADO = "State"

PROPIEDAD_SUBSTITUTE = "Substitute"
SEPARADOR_NOMBRE_COMPONENTE = " "
GUION = "-"
LINEA_ARCHIVO = 1
# Lo que sacaría un valor de su declaración CSS o cargaría un recurso desde ella.
FRAGMENTOS_PELIGROSOS_EN_VALOR = (";", "{", "}", "<", ">", "\\", "@", "/*", "url(", "image-set(")
INDENTACION_CSS = "  "
SELECTOR_RAIZ = ":root"
FORMATO_VARIABLE_CSS = "{sangria}{variable}: {valor};"
SUFIJO_TAMANO = "-size"
SUFIJO_INTERLINEADO = "-line-height"
SUFIJO_ESPACIADO = "-letter-spacing"

UXD_01 = "UXD-01"
UXD_02 = "UXD-02"
UXD_03 = "UXD-03"
UXD_04 = "UXD-04"
UXD_05 = "UXD-05"
UXD_06 = "UXD-06"
UXD_07 = "UXD-07"
UXP_01 = "UXP-01"
UXP_02 = "UXP-02"
UXP_03 = "UXP-03"
UXP_04 = "UXP-04"
UXP_05 = "UXP-05"
UXP_06 = "UXP-06"
UXP_07 = "UXP-07"
UXP_08 = "UXP-08"
UXP_09 = "UXP-09"
UXE_01 = "UXE-01"
UXE_02 = "UXE-02"
UXE_03 = "UXE-03"
UXE_04 = "UXE-04"
UXE_05 = "UXE-05"

MENSAJES_UX = {
    UXD_01: ("Falta la sección \"{seccion}\" de DESIGN.md",
             "Añade \"{seccion}\" con el formato de referencias/formato-design.md"),
    UXD_02: ("{motivo}", "{arreglo}"),
    UXD_03: ("Falta el token {grupo}.{nombre}",
             "Añade una fila \"{nombre}\" en la tabla del grupo {grupo}"),
    UXD_04: ("{motivo}", "{arreglo}"),
    UXD_05: ("El componente \"{componente}\" apunta a {referencia}, que no existe",
             "Define ese token en su tabla o usa uno que exista"),
    UXD_06: ("La familia tipográfica \"{familia}\" no tiene Substitute",
             "Añade \"- **Substitute:** <alternativa libre>\" bajo esa familia"),
    UXD_07: ("tokens.css no existe o no coincide con DESIGN.md",
             "No lo edites a mano: la puerta lo regenera desde DESIGN.md al terminar el diseñador"),
    UXP_01: ("Falta <meta name=\"viewport\"> en la página",
             "Añade <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"> en el <head>"),
    UXP_02: ("La página no enlaza {archivo}", "Añade <link rel=\"stylesheet\" href=\"{href}\"> en el <head>"),
    UXP_03: ("Color suelto \"{color}\" fuera de :root", "Usa var(--...) con un token de DESIGN.md"),
    UXP_04: ("{motivo}", "{arreglo}"),
    UXP_05: ("Hay un javascript: en \"{url}\"", "Quita ese enlace o apunta a otra pantalla del prototipo"),
    UXP_06: ("El enlace \"{url}\" {motivo}", "Apunta a una pantalla que exista dentro de {carpeta}"),
    UXP_07: ("La historia o tarea {id} no tiene ninguna pantalla que la cubra",
             "Añade {id} al data-cubre de la pantalla que la resuelve, o crea esa pantalla"),
    UXP_08: ("{motivo}", "{arreglo}"),
    UXP_09: ("{motivo}", "{arreglo}"),
    UXE_01: ("{motivo}", "{arreglo}"),
    UXE_02: ("{motivo}", "{arreglo}"),
    UXE_03: ("{motivo}", "{arreglo}"),
    UXE_04: ("El PRD fuente {fuente} no tiene historias US-NNN",
             "Completa la sección 6 del PRD antes de diseñar, o usa otra fuente"),
    UXE_05: ("{motivo}", "{arreglo}. Esta sección la decide la usuaria: si eres el diseñador, no la cambies y dilo en tu "
             "lista final"),
}

MOTIVO_TABLA_SIN_GRUPO = "Una tabla de tokens no está bajo ninguna subsección de su grupo"
ARREGLO_TABLA_SIN_GRUPO = "Muévela bajo su subsección (Type Scale, Spacing Scale, Border Radius, Elevation o Motion)"
MOTIVO_TABLA_COLUMNAS = "Una tabla de tokens no tiene las columnas que le tocan"
ARREGLO_TABLA_COLUMNAS = "Usa las columnas \"{token}\" o \"{escala}\""
SEPARADOR_COLUMNAS = " | "
MOTIVO_TOKEN_INVALIDO = "El token \"{variable}\" no es una variable CSS válida"
ARREGLO_TOKEN_INVALIDO = "Escríbelo como --grupo-nombre, en minúsculas y con guiones"
MOTIVO_TOKEN_REPETIDO = "El token \"{variable}\" está repetido"
ARREGLO_TOKEN_REPETIDO = "Cada fila necesita su propia variable"
MOTIVO_VALOR_PELIGROSO = "El valor de \"{variable}\" lleva caracteres que no caben en un valor CSS"
ARREGLO_VALOR_PELIGROSO = "Quita ; { } < > \\ @, comentarios, url() e image-set() del valor"
MOTIVO_COMPONENTE_FALTA = "Falta el componente \"{componente}\""
ARREGLO_COMPONENTE_FALTA = "Añade \"### {componente}\" en Components"
MOTIVO_ESTADO_FALTA = "Falta el estado \"{estado}\" de \"{componente}\" en States"
ARREGLO_ESTADO_FALTA = "Añade la fila \"{componente} | {estado} | ...\" en States"
FORMATO_REFERENCIA = "{{{grupo}.{nombre}}}"
FORMATO_SUBSECCION = "{titulo} / {sub}"
FORMATO_APERTURA_BLOQUE = "{selector} {{"
CIERRE_BLOQUE_CSS = "}"
SEPARADOR_VALORES_ESCALA = " "
NOMBRE_ALGUN_TOKEN = "(al menos uno)"

# Lectura del prototipo HTML.
ATRIBUTO_CUBRE = "data-cubre"
META_ESTADO = "estado"
META_VIEWPORT = "viewport"
ARCHIVO_TOKENS = "tokens.css"
ETIQUETA_BODY = "body"
ETIQUETA_META = "meta"
ETIQUETA_ESTILO = "style"
ETIQUETA_NAVEGACION = "a"
ETIQUETA_AREA = "area"
ETIQUETAS_NAVEGACION = (ETIQUETA_NAVEGACION, ETIQUETA_AREA)
ETIQUETA_ENLACE_RECURSO = "link"
ATRIBUTO_NOMBRE = "name"
ATRIBUTO_CONTENIDO = "content"
ATRIBUTO_REL = "rel"
ATRIBUTO_HREF = "href"
ATRIBUTO_ESTILO = "style"
ATRIBUTO_SRC = "src"
ATRIBUTO_SRCSET = "srcset"
ATRIBUTO_IMAGESRCSET = "imagesrcset"
ATRIBUTOS_CON_CANDIDATOS = (ATRIBUTO_SRCSET, ATRIBUTO_IMAGESRCSET)
ATRIBUTO_SRCDOC = "srcdoc"
ATRIBUTO_FONDO = "background"
ATRIBUTO_POSTER = "poster"
ATRIBUTO_ACCION = "action"
ATRIBUTO_ACCION_BOTON = "formaction"
ATRIBUTO_HREF_XLINK = "xlink:href"
ATRIBUTO_PING = "ping"
ATRIBUTOS_DE_ENLACE = (ATRIBUTO_HREF, ATRIBUTO_HREF_XLINK)
# Atributos cuyo valor es CSS: style y los de presentación de SVG que aceptan url() o un color.
ATRIBUTOS_CON_CSS = (
    ATRIBUTO_ESTILO, "fill", "stroke", "filter", "mask", "clip-path", "marker-start", "marker-mid", "marker-end", "cursor",
)
ATRIBUTO_DATA = "data"
ATRIBUTO_HTTP_EQUIV = "http-equiv"
ETIQUETA_SCRIPT = "script"
ETIQUETA_META_REFRESH = "meta-refresh"
META_REFRESH = "refresh"
PREFIJO_EVENTO = "on"
SEPARADOR_CANDIDATOS = ","
PATRON_URL_REFRESH = r"url\s*=\s*[\"']?([^\"']+)"
# Etiqueta -> atributos que llevan la URL de un recurso.
ATRIBUTOS_URL_POR_ETIQUETA = {
    ETIQUETA_SCRIPT: (ATRIBUTO_SRC,),
    ETIQUETA_ENLACE_RECURSO: (ATRIBUTO_HREF, ATRIBUTO_IMAGESRCSET),
    "img": (ATRIBUTO_SRC, ATRIBUTO_SRCSET),
    "source": (ATRIBUTO_SRC, ATRIBUTO_SRCSET),
    "iframe": (ATRIBUTO_SRC,),
    "frame": (ATRIBUTO_SRC,),
    "track": (ATRIBUTO_SRC,),
    ETIQUETA_BODY: (ATRIBUTO_FONDO,),
    "video": (ATRIBUTO_SRC, ATRIBUTO_POSTER),
    "audio": (ATRIBUTO_SRC,),
    "object": (ATRIBUTO_DATA,),
    "embed": (ATRIBUTO_SRC,),
    "base": (ATRIBUTO_HREF,),
    "form": (ATRIBUTO_ACCION,),
    "button": (ATRIBUTO_ACCION_BOTON,),
    "input": (ATRIBUTO_SRC, ATRIBUTO_ACCION_BOTON),
    "use": ATRIBUTOS_DE_ENLACE,
    "image": ATRIBUTOS_DE_ENLACE,
    "feimage": ATRIBUTOS_DE_ENLACE,
    ETIQUETA_NAVEGACION: (ATRIBUTO_PING,),
    ETIQUETA_AREA: (ATRIBUTO_PING,),
}
PATRON_SEPARADOR_CUBRE = r"[\s,]+"

# Reglas del HTML del prototipo.
HOSTS_FUENTES_PERMITIDOS = ("fonts.googleapis.com", "fonts.gstatic.com", "fonts.bunny.net")
SEPARADOR_HOSTS = ", "
ESQUEMAS_NAVEGACION_PERMITIDOS = ("http", "https", "mailto", "tel")
# Etiquetas que nunca cargan nada de fuera, ni siquiera de un host de fuentes.
ETIQUETAS_SIN_EXTERNOS = (
    "iframe", "frame", "object", "embed", "base", "form", "button", "input", "use", *ETIQUETAS_NAVEGACION,
    ETIQUETA_META_REFRESH,
)
ETIQUETA_CSS = "css"
PATRON_COLOR_SUELTO = (
    r"#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})(?![0-9a-f])|(?:rgba?|hsla?)\("
)
PATRON_BLOQUE_RAIZ = r":root\s*\{[^{}]*\}"
PATRON_CUERPO_DE_REGLA = r"\{[^{}]*\}"
PATRON_COMENTARIO_CSS = r"/\*.*?\*/"
PATRON_ESCAPE_CSS = r"\\(?:([0-9a-fA-F]{1,6})[ \t\r\n\f]?|(.))"
PATRONES_URL_EN_CSS = (
    r"url\(\s*[\"']?([^\"')]*)[\"']?\s*\)",
    r"@import\s+[\"']([^\"']+)[\"']",
)
PATRON_CONTROL_Y_ESPACIO = r"[\x00-\x20]"
PATRON_URL_EXTERNA = r"^(?:[a-z][a-z0-9+.\-]*:|//)"
PATRON_ESQUEMA_URL = r"^([a-z][a-z0-9+.\-]*):"
PREFIJO_SIN_ESQUEMA = "//"
ESQUEMA_JAVASCRIPT = "javascript:"
BASE_HEXADECIMAL = 16
CARACTER_REEMPLAZO = "\ufffd"
CARACTER_BARRA_INVERTIDA = "\\"
BARRA = "/"
MOTIVO_SCRIPT_CON_SRC = "El script \"{url}\" no está permitido: el prototipo no lleva scripts"
MOTIVO_RECURSO_EXTERNO = "El recurso externo \"{url}\" ({etiqueta}) no está permitido"
ARREGLO_RECURSO_EXTERNO = "Usa solo archivos de la carpeta; las fuentes, solo de {hosts}"
MOTIVO_SCRIPT_EN_LINEA = "Hay un script o un srcdoc en la página; el prototipo no los lleva"
ARREGLO_SCRIPT_EN_LINEA = "Quita el <script>, el srcdoc o el atributo on...= que lo carga"
MOTIVO_ENLACE_INEXISTENTE = "no existe"
MOTIVO_ENLACE_FUERA = "sale de la carpeta del prototipo"
MOTIVO_ENLACE_ESQUEMA = "usa un esquema que el prototipo no permite"
# Recursos locales cuya existencia se comprueba como la de un enlace.
ETIQUETAS_LOCALES_COMPROBADAS = ("img", "link", "source")
PATRON_IMAGE_SET = r"image-set\((?:[^()]|\([^()]*\))*\)"
PATRON_CADENA_CSS = r"[\"']([^\"']+)[\"']"

# Entrada (entrada.md) y cobertura.
PREFIJOS_CUBRE_PRD = ("US", "FR")
PREFIJO_TAREA = "T"
PATRON_ITEM_PEDIDO = r"^- (T-\d{3}) — .+$"
FORMATO_ID_TAREA = "{prefijo}-{numero:03d}"
PRIMER_NUMERO_TAREA = 1
CAMPO_TIPO = "tipo"
CAMPO_FUENTE = "fuente"
CAMPO_PROYECTO = "proyecto"
CAMPO_FECHA = "fecha"
TITULO_PEDIDO = "## Pedido"
PREFIJO_TITULO = "## "
PRIMERA_LINEA_ARCHIVO = 1
ARREGLO_ENTRADA_SIN_FRONTMATTER = "Empieza entrada.md con un frontmatter entre líneas ---"
MOTIVO_ENTRADA_SIN_FRONTMATTER = "entrada.md no tiene frontmatter"
MOTIVO_ENTRADA_CAMPO_INVALIDO = "El campo \"{campo}\" de entrada.md tiene el valor \"{valor}\", que no es válido"
ARREGLO_ENTRADA_CAMPO = "Usa uno de: {permitidos}"
ARREGLO_ENTRADA_FECHA = "Escribe la fecha como AAAA-MM-DD, y que exista"
SEPARADOR_PERMITIDOS = ", "
MOTIVO_ENTRADA_SIN_FUENTE = "entrada.md es de tipo prd pero no tiene \"fuente\""
ARREGLO_ENTRADA_SIN_FUENTE = "Añade \"fuente: docs/prd/<nombre>/prd.md\" al frontmatter"
MOTIVO_FUENTE_FUERA = "La fuente \"{fuente}\" sale de la carpeta del proyecto"
ARREGLO_FUENTE_FUERA = "Usa una ruta relativa al proyecto, sin .. ni rutas absolutas"
MOTIVO_FUENTE_INEXISTENTE = "La fuente \"{fuente}\" no existe"
ARREGLO_FUENTE_INEXISTENTE = "Apunta al prd.md aprobado dentro de docs/prd/"
MOTIVO_FUENTE_ILEGIBLE = "La fuente \"{fuente}\" no se pudo leer: {motivo}"
ARREGLO_FUENTE_ILEGIBLE = "Comprueba que el archivo se pueda abrir y que esté guardado en UTF-8"
MOTIVO_PEDIDO_VACIO = "El pedido de entrada.md no tiene ningún T-NNN"
ARREGLO_PEDIDO_VACIO = "Lista cada cosa que pide el documento como \"- T-001 — <qué pide>\""
MOTIVO_PEDIDO_SALTO = "Los IDs del pedido no son correlativos: se esperaba {esperado} y está {encontrado}"
ARREGLO_PEDIDO_SALTO = "Numera el pedido T-001, T-002, ... sin saltos ni repetidos"
PATRON_RUTA_CON_UNIDAD = r"^[A-Za-z]:"
SEGMENTO_PADRE = ".."
MOTIVO_CUBRE_DESCONOCIDO = "{pantalla} cubre \"{id}\", que no existe o no está en mayúsculas"
ARREGLO_CUBRE_DESCONOCIDO = "Usa un ID que exista, escrito en mayúsculas, como US-001"
MOTIVO_PANTALLA_SIN_CUBRE = "La pantalla {pantalla} no tiene data-cubre"
ARREGLO_PANTALLA_SIN_CUBRE = "Añade data-cubre=\"US-001 ...\" al <body> con lo que resuelve esa pantalla"
MOTIVO_ITEM_MAL_FORMADO = "El item \"{id}\" del pedido no tiene el formato \"- T-NNN — texto\""
ARREGLO_ITEM_MAL_FORMADO = "Escribe el ID con tres dígitos, como T-001, seguido de \" — \" y el texto"
PREFIJO_ITEM_PEDIDO = "- T-"
PATRON_ID_DE_ITEM = r"^- (\S+)"
SEGMENTOS_NEUTROS = ("", ".")
PASO_PROFUNDIDAD = 1

# Listas que crecen: cómo se declaran en entrada.md y cómo se marcan en el prototipo.
TITULO_LISTAS = "Listas que crecen"
COLUMNA_ID_LISTA = "ID"
COLUMNA_PANTALLA = "Pantalla"
COLUMNA_FORMA = "Forma"
COLUMNAS_LISTAS = (COLUMNA_ID_LISTA, "Lista", COLUMNA_PANTALLA, "Crece con", COLUMNA_FORMA, "Por qué")
PATRON_ID_LISTA = r"L-\d{3}"
PATRON_SIN_LISTAS = r"^Ninguna: *(?!<[^>]*>\s*$)\S"
# Un comentario HTML o un bloque de código no declara nada. Bien cerrado, puede esconder la sección entera.
# Dentro no puede abrirse otro igual: así algo que quedó sin cerrar no se une con lo que viene después.
PATRON_BLOQUE_CERRADO = (
    r"^ {0,3}(?P<cerca>`{3,}(?!`)|~{3,}(?!~))[^\n]*\n"
    r"(?:(?!^ {0,3}(?P=cerca)[`~]*[^\s`~]).)*?^ {0,3}(?P=cerca)[`~]*[ \t]*$"
    r"|<!--(?:(?!<!--).)*?-->"
)
# Sin cerrar, solo tapa lo que sigue dentro de la sección.
PATRON_BLOQUE_SIN_CERRAR = r"(?:<!--|^ {0,3}(?:`{3}|~{3})).*\Z"
PATRON_NO_ES_SALTO = r"[^\n]"
LARGO_DE_CITA = 40
MARCA_RECORTE = "…"
ESPACIO = " "
FORMA_PAGINAS = "paginas"
FORMA_CARGAR_MAS = "cargar-mas"
FORMA_AUTOMATICA = "automatico"
FORMAS_DE_PEDIR_MAS = (FORMA_PAGINAS, FORMA_CARGAR_MAS, FORMA_AUTOMATICA)
ESTADOS_DE_LISTA = ("cargando", "cargando-mas", "vacio", "fallo", "fin")
CONTROL_REINTENTAR = "reintentar"
ATRIBUTO_LISTA = "data-lista"
ATRIBUTO_ESTADO_LISTA = "data-estado"
ATRIBUTO_CONTROL_LISTA = "data-control"
ATRIBUTO_DESHABILITADO = "disabled"
ATRIBUTO_OCULTO = "hidden"
ETIQUETA_BLOQUE_NAVEGACION = "nav"
ETIQUETA_BOTON = "button"
SEPARADOR_LISTADO = ", "
NADA_MOSTRADO = "nada"
MOTIVO_LISTAS_SIN_DECIDIR = "La sección \"## Listas que crecen\" de entrada.md no dice qué listas crecen"
ARREGLO_LISTAS_SIN_DECIDIR = (
    "Pregunta a la usuaria cómo quiere ver más en cada lista y anota la tabla, o \"Ninguna:\" con el motivo real"
)
MOTIVO_LISTAS_SIN_SECCION = (
    "entrada.md no tiene la sección \"## Listas que crecen\" y esta UX no está aprobada: falta decidir cómo se "
    "recorren sus listas"
)
MOTIVO_LISTAS_CONTRADICTORIAS = "entrada.md dice \"Ninguna\" y trae una tabla de listas que crecen, a la vez"
ARREGLO_LISTAS_CONTRADICTORIAS = "Deja solo la tabla o solo la línea \"Ninguna: <por qué>\""
MOTIVO_LISTAS_COLUMNAS = "La tabla de listas que crecen de entrada.md no tiene las columnas que le tocan"
ARREGLO_LISTAS_COLUMNAS = "Usa las columnas \"{columnas}\""
MOTIVO_LISTA_CELDA_VACIA = "Una lista que crece de entrada.md no llena la columna \"{columna}\""
ARREGLO_LISTA_CELDA_VACIA = "Llena ese dato en su fila"
MOTIVO_LISTA_ID_INVALIDO = "El ID \"{id}\" de una lista que crece no tiene la forma L-NNN"
ARREGLO_LISTA_ID_INVALIDO = "Escríbelo con tres dígitos, como L-001"
MOTIVO_LISTA_ID_REPETIDO = "El ID {id} está en dos listas que crecen de entrada.md"
ARREGLO_LISTA_ID_REPETIDO = "Dale a cada lista su propio ID"
MOTIVO_LISTA_FORMA_INVALIDA = "La forma \"{forma}\" de una lista que crece no es válida"
ARREGLO_LISTA_FORMA_INVALIDA = "Usa una de: {formas}"
MOTIVO_LISTA_SIN_PANTALLA = "La lista {id} dice que está en \"{pantalla}\", que no es una pantalla del prototipo"
ARREGLO_LISTA_SIN_PANTALLA = "Crea la pantalla con ese nombre; en la tabla va el archivo sin carpeta, como inicio.html"
MOTIVO_LISTA_OTRA_FORMA = (
    "La lista {id} se recorre con \"{forma}\" según entrada.md, pero {pantalla} muestra: {en_ella}; "
    "y todo el prototipo: {en_total}"
)
ARREGLO_LISTA_OTRA_FORMA = (
    "Pon en {pantalla} el control con data-lista=\"{id}\" y data-control=\"{forma}\", sin hidden, y quita el de otra "
    "forma; las paginas van en un <nav>, las demás en un enlace o botón"
)
MOTIVO_LISTA_SIN_ESTADOS = "La lista {id} no muestra en el prototipo: {estados}"
ARREGLO_LISTA_SIN_ESTADOS = (
    "Añade un ejemplo de cada uno con data-lista=\"{id}\" y data-estado=\"<estado>\", sin hidden"
)
MOTIVO_LISTA_SIN_REINTENTAR = "La lista {id} no tiene en el prototipo un botón para reintentar cuando falla"
ARREGLO_LISTA_SIN_REINTENTAR = (
    "Añade un enlace o botón con data-lista=\"{id}\" y data-control=\"reintentar\", sin hidden"
)
MOTIVO_LISTA_SIN_DECLARAR = "{pantalla} muestra la lista \"{id}\", que no está en la tabla de entrada.md"
ARREGLO_LISTA_SIN_DECLARAR = (
    "Quita sus marcas; si de verdad crece, se declara en \"## Listas que crecen\" con la forma que elija la usuaria"
)
AVISO_LISTAS_SIN_DECLARAR = (
    "AVISO: entrada.md no tiene la sección \"## Listas que crecen\". Esta UX ya está aprobada y sigue siendo válida. "
    "Si la reabres, decide antes con la usuaria cómo se recorre cada lista"
)

# Carpeta de UX, éxito y lectura de archivos.
SUFIJO_AGENTE_DISENADOR = "disenador-ux"
RUTA_PUNTERO_UX = Path("docs/ux/.ux-activo.json")
ARCHIVO_ENTRADA = "entrada.md"
ARCHIVO_DESIGN = "DESIGN.md"
ARCHIVO_CATALOGO = "sistema-de-diseno.html"
CARPETA_PROTOTIPO = "prototipo"
ARCHIVO_INDICE = "index.html"
RUTA_ENTRADA = Path(ARCHIVO_ENTRADA)
RUTA_DESIGN = Path(ARCHIVO_DESIGN)
RUTA_TOKENS = Path(ARCHIVO_TOKENS)
RUTA_CATALOGO = Path(ARCHIVO_CATALOGO)
RUTA_INDICE = Path(CARPETA_PROTOTIPO) / ARCHIVO_INDICE
PATRON_PAGINAS = "*.html"
SIN_CONTEO = 0
FORMATO_EXITO_UX = "OK: UX válida · {pantallas} pantallas · {cubiertos}/{obligatorios} cubiertos"
MOTIVO_ARCHIVO_ILEGIBLE = "No se pudo leer {archivo}: {motivo}"
ARREGLO_ARCHIVO_ILEGIBLE = "Escribe {archivo} como texto UTF-8 dentro de la carpeta de UX"
MOTIVO_FUERA_DE_CARPETA = "queda fuera de la carpeta"

# CLI y puerta del diseñador.
ARGUMENTO_CARPETA = "carpeta"
AYUDA_CARPETA = "Carpeta de UX dentro del proyecto, por ejemplo docs/ux/taller"
ARGUMENTO_FASE = "fase"
OPCION_FASE = "--fase"
AYUDA_FASE = "sistema: sin mirar el prototipo todavía; prototipo (por defecto): la carpeta completa"
MENSAJE_CARPETA_INVALIDA = "La carpeta \"{carpeta}\" no existe o está fuera del proyecto"
RAIZ_UX = Path("docs/ux")
MOTIVO_ARCHIVO_AUSENTE = "no existe o no es un archivo"

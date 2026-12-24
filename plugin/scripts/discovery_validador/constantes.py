"""Constantes del paquete discovery_validador."""
from __future__ import annotations

from pathlib import Path

AGENTE_MERCADO = "investigador-mercado"
AGENTE_QUEJAS = "investigador-quejas"
AGENTE_COMPETENCIA = "investigador-competencia"

ARCHIVO_MERCADO = "mercado.md"
ARCHIVO_QUEJAS = "quejas.md"
ARCHIVO_COMPETENCIA = "competencia.md"

PREFIJO_MERCADO = "MER"
PREFIJO_QUEJAS = "QUE"
PREFIJO_COMPETENCIA = "COMP"

COLUMNAS_MERCADO = ("ID", "Tipo", "Dato", "Cita", "Fuente", "Fecha de la fuente")
COLUMNAS_QUEJAS = ("ID", "Dato", "Cita", "Fuente", "Fecha de la fuente")
COLUMNAS_COMPETENCIA = (
    "ID", "Competidor o alternativa", "Qué resuelve", "Modelo o precio",
    "Fortaleza", "Debilidad", "Cita", "Fuente", "Fecha de la fuente",
)
COLUMNAS_BUSQUEDAS = ("Consulta", "Pregunta que investigaba")

TIPOS_MERCADO = ("magnitud", "por-que-ahora")

TITULO_HALLAZGOS = "Hallazgos"
TITULO_BUSQUEDAS = "Búsquedas"
TITULO_SIN_DATOS = "Sin datos públicos"

MAX_CARACTERES_CITA = 300
MAX_CONSULTAS_POR_PREGUNTA = 3

SEPARADOR_AGENTE = ":"
FORMA_SIN_TILDES = "NFKD"
PATRON_NO_ALFANUMERICO = r"[\W_]+"
ESPACIO = " "
CADENA_VACIA = ""
LARGO_MINIMO_FORMA_COMPACTA = 4

PATRON_FECHA_FUENTE = r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$"
MES_INICIAL = 1
DIA_INICIAL = 1

# --- Reglas del validador de hallazgos ---------------------------------
COLUMNA_ID = "ID"
COLUMNA_TIPO = "Tipo"
COLUMNA_CITA = "Cita"
COLUMNA_FUENTE = "Fuente"
COLUMNA_FECHA = "Fecha de la fuente"
COLUMNA_CONSULTA = "Consulta"
COLUMNA_PREGUNTA = "Pregunta que investigaba"

ESQUEMAS_FUENTE = ("http", "https")
FORMATO_ID = "{prefijo}-{numero:03d}"
NUMERO_INICIAL_ID = 1
LINEA_DEL_ARCHIVO = 1
SEPARADOR_COLUMNAS = ", "
SIN_FILAS = 0
LINEAS_DE_CABECERA = 1

DSC_01 = "DSC-01"
DSC_02 = "DSC-02"
DSC_03 = "DSC-03"
DSC_04 = "DSC-04"
DSC_05 = "DSC-05"
DSC_06 = "DSC-06"
DSC_07 = "DSC-07"
DSC_08 = "DSC-08"
DSC_09 = "DSC-09"
DSC_10 = "DSC-10"
DSC_11 = "DSC-11"
DSC_12 = "DSC-12"
DSC_13 = "DSC-13"
ARREGLO_HALLAZGOS_ILEGIBLES = "Comprueba la ruta y que el archivo esté guardado en UTF-8"

# Código -> (mensaje, arreglo)
MENSAJES_DISCOVERY = {
    DSC_01: (
        "Falta la sección `## {titulo}`",
        "Agrega la sección `## {titulo}` con el formato de formato-hallazgos.md",
    ),
    DSC_02: (
        "La tabla de `{titulo}` no tiene las columnas esperadas",
        "Usa exactamente estas columnas, en este orden: {columnas}",
    ),
    DSC_03: (
        "La fuente `{fuente}` no es una URL http(s) con host",
        "Escribe la dirección completa de la página, que empiece por http:// o https://",
    ),
    DSC_04: (
        "La cita está vacía o pasa de {maximo} caracteres",
        "Copia de la página un fragmento textual de entre 1 y {maximo} caracteres",
    ),
    DSC_05: (
        "La fecha de la fuente `{fecha}` falta, tiene mal formato, no existe o es futura",
        "Usa AAAA, AAAA-MM o AAAA-MM-DD con una fecha que ya pasó; si la fuente no tiene fecha, descarta el hallazgo",
    ),
    DSC_06: (
        "El tipo `{tipo}` no es válido",
        "Usa uno de estos tipos: {validos}",
    ),
    DSC_07: (
        "El ID `{id}` no es el esperado",
        "Numera las filas en orden desde 001, sin repetir ni saltar; aquí corresponde `{esperado}`",
    ),
    DSC_08: (
        "La consulta `{consulta}` contiene el término prohibido `{termino}`",
        "Reformula la consulta sin ese término ni el nombre de la idea",
    ),
    DSC_09: (
        "La pregunta `{pregunta}` tiene más de {maximo} consultas",
        "Deja como máximo {maximo} consultas por pregunta",
    ),
    DSC_10: (
        "Hallazgos no tiene filas y Sin datos públicos no tiene viñetas",
        "Si no hay hallazgos, anota en Sin datos públicos una viñeta por cada pregunta sin respuesta",
    ),
    DSC_11: (
        "No se puede leer el archivo `{ruta}`: {motivo}",
        "{arreglo}",
    ),
    DSC_12: (
        "El nombre `{nombre}` no es el de un investigador",
        "Usa uno de estos nombres de archivo: {validos}",
    ),
    DSC_13: (
        "La sección `## {titulo}` aparece más de una vez",
        "Deja una sola sección `## {titulo}` y reúne en ella todo su contenido",
    ),
}
SIN_MARCAS_POR_ACLARAR = 0

# --- Aplicación, adaptadores y CLI -------------------------------------
ARGUMENTO_TERMINOS = "--terminos"
DESTINO_TERMINOS = "terminos"
AYUDA_TERMINOS = "Ruta del JSON con las listas `categoria` y `prohibidos`"
CAMPO_CATEGORIA = "categoria"
CAMPO_PROHIBIDOS = "prohibidos"
FORMATO_EXITO_DISCOVERY = "Hallazgos válidos."
AYUDA_RUTA_HALLAZGOS = "Ruta del archivo de hallazgos (mercado.md, quejas.md o competencia.md)"
MOTIVO_TERMINOS_ILEGIBLES = "faltan, están corruptos o no son listas de textos"
ERRORES_LECTURA_TERMINOS = (OSError, ValueError, RecursionError)

# --- Bloqueo de búsquedas (hook PreToolUse) ---------------------------------
RUTA_PUNTERO_DISCOVERY = Path("docs/prd/.discovery-activo.json")
CAMPO_CARPETA = "carpeta"
CAMPO_ACTIVO = "activo"
NOMBRE_TERMINOS = "terminos.json"
CAMPO_HERRAMIENTA = "tool_name"
CAMPO_ENTRADA_HERRAMIENTA = "tool_input"
HERRAMIENTA_BUSQUEDA = "WebSearch"
HERRAMIENTA_LECTURA = "WebFetch"
CAMPO_POR_HERRAMIENTA_WEB = {HERRAMIENTA_BUSQUEDA: "query", HERRAMIENTA_LECTURA: "url"}
SIN_MENSAJE = ""
MAX_RONDAS_DECODIFICACION = 5
MENSAJE_BLOQUEO_PUNTERO_INVALIDO = (
    "black-queen: docs/prd/.discovery-activo.json no es válido; la web queda cerrada. "
    "El skill de Discovery debe reescribirlo (o bórralo si quieres salir de Discovery)."
)
FORMATO_BLOQUEO_PROHIBIDO = (
    "black-queen: búsqueda bloqueada: contiene «{termino}», que revela la idea. "
    "Usa solo términos genéricos de la categoría."
)
MENSAJE_BLOQUEO_SIN_TERMINOS = (
    "black-queen: Discovery está activo pero no se pudo leer terminos.json; "
    "la web queda cerrada hasta que el skill lo escriba de nuevo. Para salir: reescríbelo con el skill de "
    'Discovery, pon `"activo": false` en docs/prd/.discovery-activo.json o bórralo.'
)
FORMATO_BLOQUEO_ERROR = (
    "black-queen: no se pudo comprobar la búsqueda ({tipo}); "
    "la web queda cerrada mientras Discovery esté activo. Para salir: usa el skill de Discovery, "
    'pon `"activo": false` en docs/prd/.discovery-activo.json o bórralo.'
)
CARPETA_ACTUAL = "."

# --- Puerta de los investigadores (hook SubagentStop) ----------------------
FORMATO_RUTA_CONTADOR = "docs/prd/.discovery-activo-{agente}.json"

"""Todos los números, textos y códigos del validador viven aquí."""
from __future__ import annotations

from typing import Mapping, Tuple

# --- Salida y formato ---------------------------------------------------
SALIDA_OK = 0
SALIDA_ERRORES = 2
CODIFICACION = "utf-8"
CODIFICACION_CON_BOM = "utf-8-sig"
FORMATO_LINEA_ERROR = "{codigo} línea {linea}: {mensaje}. Arreglo: {arreglo}"
FORMATO_EXITO = "OK: PRD válido · {marcas} marcas [POR ACLARAR]"
MARCA_POR_ACLARAR = "[POR ACLARAR"
TAMANO_MAXIMO_BYTES = 1_000_000

# --- CLI ----------------------------------------------------------------
ARGUMENTO_RUTA = "ruta"
AYUDA_RUTA = "Ruta del PRD en Markdown"
BANDERA_ESTRICTO = "--estricto"
AYUDA_ESTRICTO = "Trata cada marca [POR ACLARAR] como un error"

# --- Lectura del Markdown -------------------------------------------------
SEPARADOR_LINEAS = "\n"
FIN_DE_LINEA_WINDOWS = "\r\n"
DELIMITADOR_ENCABEZADO = "---"
PATRON_COMENTARIO = r"(?:^|\s)#.*$"
PREFIJO_SECCION = "## "
PATRON_CABECERA_SECCION = r"^##\s+(\d+)\b"
PREFIJO_SUBSECCION = "### "
NUMERO_SUBSECCION = 0
PATRON_SEPARADOR_TABLA = r"^:?-+:?$"
PATRON_VINETA = r"^\s*(?:[-*+]|\d+\.)\s+"
PATRON_PALABRA = r"\w"
BARRA_TABLA = "|"
BARRA_ESCAPADA = "\\|"
PATRON_BARRA_SIN_ESCAPAR = r"(?<!\\)\|"
LINEA_INICIAL = 1
LINEA_SIN_UBICACION = 0

# --- Identificadores ------------------------------------------------------
PATRON_ID = r"^([A-Z]+)-(\d{3})$"
FORMATO_ID = "{prefijo}-{numero:03d}"

# --- Encabezado -----------------------------------------------------------
CAMPO_TITULO = "titulo"
CAMPO_AUTORA = "autora"
CAMPO_FECHA = "fecha"
CAMPO_ESTADO = "estado"
CAMPO_MODO = "modo"
CAMPO_VERSION = "version"
CAMPO_ENTRADA = "entrada"
CAMPOS_ENCABEZADO: Tuple[str, ...] = (
    CAMPO_TITULO, CAMPO_AUTORA, CAMPO_FECHA, CAMPO_ESTADO,
    CAMPO_MODO, CAMPO_VERSION, CAMPO_ENTRADA,
)
VALORES_ESTADO: Tuple[str, ...] = ("borrador", "en-revision", "aprobado")
VALORES_MODO: Tuple[str, ...] = ("ligero", "completo")
VALORES_ENTRADA: Tuple[str, ...] = ("idea", "archivos", "prd-existente", "link")
PATRON_VERSION = r"^\d+$"
VERSION_MINIMA = 1
PATRON_FECHA = r"^\d{4}-\d{2}-\d{2}$"
ESPERADO_UNO_DE = "uno de: {valores}"
ESPERADO_VERSION = "un entero mayor o igual que {minimo}"
ESPERADO_FECHA = "una fecha AAAA-MM-DD válida"

# --- Secciones --------------------------------------------------------------
TITULOS_SECCION: Mapping[int, str] = {
    1: "Resumen",
    2: "Problema y contexto",
    3: "Usuarios y propuesta de valor",
    4: "Objetivos y KPI esperados",
    5: "Alcance",
    6: "Historias de usuario",
    7: "Requisitos",
    8: "Supuestos, riesgos y preguntas abiertas",
    9: "Lanzamiento",
    10: "Comunicado de prensa y FAQ",
    11: "Mercado y competencia",
}
SECCIONES_OBLIGATORIAS = range(1, 9)
FORMATO_TITULO_SECCION = "{numero}. {titulo}"
MOTIVO_SECCION_DESCONOCIDA = "no existe en la plantilla"
MOTIVO_SECCION_REPETIDA = "está repetida"

# --- Mensajes: código -> (mensaje, arreglo), con campos para str.format -----
MENSAJES: Mapping[str, Tuple[str, str]] = {
    "ARC-01": ("No se puede leer el archivo: {motivo}",
               "Comprueba la ruta y que el archivo esté guardado en UTF-8"),
    "ARC-02": ("El archivo pesa {tamano} bytes y el máximo es {maximo}",
               "Quita lo que no sea del PRD o divide el contenido"),
    "ENC-01": ("Falta el encabezado entre líneas ---",
               "Empieza el archivo con una línea ---, los siete campos y otra línea ---"),
    "ENC-02": ("Falta el campo \"{campo}\" en el encabezado",
               "Agrega la línea \"{campo}: <valor>\" dentro del encabezado"),
    "ENC-03": ("El campo \"{campo}\" tiene el valor \"{valor}\", que no es válido",
               "Usa {esperado}"),
    "SEC-01": ("Falta la sección obligatoria {numero}",
               "Agrega la sección con el título \"{encabezado}\""),
    "SEC-02": ("El título de la sección {numero} no coincide con la plantilla",
               "Usa el título exacto: \"{esperado}\""),
    "SEC-03": ("La sección {numero} {motivo}",
               "Usa solo las secciones 1 a 11 de la plantilla, una vez cada una"),
    "IDS-01": ("El ID \"{id}\" está mal formado",
               "Usa el formato PREFIJO-NNN con tres dígitos, por ejemplo {ejemplo}"),
    "IDS-02": ("El ID {id} está definido más de una vez",
               "Deja una sola definición y no reutilices el número"),
    "ACL-01": ("Quedan marcas [POR ACLARAR] y el PRD debe estar cerrado",
               "Resuelve cada marca con la usuaria o conviértela en un supuesto en la sección 8"),
    "RSM-01": ("El resumen está vacío",
               "Escribe qué es, para quién y por qué ahora"),
    "RSM-02": ("El resumen tiene {palabras} palabras y el máximo es {maximo}",
               "Acórtalo a {maximo} palabras o menos"),
    "RSM-03": ("El resumen tiene viñetas",
               "Reescríbelo como un párrafo corto sin viñetas"),
    "PRB-01": ("Falta o está vacía la subsección \"{subseccion}\" de la sección 2",
               "Agrega \"### {subseccion}\" con contenido"),
    "SEG-01": ("Hay {cantidad} segmentos y debe haber de 1 a 3",
               "Deja entre 1 y 3 segmentos definidos por problema"),
    "SEG-02": ("A {segmento} le falta \"{parte}\"",
               "Agrega la línea \"- **{parte}:** …\""),
    "SEG-03": ("Falta \"**Propuesta de valor:**\" en {segmento}",
               "Agrega \"**Propuesta de valor:**\" con 1 o 2 frases"),
    "OBJ-01": ("Hay {cantidad} objetivos y debe haber de 1 a 3",
               "Deja entre 1 y 3 objetivos"),
    "OBJ-02": ("{objetivo} no tiene \"Segmentos:\" o nombra un segmento que no existe",
               "Agrega \"Segmentos: SEG-NNN\" con IDs definidos en la sección 3"),
    "KPI-01": ("{objetivo} tiene {cantidad} KPI y debe tener de 1 a 3",
               "Deja entre 1 y 3 KPI por objetivo"),
    "KPI-02": ("{kpi} no tiene \"{columna}\"",
               "Completa la columna \"{columna}\" de la tabla de KPI"),
    "KPI-03": ("{kpi} tiene \"sin dato\" y ningún supuesto lo cubre",
               "Agrega en la sección 8 un supuesto cuyo \"Afecta a\" incluya {kpi}"),
    "GUA-01": ("No hay ninguna métrica de guarda",
               "Agrega al menos una fila GUA-NNN en \"Métricas de guarda\""),
    "ALC-01": ("Falta la lista \"Dentro de la primera versión\"",
               "Agrega \"### Dentro de la primera versión\" con una capacidad por línea"),
    "ALC-02": ("Falta un no-objetivo o \"{id}\" no tiene \"Por qué\"",
               "Agrega al menos un no-objetivo y explica por qué queda fuera"),
    "APE-01": ("Falta \"**Apetito:**\"",
               "Agrega \"**Apetito:** <tiempo> · Si no alcanza, se recorta alcance\""),
    "APE-02": ("El apetito está \"sin definir\" y ningún supuesto lo cubre",
               "Agrega en la sección 8 un supuesto cuyo \"Afecta a\" incluya Apetito"),
    "REC-01": ("El orden de recorte nombra \"{capacidad}\", que no está en \"Dentro\"",
               "Copia el texto exacto de una capacidad de \"Dentro de la primera versión\""),
    "HIS-01": ("El título de la historia no sigue el formato: \"{titulo}\"",
               "Usa \"### US-NNN — Título (P1)\" con prioridad P1, P2 o P3"),
    "HIS-02": ("{historia} no tiene \"Como …, quiero …, para …\"",
               "Agrega la frase \"Como …, quiero …, para ….\""),
    "HIS-03": ("{historia} no tiene la línea de segmento y objetivo o nombra IDs que no existen",
               "Agrega \"Segmento: SEG-NNN · Objetivo: OBJ-NNN\" con IDs definidos"),
    "HIS-04": ("{id} no tiene ninguna historia",
               "Agrega una historia que apunte a {id}"),
    "HIS-05": ("No hay ninguna historia P1",
               "Marca como P1 la historia sin la cual la primera versión no sirve"),
    "HIS-06": ("El criterio \"{criterio}\" no sigue el formato",
               "Usa \"- **CA-n** Dado que …, cuando …, entonces ….\""),
    "HIS-07": ("{historia} es P1 y tiene {cantidad} criterios; necesita al menos 2",
               "Agrega un criterio, uno de ellos para el caso que sale mal"),
    "REQ-01": ("{requisito} no tiene forma EARS o no dice \"el sistema debe\"",
               "Empieza por Cuando, Mientras, Si … entonces, Donde o \"El sistema debe\" e incluye \"el sistema debe\""),
    "REQ-02": ("{requisito} apunta a la historia {historia}, que no existe",
               "Usa el ID de una historia de la sección 6"),
    "REQ-03": ("{requisito} tiene la categoría \"{categoria}\", que no es válida",
               "Usa una de: {validas}"),
    "RST-01": ("{restriccion} tiene la columna \"{columna}\" vacía",
               "Completa la columna \"{columna}\""),
    "SUP-01": ("{supuesto} tiene el riesgo \"{riesgo}\", que no es válido",
               "Usa uno de: {validos}"),
    "SUP-02": ("{supuesto} no dice cómo se valida",
               "Describe el experimento o la prueba que lo confirma"),
    "SUP-03": ("{supuesto} afecta a \"{id}\", que no existe",
               "Usa IDs definidos en el PRD, o Apetito"),
    "CPR-01": ("La sección 10 no tiene \"{parte}\"",
               "Agrega \"### {parte}\""),
    "CPR-02": ("El comunicado tiene {palabras} palabras y el máximo es {maximo}",
               "Acórtalo a {maximo} palabras o menos"),
    "CPR-03": ("\"{faq}\" tiene {cantidad} preguntas y debe tener de 3 a 5",
               "Deja entre 3 y 5 preguntas"),
    "MER-01": ("{competidor} tiene la columna \"{columna}\" vacía",
               "Completa la columna \"{columna}\" con dato, fuente y fecha"),
}

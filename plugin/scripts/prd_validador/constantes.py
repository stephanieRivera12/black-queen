"""Todos los números, textos y códigos del validador viven aquí."""
from __future__ import annotations

from pathlib import Path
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

# --- Puerta del redactor --------------------------------------------------
MAX_INTENTOS_PUERTA = 3
SUFIJO_AGENTE_REDACTOR = "redactor-prd"
RUTA_ESTADO_PUERTA = Path("docs/prd/.prd-activo.json")
NOMBRE_ARCHIVO_PRD = "prd.md"
VARIABLE_PROYECTO = "CLAUDE_PROJECT_DIR"
SALIDA_BLOQUEAR = SALIDA_ERRORES
FORMATO_AVISO_PUERTA = "black-queen: la puerta no pudo validar ({tipo})"
FALLOS_MINIMOS = 0
CAMPO_TIPO_AGENTE = "agent_type"
CAMPO_RUTA_PRD = "ruta_prd"
CAMPO_FALLOS = "fallos"
CAMPO_ERRORES_RESTANTES = "errores_restantes"
INCREMENTO_FALLO = 1
FALLOS_INICIALES = 0
INDENTACION_JSON = 2

# --- CLI ----------------------------------------------------------------
ARGUMENTO_RUTA = "ruta"
DESTINO_ESTRICTO = "estricto"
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
NUMERO_SIN_SECCION = 0
PATRON_SEPARADOR_TABLA = r"^:?-+:?$"
PATRON_VINETA = r"^\s*(?:[-*+]|\d+\.)\s+"
PATRON_PALABRA = r"\w"
BARRA_TABLA = "|"
BARRA_ESCAPADA = "\\|"
PATRON_BARRA_SIN_ESCAPAR = r"(?<!\\)\|"
LINEA_INICIAL = 1
CADENA_VACIA = ""
SEPARADOR_CLAVE_VALOR = ":"
LINEA_SIN_UBICACION = 0
SIN_MARCAS = 0

# --- Identificadores ------------------------------------------------------
PATRON_ID = r"^([A-Z]+)-(\d{3})$"
PREFIJOS_ID: Tuple[str, ...] = (
    "SEG", "OBJ", "KPI", "GUA", "NG", "US", "FR", "NFR", "RES", "SUP", "COMP",
)
PATRON_CANDIDATO_ID = r"^[A-Z]+-\w+$"
EJEMPLO_ID = "SEG-001"
COLUMNA_ID = "ID"
PUNTUACION_FINAL_TITULO = ":.,;"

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
ESTADO_EN_REVISION = "en-revision"
VALORES_ESTADO: Tuple[str, ...] = ("borrador", ESTADO_EN_REVISION, "aprobado")
VALORES_MODO: Tuple[str, ...] = ("ligero", "completo")
VALORES_ENTRADA: Tuple[str, ...] = ("idea", "archivos", "prd-existente", "link")
PATRON_VERSION = r"^\d+$"
VERSION_MINIMA = 1
SEPARADOR_VALORES = ", "
MOTIVO_NO_UTF8 = "el archivo no está en UTF-8"
FORMATO_MOTIVO_TAMANO = "pesa {tamano} bytes y el máximo es {maximo}"
ARREGLO_TAMANO = "Reduce su contenido hasta que quepa en ese máximo"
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

# --- Marcas y supuestos ---------------------------------------------------
ESTADO_APROBADO = "aprobado"
NUMERO_SECCION_SUPUESTOS = 8
VALORES_RIESGO: Tuple[str, ...] = ("valor", "usabilidad", "factibilidad", "viabilidad")
AFECTA_APETITO = "Apetito"
CATEGORIA_RENDIMIENTO = "rendimiento"
CATEGORIA_ACCESIBILIDAD = "accesibilidad"
CATEGORIA_USO_ESPERADO = "uso esperado"
CATEGORIA_COMPATIBILIDAD = "compatibilidad"
# Lo que las fases siguientes buscan: cada uno es un NFR de esa categoría o un supuesto que lo nombra.
DATOS_DE_USO: Tuple[str, ...] = (
    CATEGORIA_USO_ESPERADO, CATEGORIA_COMPATIBILIDAD, CATEGORIA_RENDIMIENTO, CATEGORIA_ACCESIBILIDAD,
)
COLUMNA_RIESGO = "Riesgo"
COLUMNA_COMO_SE_VALIDA = "Cómo se valida"
COLUMNA_AFECTA_A = "Afecta a"
SEPARADOR_LISTA = ","

# --- Secciones 1 a 3 -----------------------------------------------------
NUMERO_SECCION_RESUMEN = 1
NUMERO_SECCION_PROBLEMA = 2
NUMERO_SECCION_SEGMENTOS = 3
MAX_PALABRAS_RESUMEN = 60
SUBSECCIONES_PROBLEMA: Tuple[str, ...] = ("Problema", "Evidencia", "Por qué ahora")
PARTES_SEGMENTO: Tuple[str, ...] = (
    "Quién", "Para qué", "Cómo lo hace hoy", "Cómo lo resolvemos", "Qué cambia", "Alternativas",
)
RANGO_SEGMENTOS: Tuple[int, int] = (1, 3)
ETIQUETA_PROPUESTA_VALOR = "Propuesta de valor"
PREFIJO_SEGMENTO = "SEG"
FORMA_UNICODE = "NFC"
PATRON_ETIQUETA_NEGRITA = r"^\s*(?:[-*+]\s+)?\*\*{etiqueta}:\*\*\s*(\S.*)$"

# --- Sección 4 ----------------------------------------------------------
NUMERO_SECCION_OBJETIVOS = 4
RANGO_OBJETIVOS: Tuple[int, int] = (1, 3)
RANGO_KPI_POR_OBJETIVO: Tuple[int, int] = (1, 3)
COLUMNAS_KPI: Tuple[str, ...] = (
    "ID", "KPI", "Línea base", "Objetivo", "Plazo", "Cómo se mide",
)
COLUMNA_LINEA_BASE = COLUMNAS_KPI[2]
VALOR_SIN_DATO = "sin dato"
SUBSECCION_GUARDA = "Métricas de guarda"
PREFIJO_OBJETIVO = "OBJ"
PATRON_LINEA_SEGMENTOS = r"^\s*Segmentos:(.*)$"

# --- Sección 5 ----------------------------------------------------------
NUMERO_SECCION_ALCANCE = 5
SUBSECCION_DENTRO = "Dentro de la primera versión"
SUBSECCION_NO_OBJETIVOS = "No-objetivos"
COLUMNA_POR_QUE = "Por qué"
SIN_NO_OBJETIVOS = "(ningún no-objetivo)"
ETIQUETA_APETITO = AFECTA_APETITO
SEPARADOR_APETITO = "·"
VALOR_SIN_DEFINIR = "sin definir"
SUBSECCION_RECORTE = "Orden de recorte"
ETIQUETAS_RECORTE: Tuple[str, ...] = (
    "Nunca se corta", "Se corta primero", "Puede salir en versión reducida",
)
SEPARADOR_VERSION_REDUCIDA = "→"

# --- Sección 6 ----------------------------------------------------------
NUMERO_SECCION_HISTORIAS = 6
PREFIJO_HISTORIA = "US"
PATRON_TITULO_HISTORIA = r"^### (US-\d{3}) — .+ \((P[123])\)$"
PATRON_COMO_QUIERO_PARA = r"^Como .+, quiero .+, para .+\.$"
PATRON_TRAZA_HISTORIA = r"^Segmento:\s*([^\s·]+)\s*·\s*Objetivo:\s*([^\s·]+)$"
PATRON_CRITERIO = r"^- \*\*CA-\d+\*\* Dado que .+, cuando .+, entonces .+\.$"
PRIMERA_LINEA = 1
PRIORIDAD_ALTA = "P1"
MIN_CRITERIOS_P1 = 2

# --- Sección 7 ----------------------------------------------------------
NUMERO_SECCION_REQUISITOS = 7
SUBSECCION_FUNCIONALES = "Funcionales"
SUBSECCION_NO_FUNCIONALES = "No funcionales"
SUBSECCION_RESTRICCIONES = "Restricciones dadas"
COLUMNA_REQUISITO = "Requisito"
COLUMNA_HISTORIA = "Historia"
COLUMNA_CATEGORIA = "Categoría"
COLUMNAS_RESTRICCION: Tuple[str, ...] = ("ID", "Restricción", "Origen")
# El espacio final fija el límite de palabra: "el sistema debería" no cuenta.
INICIO_CONDICIONAL = "si "
FRASE_OBLIGATORIA = "el sistema debe "
INICIOS_EARS: Tuple[str, ...] = ("cuando ", "mientras ", INICIO_CONDICIONAL, "donde ", FRASE_OBLIGATORIA)
CONECTOR_SI = " entonces "
CATEGORIAS_NFR: Tuple[str, ...] = (
    CATEGORIA_RENDIMIENTO, "seguridad", "privacidad", CATEGORIA_ACCESIBILIDAD, "disponibilidad",
    CATEGORIA_USO_ESPERADO, CATEGORIA_COMPATIBILIDAD,
)
# Un dígito suelto; los de un ID (US-001) no cuentan.
PATRON_CIFRA = r"(?<![\w-])\d"

# --- Secciones 10 y 11 (opcionales) ----------------------------------------
NUMERO_SECCION_COMUNICADO = 10
NUMERO_SECCION_MERCADO = 11
PARTES_COMUNICADO: Tuple[str, ...] = ("Comunicado de prensa", "FAQ externa", "FAQ interna")
MAX_PALABRAS_COMUNICADO = 250
RANGO_PREGUNTAS_FAQ = (3, 5)
PREFIJO_PREGUNTA_FAQ = "**¿"
COLUMNAS_MERCADO: Tuple[str, ...] = (
    "ID", "Competidor o alternativa", "Qué resuelve", "Modelo o precio", "Fortaleza", "Debilidad",
    "Fuente y fecha",
)
SUFIJO_OPCIONAL = " (opcional)"

# --- Historial de cambios ---------------------------------------------------
TITULO_HISTORIAL = "Historial de cambios"
ENCABEZADO_HISTORIAL = PREFIJO_SECCION + TITULO_HISTORIAL
COLUMNAS_HISTORIAL: Tuple[str, ...] = (
    "Versión", "Fecha", "Quién", "Qué cambió", "IDs", "Origen", "Reaprobado",
)
COLUMNA_HISTORIAL_VERSION, COLUMNA_HISTORIAL_FECHA, COLUMNA_HISTORIAL_QUIEN, COLUMNA_HISTORIAL_QUE = (
    COLUMNAS_HISTORIAL[:4]
)
COLUMNA_HISTORIAL_ORIGEN, COLUMNA_HISTORIAL_REAPROBADO = COLUMNAS_HISTORIAL[5:]
ORIGENES_HISTORIAL: Tuple[str, ...] = ("prd", "ux", "arquitectura")
VERSION_DESDE_LA_QUE_SE_EXIGE = 2
PRIMERA_VERSION = 1
MOTIVO_SIN_REAPROBAR_APROBADO = "no tiene fecha en \"Reaprobado\" y el PRD está aprobado"
MOTIVO_SIN_REAPROBAR_ANTERIOR = "no tiene fecha en \"Reaprobado\" y ya hay una versión posterior"
MOTIVO_REAPROBADA_EN_REVISION = "tiene fecha en \"Reaprobado\" y el PRD sigue en revisión"
ESPERADO_HISTORIAL_TEXTO = "un texto no vacío"

# --- Códigos de error ---------------------------------------------------
ARC_01 = "ARC-01"
ARC_02 = "ARC-02"
ENC_01 = "ENC-01"
ENC_02 = "ENC-02"
ENC_03 = "ENC-03"
SEC_01 = "SEC-01"
SEC_02 = "SEC-02"
SEC_03 = "SEC-03"
IDS_01 = "IDS-01"
IDS_02 = "IDS-02"
ACL_01 = "ACL-01"
RSM_01 = "RSM-01"
RSM_02 = "RSM-02"
RSM_03 = "RSM-03"
PRB_01 = "PRB-01"
SEG_01 = "SEG-01"
SEG_02 = "SEG-02"
SEG_03 = "SEG-03"
OBJ_01 = "OBJ-01"
OBJ_02 = "OBJ-02"
KPI_01 = "KPI-01"
KPI_02 = "KPI-02"
KPI_03 = "KPI-03"
GUA_01 = "GUA-01"
ALC_01 = "ALC-01"
ALC_02 = "ALC-02"
APE_01 = "APE-01"
APE_02 = "APE-02"
REC_01 = "REC-01"
HIS_01 = "HIS-01"
HIS_02 = "HIS-02"
HIS_03 = "HIS-03"
HIS_04 = "HIS-04"
HIS_05 = "HIS-05"
HIS_06 = "HIS-06"
HIS_07 = "HIS-07"
REQ_01 = "REQ-01"
REQ_02 = "REQ-02"
REQ_03 = "REQ-03"
REQ_04 = "REQ-04"
RST_01 = "RST-01"
SUP_01 = "SUP-01"
SUP_02 = "SUP-02"
SUP_03 = "SUP-03"
CPR_01 = "CPR-01"
CPR_02 = "CPR-02"
CPR_03 = "CPR-03"
MER_01 = "MER-01"
HST_01 = "HST-01"
HST_02 = "HST-02"
HST_03 = "HST-03"
HST_04 = "HST-04"
HST_05 = "HST-05"

# --- Mensajes: código -> (mensaje, arreglo), con campos para str.format -----
MENSAJES: Mapping[str, Tuple[str, str]] = {
    ARC_01: ("No se puede leer el archivo: {motivo}",
               "Comprueba la ruta y que el archivo esté guardado en UTF-8"),
    ARC_02: ("El archivo pesa {tamano} bytes y el máximo es {maximo}",
               "Quita lo que no sea del PRD o divide el contenido"),
    ENC_01: ("Falta el encabezado entre líneas ---",
               "Empieza el archivo con una línea ---, los siete campos y otra línea ---"),
    ENC_02: ("Falta el campo \"{campo}\" en el encabezado",
               "Agrega la línea \"{campo}: <valor>\" dentro del encabezado"),
    ENC_03: ("El campo \"{campo}\" tiene el valor \"{valor}\", que no es válido",
               "Usa {esperado}"),
    SEC_01: ("Falta la sección obligatoria {numero}",
               "Agrega la sección con el título \"{encabezado}\""),
    SEC_02: ("El título de la sección {numero} no coincide con la plantilla",
               "Usa el título exacto: \"{esperado}\""),
    SEC_03: ("La sección {numero} {motivo}",
               "Usa solo las secciones 1 a 11 de la plantilla, una vez cada una"),
    IDS_01: ("El ID \"{id}\" está mal formado",
               "Usa el formato PREFIJO-NNN con tres dígitos, por ejemplo {ejemplo}"),
    IDS_02: ("El ID {id} está definido más de una vez",
               "Deja una sola definición y no reutilices el número"),
    ACL_01: ("Quedan marcas [POR ACLARAR] y el PRD debe estar cerrado",
               "Resuelve cada marca con la usuaria o conviértela en un supuesto en la sección 8"),
    RSM_01: ("El resumen está vacío",
               "Escribe qué es, para quién y por qué ahora"),
    RSM_02: ("El resumen tiene {palabras} palabras y el máximo es {maximo}",
               "Acórtalo a {maximo} palabras o menos"),
    RSM_03: ("El resumen tiene viñetas",
               "Reescríbelo como un párrafo corto sin viñetas"),
    PRB_01: ("Falta o está vacía la subsección \"{subseccion}\" de la sección 2",
               "Agrega \"### {subseccion}\" con contenido"),
    SEG_01: ("Hay {cantidad} segmentos y debe haber de 1 a 3",
               "Deja entre 1 y 3 segmentos definidos por problema"),
    SEG_02: ("A {segmento} le falta \"{parte}\"",
               "Agrega la línea \"- **{parte}:** …\""),
    SEG_03: ("Falta \"**Propuesta de valor:**\" en {segmento}",
               "Agrega \"**Propuesta de valor:**\" con 1 o 2 frases"),
    OBJ_01: ("Hay {cantidad} objetivos y debe haber de 1 a 3",
               "Deja entre 1 y 3 objetivos"),
    OBJ_02: ("{objetivo} no tiene \"Segmentos:\" o nombra un segmento que no existe",
               "Agrega \"Segmentos: SEG-NNN\" con IDs definidos en la sección 3"),
    KPI_01: ("{objetivo} tiene {cantidad} KPI y debe tener de 1 a 3",
               "Deja entre 1 y 3 KPI por objetivo"),
    KPI_02: ("{kpi} no tiene \"{columna}\"",
               "Completa la columna \"{columna}\" de la tabla de KPI"),
    KPI_03: ("{kpi} tiene \"sin dato\" y ningún supuesto lo cubre",
               "Agrega en la sección 8 un supuesto cuyo \"Afecta a\" incluya {kpi}"),
    GUA_01: ("No hay ninguna métrica de guarda",
               "Agrega al menos una fila GUA-NNN en \"Métricas de guarda\""),
    ALC_01: ("Falta la lista \"Dentro de la primera versión\"",
               "Agrega \"### Dentro de la primera versión\" con una capacidad por línea"),
    ALC_02: ("Falta un no-objetivo o \"{id}\" no tiene \"Por qué\"",
               "Agrega al menos un no-objetivo y explica por qué queda fuera"),
    APE_01: ("Falta \"**Apetito:**\"",
               "Agrega \"**Apetito:** <tiempo> · Si no alcanza, se recorta alcance\""),
    APE_02: ("El apetito está \"sin definir\" y ningún supuesto lo cubre",
               "Agrega en la sección 8 un supuesto cuyo \"Afecta a\" incluya Apetito"),
    REC_01: ("El orden de recorte nombra \"{capacidad}\", que no está en \"Dentro\"",
               "Copia el texto exacto de una capacidad de \"Dentro de la primera versión\""),
    HIS_01: ("El título de la historia no sigue el formato: \"{titulo}\"",
               "Usa \"### US-NNN — Título (P1)\" con prioridad P1, P2 o P3"),
    HIS_02: ("{historia} no tiene \"Como …, quiero …, para …\"",
               "Agrega la frase \"Como …, quiero …, para ….\""),
    HIS_03: ("{historia} no tiene la línea de segmento y objetivo o nombra IDs que no existen",
               "Agrega \"Segmento: SEG-NNN · Objetivo: OBJ-NNN\" con IDs definidos"),
    HIS_04: ("{id} no tiene ninguna historia",
               "Agrega una historia que apunte a {id}"),
    HIS_05: ("No hay ninguna historia P1",
               "Marca como P1 la historia sin la cual la primera versión no sirve"),
    HIS_06: ("El criterio \"{criterio}\" no sigue el formato",
               "Usa \"- **CA-n** Dado que …, cuando …, entonces ….\""),
    HIS_07: ("{historia} es P1 y tiene {cantidad} criterios; necesita al menos 2",
               "Agrega un criterio, uno de ellos para el caso que sale mal"),
    REQ_01: ("{requisito} no tiene forma EARS o no dice \"el sistema debe\"",
               "Empieza por Cuando, Mientras, Si … entonces, Donde o \"El sistema debe\" e incluye \"el sistema debe\""),
    REQ_02: ("{requisito} apunta a la historia {historia}, que no existe",
               "Usa el ID de una historia de la sección 6"),
    REQ_03: ("{requisito} tiene la categoría \"{categoria}\", que no es válida",
               "Usa una de: {validas}"),
    REQ_04: ("{requisito} es de uso esperado y no tiene ninguna cifra",
               "Escribe con cifras cuántas personas y cuántos datos; si no se saben, quita la fila y agrega en la sección 8 un supuesto cuyo \"Afecta a\" diga Uso esperado"),
    RST_01: ("{restriccion} tiene la columna \"{columna}\" vacía",
               "Completa la columna \"{columna}\""),
    SUP_01: ("{supuesto} tiene el riesgo \"{riesgo}\", que no es válido",
               "Usa uno de: {validos}"),
    SUP_02: ("{supuesto} no dice cómo se valida",
               "Describe el experimento o la prueba que lo confirma"),
    SUP_03: ("{supuesto} afecta a \"{id}\", que no existe",
               "Usa IDs definidos en el PRD, Apetito, Uso esperado, Compatibilidad, Rendimiento o Accesibilidad"),
    CPR_01: ("La sección 10 no tiene \"{parte}\"",
               "Agrega \"### {parte}\""),
    CPR_02: ("El comunicado tiene {palabras} palabras y el máximo es {maximo}",
               "Acórtalo a {maximo} palabras o menos"),
    CPR_03: ("\"{faq}\" tiene {cantidad} preguntas y debe tener de 3 a 5",
               "Deja entre 3 y 5 preguntas con el formato \"- **¿Pregunta?** Respuesta\""),
    MER_01: ("{competidor} tiene la columna \"{columna}\" vacía",
               "Completa la columna \"{columna}\" con dato, fuente y fecha"),
    HST_01: ("La versión es {version} y falta la sección \"Historial de cambios\"",
               "Agrega \"## Historial de cambios\" al final con una fila por versión, desde la 1"),
    HST_02: ("La tabla del historial no tiene las columnas esperadas",
               "Usa exactamente: {columnas}"),
    HST_03: ("Las versiones del historial no son consecutivas desde 1 o la última no es la versión {version}",
               "Deja una fila por versión, de 1 en 1, y que la última sea la {version}"),
    HST_04: ("La fila de la versión {fila} tiene \"{columna}\" con el valor \"{valor}\", que no es válido",
               "Usa {esperado}"),
    HST_05: ("La fila de la versión {fila} {motivo}",
               "Llena \"Reaprobado\" al reaprobar y déjalo vacío en la última fila mientras el PRD esté en revisión"),
}

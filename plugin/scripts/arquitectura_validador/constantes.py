"""Constantes del paquete arquitectura_validador."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Mapping, Tuple

FASE_GENERAL = "general"
FASE_FUNCIONALIDAD = "funcionalidad"
FASE_COMPLETA = "completa"

ADR_PROPUESTO = "propuesto"
ADR_EN_PRUEBA = "en-prueba"
ADR_ACEPTADO = "aceptado"
ADR_REEMPLAZADO = "reemplazado"

DECISION_PENDIENTE = "pendiente"
DECISION_DECIDIDA = "decidida"
DECISION_DESCARTADA = "descartada"

# CommonMark también corta la línea en un `\r` suelto: GitHub vería líneas que aquí no se revisarían.
PATRON_FIN_DE_LINEA = r"\r\n?"

# Una cerca mermaid abre a cualquier sangría y dentro de cualquier construcción: ante la duda, se revisa.
PATRON_APERTURA_BLOQUE = (
    r"^(?P<prefijo>[\s>]*(?:(?:[-*+]|\d+[.)])\s+)*)"
    r"(?P<cerca>`{3,}(?=[^`]*$)|~{3,})\s*(?P<lenguaje>[^\s{`]*)"
)
# Las demás cercas siguen CommonMark: hasta 3 espacios sobre su cita o viñeta.
PATRON_PREFIJO_COMUN = r"^(?: {0,3}>)* {0,3}(?:(?:[-*+]|\d+[.)])\s+)*$"
ANCHO_TABULADOR = 4
# El cierre de CommonMark: hasta 3 espacios de sangría.
PATRON_CIERRE_BLOQUE = r"^ {{0,3}}{caracter}{{{largo},}}\s*$"
# Un diagrama solo se admite en la primera columna: fuera de ella, GitHub cierra la cerca de otra forma.
PATRON_PRIMERA_COLUMNA = r"^(?:`|~)"
# `<pre lang="mermaid">` en HTML también se dibuja. Se rechaza en cualquier línea: eximir el código
# obligaría a saber dónde lo ve GitHub.
PATRON_ETIQUETA_PRE = r"(?i)<pre(?=[\s/>]|$)"
PATRON_PREFIJO_CITA = r"^\s*(?:>\s?)+"
MARCA_CITA = ">"

# Lo que abre o cierra un comentario HTML o un código en línea; `parrafo` es un salto antes de una línea en blanco.
# Se emparejan en `dominio/tramos.py`: un solo patrón que buscara cada cierre costaría tiempo cuadrático.
# `abre` consume solo el `<`: el `-->` que cierra puede empezar dentro de otro `<!--`.
PATRON_MARCA_DE_TRAMO = r"(?P<abre><(?=!--))|(?P<cierra>-->)|(?P<comillas>`+)|(?P<parrafo>\n(?=[ \t]*\n))"
# `<!-->` no es un comentario: el cierre va después de la apertura entera.
LARGO_APERTURA_COMENTARIO = len("<!--")
PATRON_TITULO = r"^\s*#{1,6}(?:\s|$)"
# Rachas de `*` o `_` que abren o cierran: las de en medio de una palabra no se tocan. Solo se empieza al
# principio de la racha: probar desde cada carácter costaría tiempo cuadrático.
PATRON_ENFASIS = r"(?<![\w*])[*_]+|(?<![*_])[*_]+(?![\w*])"

LENGUAJE_MERMAID = "mermaid"
TIPO_FLOWCHART = "flowchart"
TIPO_ER = "erDiagram"
TIPO_SECUENCIA = "sequenceDiagram"
TIPO_ESTADOS = "stateDiagram-v2"
TIPOS_MERMAID = (TIPO_FLOWCHART, TIPO_ER, TIPO_SECUENCIA, TIPO_ESTADOS)
PREFIJO_COMENTARIO_MERMAID = "%%"
FIN_DE_SENTENCIA_MERMAID = ";"

# (patrón, qué se encontró). Se buscan en cada línea tal como está escrita.
PATRONES_PROHIBIDOS_MERMAID = (
    (r"%%\{", "una directiva %%{"),
    (r"(?i)javascript:(?=\S)", "javascript:"),
    (r"(?i)(?<![\w-])url\(", "url(, que carga un recurso externo"),
    (r"<(?!br\s*/?>)[A-Za-z/!][\w:!-]*(?=[\s/>]|$)", "una etiqueta HTML distinta de <br/>"),
)
# Estereotipos de stateDiagram-v2: parecen etiquetas y no lo son.
PATRON_ESTEREOTIPO_MERMAID = r"<<(?:choice|fork|join)>>"

# Las instrucciones se buscan al inicio de la línea o de un tramo separado por `;`.
PATRON_CLICK_MERMAID = r"^\s*click\s"
MOTIVO_CLICK = "una instrucción click"
# Mermaid no distingue mayúsculas en secuencias; `Link ->> B` es un participante, no la instrucción.
PATRON_INSTRUCCION_SECUENCIA = r"(?i)^\s*(?:sequenceDiagram\s+)?(?:links?|properties|details)\s+(?![-<\s])"
MOTIVO_INSTRUCCION_SECUENCIA = "una instrucción link, properties o details"

# Los datos de nodo pueden cargar recursos (`img:`) y admiten escapes y alias de YAML: se rechazan enteros.
MARCA_DATOS_DE_NODO = "@{"
MOTIVO_DATOS_DE_NODO = "@{, los datos de nodo que pueden cargar un recurso externo"
ARREGLO_DATOS_DE_NODO = "Usa las formas clásicas: A[texto], A(texto) o A{texto}"

PATRON_TEXTO_ENTRE_COMILLAS = r'"[^"]*"'
COMILLA = '"'
PATRON_FLECHA_AL_FINAL = (
    r"(?:-{2,3}>?|-\.+->?|={2,3}>?|--?>>|->|--?[x)]|--o|~~~)(?:\s*\|[^|]*\|)?(?:\s*;)?\s*$"
)
# En estos tipos, lo que sigue a `:` es texto libre y puede terminar en algo que parece flecha.
SEPARADOR_MENSAJE_MERMAID = ":"
PATRON_SUBGRAPH = r"^\s*subgraph\b"
PATRON_END = r"^\s*end\s*$"
PATRON_END_SECUENCIA = r"(?i)^\s*end\s*$"
# rect, box, critical y break también cierran con `end`: sin ellos habría falsos errores.
# Seguida de una flecha, la palabra es el nombre de un participante.
PATRON_APERTURA_SECUENCIA = (
    r"(?i)^\s*(?:alt|loop|opt|par_over|par|critical|break|rect|box)(?=\s|$)(?!\s*(?:<<)?--?[>x)])"
)
# El cierre es opcional para que un intento fallido consuma lo que recorrió y no se repita.
PATRON_FORMA_ASIMETRICA = r"\w>[^\[\]]*(?P<cierre>\])?"
PATRON_NO_DELIMITADOR = r"[^()\[\]{}]"
PARES_DE_DELIMITADORES = ("()", "[]", "{}")
LLAVE_ABRE = "{"
LLAVE_CIERRA = "}"
# Un `:` suelto abre texto libre; `:::` es una clase.
PATRON_ETIQUETA = r"(?<!:):(?!:)"
# (apertura, cierre) de los tramos cuyo contenido es texto libre o atributos.
TRAMO_DESCRIPCION = (r"^\s*accDescr\s*\{", r"\}")
TRAMO_NOTA = (r"(?i)^\s*note\s+(?:left|right)\s+of\s+[^:]+$", r"(?i)^\s*end\s+note\b")
TRAMO_ATRIBUTOS = (r"\{\s*$", r"\}\s*$")

_NOMBRE_ENTIDAD = r'("[^"]+"|[^\s"{}|:\[\]]+)(?:\[[^\]]*\])?(?::::[\w,-]+)?'
_SIMBOLO_CARDINALIDAD = r"(?:\|o|o\||\|\||\}o|o\{|\}\||\|\{)"
_PALABRA_CARDINALIDAD = (
    r"(?i:one or zero|one or more|one or many|only one|zero or one|zero or more|zero or many"
    r"|many\([01]\)|[01]\+|1|u)"
)
# A la izquierda, una palabra necesita un espacio delante para no confundirse con el nombre.
_CARDINALIDAD_IZQUIERDA = rf"(?:\s*{_SIMBOLO_CARDINALIDAD}|\s+{_PALABRA_CARDINALIDAD})"
_CARDINALIDAD_DERECHA = rf"\s*(?:{_SIMBOLO_CARDINALIDAD}|{_PALABRA_CARDINALIDAD})"
_IDENTIFICACION = r"(?:--|\.\.|\.-|-\.|(?i:optionally to|to))"
PATRON_RELACION_ER = (
    rf"^\s*{_NOMBRE_ENTIDAD}{_CARDINALIDAD_IZQUIERDA}\s*{_IDENTIFICACION}"
    rf"{_CARDINALIDAD_DERECHA}\s*{_NOMBRE_ENTIDAD}"
)
PATRON_BLOQUE_ER = rf"^\s*{_NOMBRE_ENTIDAD}\s*\{{"
PATRON_ENTIDAD_SOLA = rf"^\s*{_NOMBRE_ENTIDAD}\s*$"

MOTIVO_SIN_CERRAR = "El bloque mermaid no está cerrado"
ARREGLO_SIN_CERRAR = "Ciérralo con ``` en su propia línea"
MOTIVO_SANGRADO = "El bloque mermaid está sangrado o dentro de una viñeta o cita"
ARREGLO_SANGRADO = "Empieza el diagrama en la primera columna, fuera de viñetas y citas"
MOTIVO_PRE = "Hay una etiqueta <pre"
ARREGLO_PRE = "Quítala, también de los ejemplos: un diagrama se escribe en un bloque mermaid"
MOTIVO_VACIO = "El bloque mermaid está vacío"
ARREGLO_VACIO = "Dibuja el diagrama o quita el bloque"
MOTIVO_TIPO = "El tipo de diagrama \"{tipo}\" no está permitido"
ARREGLO_TIPO = "Usa {permitidos}"
SEPARADOR_TIPOS = ", "
MOTIVO_PROHIBIDO = "El diagrama lleva {hallazgo}"
ARREGLO_PROHIBIDO = "Quítalo: un diagrama solo dibuja"
MOTIVO_FLECHA = "El diagrama termina en una flecha sin destino"
ARREGLO_FLECHA = "Añade el destino o quita la flecha"
MOTIVO_END = "Los bloques y sus end no cuadran"
ARREGLO_END = "Cierra cada subgraph, alt, loop, opt o par con su end"
MOTIVO_DELIMITADORES = "Hay un [, ( o { sin su pareja en la línea"
ARREGLO_DELIMITADORES = "Ciérralo o pon el texto entre comillas"
MOTIVO_LLAVES = "Las llaves de los bloques no cuadran"
ARREGLO_LLAVES = "Cierra cada { con su } en una línea aparte"

ARCHIVO_README = "README.md"
ARCHIVO_RFC = "rfc.md"
ARCHIVO_FICHA = "ficha.md"

# El mismo límite para toda cita: un ID más largo o pegado a un guion no es una cita.
_FORMA_DE_CITA = r"(?<![\w-])((?:{prefijos})-\d{{3}})(?![\w-])"

CAMPO_UX = "ux"
CAMPO_VERSION_PRD = "version_prd"
UX_SIN_INTERFAZ = "sin-interfaz"
MOTIVO_UX_AUSENTE = "A entrada.md le falta el campo ux"
ARREGLO_UX_AUSENTE = "Añade \"ux: docs/ux/<nombre>\" o \"ux: sin-interfaz\""
# Con tope: `int` lanza una excepción a partir de miles de dígitos.
PATRON_VERSION_PRD = r"^\d{1,6}$"
MOTIVO_VERSION_INVALIDA = "entrada.md no tiene un version_prd válido"
ARREGLO_VERSION_INVALIDA = "Añade \"version_prd: N\" con la versión del PRD, un número desde 1"

CAMPO_ID = "id"
CAMPO_ESTADO_ADR = "estado"
CAMPO_FECHA_ADR = "fecha"
CAMPO_DECIDIO = "decidio"
CAMPO_RESPONDE_A = "responde_a"
CAMPO_REEMPLAZA = "reemplaza"
CAMPO_REEMPLAZADO_POR = "reemplazado_por"
CAMPOS_ADR = (CAMPO_ID, CAMPO_ESTADO_ADR, CAMPO_FECHA_ADR, CAMPO_DECIDIO, CAMPO_RESPONDE_A)
SECCIONES_ADR = ("Contexto", "Opciones", "Decisión", "Qué cambia para el producto", "Consecuencias")
PATRON_ARCHIVO_ADR = r"^(ADR-\d{3})-.+\.md$"

MOTIVO_ADR_SIN_CAMPO = "Al ADR le falta el campo {campo}"
ARREGLO_ADR_SIN_CAMPO = "Añade \"{campo}: ...\" al frontmatter"
MOTIVO_ADR_SIN_SECCION = "Al ADR le falta la sección \"{seccion}\""
ARREGLO_ADR_SIN_SECCION = "Añade \"## {seccion}\""
MOTIVO_ADR_VALOR = "El campo {campo} del ADR tiene el valor \"{valor}\", que no es válido"
ARREGLO_ADR_ESTADO = "Usa uno de: {permitidos}"
ARREGLO_ADR_FECHA = "Escribe la fecha como AAAA-MM-DD, y que exista"
SEPARADOR_ESTADOS = ", "
MOTIVO_REEMPLAZO_INEXISTENTE = "{campo} nombra {destino}, que no existe"
MOTIVO_REEMPLAZO_UN_SENTIDO = "{campo} nombra {destino}, pero {destino} no enlaza de vuelta"
MOTIVO_REEMPLAZADO_SIN_DESTINO = "El ADR está reemplazado y no dice cuál lo reemplaza"
MOTIVO_SUCESOR_SIN_REEMPLAZO = "El ADR nombra reemplazado_por y su estado no es reemplazado"
MOTIVO_REEMPLAZO_CICLO = "La cadena de reemplazos de {id} vuelve a {id}"

COLUMNA_ESTADO_DECISION = "Estado"
COLUMNA_RESULTADO = "Resultado"
COLUMNAS_DECISIONES = (
    "ID", "Tema", "Por qué hace falta", COLUMNA_ESTADO_DECISION, "Decidió", COLUMNA_RESULTADO,
)
# Celdas que se leen como "todavía sin resultado".
SIN_RESULTADO = ("", "-", "—")
MOTIVO_SIN_TABLA = "decisiones.md no tiene su tabla de decisiones"
ARREGLO_SIN_TABLA = "Añade una tabla con las columnas {columnas}"
MOTIVO_ESTADO_DECISION = "El estado \"{valor}\" de la decisión no es válido"
ARREGLO_ESTADO_DECISION = "Usa uno de: {permitidos}"
MOTIVO_SIN_RESULTADO = "La decisión está decidida y no tiene resultado"
ARREGLO_SIN_RESULTADO = "Escribe en Resultado el ADR-NNN o la decisión en una línea"
SEPARADOR_COLUMNAS = " | "

SECCION_CONSTRUIDO = "Cómo está construido"
SECCION_RESTRICCIONES = "Restricciones"
SECCION_CIMIENTOS = "Cimientos"
SECCION_CRECE = "Cómo crece"
SECCION_ENTIDADES = "Entidades"
SECCIONES_README = ("Qué es", SECCION_CONSTRUIDO, "Dónde seguir")
SECCION_SUPUESTOS = "Supuestos"
SECCIONES_RFC = (
    "Resumen", SECCION_RESTRICCIONES, "Arquitectura general", "Tecnologías", "Infraestructura y despliegue",
    "Rendimiento y disponibilidad", "Observabilidad", SECCION_CIMIENTOS, SECCION_CRECE, "Decisiones",
    "Funcionalidades", SECCION_SUPUESTOS,
)
SECCIONES_MODELO = (SECCION_ENTIDADES, "Relaciones", "Datos sensibles y conservación")
COLUMNA_PARTE = "Parte"
COLUMNA_DECISION = "Decisión"
COLUMNAS_CONSTRUIDO = (COLUMNA_PARTE, "Qué usamos", "Por qué", "Qué descartamos", COLUMNA_DECISION)
COLUMNA_TIPO = "Tipo"
COLUMNAS_RESTRICCIONES = ("ID", "Restricción", "Origen", COLUMNA_TIPO)
TIPOS_RESTRICCION = ("obligatoria", "preferida")
COLUMNA_COMO_SE_CUMPLE = "Cómo se cumple aquí"
COLUMNAS_CIMIENTOS = ("ID", "Cimiento", COLUMNA_COMO_SE_CUMPLE)
COLUMNAS_CRECE = ("Qué se queda corto", "Qué medida lo avisa", "Siguiente paso")
# (sección, columnas de la tabla que debe llevar)
TABLAS_README = ((SECCION_CONSTRUIDO, COLUMNAS_CONSTRUIDO),)
TABLAS_RFC = (
    (SECCION_RESTRICCIONES, COLUMNAS_RESTRICCIONES), (SECCION_CIMIENTOS, COLUMNAS_CIMIENTOS),
    (SECCION_CRECE, COLUMNAS_CRECE),
)
# Estado del RFC y de las fichas.
ESTADOS_APROBACION = ("borrador", "aprobado")

MOTIVO_SIN_SECCION = "Falta la sección \"{seccion}\""
ARREGLO_SIN_SECCION = "Añade \"## {seccion}\" con su contenido"
MOTIVO_SECCION_VACIA = "La sección \"{seccion}\" está vacía"
ARREGLO_SECCION_VACIA = "Escribe su contenido o \"No aplica: <razón>\""
MOTIVO_SIN_TABLA_EN_SECCION = "La sección \"{seccion}\" no tiene su tabla"
MOTIVO_TABLA_SIN_FILAS = "La tabla de la sección \"{seccion}\" no tiene filas"
ARREGLO_TABLA_SIN_FILAS = "Añade sus filas"
MOTIVO_TIPO_RESTRICCION = "El tipo \"{valor}\" de la restricción no es válido"
ARREGLO_TIPO_RESTRICCION = "Usa uno de: {permitidos}"
MOTIVO_ARCHIVO_VACIO = "El archivo está vacío"
ARREGLO_ARCHIVO_VACIO = "Escribe las reglas generales o \"No aplica: <razón>\""
MOTIVO_RFC_CAMPO = "El campo {campo} del RFC falta o no es válido"
ARREGLO_ESTADO_APROBACION = "Escribe \"estado: borrador\" o \"estado: aprobado\""
ARREGLO_RFC_FECHA = "Escribe \"fecha: AAAA-MM-DD\", con una fecha que exista"

PREFIJO_RESTRICCION = "RES"
PREFIJOS_EN_RFC = ("NFR", PREFIJO_RESTRICCION)
PATRON_ID_COMO_PALABRA = r"(?<![\w-]){id}(?![\w-])"

# Un cimiento por punto del diseño, en su orden.
CIMIENTOS: Mapping[str, str] = {
    "CIM-001": "Las reglas de negocio no dependen de la base de datos, el framework ni los servicios externos",
    "CIM-002": "Los módulos tienen límites claros y dependencias en un solo sentido",
    "CIM-003": "Las entradas se validan, los permisos se comprueban en el servidor y los secretos quedan fuera",
    "CIM-004": "La base cambia con migraciones versionadas y las copias se prueban restaurándolas",
    "CIM-005": "Los errores tienen un formato común y los registros no llevan datos personales",
    "CIM-006": "Hay pruebas y revisión automática en cada cambio, y un entorno local reproducible",
}
# Una evasiva no responde: nada, rayas, N/A, TBD o "No aplica" sin la razón.
PATRON_SIN_RESPUESTA = r"(?i)^(?:no aplica|n/a|tbd)?[\s:.—–-]*$"

PATRON_CITA_ADR = _FORMA_DE_CITA.format(prefijos="ADR")
# El resto de un destino: ancla y título, los dos opcionales.
# Ningún tramo pasa de un `]`, `<` o `>`: así un enlace sin cerrar no se recorre hasta el final una y otra vez.
_FIN_DE_ENLACE = r"""(?:#[^)\s\]]*)?(?:\s+(?:"[^"]*"|'[^']*'))?\)"""
PATRON_ENLACE_AL_RFC = r"\]\((?:\./)?" + re.escape(ARCHIVO_RFC) + _FIN_DE_ENLACE
PATRON_ENLACE_A_ADR = r"\]\((?:\./)?adr/(ADR-\d{3})-[^)#\s\]]*\.md" + _FIN_DE_ENLACE

PATRON_NO_APLICA_CON_RAZON = r"(?i)^no aplica\s*:\s*\S"
DIAGRAMA_GENERAL = "general (flowchart) en README.md"
DIAGRAMA_ERD = "de entidades (erDiagram) en modelo-de-datos.md"
MOTIVO_ERD_SOBRAN = "en el ERD sobran {nombres}"
MOTIVO_ERD_FALTAN = "en el ERD faltan {nombres}"
SEPARADOR_MOTIVOS = "; "
SEPARADOR_NOMBRES = ", "

CAMPO_ESTADO_FICHA = "estado"
CAMPO_CUBRE = "cubre"
CAMPO_PANTALLAS = "pantallas"
CAMPO_ADR = "adr"
CAMPO_ENTIDADES = "entidades"
CAMPOS_FICHA_CON_VALOR = (CAMPO_ID, CAMPO_ESTADO_FICHA, CAMPO_CUBRE)
# Deben estar, aunque queden vacíos: sin interfaz, sin ADR que la afecte o sin datos.
CAMPOS_FICHA = (*CAMPOS_FICHA_CON_VALOR, CAMPO_PANTALLAS, CAMPO_ADR, CAMPO_ENTIDADES)
SECCION_DIAGRAMAS = "Diagramas"
SECCIONES_FICHA = (
    "Qué hace", "Camino normal", "Errores y casos frontera", "Permisos", "Datos", "Contratos", "Seguridad propia",
    SECCION_DIAGRAMAS,
)
PATRON_CARPETA_FICHA = r"^(F-\d{3})-.+$"
CARPETA_FICHAS = "funcionalidades"
DIAGRAMA_FLUJO = "de flujo (flowchart) en la sección Diagramas"
TIPO_PANTALLA = "la pantalla"
TIPO_ENTIDAD = "la entidad"

MOTIVO_FICHA_SIN_CAMPO = "A la ficha le falta el campo {campo}"
ARREGLO_FICHA_SIN_CAMPO = "Añade \"{campo}: ...\" al frontmatter"
MOTIVO_FICHA_ESTADO = "El estado \"{valor}\" de la ficha no es válido"
MOTIVO_FICHA_VALOR = "El campo {campo} de la ficha tiene \"{valor}\", que no es válido"
# (campo, forma de cada elemento, cómo arreglarlo)
FORMAS_DE_FICHA = (
    (CAMPO_CUBRE, r"(?:US|FR|T)-\d{3}", "Usa IDs US-NNN, FR-NNN o T-NNN separados por comas"),
    (CAMPO_ADR, r"ADR-\d{3}", "Usa IDs ADR-NNN separados por comas"),
)
MOTIVO_FICHA_ID = "El id {id} no coincide con el de la carpeta de la ficha"
ARREGLO_FICHA_ID = "Guarda la ficha en funcionalidades/{id}-<titulo>/ficha.md o corrige el id"
MOTIVO_FICHA_REPETIDA = "El id {id} está repetido en otra ficha"
ARREGLO_FICHA_REPETIDA = "Usa un id único"

# Los documentos que cuentan lo que hoy vale: no pueden apoyarse en un ADR reemplazado.
ARCHIVOS_SIN_ADR_REEMPLAZADO = (ARCHIVO_README, ARCHIVO_RFC, ARCHIVO_FICHA)
MOTIVO_CITA_INEXISTENTE = "Cita {id}, que no existe"
ARREGLO_CITA_INEXISTENTE = "Corrige el ID o crea la pieza"
MOTIVO_CITA_REEMPLAZADA = "Cita {id}, que está reemplazado"
ARREGLO_CITA_REEMPLAZADA = "Cita {vigente}, que es el vigente"
ARREGLO_CITA_SIN_VIGENTE = "Arregla la cadena de reemplazos y cita el ADR vigente"

# Lo que hay en una URL es de otro sitio, no de esta carpeta.
PATRON_URL = r"(?i)https?://[^\s)<>\]|\"'`]+"
_PREFIJOS_DE_CITA = "ADR|F|US|FR|NFR|RES|T"
PATRON_CITA = _FORMA_DE_CITA.format(prefijos=_PREFIJOS_DE_CITA)
# Para saber a quién afecta un cambio cuentan más ids. No se exige que existan: antes no se miraban.
PATRON_CITA_AMPLIA = _FORMA_DE_CITA.format(prefijos=f"{_PREFIJOS_DE_CITA}|KPI|SUP|L")

# --- Carpeta, entradas y puerta -----------------------------------------------------------------

RAIZ_ARQUITECTURA = Path("docs/arquitectura")
ARCHIVO_DECISIONES = "decisiones.md"
ARCHIVO_MODELO = "modelo-de-datos.md"
ARCHIVO_SEGURIDAD = "seguridad.md"
ARCHIVO_CONTRATOS = "contratos.md"
# En el orden de `Generales`.
ARCHIVOS_GENERALES = (ARCHIVO_README, ARCHIVO_RFC, ARCHIVO_MODELO, ARCHIVO_SEGURIDAD, ARCHIVO_CONTRATOS)
# Cuentan lo que pasó: pueden nombrar IDs que ya no existen o marcas ya resueltas.
ARCHIVOS_DE_HISTORIA = ("cambios.md", "revision.md")
ARCHIVOS_DE_BITACORA = (ARCHIVO_DECISIONES, *ARCHIVOS_DE_HISTORIA)
RUTA_PUNTERO_ARQUITECTURA = RAIZ_ARQUITECTURA / ".arquitectura-activo.json"
# Por igualdad: "arquitecto" es un nombre común en otros plugins.
AGENTES_ARQUITECTO = ("arquitecto", "black-queen:arquitecto")
CARPETA_ADR = "adr"
PATRON_ADRS = "*.md"
PATRON_FICHAS = f"*/{ARCHIVO_FICHA}"
PATRON_DOCUMENTOS = "*.md"

MOTIVO_NO_SE_LEE = "No se pudo leer {archivo}: {motivo}"
ARREGLO_NO_SE_LEE = "Escribe {archivo} como texto UTF-8 dentro de la carpeta de arquitectura"

PREFIJO_CUBIERTO_ADEMAS = "FR"
PREFIJO_FUNCIONALIDAD = "F-"

# Destinos de enlaces `[x](destino)` y definiciones `[x]: destino`; el destino puede ir entre <>.
PATRON_DESTINO = r"(?:\]\(\s*|^ {0,3}\[[^\]]+\]:\s*)(?:<(?P<angulos>[^<>]*)>|(?P<simple>[^)\s]+))"
# Con esquema (https:, mailto:) o relativo al protocolo: no es un archivo.
PATRON_DESTINO_EXTERNO = r"^(?:[A-Za-z][A-Za-z0-9+.-]*:|//)"
PATRON_ANCLA_Y_CONSULTA = r"[#?].*$"
MOTIVO_ENLACE_ROTO = "Enlaza {destino}, que no existe"
ARREGLO_ENLACE_ROTO = "Corrige la ruta o crea el archivo"
MOTIVO_ENLACE_FUERA = "Enlaza {destino}, que sale del proyecto"
ARREGLO_ENLACE_FUERA = "Enlaza un archivo del proyecto"

MOTIVO_ADR_SIN_CERRAR = "El ADR sigue {estado}"
ARREGLO_ADR_SIN_CERRAR = "Ciérralo como aceptado o reemplazado antes de aprobar"
MOTIVO_DECISION_PENDIENTE = "Hay una decisión pendiente"
ARREGLO_DECISION_PENDIENTE = "Decídela o descártala antes de aprobar"
MOTIVO_MARCA = "Queda una marca [POR ACLARAR"
ARREGLO_MARCA = "Resuelve la duda y quita la marca"
MOTIVO_PRD_SIN_APROBAR = "El PRD no está aprobado"
ARREGLO_PRD_SIN_APROBAR = "Aprueba el PRD antes de aprobar la arquitectura"

FORMATO_LINEA_ARQUITECTURA = "{archivo}: {linea}"
FORMATO_EXITO_ARQUITECTURA = (
    "OK: arquitectura válida · {adrs} ADR · {fichas} funcionalidades · {cubiertos}/{obligatorios} cubiertos"
)
ARGUMENTO_CARPETA_AYUDA = "Carpeta de arquitectura dentro del proyecto, por ejemplo docs/arquitectura/taller"
OPCION_ESTRICTO = "--estricto"
AYUDA_ESTRICTO = "Exige además lo necesario para aprobar"

OPCION_DESDE_VERSION = "--desde-version"
ARGUMENTO_OBJETIVO = "objetivo"
AYUDA_OBJETIVO = "Un ID (ADR-001, F-001, FR-001, KPI-001, SUP-001, L-001) o el nombre de una entidad"
AYUDA_DESDE_VERSION = "Lo afectado por los cambios del PRD posteriores a esa versión"
MENSAJE_NADA_LO_USA = "Nada más lo usa"
MENSAJE_OBJETIVO_INEXISTENTE = "\"{objetivo}\" no existe en esta arquitectura"
MENSAJE_SIN_PRD = "No hay un PRD legible en entrada.md: no hay versiones que comparar"

# --- Llamadas entre pantalla y servidor -----------------------------------------------------------

SECCION_LLAMADAS = "Llamadas"
SECCION_RESPUESTAS = "Respuestas"
PARTE_PANTALLAS = "Desde las pantallas"
PARTE_SERVICIOS = "A otros servicios"
COLUMNA_PANTALLA = "Pantalla"
COLUMNA_MOMENTO = "Momento"
COLUMNA_LLAMADAS = "Llamadas"
COLUMNA_CUALES = "Cuáles"
COLUMNA_DETALLE = "Detalle"
COLUMNAS_PANTALLAS = (COLUMNA_PANTALLA, COLUMNA_MOMENTO, COLUMNA_LLAMADAS, COLUMNA_CUALES, COLUMNA_DETALLE)
COLUMNA_A_LA_VEZ = "Máximo a la vez"
COLUMNA_REINTENTOS = "Reintentos"
COLUMNA_TIEMPO_LIMITE = "Tiempo límite"
# Las que había antes de pedir el tiempo límite: siguen valiendo en una ficha ya aprobada.
COLUMNAS_SERVICIOS_ANTERIORES = ("Servicio", "Cuándo", "Cómo se agrupa", COLUMNA_A_LA_VEZ, COLUMNA_REINTENTOS)
COLUMNAS_SERVICIOS = (*COLUMNAS_SERVICIOS_ANTERIORES, COLUMNA_TIEMPO_LIMITE)
COLUMNA_TEMA = "Tema"
COLUMNA_REGLA = "Regla"
COLUMNAS_REGLAS = (COLUMNA_TEMA, COLUMNA_REGLA)
TEMA_REINTENTOS = "Reintentos"
TEMAS_DE_LLAMADAS = ("Agrupar", "Caché", TEMA_REINTENTOS, "Máximos")

MOMENTO_ABRIR = "al abrir"
MOMENTO_ACTUAR = "al actuar"
MOMENTO_QUIETA = "sin tocar nada"
MOMENTOS = (MOMENTO_ABRIR, MOMENTO_ACTUAR, MOMENTO_QUIETA)
SEPARADOR_DE_ACCION = ":"

# Valor inicial propio: no sale de ningún estándar.
LLAMADAS_AL_ABRIR_SIN_MOTIVO = 6
REINTENTOS_MAXIMOS = 2
A_LA_VEZ_MINIMO = 1

APERTURA_COMENTARIO = "<!--"
# Con tope: `int` lanza una excepción a partir de miles de dígitos.
PATRON_CANTIDAD = r"[0-9]{1,6}"
ADORNOS_DE_CELDA = "`* "
# Una llamada nombrada: `GET /api/pedidos`, `QUERY pedidos`.
PATRON_LLAMADA = r"`([A-Z]+ [^`\s]+)`"
# Lo que se escribe cuando aún no se decidió, incluida la plantilla `<...>` sin rellenar.
_DECIDIR = r"(?:definir|decidir|confirmar|aclarar|determinar)(?:l[oa])?(?!\w)"
_FIN_DE_FRASE = r"[\s:.…?¿)—–-]*$"
# Dejan la decisión abierta aunque sigan con más texto. Lo demás lo juzga el revisor.
_FORMULAS_ABIERTAS = (
    rf"(?:(?:aún|aun|todavía|todavia|falta) )?por {_DECIDIR}",
    rf"(?:a|falta|pendiente (?:de|por)) {_DECIDIR}",
    r"pendiente (?:hasta|para)(?!\w)",
    r"sin definir(?!\w)",
    r"se (?:definirá|decidirá|determinará)(?!\w)",
    r"(?:(?:aún|aun|todavía|todavia) )?no (?:lo )?sé(?!\w)",
    r"ya veremos(?!\w)",
    r"(?-i:TODO)(?!\w)",
)
# Solo cuando son toda la respuesta: "Todo llega en una respuesta" o "Se verá la lista completa" sí deciden.
_FORMULAS_VACIAS = (
    r"<[^<>]*>", "pendiente", "todo", "no aplica", "n/a", "tbd", r"no (?:lo )?se", r"(?:ya )?se verá",
    r"(?:(?:aún|aun|todavía|todavia) )?no se sabe",
    r"(?:cuando|como|según|si) (?:convenga|se pueda|haga falta|hace falta|sea (?:posible|necesario))",
)
PATRON_SIN_DECIDIR = f"(?i)^\\(?(?:{'|'.join(_FORMULAS_ABIERTAS)}|(?:{'|'.join(_FORMULAS_VACIAS)})?{_FIN_DE_FRASE})"
PATRON_RAZON_NO_APLICA = r"(?i)^no aplica\s*:(.*)$"
PATRON_MOTIVO = r"(?i)(?<!\w)motivo\s*:([^.;]*)"
PATRON_PARADA = r"(?i)(?<!\w)para\s*:([^.;]*)"
_CANTIDAD_POSITIVA = r"(?!0+(?:[.,]0+)?(?![\d.,]))[0-9]{1,6}(?:[.,][0-9]{1,3})?\s*"
_UNIDADES = r"s|seg|segundos?|min|minutos?|h|horas?|d[ií]as?"
PATRON_INTERVALO = rf"(?i)(?<!\w)cada\s*:\s*{_CANTIDAD_POSITIVA}(?:{_UNIDADES})(?!\w)"
PATRON_DURACION = rf"(?i){_CANTIDAD_POSITIVA}(?:ms|milisegundos?|{_UNIDADES})\.?"

# Su sí a la arquitectura completa, en `## Respuestas`: una viñeta, una fila o un párrafo que empieza por la pregunta.
PATRON_ENTRE_APUNTES = r"\n(?=(?:[-*+]|\d{1,9}[.)])\s|[|#])|(?<=\n)\n(?=\S)"
_APRUEBAS = "aprueb(?:a|as) (?:usted )?la arquitectura"
PATRON_PREGUNTA_FINAL = (
    r"(?i)\s*(?:[-*+|]|\d{1,9}[.)])?\s*¿?"
    rf"(?:(?P<completa>aprobaci[oó]n final|{_APRUEBAS} completa)|{_APRUEBAS})\s*[?:]"
)
# La puntuación no cuenta, salvo la que cambia el sentido: una pregunta o un tachado.
PATRON_PALABRA_DE_RESPUESTA = r"\w+|[¿?~]"
_DICE_QUE_SI = (
    r"s[ií](?: señora?)?", r"claro(?: que s[ií])?", "dale", "listo", "de acuerdo", "ok", "okay", "vale", "adelante",
    "perfecto", "por supuesto", r"h[áa]gale", r"(?:la |lo )?apruebo(?: todo| la arquitectura(?: completa)?)?",
    r"(?:est[áa] |queda )?aprobad[ao]", "todo bien", r"(?:todo )?est[áa] (?:todo )?bien",
)
_ACOMPANA_AL_SI = (
    "(?:muchas )?gracias", r"(?:sin|no tengo|no hay) (?:m[áa]s )?(?:cambios|dudas|comentarios)", "no falta nada",
    r"\d{4} \d{2} \d{2}", r"\d{1,2} \d{1,2} \d{4}",
)
# La respuesta entera son fórmulas conocidas y al menos una dice que sí. Con cualquier otra cosa se vuelve a preguntar.
# El tope evita que un texto repetido, como "apruebo todo está bien", se pueda partir de miles de maneras.
_HASTA_CINCO = "{0,5}"
PATRON_SI = (
    f"(?:(?:{'|'.join(_ACOMPANA_AL_SI)}) ){_HASTA_CINCO}(?:{'|'.join(_DICE_QUE_SI)})"
    f"(?: (?:{'|'.join((*_DICE_QUE_SI, *_ACOMPANA_AL_SI))})){_HASTA_CINCO}"
)

DECIDE_ARQUITECTO = "lo decide el arquitecto"
REINTENTO_DELICADO = "si se repite un cobro, un envío o un borrado, se le pregunta a la usuaria"
MOTIVO_COMENTARIO_ABIERTO = "Un comentario <!-- sin cerrar oculta la sección \"{seccion}\""
ARREGLO_COMENTARIO_ABIERTO = "Ciérralo con --> o quítalo"
REGLA_NUEVA = "La regla es nueva. "
ARREGLO_SIN_SECCION_NUEVA = (
    REGLA_NUEVA + "Añade \"## {pedido}\" como dice la guía de documentos; {fuente}"
)
DECIDE_ARQUITECTO_CON_LO_ESCRITO = DECIDE_ARQUITECTO + " con el PRD, la UX y los Contratos"
_SIN_SU_SI = (
    REGLA_NUEVA + "Si la usuaria ya aprobó la arquitectura completa, esa respuesta en \"## Respuestas\" de entrada.md "
    "falta o no es un sí claro: pregúntaselo a ella y no escribas un sí que no dio. Si no la aprobó, "
)
ARREGLO_APROBADO_SIN_SU_SI = (
    _SIN_SU_SI + "añade \"## {pedido}\" como dice la guía de documentos; {fuente}"
)
MOTIVO_SIN_PARTE = "En {seccion} falta \"### {parte}\""
MOTIVO_PARTE_SIN_DECIDIR = "\"{parte}\" no trae su tabla ni dice por qué no aplica"
ARREGLO_PARTE = "Añade su tabla ({columnas}) o \"No aplica: <razón>\" con la razón escrita; {fuente}"
MOTIVO_NO_APLICA_Y_TABLA = "\"{parte}\" dice \"No aplica\" y también lleva una tabla"
ARREGLO_NO_APLICA_Y_TABLA = "Deja solo una de las dos"
MOTIVO_NO_APLICA_EXIGIDA = "\"{parte}\" dice \"No aplica\" y {porque}"
ARREGLO_NO_APLICA_EXIGIDA = "Escribe su tabla ({columnas}); " + DECIDE_ARQUITECTO
HAY_PANTALLAS = "hay pantallas"
MOTIVO_COLUMNAS = "Una tabla de \"{parte}\" no tiene las columnas de la guía"
ARREGLO_COLUMNAS = "Usa {columnas}"
MOTIVO_PARTE_SIN_FILAS = "La tabla de \"{parte}\" no tiene filas"
MOTIVO_PANTALLA_AJENA = "Llamadas nombra la pantalla \"{pantalla}\", que no está en el encabezado"
ARREGLO_PANTALLA_AJENA = "Usa una de pantallas o añádela allí si la ficha la usa"
MOTIVO_MOMENTO = "El momento \"{momento}\" no es válido"
ARREGLO_MOMENTO = "Usa \"al abrir\", \"al actuar: <acción>\" o \"sin tocar nada\""
MOTIVO_MOMENTO_REPETIDO = "El momento \"{momento}\" de {pantalla} está repetido"
ARREGLO_MOMENTO_REPETIDO = "Junta sus llamadas en una sola fila"
MOTIVO_SIN_MOMENTO = "Falta decir qué llama {pantalla} en {momentos}"
ARREGLO_SIN_MOMENTO = "Añade una fila por momento, con 0 si no llama nada; " + DECIDE_ARQUITECTO
MOTIVO_CANTIDAD = "Llamadas dice \"{valor}\" y debe ser un número fijo"
ARREGLO_CANTIDAD = "Pide en un solo grupo lo que se necesita junto: la cantidad no depende de las filas"
MOTIVO_CUALES = "Llamadas dice {cantidad} y Cuáles nombra {nombradas}"
ARREGLO_CUALES = "Nombra cada llamada entre comillas de código, como `GET /ruta`, y haz que cuadren"
MOTIVO_SIN_INTERVALO = "{pantalla} llama sola y no dice cada cuánto"
MOTIVO_SIN_PARADA = "{pantalla} llama sola y no dice cuándo para"
ARREGLO_SONDEO = (
    "Escribe en Detalle \"Cada: <n> segundos\" y \"Para: <cuándo>\", también al ocultar la pestaña. "
    "Si ni el PRD ni la UX piden que se actualice sola, quita la llamada o pregúntale a la usuaria"
)
MOTIVO_PRESUPUESTO = "{pantalla} hace {total} llamadas al abrir, contando todas las fichas, y ninguna dice el motivo"
ARREGLO_PRESUPUESTO = (
    "Agrupa hasta dejar {maximo} o menos, o escribe en Detalle \"Motivo: <por qué hacen falta>\"; " + DECIDE_ARQUITECTO
)
MOTIVO_SERVICIO_SIN_DECIDIR = "Falta decidir \"{columna}\" de un servicio"
ARREGLO_SERVICIO_SIN_DECIDIR = "Llena esa celda; " + DECIDE_ARQUITECTO
MOTIVO_A_LA_VEZ = "\"Máximo a la vez\" dice \"{valor}\" y debe ser un número desde 1"
ARREGLO_A_LA_VEZ = "Escribe cuántas peticiones salen a la vez como mucho; " + DECIDE_ARQUITECTO
MOTIVO_REINTENTOS = "\"Reintentos\" dice \"{valor}\" y debe ser un número de 0 a {maximo}"
ARREGLO_REINTENTOS = (
    "Repite como mucho {maximo} veces, en una sola capa, y solo lo que no hace daño repetir; " + REINTENTO_DELICADO
)
MOTIVO_SIN_TIEMPO_LIMITE = "\"A otros servicios\" no tiene la columna \"Tiempo límite\""
ARREGLO_SIN_TIEMPO_LIMITE = (
    REGLA_NUEVA + "Añádela al final, con lo que se espera a cada servicio antes de cortar; " + DECIDE_ARQUITECTO
)
MOTIVO_TIEMPO_LIMITE = "\"Tiempo límite\" dice \"{valor}\" y debe ser un tiempo, como 10 segundos"
ARREGLO_TIEMPO_LIMITE = "Escribe cuánto se espera al servicio antes de cortar; " + DECIDE_ARQUITECTO
MOTIVO_TEMA = "En {seccion} falta la regla de \"{tema}\""
ARREGLO_TEMA = (
    "Añade su fila con la regla de todo el producto, aunque sea que no se usa y por qué; " + DECIDE_ARQUITECTO
)
ARREGLO_TEMA_REINTENTOS = f"{ARREGLO_TEMA}; {REINTENTO_DELICADO}"
MOTIVO_TEMA_REPETIDO = "En {seccion} el tema \"{tema}\" está repetido"
ARREGLO_TEMA_REPETIDO = "Deja una sola fila, con la regla que vale; " + DECIDE_ARQUITECTO
AVISO_REGLAS_NUEVAS = (
    "AVISO: esta arquitectura ya está aprobada y sigue siendo válida, pero le falta algo que ahora se pide: "
    "{documentos}. Se decide cuando ese documento se reabra"
)
FORMATO_DOCUMENTO_CALLADO = "{documento} ({faltas})"

# --- Listas que crecen ----------------------------------------------------------------------------

SECCION_LISTAS = "Listas"
COLUMNA_LISTA = "Lista"
COLUMNA_ORDEN = "Orden"
COLUMNA_DESEMPATE = "Desempate"
COLUMNA_FILTROS = "Filtros"
COLUMNA_FORMA = "Forma"
COLUMNA_CONTINUA = "Continúa"
COLUMNAS_LISTAS = (
    COLUMNA_LISTA, COLUMNA_ORDEN, COLUMNA_DESEMPATE, COLUMNA_FILTROS, COLUMNA_FORMA, COLUMNA_CONTINUA,
)
# Una lista que ninguna pantalla muestra: no está en la UX.
FORMA_SIN_PANTALLA = "sin-pantalla"
TEMA_TAMANO_NORMAL = "Tamaño normal"
TEMA_TAMANO_MAXIMO = "Tamaño máximo"
TEMAS_DE_LISTAS = (
    TEMA_TAMANO_NORMAL, TEMA_TAMANO_MAXIMO, "Continuar", "Buscar y ordenar", "Total", "Buscadores",
)
# Valores iniciales propios: no salen de ningún estándar.
TAMANOS_INICIALES: Mapping[str, int] = {TEMA_TAMANO_NORMAL: 20, TEMA_TAMANO_MAXIMO: 50}
PATRON_TAMANO = r"([0-9]{1,6})(?!\d|[.,–-]\d)"
# Un campo entre comillas de código; `<campo>` es la plantilla sin rellenar.
PATRON_CAMPO = r"`[^`\s<>]+`"
CONTINUA_ULTIMO_VISTO = "último visto"
PATRON_CONTINUA_PAGINAS = r"hasta la página 0*[1-9][0-9]{0,5}"

HAY_LISTAS = "hay listas que crecen"
MOTIVO_TAMANO = "\"{tema}\" dice \"{valor}\" y debe empezar por un número desde 1"
ARREGLO_TAMANO = "Escribe cuántos elementos trae una respuesta; el valor inicial es {inicial}; " + DECIDE_ARQUITECTO
MOTIVO_TAMANO_SIN_MOTIVO = "\"{tema}\" no es el valor inicial ({inicial}) y no dice por qué"
ARREGLO_TAMANO_SIN_MOTIVO = "Usa {inicial} o añade \"Motivo: <qué lo pide>\"; " + DECIDE_ARQUITECTO
MOTIVO_TAMANOS_AL_REVES = "\"Tamaño normal\" es mayor que \"Tamaño máximo\""
ARREGLO_TAMANOS_AL_REVES = "Deja el normal igual o menor que el máximo"
MOTIVO_LISTA_AUSENTE = "Ninguna ficha dice cómo se pide la lista {id} de {pantalla}"
ARREGLO_LISTA_AUSENTE = "Añade su fila en \"## Listas\" de la ficha que la trae; " + DECIDE_ARQUITECTO
MOTIVO_LISTA_AJENA = "La UX no declara la lista \"{lista}\""
ARREGLO_LISTA_AJENA = (
    "Usa el ID de \"## Listas que crecen\" de la UX, o \"sin-pantalla\" en Forma si ninguna pantalla la muestra. "
    "Si es una lista nueva de una pantalla, cómo se ve más lo decide la usuaria en la fase de UX"
)
MOTIVO_LISTA_DE_OTRA_PANTALLA = "La lista {id} está en {pantalla}, que no está en el encabezado de esta ficha"
ARREGLO_LISTA_DE_OTRA_PANTALLA = "Pásala a la ficha de esa pantalla o añade la pantalla a esta"
MOTIVO_LISTA_REPETIDA = "La lista \"{lista}\" está repetida"
ARREGLO_LISTA_REPETIDA = "Déjala solo en la ficha que la trae; las demás dicen \"No aplica: <razón>\""
MOTIVO_LISTA_SIN_DECIDIR = "Falta decidir \"{columna}\" de una lista"
ARREGLO_LISTA_SIN_DECIDIR = "Llena esa celda, aunque sea \"Ninguno\" en Filtros; " + DECIDE_ARQUITECTO
ARREGLO_LISTA_SIN_CAMPO = "Nombra el campo entre comillas de código, como `creado_el`; " + DECIDE_ARQUITECTO
ARREGLO_LISTA_SIN_DESEMPATE = (
    "Nombra un campo que nunca se repita, como `id`: sin él, dos elementos iguales se saltan o salen dos veces; "
    + DECIDE_ARQUITECTO
)
MOTIVO_LISTA_FORMA = "La forma de \"{lista}\" es \"{forma}\" y debe ser {esperada}"
ARREGLO_LISTA_FORMA = "Cópiala de la UX; si no la dice, pregúntale a la usuaria cómo quiere ver más"
SEPARADOR_ALTERNATIVAS = " o "
MOTIVO_LISTA_CONTINUA = "\"Continúa\" de una lista dice \"{valor}\""
ARREGLO_CONTINUA_ULTIMO = (
    "Escribe \"último visto\": con cargar-mas y automatico se sigue desde el último elemento, no por número de página"
)
ARREGLO_CONTINUA_PAGINAS = (
    "Escribe \"hasta la página N\": sin ese tope, las últimas páginas son cada vez más lentas; " + DECIDE_ARQUITECTO
)

# --- Seguridad ------------------------------------------------------------------------------------

SECCION_RIESGOS = "Riesgos"
SECCION_CONTROLES = "Controles"
COLUMNA_RIESGO = "Riesgo"
COLUMNA_APLICA = "¿Aplica?"
COLUMNA_POR_QUE = "Por qué"
COLUMNA_CONTROL = "Control"
COLUMNAS_RIESGOS = (COLUMNA_RIESGO, COLUMNA_APLICA, COLUMNA_POR_QUE, COLUMNA_CONTROL)
TEMAS_DE_CONTROLES = ("Intentos y ráfagas", "Sesión", "CSRF", "CORS")
# Con el nombre oficial: https://top10.owasp.org/2025 y
# https://api-security.owasp.org/editions/2023/en/0x11-t10 (consultados el 2026-12-28).
# Todo producto tiene configuración, piezas de terceros y errores.
RIESGOS_QUE_SIEMPRE_APLICAN = ("A02", "A03", "A10")
RIESGOS_OWASP: Mapping[str, str] = {
    "A01": "Broken Access Control",
    "A02": "Security Misconfiguration",
    "A03": "Software Supply Chain Failures",
    "A04": "Cryptographic Failures",
    "A05": "Injection",
    "A06": "Insecure Design",
    "A07": "Authentication Failures",
    "A08": "Software or Data Integrity Failures",
    "A09": "Security Logging and Alerting Failures",
    "A10": "Mishandling of Exceptional Conditions",
    "API1": "Broken Object Level Authorization",
    "API2": "Broken Authentication",
    "API3": "Broken Object Property Level Authorization",
    "API4": "Unrestricted Resource Consumption",
    "API5": "Broken Function Level Authorization",
    "API6": "Unrestricted Access to Sensitive Business Flows",
    "API7": "Server Side Request Forgery",
    "API8": "Security Misconfiguration",
    "API9": "Improper Inventory Management",
    "API10": "Unsafe Consumption of APIs",
}
# También los que no existen, como A11: se rechazan en lugar de ignorarse.
PATRON_ID_RIESGO = r"(?<![\w-])(?:API|A)\d{1,3}(?![\w-])"
PATRON_APLICA = r"(?i)s[ií]"
PATRON_NO_APLICA_RIESGO = r"(?i)no"
PATRON_APLICA_O_NO = rf"{PATRON_APLICA}|no"
PATRON_SIN_CONTROL = r"(?i)^(?:no aplica(?!\w)|ningun[oa][\s.]*$)"

SIEMPRE_HAY_RIESGOS = "los 20 riesgos se revisan siempre"
FORMATO_RIESGO = "{id} ({nombre})"
MOTIVO_RIESGOS_AUSENTES = "En Riesgos no se dice si aplica: {riesgos}"
ARREGLO_RIESGOS_AUSENTES = (
    "Añádelos a la primera columna, juntos si se resuelven igual, y di por qué aplican o no; " + DECIDE_ARQUITECTO
)
MOTIVO_RIESGO_INEXISTENTE = "{id} no es uno de los 20 riesgos"
ARREGLO_RIESGO_INEXISTENTE = "Usa A01 a A10 y API1 a API10"
MOTIVO_RIESGO_REPETIDO = "{id} está repetido en Riesgos"
ARREGLO_RIESGO_REPETIDO = "Déjalo en una sola fila"
MOTIVO_RIESGO_APLICA = "\"¿Aplica?\" dice \"{valor}\" y debe ser Sí o No"
ARREGLO_RIESGO_APLICA = "Elige uno; si una parte aplica y otra no, sepáralas en dos filas; " + DECIDE_ARQUITECTO
MOTIVO_RIESGO_SIEMPRE_APLICA = "{id} aplica siempre y la fila dice No"
ARREGLO_RIESGO_SIEMPRE_APLICA = "Pon Sí y su control; si otro de la fila no aplica, sepáralos; " + DECIDE_ARQUITECTO
MOTIVO_RIESGO_SIN_DECIDIR = "Falta decidir \"{columna}\" de un riesgo"
ARREGLO_RIESGO_SIN_RAZON = "Di qué tiene o qué no tiene este producto para que aplique o no; " + DECIDE_ARQUITECTO
ARREGLO_RIESGO_SIN_CONTROL = "Un riesgo que aplica dice con qué se controla aquí; " + DECIDE_ARQUITECTO

# --- Funcionamiento y medición --------------------------------------------------------------------

SECCION_FUNCIONAMIENTO = "Funcionamiento"
TEMAS_DE_FUNCIONAMIENTO = ("Segundo plano", "Varias copias")
SECCION_MEDICION = "Medición"
PREFIJO_KPI = "KPI"
COLUMNA_KPI = "KPI"
COLUMNA_DONDE = "Dónde se mide"
COLUMNA_QUE_SE_REGISTRA = "Qué se registra o por qué"
COLUMNAS_MEDICION = (COLUMNA_KPI, COLUMNA_DONDE, COLUMNA_QUE_SE_REGISTRA)
PATRON_ID_KPI = r"(?<![\w-])KPI-\d{1,6}(?![\w-])"
PATRON_DONDE = r"(?i)producto|fuera"
SECCION_VENCIMIENTOS = "Vencimientos"
COLUMNAS_VENCIMIENTOS = ("Qué vence", "Cuándo", "Qué pasa")

HAY_KPI = "el PRD tiene KPI"
MOTIVO_KPI_AUSENTE = "En Medición no se dice cómo se mide {id}"
ARREGLO_KPI_AUSENTE = (
    "Añade su fila con lo que registra el producto, o \"fuera\" y por qué no puede medirlo; " + DECIDE_ARQUITECTO
)
MOTIVO_KPI_INEXISTENTE = "{id} no está en el PRD"
ARREGLO_KPI_INEXISTENTE = "Usa un KPI del PRD; si falta uno, lo decide la usuaria en el PRD"
MOTIVO_KPI_REPETIDO = "{id} está repetido en Medición"
ARREGLO_KPI_REPETIDO = "Déjalo en una sola fila"
MOTIVO_DONDE = "\"Dónde se mide\" dice \"{valor}\" y debe ser producto o fuera"
ARREGLO_DONDE = "Elige uno; si el producto no puede registrarlo, es fuera; " + DECIDE_ARQUITECTO
MOTIVO_KPI_SIN_DETALLE = "Falta decidir \"Qué se registra o por qué\" de {id}"
ARREGLO_KPI_SIN_DETALLE = "Di qué dato se guarda y cuándo, o por qué se mide fuera; " + DECIDE_ARQUITECTO
MOTIVO_VENCIMIENTO_SIN_DECIDIR = "Falta decidir \"{columna}\" en Vencimientos"
ARREGLO_VENCIMIENTO_SIN_DECIDIR = "Llena esa celda; lo que ve la persona sale del PRD, y lo demás " + DECIDE_ARQUITECTO

# --- Dependencias ---------------------------------------------------------------------------------

SECCION_DEPENDENCIAS = "Dependencias"
COLUMNA_VIVE = "Dónde vive"
COLUMNA_PUEDE_USAR = "Puede usar"
COLUMNAS_DEPENDENCIAS = (COLUMNA_PARTE, COLUMNA_VIVE, COLUMNA_PUEDE_USAR)
PARTE_REGLAS = "Reglas del negocio"
PARTE_ARRANQUE = "Arranque"
USA_NADA = "Nada"
USA_TODO = "Todo"
SEPARADOR_CIRCULO = " → "
PUNTO_FINAL = "."

MOTIVO_SIN_REGLAS_DEL_NEGOCIO = f"En Dependencias falta la fila \"{PARTE_REGLAS}\""
ARREGLO_SIN_REGLAS_DEL_NEGOCIO = (
    f"Añádela con \"{USA_NADA}\" en Puede usar; si el producto no tiene reglas propias, \"No aplica: <razón>\""
)
MOTIVO_REGLAS_USAN = f"\"{PARTE_REGLAS}\" dice que puede usar \"{{valor}}\""
ARREGLO_REGLAS_USAN = (
    f"Escribe \"{USA_NADA}\": las reglas declaran lo que necesitan y otra parte lo cumple; " + DECIDE_ARQUITECTO
)
MOTIVO_PARTE_SIN_NOMBRE = "Una fila de Dependencias no tiene un nombre propio en Parte"
ARREGLO_PARTE_SIN_NOMBRE = f"Nombra la parte; \"{USA_NADA}\" y \"{USA_TODO}\" solo valen en Puede usar"
MOTIVO_PARTE_CON_COMA = "El nombre \"{parte}\" lleva una coma"
ARREGLO_PARTE_CON_COMA = "Quítala o haz una fila por parte: en Puede usar la coma separa los nombres"
MOTIVO_PARTE_REPETIDA = "La parte \"{parte}\" está repetida en Dependencias"
ARREGLO_PARTE_REPETIDA = "Deja una sola fila por parte"
MOTIVO_PARTE_SIN_LUGAR = "Falta decidir \"Dónde vive\" de \"{parte}\""
ARREGLO_PARTE_SIN_LUGAR = "Escribe su carpeta; " + DECIDE_ARQUITECTO
MOTIVO_PARTE_SIN_USO = "Falta decidir \"Puede usar\" de \"{parte}\""
ARREGLO_USO = (
    f"Escribe \"{USA_NADA}\" o nombres de la columna Parte separados por comas; " + DECIDE_ARQUITECTO
)
MOTIVO_USA_TODO = f"\"{{parte}}\" dice \"{USA_TODO}\", que solo vale para {PARTE_ARRANQUE}"
MOTIVO_USA_ARRANQUE = "\"{parte}\" usa \"{usada}\", y ninguna parte puede"
MOTIVO_USA_INEXISTENTE = "\"{parte}\" usa \"{usada}\", que no está en la columna Parte"
MOTIVO_SE_USA_A_SI_MISMA = "\"{parte}\" se usa a sí misma"
ARREGLO_QUITA_EL_USO = "Quítala de su Puede usar; " + DECIDE_ARQUITECTO
MOTIVO_CIRCULO = "Hay partes que se usan en círculo: {circulo}"
ARREGLO_CIRCULO = "Quita uno de esos usos: una declara lo que necesita y la otra lo cumple; " + DECIDE_ARQUITECTO

# --- Operación ------------------------------------------------------------------------------------

SECCION_OPERACION = "Operación"
TEMA_RECUPERACION = "Recuperación"
TEMA_VERSION_MALA = "Versión mala"
TEMA_AVISOS = "Avisos"
TEMA_INCIDENTE = "Incidente"
ETIQUETA_CAIDO = "Caído"
ETIQUETA_PERDIDA = "Pérdida"
ETIQUETA_COPIAS = "Copias"
ETIQUETA_RECIBE = "Recibe"
ETIQUETA_HACE = "Hace"
# Lo que responde cada tema, con el nombre que lleva delante: "Decide: <quién>".
ETIQUETAS_DE_OPERACION: Mapping[str, Tuple[str, ...]] = {
    TEMA_RECUPERACION: (ETIQUETA_CAIDO, ETIQUETA_PERDIDA, ETIQUETA_COPIAS),
    TEMA_VERSION_MALA: ("Señal", "Vuelta", "Datos"),
    TEMA_AVISOS: (ETIQUETA_RECIBE, ETIQUETA_HACE),
    TEMA_INCIDENTE: ("Cortar", "Decide", "Avisar"),
}
PATRON_ETIQUETA_DE_OPERACION = r"(?i)(?<!\w)({etiquetas})\s*:"
# Hasta dos decimales: "1.000 horas" no se lee como una hora.
_CANTIDAD_DE_TIEMPO = r"(?P<cantidad>[0-9]{1,6}(?:[.,][0-9]{1,2})?)\s*"
_UNIDAD_DE_TIEMPO = rf"(?P<unidad>{_UNIDADES}|semanas?)(?!\w)"
_COMO_MAXIMO = r"(?:(?:hasta|como\s+mucho|(?:como\s+)?m[áa]ximo(?:\s+de)?)\s+)?"
PATRON_PLAZO = rf"(?i)\s*{_COMO_MAXIMO}{_CANTIDAD_DE_TIEMPO}{_UNIDAD_DE_TIEMPO}"
# "cada hora" es cada 1 hora.
# Lo que sigue va tras un signo: "cada hora y media" no es cada hora, ni "continuas no hay" es continua.
_FIN_DE_LA_FRECUENCIA = r"(?=\s*(?:[.,;(]|$))"
PATRON_FRECUENCIA = rf"(?i)\s*cada\s+(?:{_CANTIDAD_DE_TIEMPO})?{_UNIDAD_DE_TIEMPO}{_FIN_DE_LA_FRECUENCIA}"
_OTRA_FRECUENCIA = (
    rf"(?<!\w)(?:cada\s+(?:[0-9.,]+\s*|\w+\s+)?(?:{_UNIDADES}|semanas?|noches?|mes(?:es)?)(?!\w)"
    r"|diari[ao]|semanal|mensual|nocturn[ao])"
)
PATRON_COPIA_CONTINUA = rf"(?is)\s*continuas?{_FIN_DE_LA_FRECUENCIA}(?!.*{_OTRA_FRECUENCIA})"
CANTIDAD_SIN_DECIR = "1"
# Por cómo empieza la unidad; "semana" va antes que la "s" de segundo.
SEGUNDOS_POR_UNIDAD: Mapping[str, int] = {"semana": 604800, "s": 1, "m": 60, "h": 3600, "d": 86400}
COMA_DECIMAL = ","
PUNTO_DECIMAL = "."

_SALE_DE_SUS_RESPUESTAS = (
    "\"## Respuestas\" de entrada.md dice {dato}; si no lo dice, deja [POR ACLARAR: <qué falta>] "
    "y pregúntaselo a la usuaria"
)
_LOS_PLAZOS = "cuánto puede estar caído y cuántos datos se pueden perder"
_QUIEN_RECIBE = "quién recibe el aviso cuando algo falla"
FUENTE_DE_OPERACION = _SALE_DE_SUS_RESPUESTAS.format(dato=f"{_LOS_PLAZOS}, y {_QUIEN_RECIBE}")
ARREGLOS_DE_OPERACION: Mapping[str, str] = {
    TEMA_RECUPERACION: (
        "Escribe \"Caído: <tiempo>. Pérdida: <tiempo>. Copias: cada <tiempo>\"; "
        + _SALE_DE_SUS_RESPUESTAS.format(dato=_LOS_PLAZOS)
    ),
    TEMA_VERSION_MALA: (
        "Escribe \"Señal: <cómo se nota>. Vuelta: <cómo se repone la anterior>. Datos: <qué pasa con los que ya "
        "cambiaron>\", según las medidas de Observabilidad y lo que permite el alojamiento"
    ),
    TEMA_AVISOS: (
        "Escribe por cada aviso \"Recibe: <quién>. Hace: <qué>\"; " + _SALE_DE_SUS_RESPUESTAS.format(dato=_QUIEN_RECIBE)
    ),
    TEMA_INCIDENTE: (
        "Escribe \"Cortar: <qué se cierra primero>. Decide: <quién>. Avisar: <a quién>\", según los datos y claves de "
        "seguridad.md; quién cuida el producto está en \"## Respuestas\""
    ),
}
MOTIVO_SIN_ETIQUETA = "En Operación, \"{tema}\" no dice \"{etiqueta}:\""
MOTIVO_AVISO_A_MEDIAS = "En Operación, los avisos dicen {recibe} \"Recibe:\" y {hace} \"Hace:\""
ARREGLO_AVISO_A_MEDIAS = "Cada aviso lleva los dos: quién lo recibe y qué hace al recibirlo"
MOTIVO_PLAZO = "\"{etiqueta}:\" dice \"{valor}\" y debe empezar por un tiempo"
ARREGLO_PLAZO = "Escribe un número y su unidad, como \"{etiqueta}: 8 horas\""
ARREGLO_PLAZO_PERDIDA = ARREGLO_PLAZO + "; no perder nada se escribe \"0 minutos\""
MOTIVO_META_REPETIDA = "En Recuperación, \"{etiqueta}:\" está repetida"
_ARREGLO_META_EXIGENTE = "Déjala una sola vez, con la más exigente de las metas"
# Entre varias copias, la que limita lo que se pierde es la lenta.
ARREGLOS_DE_META_REPETIDA = {
    ETIQUETA_CAIDO: _ARREGLO_META_EXIGENTE,
    ETIQUETA_PERDIDA: _ARREGLO_META_EXIGENTE,
    ETIQUETA_COPIAS: "Déjala una sola vez, con la copia más espaciada: es la que limita",
}
MOTIVO_PERDIDA_SIN_COPIAS = "\"Pérdida:\" dice \"No aplica\" y \"Copias:\" sí hace copias"
ARREGLO_PERDIDA_SIN_COPIAS = (
    "Si no hay datos, \"No aplica: <razón>\" va en las dos; si los hay, escribe cuánto se puede perder, y no perder "
    "nada es \"0 minutos\""
)
MOTIVO_FRECUENCIA = "\"Copias:\" dice \"{valor}\" y no da cada cuánto se hacen"
ARREGLO_FRECUENCIA = (
    "Escribe una sola frecuencia, \"cada 24 horas\" o \"continua\", y lo demás tras una coma. "
    "Si no hay datos que copiar, \"No aplica: <razón>\""
)
MOTIVO_COPIAS_INSUFICIENTES = "Las copias no alcanzan: se hacen cada {copias} y solo se acepta perder {perdida}"
ARREGLO_COPIAS_INSUFICIENTES = (
    "Haz copias más seguidas, o pregúntale a la usuaria si acepta perder más; no cambies su respuesta por tu cuenta"
)

# --- Costos ---------------------------------------------------------------------------------------

SECCION_COSTOS = "Costos"
COLUMNA_PIEZA = "Pieza"
COLUMNAS_DE_COSTO = ("Al inicio", "Al crecer")
COLUMNA_FUENTE = "Fuente"
COLUMNAS_COSTOS = (COLUMNA_PIEZA, *COLUMNAS_DE_COSTO, COLUMNA_FUENTE)
SIN_CONFIRMAR = "sin confirmar"
# Un número y el código de tres letras de su moneda.
PATRON_COSTO = r"[0-9]{1,12}(?:[.,][0-9]{1,3}){0,4} ?[A-Z]{3}"
PATRON_ENLACE_SEGURO = r"https://[^\s/)]"
PATRON_FECHA = r"(?<![\w-])\d{4}-\d{2}-\d{2}(?![\w-])"
AVISO_DE_GASTO = "aviso de gasto"
PATRON_LINEA_DE_GASTO = rf"(?i)\s*(?:[-*+]\s+)?{AVISO_DE_GASTO}(?!\w)(?P<dicho>.*)"
PATRON_GASTO_Y_QUIEN = rf"(?i)\s*:\s*(?:desde\s+)?(?-i:{PATRON_COSTO}) al mes, (?:al?|para) (?P<quien>\S.*)"
FUENTE_DE_COSTOS = (
    "los precios salen de decisiones.md, un ADR o entrada.md, con su enlace y su fecha, y el que nadie consultó es "
    f"\"{SIN_CONFIRMAR}\""
)

MOTIVO_PIEZA_SIN_NOMBRE = "Una fila de Costos no nombra su Pieza"
ARREGLO_PIEZA_SIN_NOMBRE = "Nombra la pieza que se paga"
MOTIVO_COSTO = "\"{columna}\" dice \"{valor}\" y debe ser un costo mensual, como 7 USD"
ARREGLO_COSTO = (
    "Escribe el número y las tres letras de la moneda. Si no lo consultaste en la página oficial, "
    f"\"{SIN_CONFIRMAR}\": nunca un precio de memoria. Lo gratuito o ya incluido es 0 USD"
)
MOTIVO_COSTO_SIN_FUENTE = "La Fuente de un costo no trae su enlace https y su fecha"
ARREGLO_COSTO_SIN_FUENTE = (
    f"Añade el enlace oficial y el día en que lo consultaste, AAAA-MM-DD; "
    f"si no lo abriste, pon \"{SIN_CONFIRMAR}\" en el costo"
)
MOTIVO_SIN_CONFIRMAR_SIN_FUENTE = "La Fuente de un costo sin confirmar está vacía"
ARREGLO_SIN_CONFIRMAR_SIN_FUENTE = "Di dónde se consulta o de qué depende"
MOTIVO_SIN_AVISO_DE_GASTO = "Costos no dice desde qué gasto se avisa y a quién en \"Aviso de gasto:\""
_FORMA_DEL_AVISO_DE_GASTO = "\"Aviso de gasto: 50 USD al mes, a <quién>\", comparado con el presupuesto de entrada.md"
ARREGLO_SIN_AVISO_DE_GASTO = "Añade bajo la tabla " + _FORMA_DEL_AVISO_DE_GASTO
MOTIVO_AVISO_DE_GASTO_MAL_ESCRITO = "El aviso de gasto está mal escrito: dice \"{dicho}\""
ARREGLO_AVISO_DE_GASTO_MAL_ESCRITO = "Escríbelo así: " + _FORMA_DEL_AVISO_DE_GASTO

# De dónde sale lo que piden estas dos secciones: el arquitecto no lo decide.
FUENTES_DE_SECCION: Mapping[str, str] = {
    SECCION_OPERACION: FUENTE_DE_OPERACION, SECCION_COSTOS: FUENTE_DE_COSTOS,
}

PREFIJO_SUPUESTO = "SUP"
PATRON_SUPUESTO_TRATADO = r"^\s*(?:[-*+]\s+)?(SUP-\d{3})\s*:(.*)$"
MOTIVO_SUPUESTO_SIN_TRATAR = "Supuestos no dice cómo se trata {pedido} del PRD"
_LINEA_DE_SUPUESTO = "\"- {pedido}: <qué se hace mientras tanto>\" en \"## Supuestos\"; "
ARREGLO_SUPUESTO_SIN_TRATAR = f"{REGLA_NUEVA}Añade {_LINEA_DE_SUPUESTO}{DECIDE_ARQUITECTO}"
ARREGLO_SUPUESTO_SIN_SU_SI = f"{_SIN_SU_SI}añade {_LINEA_DE_SUPUESTO}{DECIDE_ARQUITECTO}"
ARREGLO_SUPUESTO_EXIGIDO = (
    "El RFC debe tratar cada supuesto de uso, también el que llega después. Si está aprobado, reábrelo; "
    f"añade {_LINEA_DE_SUPUESTO}{DECIDE_ARQUITECTO}"
)
# Los ids del PRD que el RFC responde uno por uno; de los SUP- solo los de uso.
PREFIJOS_QUE_RESPONDE_EL_RFC = (*PREFIJOS_EN_RFC, PREFIJO_KPI)

AQE_01 = "AQE-01"
AQE_02 = "AQE-02"
AQE_03 = "AQE-03"
AQD_01 = "AQD-01"
AQD_02 = "AQD-02"
AQD_03 = "AQD-03"
AQD_04 = "AQD-04"
AQR_01 = "AQR-01"
AQR_02 = "AQR-02"
AQR_03 = "AQR-03"
AQR_04 = "AQR-04"
AQR_05 = "AQR-05"
AQR_06 = "AQR-06"
AQR_07 = "AQR-07"
AQR_08 = "AQR-08"
AQR_09 = "AQR-09"
AQR_10 = "AQR-10"
AQR_11 = "AQR-11"
AQF_01 = "AQF-01"
AQF_02 = "AQF-02"
AQF_03 = "AQF-03"
AQF_04 = "AQF-04"
AQF_05 = "AQF-05"
AQG_01 = "AQG-01"
AQG_02 = "AQG-02"
AQG_03 = "AQG-03"
AQX_01 = "AQX-01"

# Lo que se exige desde una regla posterior a las primeras arquitecturas: (sección, código si falta).
SECCIONES_DE_CONTRATOS = ((SECCION_LLAMADAS, AQR_06), (SECCION_LISTAS, AQR_06))
SECCIONES_DE_SEGURIDAD = ((SECCION_RIESGOS, AQR_07), (SECCION_CONTROLES, AQR_07))
SECCIONES_DEL_RFC = (
    (SECCION_FUNCIONAMIENTO, AQR_08), (SECCION_MEDICION, AQR_08), (SECCION_DEPENDENCIAS, AQR_09),
    (SECCION_OPERACION, AQR_10), (SECCION_COSTOS, AQR_11),
)
SECCIONES_NUEVAS_DE_FICHA = ((SECCION_LLAMADAS, AQF_04), (SECCION_LISTAS, AQF_05), (SECCION_VENCIMIENTOS, AQF_05))

_LIBRE = ("{motivo}", "{arreglo}")

MENSAJES_ARQUITECTURA = {
    AQE_01: _LIBRE,
    AQE_02: ("La entrada declara version_prd {declarada} y el PRD va en la versión {actual}",
             "Revisa qué cambió en el PRD y actualiza version_prd a {actual}"),
    AQE_03: ("La carpeta de UX {ux} sale del proyecto o no existe",
             "Apunta ux a una carpeta del proyecto o escribe sin-interfaz"),
    AQD_01: _LIBRE,
    AQD_02: ("El id {id} está repetido o no coincide con el nombre del archivo",
             "Usa un id único, igual al del nombre del archivo"),
    AQD_03: ("{motivo}", "Deja reemplaza y reemplazado_por en los dos ADR, sin ciclos"),
    AQD_04: _LIBRE,
    AQR_01: _LIBRE,
    AQR_02: ("{id} del PRD no aparece en el RFC", "Nómbralo en rfc.md donde se resuelve"),
    AQR_03: ("El cimiento {id} falta o está sin respuesta",
             "Llena su fila en Cimientos o escribe \"No aplica: <razón>\""),
    AQR_04: ("La parte \"{parte}\" no apunta a un ADR existente ni a rfc.md",
             "Pon en Decisión el ADR-NNN o un enlace a rfc.md"),
    AQR_05: _LIBRE,
    AQR_06: _LIBRE,
    AQR_07: _LIBRE,
    AQR_08: _LIBRE,
    AQR_09: _LIBRE,
    AQR_10: _LIBRE,
    AQR_11: _LIBRE,
    AQF_01: _LIBRE,
    AQF_02: ("{id} no tiene ninguna funcionalidad que lo cubra",
             "Añade {id} a cubre en la ficha que lo resuelve, o crea esa ficha"),
    AQF_03: ("La ficha nombra {tipo} \"{nombre}\", que no existe",
             "Usa un nombre que exista o créalo primero"),
    AQF_04: _LIBRE,
    AQF_05: _LIBRE,
    AQG_01: ("Falta el diagrama {diagrama}", "Añádelo en un bloque ```mermaid"),
    AQG_02: _LIBRE,
    AQG_03: ("El ERD y la sección Entidades no coinciden: {motivo}",
             "Deja las mismas entidades en el ERD y en Entidades"),
    AQX_01: _LIBRE,
}

"""Constantes del paquete arquitectura_validador."""
from __future__ import annotations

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

# Cercas de código de Markdown, también sangradas, en citas o en viñetas (GitHub las dibuja igual).
PATRON_APERTURA_BLOQUE = (
    r"^(?P<prefijo>[\s>]*(?:(?:[-*+]|\d+[.)])\s+)*)"
    r"(?P<cerca>`{3,}(?=[^`]*$)|~{3,})\s*(?P<lenguaje>[^\s{`]*)"
)
PATRON_CIERRE_BLOQUE = r"^\s*{caracter}{{{largo},}}\s*$"
PATRON_PREFIJO_CITA = r"^\s*(?:>\s?)+"
MARCA_CITA = ">"

LENGUAJE_MERMAID = "mermaid"
TIPO_FLOWCHART = "flowchart"
TIPO_ER = "erDiagram"
TIPO_SECUENCIA = "sequenceDiagram"
TIPO_ESTADOS = "stateDiagram-v2"
TIPOS_MERMAID = (TIPO_FLOWCHART, TIPO_ER, TIPO_SECUENCIA, TIPO_ESTADOS)
PREFIJO_COMENTARIO_MERMAID = "%%"
FIN_DE_SENTENCIA_MERMAID = ";"

# (patrón, qué se encontró). `click` se busca por sentencia y sin el texto entre comillas.
PATRON_CLICK_MERMAID = r"^\s*click\s"
PATRONES_PROHIBIDOS_MERMAID = (
    (r"%%\{", "una directiva %%{"),
    (r"(?i)javascript:(?=\S)", "javascript:"),
    (r"<(?!br\s*/?>)[A-Za-z/!][\w:!-]*(?=[\s/>]|$)", "una etiqueta HTML distinta de <br/>"),
)
# Estereotipos de stateDiagram-v2: parecen etiquetas y no lo son.
PATRON_ESTEREOTIPO_MERMAID = r"<<(?:choice|fork|join)>>"
MOTIVO_CLICK = "una instrucción click"
# Mermaid no distingue mayúsculas en secuencias; `Link ->> B` es un participante, no la instrucción.
PATRON_LINK_SECUENCIA = r"(?i)^\s*links?\s+(?![-<\s])"
MOTIVO_LINK = "una instrucción link"

# Un texto entre comillas solo empieza tras un delimitador: el apóstrofo de `it's` no abre ninguno.
_TEXTO_CITADO = r"""(?:"[^"]*"|'[^']*')"""
PATRON_DATOS_DE_NODO = rf"""@\{{(?:(?<=[:{{,\[\s]){_TEXTO_CITADO}|[^}}])*"""
# Consume los valores citados para que un `img:` escrito dentro de ellos no cuente.
PATRON_CLAVE_IMG = (
    rf"""(?P<clave>(?<![\w-])(?P<comilla>["']?)img(?P=comilla)\s*:)|[:{{,\[]\s*{_TEXTO_CITADO}(?!\s*:)"""
)
MOTIVO_IMG = "img:, que carga un recurso externo"

PATRON_TEXTO_ENTRE_COMILLAS = r'"[^"]*"'
COMILLA = '"'
PATRON_FLECHA_AL_FINAL = (
    r"(?:-{2,3}>?|-\.+->?|={2,3}>?|--?>>|->|--?[x)]|--o|~~~)(?:\s*\|[^|]*\|)?(?:\s*;)?\s*$"
)
# En estos tipos, lo que sigue a `:` es texto libre y puede terminar en algo que parece flecha.
SEPARADOR_MENSAJE_MERMAID = ":"
PATRON_SUBGRAPH = r"^\s*subgraph\b"
PATRON_END = r"^\s*end\s*$"
# rect, box, critical y break también cierran con `end`: sin ellos habría falsos errores.
PATRON_APERTURA_SECUENCIA = r"^\s*(?:alt|loop|opt|par|critical|break|rect|box)(?:\s|$)"
PATRON_FORMA_ASIMETRICA = r"\w>[^\[\]]*\]"
PATRON_NO_DELIMITADOR = r"[^()\[\]{}]"
PARES_DE_DELIMITADORES = ("()", "[]", "{}")
LLAVE_ABRE = "{"
LLAVE_CIERRA = "}"

_NOMBRE_ENTIDAD = r'("[^"]+"|[^\s"{}|:\[\]]+)(?:\[[^\]]*\])?'
_CARDINALIDAD_IZQUIERDA = r"(?:\|o|\|\||\}o|\}\|)"
_CARDINALIDAD_DERECHA = r"(?:o\||\|\||o\{|\|\{)"
PATRON_RELACION_ER = (
    rf"^\s*{_NOMBRE_ENTIDAD}\s*{_CARDINALIDAD_IZQUIERDA}(?:--|\.\.){_CARDINALIDAD_DERECHA}"
    rf"\s*{_NOMBRE_ENTIDAD}"
)
PATRON_BLOQUE_ER = rf"^\s*{_NOMBRE_ENTIDAD}\s*\{{"
PATRON_ENTIDAD_SOLA = rf"^\s*{_NOMBRE_ENTIDAD}\s*$"

MOTIVO_SIN_CERRAR = "El bloque mermaid no está cerrado"
ARREGLO_SIN_CERRAR = "Ciérralo con ``` en su propia línea"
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
AQF_01 = "AQF-01"
AQF_02 = "AQF-02"
AQF_03 = "AQF-03"
AQG_01 = "AQG-01"
AQG_02 = "AQG-02"
AQG_03 = "AQG-03"
AQX_01 = "AQX-01"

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
    AQF_01: _LIBRE,
    AQF_02: ("{id} no tiene ninguna funcionalidad que lo cubra",
             "Añade {id} a cubre en la ficha que lo resuelve, o crea esa ficha"),
    AQF_03: ("La ficha nombra {tipo} \"{nombre}\", que no existe",
             "Usa un nombre que exista o créalo primero"),
    AQG_01: ("Falta el diagrama {diagrama}", "Añádelo en un bloque ```mermaid"),
    AQG_02: _LIBRE,
    AQG_03: ("El ERD y la sección Entidades no coinciden: {motivo}",
             "Deja las mismas entidades en el ERD y en Entidades"),
    AQX_01: _LIBRE,
}

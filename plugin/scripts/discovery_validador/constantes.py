"""Constantes del paquete discovery_validador."""
from __future__ import annotations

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

PATRON_FECHA_FUENTE = r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$"
MES_INICIAL = 1
DIA_INICIAL = 1

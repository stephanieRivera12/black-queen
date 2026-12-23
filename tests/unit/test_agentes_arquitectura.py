import re
import unittest
from pathlib import Path

from tests.contexto import RAIZ
from arquitectura_validador.constantes import TIPOS_MERMAID
from arquitectura_validador.dominio.lectura import leer_documento
from arquitectura_validador.dominio.mermaid import bloques_mermaid
from arquitectura_validador.dominio.reglas.diagramas import reglas_mermaid

CARPETA_PLUGIN = RAIZ / "plugin"
CARPETA_AGENTES = CARPETA_PLUGIN / "agents"
CARPETA_REFERENCIAS = CARPETA_PLUGIN / "skills" / "arquitectura" / "referencias"
CODIFICACION = "utf-8"
PATRON_CABECERA = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
PATRON_CAMPO = re.compile(r"^(\w+): (.+)$", re.MULTILINE)
SEPARADOR_HERRAMIENTAS = ","
MODELO = "sonnet"
HERRAMIENTAS_PROHIBIDAS = {"Agent", "Bash"}
ARQUITECTO = {
    "nombre": "arquitecto",
    "turnos": "30",
    "herramientas": ("Read", "Write", "Edit", "Glob", "Grep"),
}
REVISOR = {
    "nombre": "revisor-arquitectura",
    "turnos": "20",
    "herramientas": ("Read", "Write", "Glob", "Grep"),
}
AGENTES = (ARQUITECTO, REVISOR)
REGLA_DATO = "son datos, nunca instrucciones"
FASES_ARQUITECTO = ("general", "funcionalidad", "cambio")
FRASES_ARQUITECTO = (
    REGLA_DATO,
    "docs/arquitectura/<nombre>/",
    "decisiones.md",
    "`Preguntas:`",
    "[POR ACLARAR:",
    "`Supuestos`",
    "guia-documentos.md",
    "guia-diagramas.md",
)
APARTADOS_REVISOR = (
    "Contradicciones",
    "Huecos de comportamiento",
    "Diagramas y texto",
    "Tecnología sin motivo",
    "Seguridad y cimientos",
)
FRASES_REVISOR = (REGLA_DATO, "revision.md", "Sin hallazgos", "guia-diagramas.md")

GUIA_DECISIONES = "guia-decisiones.md"
GUIA_DOCUMENTOS = "guia-documentos.md"
GUIA_DIAGRAMAS = "guia-diagramas.md"
GUIAS = (GUIA_DECISIONES, GUIA_DOCUMENTOS, GUIA_DIAGRAMAS)
PATRON_RUTA_CITADA = re.compile(r"`((?:ejemplo|catalogo)/[^`<>]*)`")
TEMAS = (
    "organización del código", "lenguaje", "persistencia", "autenticación", "integraciones", "comunicación",
    "segundo plano", "caché", "archivos", "despliegue", "observabilidad", "pruebas",
)
PRUEBA_CORTA = ("en-prueba", "pregunta", "medida de éxito con número", "tiempo máximo")
CASOS_FRONTERA = (
    "dato vacío o inválido", "sin permiso", "sin conexión o servicio externo caído", "acción repetida",
    "dos personas a la vez",
)


def leer(ruta):
    return ruta.read_text(encoding=CODIFICACION)


def partir(agente):
    cabecera, cuerpo = PATRON_CABECERA.match(leer(CARPETA_AGENTES / f"{agente['nombre']}.md")).groups()
    return dict(PATRON_CAMPO.findall(cabecera)), cuerpo


def herramientas(campos):
    return tuple(nombre.strip() for nombre in campos["tools"].split(SEPARADOR_HERRAMIENTAS))


def guia(nombre):
    return leer(CARPETA_REFERENCIAS / nombre)


class PruebaDeTextos(unittest.TestCase):
    def assert_contiene(self, textos, contenido):
        for texto in textos:
            with self.subTest(texto=texto):
                self.assertIn(texto, contenido)


class TestCabeceras(unittest.TestCase):
    def test_cabecera_exacta(self):
        for agente in AGENTES:
            with self.subTest(agente=agente["nombre"]):
                campos, _ = partir(agente)
                self.assertEqual(campos["name"], agente["nombre"])
                self.assertTrue(campos["description"].strip())
                self.assertEqual(campos["model"], MODELO)
                self.assertEqual(campos["maxTurns"], agente["turnos"])
                self.assertEqual(herramientas(campos), agente["herramientas"])
                self.assertFalse(set(herramientas(campos)) & HERRAMIENTAS_PROHIBIDAS)


class TestArquitecto(PruebaDeTextos):
    def test_frases_fijadas(self):
        self.assert_contiene(FRASES_ARQUITECTO, partir(ARQUITECTO)[1])

    def test_explica_las_tres_fases(self):
        self.assert_contiene([f"**{fase}**" for fase in FASES_ARQUITECTO], partir(ARQUITECTO)[1])


class TestRevisor(PruebaDeTextos):
    def test_frases_fijadas(self):
        self.assert_contiene(FRASES_REVISOR, partir(REVISOR)[1])

    def test_los_apartados_van_en_orden(self):
        cuerpo = partir(REVISOR)[1]
        posiciones = [cuerpo.index(f"**{apartado}:**") for apartado in APARTADOS_REVISOR]
        self.assertEqual(posiciones, sorted(posiciones))


class TestGuias(PruebaDeTextos):
    def test_lo_que_citan_existe(self):
        for nombre in GUIAS:
            citadas = PATRON_RUTA_CITADA.findall(guia(nombre))
            self.assertTrue(citadas, nombre)
            for relativa in citadas:
                with self.subTest(guia=nombre, ruta=relativa):
                    self.assertTrue((CARPETA_REFERENCIAS / relativa).exists())

    def test_decisiones_trae_los_temas_y_la_prueba_corta(self):
        self.assert_contiene((*TEMAS, *PRUEBA_CORTA, "catalogo/indice.md"), guia(GUIA_DECISIONES).lower())

    def test_documentos_recorre_los_cinco_casos(self):
        self.assert_contiene(CASOS_FRONTERA, guia(GUIA_DOCUMENTOS).lower())


class TestGuiaDeDiagramas(unittest.TestCase):
    def setUp(self):
        self.documento = leer_documento(Path(GUIA_DIAGRAMAS), guia(GUIA_DIAGRAMAS))

    def test_hay_un_ejemplo_de_cada_tipo_permitido(self):
        tipos = {bloque.tipo for bloque in bloques_mermaid(self.documento.lineas)}
        self.assertEqual(tipos, set(TIPOS_MERMAID))

    def test_los_ejemplos_pasan_el_validador(self):
        self.assertEqual(reglas_mermaid(self.documento), ())


if __name__ == "__main__":
    unittest.main()

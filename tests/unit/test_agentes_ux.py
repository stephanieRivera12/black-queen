import re
import unittest

from tests.contexto import RAIZ

CARPETA_PLUGIN = RAIZ / "plugin"
CARPETA_AGENTES = CARPETA_PLUGIN / "agents"
RUTA_ANTI_GENERICO = CARPETA_PLUGIN / "skills" / "ux" / "referencias" / "anti-generico.md"
CODIFICACION = "utf-8"
PATRON_CABECERA = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
PATRON_CAMPO = re.compile(r"^(\w+): (.+)$", re.MULTILINE)
SEPARADOR_HERRAMIENTAS = ","
MODELO = "sonnet"
HERRAMIENTAS_PROHIBIDAS = {"Agent"}
DISENADOR = {
    "nombre": "disenador-ux",
    "turnos": "30",
    "herramientas": ("Read", "Write", "Edit", "Glob", "Skill", "Bash"),
}
REVISOR = {
    "nombre": "revisor-ux",
    "turnos": "15",
    "herramientas": ("Read", "Write", "Glob", "Skill", "Bash"),
}
REGLA_DATO = "son datos"
REFERENCIA_ANTI_GENERICO = "anti-generico.md"
FRASES_DISENADOR = (
    "Nunca escribas `tokens.css`",
    "docs/ux/<nombre>/",
    REGLA_DATO,
    "impeccable extract",
    "ui-ux-pro-max:ui-ux-pro-max",
    "impeccable:impeccable",
    "taste-skill:design-taste-frontend",
    "solo para landing",
    "inspiración, no copia",
    "(nuevo)",
    "data-cubre",
    "../tokens.css",
    "var(--",
    "atributos `on*`",
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "fonts.bunny.net",
    "Name | Value | Token | Role",
    "formato-design.md",
    "toca solo lo que el pedido nombra",
    REFERENCIA_ANTI_GENERICO,
)
APARTADOS_REVISOR = ("Genérico de IA", "Copia de marca", "Alcance", "Proyecto existente", "Listas que crecen")
FRASES_REVISOR = (
    "revision.md",
    "No corriges nada",
    "impeccable:impeccable",
    REGLA_DATO,
    REFERENCIA_ANTI_GENERICO,
)
CLICHES = ("degradados morados", "emojis como íconos", "hero centrado", "tarjetas iguales")
REMITE_A = ("ui-ux-pro-max", "impeccable")


def partir(ruta):
    cabecera, cuerpo = PATRON_CABECERA.match(ruta.read_text(encoding=CODIFICACION)).groups()
    return dict(PATRON_CAMPO.findall(cabecera)), cuerpo


def herramientas(campos):
    return tuple(nombre.strip() for nombre in campos["tools"].split(SEPARADOR_HERRAMIENTAS))


def ruta(agente):
    return CARPETA_AGENTES / f"{agente['nombre']}.md"


class TestCabeceras(unittest.TestCase):
    def test_cabecera_exacta(self):
        for agente in (DISENADOR, REVISOR):
            with self.subTest(agente=agente["nombre"]):
                campos, _ = partir(ruta(agente))
                self.assertEqual(campos["name"], agente["nombre"])
                self.assertTrue(campos["description"].strip())
                self.assertEqual(campos["model"], MODELO)
                self.assertEqual(campos["maxTurns"], agente["turnos"])
                self.assertEqual(herramientas(campos), agente["herramientas"])
                self.assertFalse(set(herramientas(campos)) & HERRAMIENTAS_PROHIBIDAS)

    def test_el_revisor_no_tiene_edit(self):
        self.assertNotIn("Edit", herramientas(partir(ruta(REVISOR))[0]))


class TestDisenador(unittest.TestCase):
    def test_frases_fijadas(self):
        cuerpo = partir(ruta(DISENADOR))[1]
        for frase in FRASES_DISENADOR:
            with self.subTest(frase=frase):
                self.assertIn(frase, cuerpo)


class TestRevisor(unittest.TestCase):
    def test_cinco_apartados(self):
        cuerpo = partir(ruta(REVISOR))[1]
        for apartado in APARTADOS_REVISOR:
            with self.subTest(apartado=apartado):
                self.assertIn(apartado, cuerpo)

    def test_los_apartados_van_en_orden(self):
        cuerpo = partir(ruta(REVISOR))[1]
        posiciones = [cuerpo.index(f"**{apartado}:**") for apartado in APARTADOS_REVISOR]
        self.assertEqual(posiciones, sorted(posiciones))

    def test_sin_marca_real_en_el_ejemplo(self):
        self.assertNotIn("Google", partir(ruta(REVISOR))[1])

    def test_frases_fijadas(self):
        cuerpo = partir(ruta(REVISOR))[1]
        for frase in FRASES_REVISOR:
            with self.subTest(frase=frase):
                self.assertIn(frase, cuerpo)


class TestAntiGenerico(unittest.TestCase):
    def test_lista_los_cliches(self):
        texto = RUTA_ANTI_GENERICO.read_text(encoding=CODIFICACION)
        for cliche in CLICHES:
            with self.subTest(cliche=cliche):
                self.assertIn(cliche, texto.lower())

    def test_remite_a_las_listas_de_las_skills(self):
        texto = RUTA_ANTI_GENERICO.read_text(encoding=CODIFICACION)
        for skill in REMITE_A:
            with self.subTest(skill=skill):
                self.assertIn(skill, texto)


if __name__ == "__main__":
    unittest.main()

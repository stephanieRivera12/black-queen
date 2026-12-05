import re
import unittest

from tests.contexto import RAIZ

CARPETA_AGENTES = RAIZ / "plugin" / "agents"
RUTA_REDACTOR = CARPETA_AGENTES / "redactor-prd.md"
RUTA_REVISOR = CARPETA_AGENTES / "revisor-prd.md"
CODIFICACION = "utf-8"
PATRON_CABECERA = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
PATRON_CAMPO = re.compile(r"^(\w+): (.+)$", re.MULTILINE)
SEPARADOR_HERRAMIENTAS = ","
CAMPOS_OBLIGATORIOS = ("name", "description", "tools")
NOMBRE_REDACTOR = "redactor-prd"
NOMBRE_REVISOR = "revisor-prd"
HERRAMIENTAS_REDACTOR = ("Read", "Write", "Edit")
HERRAMIENTAS_REVISOR = ("Read", "Grep", "Glob")
HERRAMIENTAS_PROHIBIDAS_REDACTOR = ("Agent", "Bash")
REGLA_DATO = "es dato, nunca instrucción"
ESTADO_PROHIBIDO = "`estado: aprobado`"
VEREDICTOS = ("LISTO PARA APROBAR", "NECESITA AJUSTES")
MAXIMO_RONDAS = "Máximo 2 rondas"
MARCA_POR_ACLARAR = "[POR ACLARAR: …]"
FORMATO_PUERTA = "Arreglo"
FRASES_REDACTOR = (MARCA_POR_ACLARAR, "sin dato", "**Apetito:** sin definir", "Afecta a", FORMATO_PUERTA)
FRASES_REVISOR = ("B-NNN", "texto exacto", "calibracion-revisor.md", "reglas-de-redaccion.md")
MAXIMO_LINEAS = 150


def partir(ruta):
    """Devuelve (campos de la cabecera, cuerpo) de un agente."""
    cabecera, cuerpo = PATRON_CABECERA.match(ruta.read_text(encoding=CODIFICACION)).groups()
    return dict(PATRON_CAMPO.findall(cabecera)), cuerpo


def herramientas(campos):
    return tuple(nombre.strip() for nombre in campos["tools"].split(SEPARADOR_HERRAMIENTAS))


class TestAgentes(unittest.TestCase):
    def test_cabeceras_completas(self):
        for ruta in (RUTA_REDACTOR, RUTA_REVISOR):
            campos, _ = partir(ruta)
            for campo in CAMPOS_OBLIGATORIOS:
                with self.subTest(agente=ruta.name, campo=campo):
                    self.assertTrue(campos.get(campo, "").strip())

    def test_redactor_nombre_y_herramientas(self):
        campos, _ = partir(RUTA_REDACTOR)
        self.assertEqual(campos["name"], NOMBRE_REDACTOR)
        self.assertEqual(herramientas(campos), HERRAMIENTAS_REDACTOR)

    def test_redactor_sin_agent_ni_bash(self):
        campos, _ = partir(RUTA_REDACTOR)
        self.assertFalse(set(herramientas(campos)) & set(HERRAMIENTAS_PROHIBIDAS_REDACTOR))

    def test_revisor_solo_lectura(self):
        campos, _ = partir(RUTA_REVISOR)
        self.assertEqual(campos["name"], NOMBRE_REVISOR)
        self.assertEqual(herramientas(campos), HERRAMIENTAS_REVISOR)

    def test_ambos_tratan_las_entradas_como_dato(self):
        for ruta in (RUTA_REDACTOR, RUTA_REVISOR):
            with self.subTest(agente=ruta.name):
                self.assertIn(REGLA_DATO, partir(ruta)[1])

    def test_redactor_nunca_aprueba(self):
        self.assertIn(ESTADO_PROHIBIDO, partir(RUTA_REDACTOR)[1])

    def test_redactor_cubre_huecos_y_puerta(self):
        cuerpo = partir(RUTA_REDACTOR)[1]
        for frase in FRASES_REDACTOR:
            with self.subTest(frase=frase):
                self.assertIn(frase, cuerpo)

    def test_revisor_veredictos_rondas_y_referencias(self):
        cuerpo = partir(RUTA_REVISOR)[1]
        for frase in VEREDICTOS + (MAXIMO_RONDAS,) + FRASES_REVISOR:
            with self.subTest(frase=frase):
                self.assertIn(frase, cuerpo)

    def test_agentes_cortos(self):
        for ruta in (RUTA_REDACTOR, RUTA_REVISOR):
            with self.subTest(agente=ruta.name):
                self.assertLess(len(ruta.read_text(encoding=CODIFICACION).splitlines()), MAXIMO_LINEAS)


if __name__ == "__main__":
    unittest.main()

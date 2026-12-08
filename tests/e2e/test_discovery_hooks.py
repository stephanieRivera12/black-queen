import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import SCRIPTS

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
BLOQUEO = SCRIPTS / "bloqueo_busqueda.py"
RUTA_PUNTERO = Path("docs/prd/.discovery-activo.json")
CARPETA = "docs/prd/taller/discovery"
TERMINOS = {"categoria": ["taller mecánico"], "prohibidos": ["Los Olivos"]}
NOMBRE_ACTIVO = {"carpeta": CARPETA, "activo": True}
AVISO_TRAZA = "Traceback"


def evento(herramienta, **entrada):
    return json.dumps({"tool_name": herramienta, "tool_input": entrada})


def busqueda(consulta):
    return evento("WebSearch", query=consulta)


def lectura(url):
    return evento("WebFetch", url=url, prompt="resume")


class TestBloqueo(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name)
        (self.proyecto / CARPETA).mkdir(parents=True)

    def puntero(self, datos):
        (self.proyecto / RUTA_PUNTERO).write_text(json.dumps(datos), encoding="utf-8")

    def terminos(self):
        (self.proyecto / CARPETA / "terminos.json").write_text(json.dumps(TERMINOS), encoding="utf-8")

    def ejecutar(self, entrada):
        entorno = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.proyecto))
        return subprocess.run(
            [SH, str(LANZADOR), str(BLOQUEO)],
            input=entrada, capture_output=True, encoding="utf-8", env=entorno,
        )

    def activo_con_terminos(self):
        self.puntero(NOMBRE_ACTIVO)
        self.terminos()

    def test_websearch_prohibido_sale_2(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(busqueda("app Los Olivos taller"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("«Los Olivos»", resultado.stderr)
        self.assertEqual(resultado.stdout, "")

    def test_webfetch_url_codificada_sale_2(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(lectura("https://ejemplo.com/buscar?q=Los%20Olivos"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)

    def test_consulta_generica_sale_0(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(busqueda("software para taller mecánico"))
        self.assertEqual((resultado.returncode, resultado.stdout, resultado.stderr), (0, "", ""))

    def test_sin_puntero_sale_0(self):
        resultado = self.ejecutar(busqueda("Los Olivos"))
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_puntero_inactivo_sale_0(self):
        self.puntero({"carpeta": CARPETA, "activo": False})
        self.terminos()
        resultado = self.ejecutar(lectura("https://ejemplo.com/Los-Olivos"))
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_terminos_ausentes_con_activo_sale_2(self):
        self.puntero(NOMBRE_ACTIVO)
        resultado = self.ejecutar(busqueda("cualquier cosa"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("terminos.json", resultado.stderr)

    def test_terminos_corruptos_con_activo_sale_2(self):
        self.puntero(NOMBRE_ACTIVO)
        (self.proyecto / CARPETA / "terminos.json").write_text("{no es json", encoding="utf-8")
        self.assertEqual(self.ejecutar(busqueda("x")).returncode, 2)

    def test_evento_basura_sale_0_sin_traza(self):
        self.activo_con_terminos()
        for entrada in ("", "no es json", "[1]", '{"tool_name": "WebSearch"}'):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar(entrada)
                self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_herramienta_no_web_sale_0(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(evento("Bash", command="curl los-olivos.com"))
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_puntero_inutilizable_sale_2_con_el_mensaje_del_puntero(self):
        for datos in (
            {"carpeta": "../../fuera", "activo": True}, {"carpeta": 3, "activo": True},
            {"activo": True}, {"carpeta": CARPETA, "activo": "true"},
        ):
            with self.subTest(datos=datos):
                self.puntero(datos)
                resultado = self.ejecutar(busqueda("software para taller"))
                self.assertEqual(resultado.returncode, 2, resultado.stderr)
                self.assertIn(".discovery-activo.json", resultado.stderr)

    def test_puntero_corrupto_sale_2(self):
        (self.proyecto / RUTA_PUNTERO).write_text("{no es json", encoding="utf-8")
        resultado = self.ejecutar(busqueda("software para taller"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertNotIn(AVISO_TRAZA, resultado.stderr)

    def test_terminos_enlace_simbolico_hacia_fuera_sale_2(self):
        self.puntero(NOMBRE_ACTIVO)
        fuera = self.proyecto.parent / "terminos-fuera.json"
        fuera.write_text(json.dumps({"categoria": [], "prohibidos": ["zzz"]}), encoding="utf-8")
        try:
            (self.proyecto / CARPETA / "terminos.json").symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        resultado = self.ejecutar(busqueda("software para taller"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("terminos.json", resultado.stderr)

    def test_url_con_doble_codificacion_sale_2(self):
        self.activo_con_terminos()
        self.assertEqual(self.ejecutar(lectura("https://e.com/?q=Los%2520Olivos")).returncode, 2)

    def test_terminos_ilegibles_como_directorio_bloquea_sin_traza(self):
        self.puntero(NOMBRE_ACTIVO)
        (self.proyecto / CARPETA / "terminos.json").mkdir()
        resultado = self.ejecutar(busqueda("x"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertNotIn(AVISO_TRAZA, resultado.stderr)


if __name__ == "__main__":
    unittest.main()

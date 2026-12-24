import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import RAIZ, SCRIPTS, leer_ejemplo_discovery
from discovery_validador.dominio.tipos import Investigador
from prd_validador.constantes import TAMANO_MAXIMO_BYTES
from tests.mutaciones import aplicar
from tests.mutaciones_discovery import MUTACIONES_DISCOVERY

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
CLI = SCRIPTS / "validar_discovery.py"
LINEA_DE_ERROR = re.compile(r"^DSC-\d{2} línea \d+: .+\. Arreglo: .+$")
TERMINOS = {"categoria": ["taller mecánico"], "prohibidos": ["Los Olivos"]}
CONTRASENA = b"\xff\xfe\x00\x01"


def ejecutar(ruta, *extra):
    return subprocess.run(
        [SH, str(LANZADOR), str(CLI), str(ruta), *extra],
        capture_output=True, encoding="utf-8", cwd=RAIZ,
    )


class TestCliDiscovery(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.dir = Path(self._dir.name)
        self.terminos = self.dir / "terminos.json"
        self.terminos.write_text(json.dumps(TERMINOS), encoding="utf-8")

    def escribir(self, nombre, contenido: bytes) -> Path:
        ruta = self.dir / nombre
        ruta.write_bytes(contenido)
        return ruta

    def validar(self, ruta):
        return ejecutar(ruta, "--terminos", self.terminos)

    def test_cli_ejemplo_valido_sale_0(self):
        for investigador in Investigador:
            with self.subTest(investigador=investigador):
                texto = leer_ejemplo_discovery(investigador.name.lower())
                r = self.validar(self.escribir(investigador.archivo, texto.encode("utf-8")))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(r.stdout.strip(), "Hallazgos válidos.")

    def test_cli_mutacion_sale_2_con_linea_de_error(self):
        for mutacion in MUTACIONES_DISCOVERY:
            with self.subTest(codigo=mutacion.codigo, investigador=mutacion.investigador):
                texto = leer_ejemplo_discovery(mutacion.investigador.name.lower())
                for cambio in mutacion.mutaciones:
                    texto = aplicar(texto, cambio)
                r = self.validar(self.escribir(mutacion.investigador.archivo, texto.encode("utf-8")))
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(mutacion.codigo, r.stdout)
                for linea in r.stdout.strip().splitlines():
                    self.assertRegex(linea, LINEA_DE_ERROR)

    def test_cli_crlf_y_bom_validan_igual(self):
        texto = leer_ejemplo_discovery("mercado")
        variantes = {
            "crlf": texto.replace("\n", "\r\n").encode("utf-8"),
            "bom": b"\xef\xbb\xbf" + texto.encode("utf-8"),
        }
        for nombre, contenido in variantes.items():
            with self.subTest(variante=nombre):
                r = self.validar(self.escribir("mercado.md", contenido))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_cli_sin_terminos_sale_2(self):
        ruta = self.escribir("mercado.md", leer_ejemplo_discovery("mercado").encode("utf-8"))
        ausente = ejecutar(ruta, "--terminos", self.dir / "no-existe.json")
        self.terminos.write_text(json.dumps({"categoria": [], "prohibidos": "x"}), encoding="utf-8")
        corrupto = self.validar(ruta)
        for r in (ausente, corrupto):
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            lineas = r.stdout.strip().splitlines()
            self.assertEqual(len(lineas), 1)
            self.assertTrue(lineas[0].startswith("DSC-11 "), lineas[0])
            self.assertNotIn("Traceback", r.stderr)

    def test_cli_sin_traza_con_archivo_binario(self):
        r = self.validar(self.escribir("mercado.md", CONTRASENA))
        self.assertEqual(r.returncode, 2)
        self.assertIn("DSC-11", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_archivo_demasiado_grande_explica_el_limite(self):
        r = self.validar(self.escribir("mercado.md", b"a" * (TAMANO_MAXIMO_BYTES + 1)))
        self.assertEqual(r.returncode, 2)
        self.assertTrue(r.stdout.startswith("DSC-11 "), r.stdout)
        self.assertIn("pesa 1000001 bytes y el máximo es 1000000. Arreglo: Reduce su contenido", r.stdout)

    def test_cli_nombre_desconocido_da_DSC_12(self):
        r = self.validar(self.escribir("otro.md", b"x"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("DSC-12", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_cli_archivo_inexistente_da_DSC_11(self):
        r = self.validar(self.dir / "mercado.md")
        self.assertEqual(r.returncode, 2)
        self.assertIn("DSC-11", r.stdout)

    def test_cli_terminos_anidados_en_exceso_sale_2_sin_traza(self):
        ruta = self.escribir("mercado.md", leer_ejemplo_discovery("mercado").encode("utf-8"))
        self.terminos.write_text("[" * 200_000, encoding="utf-8")
        r = self.validar(ruta)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith("DSC-11 "), r.stdout)
        self.assertNotIn("Traceback", r.stderr)

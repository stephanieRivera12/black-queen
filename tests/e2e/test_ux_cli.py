import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import RUTA_EJEMPLO, RUTA_EJEMPLOS_UX, SCRIPTS

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
CLI = SCRIPTS / "validar_ux.py"
LINEA_DE_ERROR = re.compile(r"^UX[DPE]-\d{2} línea \d+: .+\. Arreglo: .+$")
EXITO = "OK: UX válida · 2 pantallas · 5/5 cubiertos"
CARPETA = "docs/ux/taller"
AVISO_TRAZA = "Traceback"


class TestCliUx(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve()
        shutil.copytree(RUTA_EJEMPLOS_UX, self.proyecto / CARPETA)
        prd = self.proyecto / "docs" / "prd" / "taller" / "prd.md"
        prd.parent.mkdir(parents=True)
        shutil.copy(RUTA_EJEMPLO, prd)
        shutil.copytree(RUTA_EJEMPLOS_UX, self.proyecto / "docs" / "otra")

    def validar(self, carpeta=CARPETA):
        return subprocess.run(
            [SH, str(LANZADOR), str(CLI), str(carpeta)],
            capture_output=True, encoding="utf-8", cwd=self.proyecto,
        )

    def editar(self, nombre, buscar, reemplazar):
        ruta = self.proyecto / CARPETA / nombre
        texto = ruta.read_text(encoding="utf-8")
        self.assertIn(buscar, texto)
        ruta.write_text(texto.replace(buscar, reemplazar), encoding="utf-8")

    def test_el_ejemplo_es_valido(self):
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, EXITO, ""))

    def test_acepta_la_ruta_absoluta_de_una_carpeta_del_proyecto(self):
        r = self.validar(self.proyecto / CARPETA)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))

    def test_mutacion_sale_2_con_una_linea_por_error(self):
        self.editar("DESIGN.md", "## Do's and Don'ts", "## Dos and Donts")
        self.editar("prototipo/inicio.html", ' data-cubre="US-001 US-004 US-005"', ' data-cubre="US-001 US-099"')
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        lineas = r.stdout.strip().splitlines()
        self.assertGreaterEqual(len(lineas), 3)
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)
        self.assertEqual(sum(linea.startswith("UXD-01") for linea in lineas), 1)
        self.assertTrue(any(linea.startswith("UXP-07") and "US-004" in linea for linea in lineas))
        self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_tokens_desactualizado_es_uxd_07_y_el_cli_no_lo_escribe(self):
        tokens = self.proyecto / CARPETA / "tokens.css"
        tokens.write_text(":root {\n}\n", encoding="utf-8")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertTrue(r.stdout.startswith("UXD-07"))
        self.assertEqual(tokens.read_text(encoding="utf-8"), ":root {\n}\n")

    def test_tokens_con_fin_de_linea_windows_sigue_valido(self):
        tokens = self.proyecto / CARPETA / "tokens.css"
        tokens.write_bytes(tokens.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.validar().returncode, 0)

    def test_fuente_fuera_del_proyecto_sale_2_sin_leerla(self):
        self.editar("entrada.md", "docs/prd/taller/prd.md", "../prd-fuera.md")
        r = self.validar()
        self.assertEqual(r.returncode, 2)
        self.assertTrue(r.stdout.startswith("UXE-02"))

    def test_carpeta_inexistente_o_fuera_sale_2_con_mensaje_sin_traza(self):
        for carpeta in ("docs/ux/no-existe", "../fuera", "/", ".", "docs/ux/taller/DESIGN.md", "docs/ux", "docs/otra", "docs/ux/taller/prototipo"):
            with self.subTest(carpeta=carpeta):
                r = self.validar(carpeta)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f'La carpeta "{carpeta}" no existe o está fuera del proyecto', r.stdout)
                self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_enlace_simbolico_hacia_fuera_no_se_sigue(self):
        fuera = self.proyecto.parent / "tokens-fuera.css"
        fuera.write_text((self.proyecto / CARPETA / "tokens.css").read_text(encoding="utf-8"), encoding="utf-8")
        self.addCleanup(fuera.unlink)
        tokens = self.proyecto / CARPETA / "tokens.css"
        tokens.unlink()
        try:
            tokens.symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertTrue(r.stdout.startswith("UXD-07"))

    def test_sin_argumentos_sale_con_el_uso_de_argparse(self):
        r = subprocess.run([SH, str(LANZADOR), str(CLI)], capture_output=True, encoding="utf-8", cwd=self.proyecto)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn(AVISO_TRAZA, r.stderr)


if __name__ == "__main__":
    unittest.main()

import re
import shutil
import subprocess
import tempfile
import unicodedata
import unittest
from pathlib import Path

from tests.contexto import RUTA_EJEMPLO, RUTA_EJEMPLO_ARQUITECTURA, RUTA_EJEMPLOS_UX, SCRIPTS

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
CLI = SCRIPTS / "validar_arquitectura.py"
CARPETA = "docs/arquitectura/taller"
EXITO = "OK: arquitectura válida · 2 ADR · 5 funcionalidades · 13/13 cubiertos"
LINEA_DE_ERROR = re.compile(r"^\S+: (AQ[EDRFGX]|UXE)-\d{2} línea \d+: .+\. Arreglo: .+$")
ADR_1 = "adr/ADR-001-monolito-modular.md"
F_001 = "funcionalidades/F-001-programar-recordatorio/ficha.md"
AVISO_TRAZA = "Traceback"


class ProyectoArq(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve() / "proyecto"
        self.carpeta = self.proyecto / CARPETA
        shutil.copytree(RUTA_EJEMPLO_ARQUITECTURA, self.carpeta)
        shutil.copytree(RUTA_EJEMPLOS_UX, self.proyecto / "docs" / "ux" / "taller")
        self.prd = self.proyecto / "docs" / "prd" / "taller" / "prd.md"
        self.prd.parent.mkdir(parents=True)
        shutil.copy(RUTA_EJEMPLO, self.prd)

    def ejecutar(self, script, *argumentos):
        return subprocess.run(
            [SH, str(LANZADOR), str(script), *map(str, argumentos)],
            capture_output=True, encoding="utf-8", cwd=self.proyecto,
        )

    def editar(self, ruta, buscar, reemplazar):
        ruta = self.carpeta / ruta
        texto = ruta.read_text(encoding="utf-8")
        self.assertIn(buscar, texto)
        ruta.write_text(texto.replace(buscar, reemplazar, 1), encoding="utf-8")

    def aprobar_prd(self):
        self.editar(self.prd, "estado: borrador", "estado: aprobado")


class TestCliArquitectura(ProyectoArq):
    def validar(self, *argumentos):
        return self.ejecutar(CLI, *(argumentos or (CARPETA,)))

    def test_el_ejemplo_es_valido(self):
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, EXITO, ""))

    def test_mutacion_sale_2_con_el_archivo_y_la_linea(self):
        self.editar(ADR_1, "estado: aceptado", "estado: firme")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        lineas = r.stdout.strip().splitlines()
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)
        self.assertTrue(lineas[0].startswith(f"{ADR_1}: AQD-01 línea 3: "), lineas)

    def test_carpeta_inexistente_o_fuera_sale_2_sin_traza(self):
        shutil.copytree(self.carpeta, self.proyecto / "docs" / "otra")
        for carpeta in ("docs/arquitectura/no", "../fuera", ".", "docs/arquitectura", "docs/otra", "docs/ux/taller"):
            with self.subTest(carpeta=carpeta):
                r = self.validar(carpeta)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f'La carpeta "{carpeta}" no existe o está fuera del proyecto', r.stdout)
                self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_estricto_con_un_adr_en_prueba_es_aqx_01(self):
        self.aprobar_prd()
        self.assertEqual(self.validar(CARPETA, "--estricto").returncode, 0)
        self.editar(ADR_1, "estado: aceptado", "estado: en-prueba")
        r = self.validar(CARPETA, "--estricto")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith(f"{ADR_1}: AQX-01 "), r.stdout)

    def test_un_documento_que_es_enlace_hacia_fuera_no_se_lee(self):
        fuera = self.proyecto.parent / "secreto.md"
        fuera.write_text("```mermaid\nflowchart TD\n  click secreto\n```\n", encoding="utf-8")
        ruta = self.carpeta / "seguridad.md"
        ruta.unlink()
        try:
            ruta.symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("seguridad.md: AQR-01", r.stdout)
        self.assertNotIn("AQG-02", r.stdout)

    def test_documento_no_utf8_o_con_bom(self):
        ruta = self.carpeta / "rfc.md"
        ruta.write_bytes(b"\xef\xbb\xbf" + ruta.read_bytes())
        self.assertEqual(self.validar().returncode, 0)
        ruta.write_bytes(b"\xff\xfe\x00")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("rfc.md: AQR-01", r.stdout)
        self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_una_pantalla_con_tilde_descompuesta_en_disco_existe(self):
        prototipo = self.proyecto / "docs" / "ux" / "taller" / "prototipo"
        shutil.copy(prototipo / "inicio.html", prototipo / unicodedata.normalize("NFD", "atención.html"))
        self.editar(F_001, "pantallas: inicio.html", "pantallas: atención.html")
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))


if __name__ == "__main__":
    unittest.main()

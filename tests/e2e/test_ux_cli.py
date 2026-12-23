import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import RUTA_EJEMPLO, RUTA_EJEMPLOS_UX, SCRIPTS
from prd_validador.constantes import TAMANO_MAXIMO_BYTES

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
CLI = SCRIPTS / "validar_ux.py"
LINEA_DE_ERROR = re.compile(r"^UX[DPE]-\d{2} línea \d+: .+\. Arreglo: .+$")
EXITO = "OK: UX válida · 2 pantallas · 5/5 cubiertos"
CARPETA = "docs/ux/taller"
AVISO_TRAZA = "Traceback"
UN_MEGABYTE = 1024 * 1024
CARPETA_CON_TILDE = "docs/ux/taller ñandú"
PRD_CON_TILDE = "docs/prd/taller ñandú/prd.md"
PEDIDO_SPEC = "\n## Pedido\n- T-001 — Pantalla de inicio\n- T-002 — Pantalla de avisos\n"


class ProyectoUx(unittest.TestCase):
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


class TestCliUx(ProyectoUx):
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
        for carpeta in ("docs/ux/no-existe", "../fuera", ".", "docs/ux/taller/DESIGN.md", "docs/ux", "docs/otra", "docs/ux/taller/prototipo"):
            with self.subTest(carpeta=carpeta):
                r = self.validar(carpeta)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f'La carpeta "{carpeta}" no existe o está fuera del proyecto', r.stdout)
                self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_carpeta_absoluta_sale_2_con_mensaje_sin_traza(self):
        r = self.validar("/")  # Git Bash cambia "/" por su propia raíz: el mensaje no se compara entero
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no existe o está fuera del proyecto", r.stdout)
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


class TestCasosFronteraUx(ProyectoUx):

    def sin_traza(self, r):
        self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def lineas_con_codigo(self, r, prefijo):
        return [linea for linea in r.stdout.splitlines() if linea.startswith(prefijo)]

    def test_design_de_cero_bytes_da_errores_uxd_sin_traza(self):
        (self.proyecto / CARPETA / "DESIGN.md").write_bytes(b"")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(self.lineas_con_codigo(r, "UXD-01"))
        self.sin_traza(r)

    def test_design_con_solo_espacios_da_errores_uxd_sin_traza(self):
        (self.proyecto / CARPETA / "DESIGN.md").write_text("  \n\n", encoding="utf-8")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(self.lineas_con_codigo(r, "UXD-"))
        self.sin_traza(r)

    def test_prototipo_sin_pantallas_pide_cada_historia_obligatoria(self):
        for pantalla in ("inicio.html", "aviso.html"):
            (self.proyecto / CARPETA / "prototipo" / pantalla).unlink()
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertEqual(len(self.lineas_con_codigo(r, "UXP-07")), 5)
        self.sin_traza(r)

    def test_entrada_sin_frontmatter_es_uxe_01(self):
        (self.proyecto / CARPETA / "entrada.md").write_text("## Dirección de diseño\nCálido.\n", encoding="utf-8")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(self.lineas_con_codigo(r, "UXE-01"))
        self.sin_traza(r)

    def test_entrada_de_cero_bytes_es_uxe_01(self):
        (self.proyecto / CARPETA / "entrada.md").write_bytes(b"")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(self.lineas_con_codigo(r, "UXE-01"))
        self.sin_traza(r)

    def test_prd_fuente_borrado_a_mitad_de_la_fase_da_uxe_02_sin_traza(self):
        self.assertEqual(self.validar().returncode, 0)
        (self.proyecto / "docs" / "prd" / "taller" / "prd.md").unlink()
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(self.lineas_con_codigo(r, "UXE-02"))
        self.sin_traza(r)

    def test_prd_fuente_que_no_se_puede_leer_dice_por_que(self):
        prd = self.proyecto / "docs" / "prd" / "taller" / "prd.md"
        casos = {
            "demasiado grande": (
                b"a" * (TAMANO_MAXIMO_BYTES + 1), "pesa 1000001 bytes y el máximo es 1000000. Arreglo: Reduce"
            ),
            "no es texto": (b"\xff\xfe\x00", "el archivo no está en UTF-8. Arreglo: "),
        }
        for nombre, (contenido, motivo) in casos.items():
            with self.subTest(caso=nombre):
                prd.write_bytes(contenido)
                r = self.validar()
                self.assertEqual((r.returncode, len(r.stdout.splitlines())), (2, 1), r.stdout + r.stderr)
                self.assertIn(f'UXE-02 línea 3: La fuente "docs/prd/taller/prd.md" no se pudo leer: {motivo}', r.stdout)
                self.sin_traza(r)

    def relleno(self, bytes_):
        return "<!-- " + "x" * bytes_ + " -->\n"

    def test_html_bajo_el_tope_de_tamano_se_valida(self):
        self.editar("prototipo/inicio.html", "</body>", self.relleno(TAMANO_MAXIMO_BYTES // 2) + "</body>")
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO), r.stderr)

    def test_html_de_un_megabyte_se_rechaza_con_uxp_08_sin_traza(self):
        self.editar("prototipo/inicio.html", "</body>", self.relleno(UN_MEGABYTE) + "</body>")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(self.lineas_con_codigo(r, "UXP-08"))
        self.assertIn("inicio.html", r.stdout)
        self.assertIn("y el máximo es 1000000. Arreglo: Reduce su contenido", r.stdout)
        self.sin_traza(r)

    def test_carpeta_y_prd_con_espacios_y_tildes_validan(self):
        carpeta = self.proyecto / CARPETA_CON_TILDE
        shutil.copytree(self.proyecto / CARPETA, carpeta)
        prd = self.proyecto / PRD_CON_TILDE
        prd.parent.mkdir(parents=True)
        shutil.copy(self.proyecto / "docs" / "prd" / "taller" / "prd.md", prd)
        entrada = carpeta / "entrada.md"
        entrada.write_text(
            entrada.read_text(encoding="utf-8").replace("docs/prd/taller/prd.md", PRD_CON_TILDE), encoding="utf-8")
        r = self.validar(CARPETA_CON_TILDE)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO), r.stderr)

    def test_entrada_de_tipo_spec_se_valida_por_el_cli(self):
        entrada = self.proyecto / CARPETA / "entrada.md"
        texto = entrada.read_text(encoding="utf-8")
        cuerpo = texto.split("---\n", 2)[2]
        entrada.write_text(f"---\ntipo: spec\nproyecto: nuevo\nfecha: 2026-12-09\n---\n{cuerpo}{PEDIDO_SPEC}", encoding="utf-8")
        for pantalla, ids in (("inicio.html", "T-001"), ("aviso.html", "T-002")):
            self.editar(f"prototipo/{pantalla}", f' data-cubre="{"US-001 US-004 US-005" if pantalla == "inicio.html" else "US-002 US-003"}"', f' data-cubre="{ids}"')
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "OK: UX válida · 2 pantallas · 2/2 cubiertos"), r.stderr)


if __name__ == "__main__":
    unittest.main()

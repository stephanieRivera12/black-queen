import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import RUTA_EJEMPLO, RUTA_EJEMPLOS_UX, SCRIPTS
from ux_validador.dominio.design import leer_diseno
from ux_validador.dominio.tokens_css import generar_tokens_css

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
PUERTA = SCRIPTS / "puerta_disenador.py"
CARPETA = "docs/ux/taller"
RUTA_PUNTERO = Path("docs/ux/.ux-activo.json")
EVENTO_DISENADOR = '{"agent_type":"black-queen:disenador-ux"}'
EVENTO_REDACTOR = '{"agent_type":"black-queen:redactor-prd"}'
LINEA_DE_ERROR = r"^UX[DPE]-\d{2} línea \d+: .+\. Arreglo: .+$"
AVISO_TRAZA = "Traceback"
AVISO_RUTA_ABSOLUTA = "{} no debe aparecer en los mensajes de los hooks"
SIN_SECCION = ("## Do's and Don'ts", "## Dos and Donts")


class TestPuertaDisenador(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve()
        self.carpeta = self.proyecto / CARPETA
        shutil.copytree(RUTA_EJEMPLOS_UX, self.carpeta)
        prd = self.proyecto / "docs" / "prd" / "taller" / "prd.md"
        prd.parent.mkdir(parents=True)
        shutil.copy(RUTA_EJEMPLO, prd)
        self.puntero()

    def puntero(self, **cambios):
        datos = {"carpeta": CARPETA, "activo": True, "fallos": 0, "errores_restantes": [], **cambios}
        (self.proyecto / RUTA_PUNTERO).write_text(json.dumps(datos), encoding="utf-8")

    def leer_puntero(self):
        return json.loads((self.proyecto / RUTA_PUNTERO).read_text(encoding="utf-8"))

    def editar(self, nombre, buscar, reemplazar):
        ruta = self.carpeta / nombre
        texto = ruta.read_text(encoding="utf-8")
        self.assertIn(buscar, texto)
        ruta.write_text(texto.replace(buscar, reemplazar), encoding="utf-8")

    def ejecutar(self, entrada=EVENTO_DISENADOR):
        entorno = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.proyecto))
        return subprocess.run(
            [SH, str(LANZADOR), str(PUERTA)],
            input=entrada, capture_output=True, encoding="utf-8", env=entorno,
        )

    def design_invalido(self):
        self.editar("DESIGN.md", *SIN_SECCION)

    def test_design_invalido_bloquea_con_lineas_de_error(self):
        self.design_invalido()
        r = self.ejecutar()
        self.assertEqual(r.returncode, 2, r.stderr)
        lineas = r.stderr.strip().splitlines()
        self.assertTrue(any(linea.startswith("UXD-01") for linea in lineas))
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)
        self.assertEqual(self.leer_puntero()["fallos"], 1)

    def test_fase_sistema_sin_prototipo_deja_terminar(self):
        shutil.rmtree(self.carpeta / "prototipo")
        self.puntero(fase="sistema")
        resultado = self.ejecutar()
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))
        self.assertEqual(self.leer_puntero()["fallos"], 0)

    def test_misma_carpeta_en_fase_prototipo_bloquea(self):
        shutil.rmtree(self.carpeta / "prototipo")
        self.puntero(fase="prototipo")
        resultado = self.ejecutar()
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("UXP-0", resultado.stderr)

    def test_design_editado_regenera_tokens_y_deja_terminar(self):
        self.editar("DESIGN.md", "#5B6B2F", "#5B6B30")
        r = self.ejecutar()
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        esperado = generar_tokens_css(leer_diseno((self.carpeta / "DESIGN.md").read_text(encoding="utf-8")))
        self.assertEqual((self.carpeta / "tokens.css").read_text(encoding="utf-8"), esperado)
        self.assertIn("#5B6B30", esperado)

    def test_tokens_borrado_se_regenera(self):
        (self.carpeta / "tokens.css").unlink()
        r = self.ejecutar()
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertTrue((self.carpeta / "tokens.css").is_file())

    def test_valido_deja_terminar_y_reinicia_el_contador(self):
        self.puntero(fallos=2, errores_restantes=["x"])
        r = self.ejecutar()
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        puntero = self.leer_puntero()
        self.assertEqual((puntero["fallos"], puntero["errores_restantes"], puntero["activo"]), (0, [], True))

    def test_tercer_intento_deja_terminar_y_guarda_lo_que_falta(self):
        self.design_invalido()
        self.puntero(fallos=2)
        r = self.ejecutar()
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        puntero = self.leer_puntero()
        self.assertEqual(puntero["fallos"], 3)
        self.assertTrue(any(linea.startswith("UXD-01") for linea in puntero["errores_restantes"]))

    def test_sin_puntero_inactivo_u_otro_agente_no_hace_nada(self):
        self.design_invalido()
        (self.carpeta / "tokens.css").unlink()
        casos = {
            "inactivo": (lambda: self.puntero(activo=False), EVENTO_DISENADOR),
            "otro agente": (lambda: self.puntero(), EVENTO_REDACTOR),
            "sin puntero": (lambda: (self.proyecto / RUTA_PUNTERO).unlink(), EVENTO_DISENADOR),
        }
        for nombre, (preparar, evento) in casos.items():
            with self.subTest(caso=nombre):
                preparar()
                r = self.ejecutar(evento)
                self.assertEqual((r.returncode, r.stderr), (0, ""))
                self.assertFalse((self.carpeta / "tokens.css").exists())

    def test_puntero_corrupto_o_carpeta_fuera_del_proyecto_deja_terminar_sin_traza(self):
        self.design_invalido()
        casos = ("{no es json", json.dumps({"carpeta": "../fuera", "activo": True, "fallos": 0, "errores_restantes": []}),
                 json.dumps({"carpeta": str(self.carpeta.parent.parent.parent), "activo": True, "fallos": 0, "errores_restantes": []}),
                 json.dumps({"carpeta": CARPETA, "activo": True}))
        for caso in casos:
            with self.subTest(caso=caso):
                (self.proyecto / RUTA_PUNTERO).write_text(caso, encoding="utf-8")
                r = self.ejecutar()
                self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_evento_basura_deja_terminar(self):
        self.design_invalido()
        for entrada in ("", "no es json", "[1]", '{"otro": 1}'):
            with self.subTest(entrada=entrada):
                r = self.ejecutar(entrada)
                self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_los_mensajes_no_traen_rutas_internas(self):
        self.design_invalido()
        self.editar("prototipo/inicio.html", "</body>", '<a href="no-existe.html">x</a></body>')
        mensaje = self.ejecutar().stderr
        self.assertTrue(mensaje)
        for ruta in (self.proyecto, SCRIPTS):
            self.assertNotIn(str(ruta), mensaje, AVISO_RUTA_ABSOLUTA.format(ruta))
        self.assertNotIn(AVISO_TRAZA, mensaje)

    def test_fuente_fuera_del_proyecto_bloquea_sin_leerla(self):
        self.editar("entrada.md", "docs/prd/taller/prd.md", "../prd-fuera.md")
        r = self.ejecutar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(r.stderr.startswith("UXE-02"))

    def test_tokens_enlace_simbolico_hacia_fuera_no_se_escribe(self):
        fuera = self.proyecto.parent / "tokens-fuera-hook.css"
        fuera.write_text("original", encoding="utf-8")
        self.addCleanup(fuera.unlink)
        tokens = self.carpeta / "tokens.css"
        tokens.unlink()
        try:
            tokens.symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        r = self.ejecutar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertEqual(fuera.read_text(encoding="utf-8"), "original")

    def test_valor_inyectado_nunca_llega_a_tokens_css(self):
        self.editar("DESIGN.md", "#5B6B2F", "red;} @import url(https://evil.example/x.css);:root{a:b")
        r = self.ejecutar()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(any(linea.startswith("UXD-02") for linea in r.stderr.splitlines()))
        tokens = (self.carpeta / "tokens.css").read_text(encoding="utf-8")
        self.assertNotIn("evil.example", tokens)
        self.assertNotIn("@import", tokens)

    def test_carpeta_que_no_es_hija_directa_de_docs_ux_deja_terminar(self):
        self.design_invalido()
        otra = self.proyecto / "docs" / "otra"
        shutil.copytree(self.carpeta, otra)
        for carpeta in ("docs/otra", "docs/ux", "docs/ux/taller/prototipo"):
            with self.subTest(carpeta=carpeta):
                self.puntero(carpeta=carpeta)
                r = self.ejecutar()
                self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_el_hook_esta_registrado_como_tercero_de_subagent_stop(self):
        hooks = json.loads((SCRIPTS.parent / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        comandos = [h["command"] for h in hooks["hooks"]["SubagentStop"][0]["hooks"]]
        self.assertEqual(len(comandos), 3)
        self.assertTrue(comandos[2].endswith('scripts/puerta_disenador.py"'))
        self.assertEqual(hooks["hooks"]["SubagentStop"][0]["hooks"][2]["timeout"], 30)


if __name__ == "__main__":
    unittest.main()

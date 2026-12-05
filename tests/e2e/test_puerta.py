import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.contexto import RAIZ, leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar

SHELL_POSIX = shutil.which("sh")
if SHELL_POSIX is None:
    raise RuntimeError("No se encontro `sh` en el PATH: las pruebas del lanzador lo necesitan")
MOTIVO_SIN_SHEBANG = "los interpretes falsos dependen de #!/bin/sh y bit ejecutable (solo POSIX)"
LANZADOR = RAIZ / "plugin" / "scripts" / "lanzador"
PUERTA = RAIZ / "plugin" / "scripts" / "puerta_redactor.py"
EVENTO_REDACTOR = '{"agent_type":"black-queen:redactor-prd","stop_hook_active":false}'
EVENTO_AJENO = '{"agent_type":"black-queen:revisor-prd","stop_hook_active":false}'
LINEA_DE_ERROR = r"^[A-Z]{3}-\d{2} línea \d+: .+\. Arreglo: .+$"
RUTA_ESTADO = Path("docs/prd/.prd-activo.json")
RUTA_PRD = Path("docs/prd/demo/prd.md")


def ejecutar(proyecto, entrada):
    entorno = dict(os.environ, CLAUDE_PROJECT_DIR=str(proyecto))
    return subprocess.run(
        [SHELL_POSIX, str(LANZADOR), str(PUERTA)],
        input=entrada, capture_output=True, encoding="utf-8", env=entorno,
    )


def ejecutar_lanzador(ruta_path, *argumentos):
    entorno = dict(os.environ, PATH=str(ruta_path))
    return subprocess.run(
        [SHELL_POSIX, str(LANZADOR), *argumentos],
        capture_output=True, encoding="utf-8", env=entorno,
    )


class TestPuerta(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name)
        (self.proyecto / RUTA_PRD).parent.mkdir(parents=True)

    def preparar(self, texto):
        (self.proyecto / RUTA_PRD).write_text(texto, encoding="utf-8")
        estado = {"ruta_prd": RUTA_PRD.as_posix(), "fallos": 0, "errores_restantes": []}
        (self.proyecto / RUTA_ESTADO).write_text(json.dumps(estado), encoding="utf-8")

    def estado(self):
        return json.loads((self.proyecto / RUTA_ESTADO).read_text(encoding="utf-8"))

    def test_invalido_bloquea_y_tras_tres_corridas_deja_terminar(self):
        self.preparar(aplicar(leer_ejemplo(), MUTACIONES["ENC-03"]))
        for _ in range(2):
            resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
            self.assertEqual(resultado.returncode, 2, resultado.stderr)
            for linea in resultado.stderr.strip().splitlines():
                self.assertRegex(linea, LINEA_DE_ERROR)
        resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(self.estado()["fallos"], 3)
        self.assertTrue(self.estado()["errores_restantes"])

    def test_corrida_interrumpida_con_fallos_a_medias_sigue_contando(self):
        self.preparar(aplicar(leer_ejemplo(), MUTACIONES["ENC-03"]))
        estado = self.estado()
        estado["fallos"] = 2
        (self.proyecto / RUTA_ESTADO).write_text(json.dumps(estado), encoding="utf-8")
        resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(self.estado()["fallos"], 3)

    def test_ruta_con_traversal_en_estado(self):
        fuera = self.proyecto.parent / "fuera-del-proyecto"
        fuera.mkdir(exist_ok=True)
        self.addCleanup(shutil.rmtree, fuera, ignore_errors=True)
        (fuera / "prd.md").write_text(aplicar(leer_ejemplo(), MUTACIONES["ENC-03"]), encoding="utf-8")
        estado = {"ruta_prd": f"../{fuera.name}/prd.md", "fallos": 0, "errores_restantes": []}
        (self.proyecto / RUTA_ESTADO).write_text(json.dumps(estado), encoding="utf-8")
        resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(self.estado()["fallos"], 0)

    def test_valido_deja_terminar(self):
        self.preparar(leer_ejemplo())
        resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(self.estado()["fallos"], 0)

    def test_otro_agente_deja_terminar(self):
        self.preparar(aplicar(leer_ejemplo(), MUTACIONES["ENC-03"]))
        self.assertEqual(ejecutar(self.proyecto, EVENTO_AJENO).returncode, 0)

    def test_stdin_no_json_no_da_traza(self):
        resultado = ejecutar(self.proyecto, "no es json")
        self.assertEqual(resultado.returncode, 0)
        self.assertNotIn("Traceback", resultado.stderr)

    def test_sin_archivo_de_estado_deja_terminar(self):
        resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(resultado.returncode, 0)
        self.assertNotIn("Traceback", resultado.stderr)

    def test_estado_corrupto_deja_terminar(self):
        (self.proyecto / RUTA_ESTADO).write_text("{no json", encoding="utf-8")
        resultado = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(resultado.returncode, 0)
        self.assertNotIn("Traceback", resultado.stderr)

    def test_sin_variable_de_proyecto_avisa_sin_traza(self):
        entorno = {clave: valor for clave, valor in os.environ.items() if clave != "CLAUDE_PROJECT_DIR"}
        resultado = subprocess.run(
            [SHELL_POSIX, str(LANZADOR), str(PUERTA)],
            input=EVENTO_REDACTOR, capture_output=True, encoding="utf-8", env=entorno,
        )
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("black-queen: la puerta no pudo validar (KeyError)", resultado.stderr)
        self.assertNotIn("Traceback", resultado.stderr)


class TestLanzador(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.vacio = Path(self._dir.name)

    def escribir_interprete(self, nombre, cuerpo):
        ruta = self.vacio / nombre
        ruta.write_text("#!/bin/sh\n" + cuerpo + "\n", encoding="utf-8")
        ruta.chmod(0o755)

    def test_sin_python_avisa_y_sale_0(self):
        resultado = ejecutar_lanzador(self.vacio, "x")
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("no se encontro Python 3.9+", resultado.stderr)

    @unittest.skipIf(sys.platform == "win32", MOTIVO_SIN_SHEBANG)
    def test_interprete_roto_se_omite_y_sin_otro_avisa(self):
        self.escribir_interprete("python3", "exit 1")
        resultado = ejecutar_lanzador(self.vacio, "x")
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("no se encontro Python 3.9+", resultado.stderr)

    @unittest.skipIf(sys.platform == "win32", MOTIVO_SIN_SHEBANG)
    def test_interprete_roto_cae_al_siguiente_con_argumentos(self):
        self.escribir_interprete("python3", "exit 1")
        self.escribir_interprete("python", 'echo "usado $1"')
        resultado = ejecutar_lanzador(self.vacio, "arg con espacio")
        self.assertEqual(resultado.returncode, 0)
        self.assertIn("usado arg con espacio", resultado.stdout.splitlines()[-1])

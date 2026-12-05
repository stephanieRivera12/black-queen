import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import RAIZ, leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar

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
        ["sh", str(LANZADOR), str(PUERTA)],
        input=entrada, capture_output=True, encoding="utf-8", env=entorno,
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
            r = ejecutar(self.proyecto, EVENTO_REDACTOR)
            self.assertEqual(r.returncode, 2, r.stderr)
            for linea in r.stderr.strip().splitlines():
                self.assertRegex(linea, LINEA_DE_ERROR)
        r = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(self.estado()["errores_restantes"])

    def test_valido_deja_terminar(self):
        self.preparar(leer_ejemplo())
        r = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.estado()["fallos"], 0)

    def test_otro_agente_deja_terminar(self):
        self.preparar(aplicar(leer_ejemplo(), MUTACIONES["ENC-03"]))
        self.assertEqual(ejecutar(self.proyecto, EVENTO_AJENO).returncode, 0)

    def test_stdin_no_json_no_da_traza(self):
        r = ejecutar(self.proyecto, "no es json")
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)

    def test_sin_estado_ni_variable_no_da_traza(self):
        r = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)

    def test_estado_corrupto_deja_terminar(self):
        (self.proyecto / RUTA_ESTADO).write_text("{no json", encoding="utf-8")
        r = ejecutar(self.proyecto, EVENTO_REDACTOR)
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)

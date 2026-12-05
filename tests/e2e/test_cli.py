import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.contexto import SCRIPTS, leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar
from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.aplicacion.validar import validar_ruta
from prd_validador.dominio.tipos import Modo, RutaPrd

CLI = SCRIPTS / "validar_prd.py"
LINEA_DE_ERROR = re.compile(r"^[A-Z]{3}-\d{2} línea \d+: .+\. Arreglo: .+$")


def ejecutar(ruta, *extra):
    return subprocess.run(
        [sys.executable, str(CLI), str(ruta), *extra],
        capture_output=True, encoding="utf-8",
    )


class TestCli(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.dir = Path(self._dir.name)

    def escribir(self, contenido: bytes) -> Path:
        ruta = self.dir / "prd.md"
        ruta.write_bytes(contenido)
        return ruta

    def test_valido_sale_0_con_una_linea(self):
        r = ejecutar(self.escribir(leer_ejemplo().encode("utf-8")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1)
        self.assertTrue(r.stdout.startswith("OK: PRD válido"))

    def test_invalido_sale_2_con_formato(self):
        texto = aplicar(leer_ejemplo(), MUTACIONES["ENC-03"])
        r = ejecutar(self.escribir(texto.encode("utf-8")))
        self.assertEqual(r.returncode, 2)
        lineas = r.stdout.strip().splitlines()
        self.assertTrue(lineas)
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)

    def test_archivo_inexistente_da_ARC_01(self):
        r = ejecutar(self.dir / "no-existe.md")
        self.assertEqual(r.returncode, 2)
        self.assertIn("ARC-01", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_archivo_no_utf8_da_ARC_01(self):
        r = ejecutar(self.escribir(b"\xff\xfe\x00"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("ARC-01", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_archivo_vacio_da_ENC_01(self):
        r = ejecutar(self.escribir(b""))
        self.assertEqual(r.returncode, 2)
        self.assertIn("ENC-01", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_crlf_y_bom_validan_igual(self):
        original = leer_ejemplo()
        windows = "﻿" + original.replace("\n", "\r\n")
        ruta_a = self.dir / "a.md"
        ruta_b = self.dir / "b.md"
        ruta_a.write_bytes(original.encode("utf-8"))
        ruta_b.write_bytes(windows.encode("utf-8"))
        fuente = FuenteArchivoUtf8()
        self.assertEqual(
            validar_ruta(RutaPrd(ruta_a), Modo.NORMAL, fuente),
            validar_ruta(RutaPrd(ruta_b), Modo.NORMAL, fuente),
        )

    def test_archivo_demasiado_grande_da_ARC_02(self):
        from prd_validador.constantes import TAMANO_MAXIMO_BYTES
        r = ejecutar(self.escribir(b"a" * (TAMANO_MAXIMO_BYTES + 1)))
        self.assertEqual(r.returncode, 2)
        self.assertIn("ARC-02", r.stdout)


if __name__ == "__main__":
    unittest.main()

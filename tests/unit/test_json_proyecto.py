import json
import os
import tempfile
import unittest
from pathlib import Path

from tests.contexto import leer_ejemplo  # noqa: F401  (configura sys.path)
from prd_validador.adaptadores.json_proyecto import ArchivoJsonDelProyecto
from prd_validador.constantes import CODIFICACION

RELATIVA = Path("docs/prd/.dato.json")
DATOS = {"clave": "valor", "n": 1}


class TestArchivoJsonDelProyecto(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        raiz = Path(self._tmp.name).resolve()
        self.proyecto = raiz / "proyecto"
        self.fuera = raiz / "fuera"
        (self.proyecto / "docs" / "prd").mkdir(parents=True)
        self.fuera.mkdir()
        self.archivo = ArchivoJsonDelProyecto(self.proyecto, RELATIVA)

    def test_lee_json_valido(self):
        (self.proyecto / RELATIVA).write_text(json.dumps(DATOS), encoding=CODIFICACION)
        self.assertEqual(self.archivo.leer(), DATOS)

    def test_ausente_da_none(self):
        self.assertIsNone(self.archivo.leer())

    def test_corrupto_da_none(self):
        (self.proyecto / RELATIVA).write_text("{no es json", encoding=CODIFICACION)
        self.assertIsNone(self.archivo.leer())

    def test_enlace_simbolico_fuera_da_none(self):
        destino = self.fuera / "dato.json"
        destino.write_text(json.dumps(DATOS), encoding=CODIFICACION)
        try:
            os.symlink(destino, self.proyecto / RELATIVA)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.assertIsNone(self.archivo.leer())

    def test_resolver_devuelve_ruta_dentro(self):
        self.assertEqual(self.archivo.resolver("docs/x/prd.md"), self.proyecto / "docs" / "x" / "prd.md")

    def test_resolver_rechaza_salida(self):
        self.assertIsNone(self.archivo.resolver("../fuera.json"))

    def test_guardar_escribe_y_se_relee(self):
        self.archivo.guardar(DATOS)
        self.assertEqual(self.archivo.leer(), DATOS)

    def test_guardar_fuera_no_escribe(self):
        destino = self.fuera / "dato.json"
        try:
            os.symlink(destino, self.proyecto / RELATIVA)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.archivo.guardar(DATOS)
        self.assertFalse(destino.exists())


if __name__ == "__main__":
    unittest.main()

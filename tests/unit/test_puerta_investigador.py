import json
import tempfile
import unittest
from pathlib import Path

from tests.contexto import SCRIPTS  # noqa: F401  (deja importable el paquete)
from discovery_validador.adaptadores.contador_json import AlmacenContadorJson
from discovery_validador.aplicacion.informe import formatear_discovery
from discovery_validador.aplicacion.puerta import Contador, decidir_investigador
from discovery_validador.constantes import FORMATO_RUTA_CONTADOR
from discovery_validador.dominio.tipos import Investigador
from prd_validador.aplicacion.intentos import Intento
from prd_validador.constantes import MAX_INTENTOS_PUERTA
from prd_validador.dominio.tipos import ErrorValidacion, Resultado

FALLO = ErrorValidacion("DSC-01", 1, "mensaje", "arreglo")
INVALIDO = Resultado((FALLO,), 0)
VALIDO = Resultado((), 0)
LINEAS = formatear_discovery(INVALIDO)
SIN_ERRORES = Contador(0, ())


class TestDecidirInvestigador(unittest.TestCase):
    def test_sin_contador_deja_terminar(self):
        self.assertIsNone(decidir_investigador(None, INVALIDO))

    def test_sin_resultado_deja_terminar(self):
        self.assertIsNone(decidir_investigador(SIN_ERRORES, None))

    def test_valido_reinicia(self):
        intento = decidir_investigador(Contador(2, ("x",)), VALIDO)
        self.assertEqual(intento, Intento(False, "", 0, ()))

    def test_invalido_bloquea(self):
        intento = decidir_investigador(SIN_ERRORES, INVALIDO)
        self.assertTrue(intento.bloquear)
        self.assertEqual(intento.fallos, 1)
        self.assertEqual(intento.mensaje, "\n".join(LINEAS))

    def test_tercer_fallo_deja_terminar_y_guarda(self):
        intento = decidir_investigador(Contador(MAX_INTENTOS_PUERTA - 1, ()), INVALIDO)
        self.assertFalse(intento.bloquear)
        self.assertEqual(intento.fallos, MAX_INTENTOS_PUERTA)
        self.assertEqual(intento.errores_restantes, LINEAS)


class TestAlmacenContadorJson(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name)
        (self.proyecto / "docs" / "prd").mkdir(parents=True)
        self.almacen = AlmacenContadorJson(self.proyecto, Investigador.MERCADO)
        self.ruta = self.proyecto / FORMATO_RUTA_CONTADOR.format(agente=Investigador.MERCADO.agente)

    def test_ausente_da_none(self):
        self.assertIsNone(self.almacen.leer())

    def test_guardar_y_leer(self):
        self.almacen.guardar(Contador(2, ("a", "b")))
        self.assertEqual(self.almacen.leer(), Contador(2, ("a", "b")))
        self.assertEqual(json.loads(self.ruta.read_text(encoding="utf-8")),
                         {"fallos": 2, "errores_restantes": ["a", "b"]})

    def test_contenido_invalido_da_none(self):
        for datos in ('{"fallos": -1, "errores_restantes": []}', '{"fallos": true, "errores_restantes": []}',
                      '{"fallos": 1, "errores_restantes": [3]}', '{"fallos": 1}', "[]", "{no"):
            with self.subTest(datos=datos):
                self.ruta.write_text(datos, encoding="utf-8")
                self.assertIsNone(self.almacen.leer())

    def test_enlace_fuera_del_proyecto_no_se_lee_ni_se_escribe(self):
        fuera = self.proyecto.parent / "contador-fuera.json"
        fuera.write_text('{"fallos": 0, "errores_restantes": []}', encoding="utf-8")
        try:
            self.ruta.symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.addCleanup(fuera.unlink)
        self.assertIsNone(self.almacen.leer())
        self.almacen.guardar(Contador(1, ()))
        self.assertEqual(json.loads(fuera.read_text(encoding="utf-8"))["fallos"], 0)

    def test_cada_investigador_tiene_su_archivo(self):
        otro = AlmacenContadorJson(self.proyecto, Investigador.QUEJAS)
        self.almacen.guardar(Contador(1, ()))
        self.assertIsNone(otro.leer())


if __name__ == "__main__":
    unittest.main()

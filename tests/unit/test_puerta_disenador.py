import json
import tempfile
import unittest
from pathlib import Path

from tests.contexto import SCRIPTS  # noqa: F401  (deja importable el paquete)
from prd_validador.aplicacion.intentos import Intento
from prd_validador.constantes import MAX_INTENTOS_PUERTA
from prd_validador.dominio.tipos import ErrorValidacion, Resultado
from ux_validador.adaptadores.puntero_json import AlmacenPunteroUx
from ux_validador.aplicacion.puerta import EstadoUx, decidir_disenador, es_disenador
from ux_validador.dominio.tipos import CarpetaUx, FaseUx

CARPETA = CarpetaUx(Path("docs/ux/taller"))
FALLO = ErrorValidacion("UXD-07", 1, "mensaje", "arreglo")
INVALIDO = Resultado((FALLO,), 0)
VALIDO = Resultado((), 0)
ACTIVO = EstadoUx(CARPETA, True, 0, ())


class TestDecidirDisenador(unittest.TestCase):
    def test_sin_estado_o_sin_resultado_deja_terminar(self):
        self.assertIsNone(decidir_disenador(None, INVALIDO))
        self.assertIsNone(decidir_disenador(ACTIVO, None))

    def test_estado_inactivo_deja_terminar(self):
        self.assertIsNone(decidir_disenador(EstadoUx(CARPETA, False, 0, ()), INVALIDO))

    def test_valido_reinicia(self):
        self.assertEqual(decidir_disenador(EstadoUx(CARPETA, True, 2, ("x",)), VALIDO), Intento(False, "", 0, ()))

    def test_invalido_bloquea_con_la_linea_de_error(self):
        intento = decidir_disenador(ACTIVO, INVALIDO)
        self.assertTrue(intento.bloquear)
        self.assertEqual(intento.fallos, 1)
        self.assertEqual(intento.mensaje, "UXD-07 línea 1: mensaje. Arreglo: arreglo")

    def test_ultimo_intento_deja_terminar_y_guarda_lo_que_falta(self):
        intento = decidir_disenador(EstadoUx(CARPETA, True, MAX_INTENTOS_PUERTA - 1, ()), INVALIDO)
        self.assertFalse(intento.bloquear)
        self.assertEqual(intento.fallos, MAX_INTENTOS_PUERTA)
        self.assertEqual(intento.errores_restantes, ("UXD-07 línea 1: mensaje. Arreglo: arreglo",))


class TestEsDisenador(unittest.TestCase):
    def test_acepta_el_nombre_con_y_sin_espacio_de_nombres(self):
        self.assertTrue(es_disenador("black-queen:disenador-ux"))
        self.assertTrue(es_disenador("disenador-ux"))

    def test_rechaza_otros_agentes(self):
        for agente in ("black-queen:redactor-prd", "black-queen:revisor-ux", "", "disenador-ux-extra"):
            with self.subTest(agente=agente):
                self.assertFalse(es_disenador(agente))


class TestAlmacenPunteroUx(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve()
        (self.proyecto / "docs" / "ux" / "taller").mkdir(parents=True)
        self.puntero = self.proyecto / "docs" / "ux" / ".ux-activo.json"

    def escribir(self, datos):
        self.puntero.write_text(datos if isinstance(datos, str) else json.dumps(datos), encoding="utf-8")

    def base(self, **cambios):
        return {"carpeta": "docs/ux/taller", "activo": True, "fallos": 0, "errores_restantes": [],
                "fase": "prototipo", **cambios}

    def test_lee_y_guarda_el_estado(self):
        self.escribir(self.base(fallos=1, errores_restantes=["a"]))
        almacen = AlmacenPunteroUx(self.proyecto)
        estado = almacen.leer()
        self.assertEqual(estado, EstadoUx(CARPETA, True, 1, ("a",)))
        almacen.guardar(EstadoUx(CARPETA, True, 2, ("b", "ñ")))
        self.assertEqual(json.loads(self.puntero.read_text(encoding="utf-8")), self.base(fallos=2, errores_restantes=["b", "ñ"]))

    def test_lee_y_guarda_la_fase(self):
        self.escribir(self.base(fase="sistema"))
        almacen = AlmacenPunteroUx(self.proyecto)
        estado = almacen.leer()
        self.assertEqual(estado.fase, FaseUx.SISTEMA)
        almacen.guardar(estado)
        self.assertEqual(json.loads(self.puntero.read_text(encoding="utf-8"))["fase"], "sistema")

    def test_sin_fase_es_prototipo(self):
        datos = self.base()
        del datos["fase"]
        self.escribir(datos)
        self.assertEqual(AlmacenPunteroUx(self.proyecto).leer().fase, FaseUx.PROTOTIPO)

    def test_fase_desconocida_da_none(self):
        for fase in ("diseno", 3, None, ""):
            with self.subTest(fase=fase):
                self.escribir(self.base(fase=fase))
                self.assertIsNone(AlmacenPunteroUx(self.proyecto).leer())

    def test_punteros_inutilizables_dan_none(self):
        casos = ("{no es json", "[1]", self.base(carpeta="../fuera"), self.base(carpeta="/etc"),
                 self.base(carpeta="docs/ux/no-existe"), self.base(carpeta=3), self.base(activo="true"),
                 self.base(fallos=-1), self.base(fallos="1"), self.base(errores_restantes="x"),
                 self.base(carpeta="."), {"carpeta": "docs/ux/taller", "activo": True})
        for caso in casos:
            with self.subTest(caso=caso):
                self.escribir(caso)
                self.assertIsNone(AlmacenPunteroUx(self.proyecto).leer())

    def test_sin_archivo_da_none(self):
        self.assertIsNone(AlmacenPunteroUx(self.proyecto).leer())


if __name__ == "__main__":
    unittest.main()

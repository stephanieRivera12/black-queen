import json
import os
import tempfile
import unittest
from pathlib import Path

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar
from prd_validador.adaptadores.estado_json import AlmacenEstadoJson
from prd_validador.aplicacion.informe import formatear
from prd_validador.aplicacion.puerta import (
    Decision, EstadoPuerta, EventoParada, decidir, es_redactor,
)
from prd_validador.constantes import (
    CODIFICACION, MAX_INTENTOS_PUERTA, NOMBRE_ARCHIVO_PRD, RUTA_ESTADO_PUERTA,
)
from prd_validador.dominio.tipos import ErrorValidacion, Resultado, RutaPrd

AGENTE_REDACTOR = "black-queen:redactor-prd"
AGENTE_AJENO = "black-queen:revisor-prd"
RUTA = RutaPrd(Path("docs/prd/demo/prd.md"))
FALLO = ErrorValidacion("ENC-01", 3, "mensaje", "arreglo")
INVALIDO = Resultado((FALLO,), 0)
VALIDO = Resultado((), 0)
LINEAS = formatear(INVALIDO)


def estado(fallos=0, errores=()):
    return EstadoPuerta(RUTA, fallos, tuple(errores))


class TestDecidir(unittest.TestCase):
    def test_es_redactor_por_sufijo(self):
        self.assertTrue(es_redactor(EventoParada(AGENTE_REDACTOR)))
        self.assertFalse(es_redactor(EventoParada(AGENTE_AJENO)))

    def test_otro_agente_deja_terminar(self):
        self.assertEqual(decidir(EventoParada(AGENTE_AJENO), estado(), INVALIDO), Decision(False, "", None))

    def test_sin_estado_deja_terminar(self):
        self.assertEqual(decidir(EventoParada(AGENTE_REDACTOR), None, INVALIDO), Decision(False, "", None))

    def test_valido_reinicia_fallos(self):
        decision = decidir(EventoParada(AGENTE_REDACTOR), estado(2, ("x",)), VALIDO)
        self.assertFalse(decision.bloquear)
        self.assertEqual(decision.estado, estado(0, ()))

    def test_invalido_bloquea_con_errores(self):
        decision = decidir(EventoParada(AGENTE_REDACTOR), estado(0), INVALIDO)
        self.assertTrue(decision.bloquear)
        self.assertEqual(decision.mensaje, "\n".join(LINEAS))
        self.assertEqual(decision.estado.fallos, 1)

    def test_ultimo_intento_con_bloqueo_antes_del_limite(self):
        decision = decidir(EventoParada(AGENTE_REDACTOR), estado(MAX_INTENTOS_PUERTA - 2), INVALIDO)
        self.assertTrue(decision.bloquear)
        self.assertEqual(decision.estado.fallos, MAX_INTENTOS_PUERTA - 1)

    def test_tercer_fallo_deja_terminar_y_guarda_errores(self):
        decision = decidir(EventoParada(AGENTE_REDACTOR), estado(MAX_INTENTOS_PUERTA - 1), INVALIDO)
        self.assertFalse(decision.bloquear)
        self.assertEqual(decision.estado.fallos, MAX_INTENTOS_PUERTA)
        self.assertEqual(decision.estado.errores_restantes, LINEAS)

    def test_agente_sin_resultado_deja_terminar(self):
        self.assertEqual(decidir(EventoParada(AGENTE_REDACTOR), estado(), None), Decision(False, "", None))


class TestAlmacenEstadoJson(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.base = Path(self._dir.name)
        self.proyecto = self.base / "proyecto"
        (self.proyecto / "docs" / "prd" / "demo").mkdir(parents=True)
        self.almacen = AlmacenEstadoJson(self.proyecto)

    def escribir_estado(self, ruta_prd, texto=None):
        contenido = texto if texto is not None else json.dumps(
            {"ruta_prd": ruta_prd, "fallos": 1, "errores_restantes": ["a"]})
        destino = self.proyecto / RUTA_ESTADO_PUERTA
        destino.write_text(contenido, encoding=CODIFICACION)

    def test_sin_archivo_es_none(self):
        self.assertIsNone(self.almacen.leer())

    def test_estado_valido_se_lee(self):
        self.escribir_estado("docs/prd/demo/prd.md")
        leido = self.almacen.leer()
        self.assertEqual(leido.fallos, 1)
        self.assertEqual(leido.errores_restantes, ("a",))
        self.assertEqual(leido.ruta_prd, (self.proyecto / "docs/prd/demo/prd.md").resolve())

    def test_estado_corrupto_es_ignorado(self):
        self.escribir_estado(None, "{no json")
        self.assertIsNone(self.almacen.leer())

    def test_estado_con_tipos_incorrectos_es_ignorado(self):
        self.escribir_estado(None, json.dumps({"ruta_prd": 5, "fallos": "x", "errores_restantes": 1}))
        self.assertIsNone(self.almacen.leer())
        self.escribir_estado(None, "[]")
        self.assertIsNone(self.almacen.leer())

    def test_estado_fuera_del_proyecto_es_ignorado(self):
        ajena = self.base / "fuera" / NOMBRE_ARCHIVO_PRD
        for ruta in ("../../fuera/prd.md", str(ajena)):
            self.escribir_estado(ruta)
            self.assertIsNone(self.almacen.leer(), ruta)

    def test_enlace_simbolico_que_sale_es_ignorado(self):
        fuera = self.base / "fuera"
        fuera.mkdir()
        (fuera / NOMBRE_ARCHIVO_PRD).write_text("x", encoding=CODIFICACION)
        enlace = self.proyecto / "docs" / "prd" / "enlace"
        try:
            os.symlink(fuera, enlace, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.escribir_estado("docs/prd/enlace/prd.md")
        self.assertIsNone(self.almacen.leer())

    def test_nombre_distinto_de_prd_md_es_ignorado(self):
        self.escribir_estado("docs/prd/demo/otro.md")
        self.assertIsNone(self.almacen.leer())

    def test_guardar_escribe_utf8_relativo_y_se_relee(self):
        self.escribir_estado("docs/prd/demo/prd.md")
        leido = self.almacen.leer()
        self.almacen.guardar(EstadoPuerta(leido.ruta_prd, 2, ("ñ línea",)))
        crudo = json.loads((self.proyecto / RUTA_ESTADO_PUERTA).read_text(encoding=CODIFICACION))
        self.assertEqual(crudo["ruta_prd"], "docs/prd/demo/prd.md")
        self.assertEqual(self.almacen.leer().errores_restantes, ("ñ línea",))

    def test_fallos_negativos_es_ignorado(self):
        self.escribir_estado(None, json.dumps(
            {"ruta_prd": "docs/prd/demo/prd.md", "fallos": -1, "errores_restantes": []}))
        self.assertIsNone(self.almacen.leer())

    def test_archivo_de_estado_enlace_fuera_es_ignorado(self):
        fuera = self.base / "estado-ajeno.json"
        fuera.write_text(json.dumps(
            {"ruta_prd": "docs/prd/demo/prd.md", "fallos": 0, "errores_restantes": []}), encoding=CODIFICACION)
        try:
            os.symlink(fuera, self.proyecto / RUTA_ESTADO_PUERTA)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.assertIsNone(self.almacen.leer())

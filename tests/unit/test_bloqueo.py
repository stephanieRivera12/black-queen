import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests import contexto  # noqa: F401
from discovery_validador.adaptadores.evento_busqueda_stdin import FuenteEventoBusquedaStdin
from discovery_validador.adaptadores.puntero_json import LectorPunteroJson
from discovery_validador.aplicacion.bloqueo import (
    DecisionBusqueda, EventoBusqueda, Puntero, PunteroAusente, PunteroInvalido, decidir_busqueda,
    evaluar_busqueda,
)
from discovery_validador.constantes import (
    FORMATO_BLOQUEO_ERROR, FORMATO_BLOQUEO_PROHIBIDO, MENSAJE_BLOQUEO_PUNTERO_INVALIDO, MENSAJE_BLOQUEO_SIN_TERMINOS, NOMBRE_TERMINOS,
    RUTA_PUNTERO_DISCOVERY,
)
from discovery_validador.adaptadores.terminos_json import LectorTerminosConfinado
from discovery_validador.dominio.tipos import Terminos
import bloqueo_busqueda

TERMINOS = Terminos(("taller mecánico",), ("Los Olivos",))
ACTIVO = Puntero(Path("/p/docs/prd/x/discovery"), True)
INACTIVO = Puntero(Path("/p/docs/prd/x/discovery"), False)
PASA = DecisionBusqueda(False, "")


class MensajesDeSalidaTest(unittest.TestCase):
    def test_los_bloqueos_sin_salida_explican_como_salir(self):
        for mensaje in (MENSAJE_BLOQUEO_SIN_TERMINOS, FORMATO_BLOQUEO_ERROR):
            with self.subTest(mensaje=mensaje[:40]):
                self.assertIn('"activo": false', mensaje)
                self.assertIn(RUTA_PUNTERO_DISCOVERY.as_posix(), mensaje)
                self.assertIn("skill de Discovery", mensaje)


def evento(texto, herramienta="WebSearch"):
    return EventoBusqueda(herramienta, texto)


class DecidirBusquedaTest(unittest.TestCase):
    def test_sin_puntero_deja_pasar_aunque_haya_termino(self):
        self.assertEqual(PASA, decidir_busqueda(evento("los olivos"), PunteroAusente(), TERMINOS))

    def test_puntero_invalido_bloquea_con_el_mensaje_del_puntero(self):
        decision = decidir_busqueda(evento("taller"), PunteroInvalido(), TERMINOS)
        self.assertEqual(DecisionBusqueda(True, MENSAJE_BLOQUEO_PUNTERO_INVALIDO), decision)

    def test_inactivo_no_bloquea_nombre_del_producto(self):
        self.assertEqual(PASA, decidir_busqueda(evento("https://x.com/Los-Olivos"), INACTIVO, TERMINOS))

    def test_activo_sin_terminos_bloquea_con_el_mensaje_de_cierre(self):
        decision = decidir_busqueda(evento("taller"), ACTIVO, None)
        self.assertEqual(DecisionBusqueda(True, MENSAJE_BLOQUEO_SIN_TERMINOS), decision)

    def test_termino_prohibido_bloquea_nombrandolo(self):
        decision = decidir_busqueda(evento("los olivos"), ACTIVO, TERMINOS)
        self.assertEqual(DecisionBusqueda(True, FORMATO_BLOQUEO_PROHIBIDO.format(termino="Los Olivos")), decision)

    def test_los_cinco_disfraces_se_bloquean(self):
        disfraces = (
            "los olivos", "LOS OLÍVOS", "https://x.com/s?q=Los%20Olivos",
            "https://x.com/s?q=los+olivos", "https://x.com/los-olivos/precios",
        )
        for texto in disfraces:
            with self.subTest(texto=texto):
                self.assertTrue(decidir_busqueda(evento(texto, "WebFetch"), ACTIVO, TERMINOS).bloquear)

    def test_palabra_parecida_no_se_bloquea(self):
        self.assertEqual(PASA, decidir_busqueda(evento("olivoso taller"), ACTIVO, TERMINOS))

    def test_consulta_generica_pasa(self):
        self.assertEqual(PASA, decidir_busqueda(evento("software para taller mecánico"), ACTIVO, TERMINOS))

    def test_termino_que_normaliza_a_vacio_no_bloquea(self):
        vacio = Terminos((), ("!!",))
        self.assertEqual(PASA, decidir_busqueda(evento("???"), ACTIVO, vacio))


class _PunteroFalso:
    def __init__(self, puntero):
        self._puntero = puntero

    def leer(self):
        return self._puntero


class _TerminosFalsos:
    def __init__(self, terminos):
        self._terminos = terminos
        self.rutas = []

    def leer(self, ruta):
        self.rutas.append(ruta)
        return self._terminos


class EvaluarBusquedaTest(unittest.TestCase):
    def test_lee_terminos_de_la_carpeta_del_puntero(self):
        fuente = _TerminosFalsos(TERMINOS)
        decision = evaluar_busqueda(evento("los olivos"), _PunteroFalso(ACTIVO), fuente)
        self.assertTrue(decision.bloquear)
        self.assertEqual([ACTIVO.carpeta / NOMBRE_TERMINOS], fuente.rutas)

    def test_sin_puntero_no_lee_terminos(self):
        fuente = _TerminosFalsos(TERMINOS)
        self.assertEqual(PASA, evaluar_busqueda(evento("los olivos"), _PunteroFalso(PunteroAusente()), fuente))
        self.assertEqual([], fuente.rutas)

    def test_puntero_inactivo_no_lee_terminos(self):
        fuente = _TerminosFalsos(TERMINOS)
        self.assertEqual(PASA, evaluar_busqueda(evento("los olivos"), _PunteroFalso(INACTIVO), fuente))
        self.assertEqual([], fuente.rutas)

    def test_puntero_invalido_no_lee_terminos_y_bloquea(self):
        fuente = _TerminosFalsos(TERMINOS)
        decision = evaluar_busqueda(evento("x"), _PunteroFalso(PunteroInvalido()), fuente)
        self.assertEqual(DecisionBusqueda(True, MENSAJE_BLOQUEO_PUNTERO_INVALIDO), decision)
        self.assertEqual([], fuente.rutas)

    def test_terminos_ilegibles_con_puntero_activo_bloquea(self):
        decision = evaluar_busqueda(evento("x"), _PunteroFalso(ACTIVO), _TerminosFalsos(None))
        self.assertEqual(DecisionBusqueda(True, MENSAJE_BLOQUEO_SIN_TERMINOS), decision)


class LectorPunteroJsonTest(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve()

    def escribir(self, datos):
        ruta = self.proyecto / RUTA_PUNTERO_DISCOVERY
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(datos), encoding="utf-8")

    def leer(self):
        return LectorPunteroJson(self.proyecto).leer()

    def test_lee_carpeta_y_activo(self):
        self.escribir({"carpeta": "docs/prd/x/discovery", "activo": True})
        self.assertEqual(Puntero(self.proyecto / "docs/prd/x/discovery", True), self.leer())

    def test_lee_inactivo(self):
        self.escribir({"carpeta": "docs/prd/x/discovery", "activo": False})
        self.assertFalse(self.leer().activo)

    def test_carpeta_fuera_del_proyecto_es_invalido(self):
        self.escribir({"carpeta": "../../fuera", "activo": True})
        self.assertEqual(PunteroInvalido(), self.leer())

    def test_activo_no_booleano_es_invalido(self):
        for activo in ("true", 1, None, [True]):
            with self.subTest(activo=activo):
                self.escribir({"carpeta": "docs/prd/x/discovery", "activo": activo})
                self.assertEqual(PunteroInvalido(), self.leer())

    def test_carpeta_no_texto_o_forma_incorrecta_es_invalido(self):
        for datos in ({"carpeta": 3, "activo": True}, {"activo": True}, [1], "x"):
            with self.subTest(datos=datos):
                self.escribir(datos)
                self.assertEqual(PunteroInvalido(), self.leer())

    def test_json_corrupto_es_invalido(self):
        ruta = self.proyecto / RUTA_PUNTERO_DISCOVERY
        ruta.parent.mkdir(parents=True)
        ruta.write_text("{no es json", encoding="utf-8")
        self.assertEqual(PunteroInvalido(), self.leer())

    def test_sin_archivo_es_ausente(self):
        self.assertEqual(PunteroAusente(), self.leer())


class AnteFalloTest(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name)

    def escribir_puntero(self, activo):
        ruta = self.proyecto / RUTA_PUNTERO_DISCOVERY
        ruta.parent.mkdir(parents=True)
        ruta.write_text(json.dumps({"carpeta": "docs", "activo": activo}), encoding="utf-8")

    def test_con_discovery_activo_bloquea_con_aviso_corto(self):
        self.escribir_puntero(True)
        with contextlib.redirect_stderr(io.StringIO()) as error:
            codigo = bloqueo_busqueda._ante_fallo(self.proyecto, KeyError("x"))
        self.assertEqual(2, codigo)
        self.assertIn("KeyError", error.getvalue())
        self.assertEqual(1, len(error.getvalue().splitlines()))

    def test_si_releer_el_puntero_falla_y_el_archivo_existe_bloquea(self):
        self.escribir_puntero(True)
        with mock.patch.object(bloqueo_busqueda.LectorPunteroJson, "leer", side_effect=RuntimeError):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(2, bloqueo_busqueda._ante_fallo(self.proyecto, KeyError("x")))

    def test_si_releer_el_puntero_falla_y_no_existe_deja_pasar(self):
        with mock.patch.object(bloqueo_busqueda.LectorPunteroJson, "leer", side_effect=RuntimeError):
            self.assertEqual(0, bloqueo_busqueda._ante_fallo(self.proyecto, KeyError("x")))

    def test_puntero_corrupto_bloquea(self):
        ruta = self.proyecto / RUTA_PUNTERO_DISCOVERY
        ruta.parent.mkdir(parents=True)
        ruta.write_text("{no es json", encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(2, bloqueo_busqueda._ante_fallo(self.proyecto, KeyError("x")))

    def test_inactivo_o_sin_puntero_deja_pasar(self):
        self.assertEqual(0, bloqueo_busqueda._ante_fallo(self.proyecto, KeyError("x")))
        self.escribir_puntero(False)
        self.assertEqual(0, bloqueo_busqueda._ante_fallo(self.proyecto, KeyError("x")))


class LectorTerminosConfinadoTest(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        base = Path(self._dir.name).resolve()
        self.proyecto = base / "proyecto"
        self.proyecto.mkdir()
        self.fuera = base / "fuera.json"
        self.fuera.write_text(json.dumps({"categoria": [], "prohibidos": ["x"]}), encoding="utf-8")

    def test_lee_terminos_dentro_del_proyecto(self):
        ruta = self.proyecto / "terminos.json"
        ruta.write_text(json.dumps({"categoria": ["a"], "prohibidos": ["b"]}), encoding="utf-8")
        self.assertEqual(Terminos(("a",), ("b",)), LectorTerminosConfinado(self.proyecto).leer(ruta))

    def test_enlace_simbolico_hacia_fuera_da_none(self):
        enlace = self.proyecto / "terminos.json"
        try:
            enlace.symlink_to(self.fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.assertIsNone(LectorTerminosConfinado(self.proyecto).leer(enlace))

    def test_ruta_fuera_del_proyecto_da_none(self):
        self.assertIsNone(LectorTerminosConfinado(self.proyecto).leer(self.fuera))


class FuenteEventoBusquedaStdinTest(unittest.TestCase):
    def leer(self, texto):
        return FuenteEventoBusquedaStdin(io.StringIO(texto)).leer()

    def test_websearch_usa_la_consulta(self):
        entrada = {"tool_name": "WebSearch", "tool_input": {"query": "taller"}}
        self.assertEqual(EventoBusqueda("WebSearch", "taller"), self.leer(json.dumps(entrada)))

    def test_webfetch_usa_la_url(self):
        entrada = {"tool_name": "WebFetch", "tool_input": {"url": "https://x.com", "prompt": "p"}}
        self.assertEqual(EventoBusqueda("WebFetch", "https://x.com"), self.leer(json.dumps(entrada)))

    def test_herramienta_no_web_da_none(self):
        entrada = {"tool_name": "Bash", "tool_input": {"query": "los olivos"}}
        self.assertIsNone(self.leer(json.dumps(entrada)))

    def test_basura_da_none(self):
        for texto in ("", "no es json", "[1]", "null", '{"tool_name": 3}',
                      '{"tool_name": "WebSearch"}', '{"tool_name": "WebSearch", "tool_input": []}',
                      '{"tool_name": "WebSearch", "tool_input": {"query": 5}}',
                      '{"tool_name": "WebFetch", "tool_input": {"query": "x"}}'):
            with self.subTest(texto=texto):
                self.assertIsNone(self.leer(texto))


if __name__ == "__main__":
    unittest.main()

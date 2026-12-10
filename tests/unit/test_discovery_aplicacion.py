import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from tests.contexto import leer_ejemplo_discovery
from discovery_validador.adaptadores.reloj_sistema import RelojSistema
from discovery_validador.adaptadores.terminos_json import LectorTerminosJson
from discovery_validador.aplicacion.informe import formatear_discovery
from discovery_validador.aplicacion.validar import DependenciasValidacion, validar_archivo_hallazgos
from discovery_validador.constantes import ARCHIVO_MERCADO, DSC_11, DSC_12, FORMATO_EXITO_DISCOVERY
from discovery_validador.dominio.tipos import RutaHallazgos, Terminos
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.constantes import FORMATO_LINEA_ERROR, TAMANO_MAXIMO_BYTES

HOY = date(2026, 12, 7)
TERMINOS = Terminos(("taller mecánico",), ("Los Olivos",))
MOTIVO = "sin permiso"
PROFUNDIDAD_EXCESIVA = 200_000
TERMINOS_DICT = {"categoria": ["a"], "prohibidos": ["b"]}


class FuenteFalsa:
    def __init__(self, texto=None, problema=None):
        self.texto, self.problema = texto, problema

    def leer(self, ruta):
        if self.problema:
            raise self.problema
        return self.texto


class RelojFalso:
    def hoy(self):
        return HOY


def validar(nombre, fuente):
    return validar_archivo_hallazgos(
        RutaHallazgos(Path("docs") / nombre), TERMINOS, DependenciasValidacion(fuente, RelojFalso())
    )


class TestValidarArchivoHallazgos(unittest.TestCase):
    def test_archivo_valido(self):
        resultado = validar(ARCHIVO_MERCADO, FuenteFalsa(leer_ejemplo_discovery("mercado")))
        self.assertEqual(resultado.errores, ())

    def test_nombre_desconocido_DSC_12(self):
        resultado = validar("otro.md", FuenteFalsa("x"))
        self.assertEqual([e.codigo for e in resultado.errores], [DSC_12])
        self.assertIn("otro.md", resultado.errores[0].mensaje)

    def test_archivo_ilegible_DSC_11(self):
        resultado = validar(ARCHIVO_MERCADO, FuenteFalsa(problema=ArchivoIlegible(MOTIVO)))
        self.assertEqual([e.codigo for e in resultado.errores], [DSC_11])
        self.assertIn(MOTIVO, resultado.errores[0].mensaje)

    def test_usa_la_fecha_del_reloj(self):
        # La fecha 2026-01-15 del ejemplo es futura si "hoy" es anterior.
        class RelojPasado:
            def hoy(self):
                return date(2025, 1, 1)
        resultado = validar_archivo_hallazgos(
            RutaHallazgos(Path(ARCHIVO_MERCADO)), TERMINOS,
            DependenciasValidacion(FuenteFalsa(leer_ejemplo_discovery("mercado")), RelojPasado()),
        )
        self.assertIn("DSC-05", [e.codigo for e in resultado.errores])


class TestFormatoInforme(unittest.TestCase):
    def test_formato_exito_y_error(self):
        valido = validar(ARCHIVO_MERCADO, FuenteFalsa(leer_ejemplo_discovery("mercado")))
        self.assertEqual(formatear_discovery(valido), (FORMATO_EXITO_DISCOVERY,))
        self.assertEqual(FORMATO_EXITO_DISCOVERY, "Hallazgos válidos.")
        invalido = validar("otro.md", FuenteFalsa("x"))
        fallo = invalido.errores[0]
        esperado = FORMATO_LINEA_ERROR.format(
            codigo=fallo.codigo, linea=fallo.linea, mensaje=fallo.mensaje, arreglo=fallo.arreglo
        )
        self.assertEqual(formatear_discovery(invalido), (esperado,))


class TestLectorTerminosJson(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.ruta = Path(self._dir.name) / "terminos.json"

    def leer(self, contenido):
        self.ruta.write_text(contenido, encoding="utf-8")
        return LectorTerminosJson().leer(self.ruta)

    def test_terminos_validos(self):
        datos = json.dumps({"categoria": ["taller mecánico"], "prohibidos": ["Los Olivos"]})
        self.assertEqual(self.leer(datos), TERMINOS)

    def test_terminos_corruptos_dan_none(self):
        self.assertIsNone(self.leer(json.dumps({"categoria": ["a"], "prohibidos": "Los Olivos"})))
        self.assertIsNone(self.leer(json.dumps({"categoria": ["a"]})))
        self.assertIsNone(self.leer(json.dumps({"categoria": ["a"], "prohibidos": [1]})))
        self.assertIsNone(self.leer("[1, 2]"))
        self.assertIsNone(self.leer("{no es json"))

    def test_json_anidado_en_exceso_da_none(self):
        self.assertIsNone(self.leer("[" * PROFUNDIDAD_EXCESIVA))

    def test_archivo_demasiado_grande_da_none(self):
        relleno = " " * TAMANO_MAXIMO_BYTES
        self.assertIsNone(self.leer(json.dumps(TERMINOS_DICT) + relleno))

    def test_archivo_binario_da_none(self):
        self.ruta.write_bytes(b"\xff\xfe\x00\x01")
        self.assertIsNone(LectorTerminosJson().leer(self.ruta))

    def test_archivo_inexistente_da_none(self):
        self.assertIsNone(LectorTerminosJson().leer(self.ruta))


class TestRelojSistema(unittest.TestCase):
    def test_hoy_es_una_fecha_reciente(self):
        hoy = RelojSistema().hoy()
        self.assertIsInstance(hoy, date)
        self.assertGreaterEqual(hoy, HOY)

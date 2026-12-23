"""Decisión de la puerta del arquitecto y su puntero."""
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from arquitectura_validador.aplicacion.puerta import EstadoArq, decidir_arquitecto, es_arquitecto
from arquitectura_validador.aplicacion.validar import ResultadoArq
from arquitectura_validador.dominio.errores import error_arq
from arquitectura_validador.dominio.tipos import FaseArquitectura

CARPETA = Path("docs/arquitectura/taller")
ERRORES = (error_arq(Path("rfc.md"), "AQR-02", 1, id="NFR-001"),)


def estado(fallos=0, activo=True):
    return EstadoArq(CARPETA, activo, FaseArquitectura.GENERAL, fallos, ())


class PuertaTest(unittest.TestCase):
    def test_solo_el_arquitecto(self):
        self.assertTrue(es_arquitecto("black-queen:arquitecto"))
        self.assertTrue(es_arquitecto("arquitecto"))
        ajenos = ("software-arquitecto", "mi-arquitecto", "otro-plugin:arquitecto", "black-queen:x:arquitecto")
        for otro in ("black-queen:revisor-arquitectura", "black-queen:disenador-ux", "", *ajenos):
            self.assertFalse(es_arquitecto(otro))

    def test_con_errores_bloquea_con_las_lineas_y_su_archivo(self):
        intento = decidir_arquitecto(estado(), ResultadoArq(ERRORES))
        self.assertEqual((intento.bloquear, intento.fallos), (True, 1))
        self.assertTrue(intento.mensaje.startswith("rfc.md: AQR-02 línea 1: "))

    def test_al_tercer_intento_deja_terminar_con_lo_que_falta(self):
        intento = decidir_arquitecto(estado(2), ResultadoArq(ERRORES))
        self.assertEqual((intento.bloquear, intento.fallos, len(intento.errores_restantes)), (False, 3, 1))

    def test_valido_reinicia(self):
        intento = decidir_arquitecto(estado(2), ResultadoArq(()))
        self.assertEqual((intento.bloquear, intento.fallos, intento.errores_restantes), (False, 0, ()))

    def test_sin_estado_activo_o_sin_resultado_no_hace_nada(self):
        for caso in ((None, ResultadoArq(ERRORES)), (estado(activo=False), ResultadoArq(ERRORES)), (estado(), None)):
            self.assertIsNone(decidir_arquitecto(*caso))


if __name__ == "__main__":
    unittest.main()

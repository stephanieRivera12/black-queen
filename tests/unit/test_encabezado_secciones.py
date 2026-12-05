import time
import unittest

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

MODO_ESTRICTO_PARA = {"ACL-01"}
CANTIDAD_DE_CABECERAS = 20_000
TIEMPO_MAXIMO_SEGUNDOS = 5


def codigos(texto, modo=Modo.NORMAL):
    return {e.codigo for e in validar_documento(parsear(texto), modo).errores}


class TestEncabezadoYSecciones(unittest.TestCase):
    def test_ejemplo_es_valido(self):
        self.assertTrue(validar_documento(parsear(leer_ejemplo()), Modo.NORMAL).valido)

    def test_mutaciones_dan_solo_su_codigo(self):
        for codigo, mutacion in MUTACIONES.items():
            with self.subTest(codigo):
                modo = Modo.ESTRICTO if codigo in MODO_ESTRICTO_PARA else Modo.NORMAL
                self.assertEqual(codigos(aplicar(leer_ejemplo(), mutacion), modo), {codigo})

    def test_encabezado_mal_formado_no_rompe(self):
        self.assertTrue(codigos("---\ntitulo\n") & {"ENC-01", "ENC-02"})

    def test_titulo_de_seccion_distinto_da_SEC_02(self):
        texto = leer_ejemplo().replace("## 4. Objetivos y KPI esperados", "## 4.  Objetivos")
        errores = [e for e in validar_documento(parsear(texto), Modo.NORMAL).errores]
        self.assertEqual([e.codigo for e in errores], ["SEC-02"])
        self.assertEqual(
            errores[0].arreglo,
            'Usa el título exacto: "## 4. Objetivos y KPI esperados"',
        )

    def test_seccion_repetida_da_SEC_03(self):
        texto = leer_ejemplo() + "\n## 4. Objetivos y KPI esperados\n"
        self.assertIn("SEC-03", codigos(texto))

    def test_muchas_cabeceras_se_validan_en_tiempo_lineal(self):
        texto = leer_ejemplo() + "## 1\n" * CANTIDAD_DE_CABECERAS
        inicio = time.monotonic()
        resultado = validar_documento(parsear(texto), Modo.NORMAL)
        self.assertLess(time.monotonic() - inicio, TIEMPO_MAXIMO_SEGUNDOS)
        self.assertIn("SEC-03", {e.codigo for e in resultado.errores})


if __name__ == "__main__":
    unittest.main()

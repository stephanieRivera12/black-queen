import tempfile
import unittest
from pathlib import Path

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar
from prd_validador.adaptadores.archivo import FuenteArchivoUtf8
from prd_validador.aplicacion.validar import validar_ruta
from prd_validador.dominio.tipos import Modo, RutaPrd
from prd_validador.dominio.markdown import contar_palabras, filas_de_ids, parsear, secciones_tituladas, tablas

BOM = "\ufeff"

TABLA_KPI = (
    "| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |\n"
    "|---|---|---|---|---|---|\n"
    "| KPI-009 | Uso de a\\|b | 1 | 2 | 30 días | x |\n"
    "| KPI-010 | Con columnas | 1 | 2 | 30 días | x | de | más |\n"
    "| KPI-011 | Corta |\n"
)


class TestMarkdown(unittest.TestCase):
    def test_filas_de_ids_reune_las_filas_de_todas_las_tablas_de_ids(self):
        texto = TABLA_KPI + "\n| Otra | Tabla |\n|---|---|\n| x | y |\n\n" + TABLA_KPI
        filas = filas_de_ids(parsear(texto).lineas)
        self.assertEqual(len(filas), 6)
        self.assertEqual(filas_de_ids(()), ())

    def test_secciones_tituladas_agrupa_por_titulo_sin_numero(self):
        doc = parsear("## Contexto\nuno\n### Sub\ndos\n## Decisión\ntres")
        secciones = secciones_tituladas(doc.lineas)
        self.assertEqual(tuple(secciones), ("contexto", "decisión"))
        self.assertEqual([l.texto for l in secciones["contexto"].cuerpo], ["uno", "### Sub", "dos"])

    def test_secciones_tituladas_repetida_conserva_la_ultima(self):
        secciones = secciones_tituladas(parsear("## Contexto\nuno\n## contexto\ndos").lineas)
        self.assertEqual([l.texto for l in secciones["contexto"].cuerpo], ["dos"])

    def test_parsea_encabezado_y_secciones(self):
        doc = parsear(leer_ejemplo())
        self.assertEqual(doc.encabezado["estado"], "borrador")
        self.assertEqual(set(doc.secciones), set(range(1, 12)))

    def test_numeros_de_linea_son_del_archivo(self):
        texto = leer_ejemplo()
        esperado = texto.split("\n").index("## 4. Objetivos y KPI esperados") + 1
        self.assertEqual(parsear(texto).secciones[4].linea, esperado)

    def test_tabla_con_pipe_escapado(self):
        doc = parsear(TABLA_KPI)
        (tabla,) = tablas(doc.lineas)
        self.assertEqual(tabla.filas[0].celdas["KPI"], "Uso de a|b")
        self.assertEqual(len(tabla.filas), 3)
        self.assertEqual(tabla.filas[2].celdas["Cómo se mide"], "")

    def test_encabezado_ignora_comentarios(self):
        doc = parsear("---\nestado: borrador   # opciones\n# nota\nversion: 1\n---\n")
        self.assertEqual(dict(doc.encabezado), {"estado": "borrador", "version": "1"})
        self.assertEqual(doc.linea_fin_encabezado, 5)

    def test_contar_palabras(self):
        self.assertEqual(contar_palabras("Hola, mundo  feliz"), 3)

    def test_crlf_y_bom_validan_igual(self):
        originales = (leer_ejemplo(), aplicar(leer_ejemplo(), MUTACIONES["ENC-03"]))
        for original in originales:
            with self.subTest(valido=original == originales[0]):
                self.assertEqual(
                    self._validar(original), self._validar(BOM + original.replace("\n", "\r\n"))
                )

    def _validar(self, texto):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "prd.md"
            ruta.write_bytes(texto.encode("utf-8"))
            return validar_ruta(RutaPrd(ruta), Modo.NORMAL, FuenteArchivoUtf8())


class TestNormalizacionUnicode(unittest.TestCase):
    def test_parsear_unifica_acentos_descompuestos(self):
        descompuesto = "## 1. Resumen\n\nQuién"
        self.assertIn("Quién", [l.texto for l in parsear(descompuesto).lineas])


if __name__ == "__main__":
    unittest.main()

import unittest

from tests.contexto import leer_ejemplo
from prd_validador.dominio.markdown import contar_palabras, parsear, tablas

TABLA_KPI = (
    "| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |\n"
    "|---|---|---|---|---|---|\n"
    "| KPI-009 | Uso de a\\|b | 1 | 2 | 30 días | x |\n"
    "| KPI-010 | Con columnas | 1 | 2 | 30 días | x | de | más |\n"
    "| KPI-011 | Corta |\n"
)


class TestMarkdown(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()

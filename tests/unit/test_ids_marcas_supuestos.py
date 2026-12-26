import unittest

from tests.ayudas import codigos
from tests.contexto import leer_ejemplo
from tests.mutaciones import Mutacion, aplicar
from prd_validador.dominio.markdown import contar_marcas, parsear
from prd_validador.dominio.reglas.ids import ids_definidos
from prd_validador.dominio.reglas.supuestos import afectados
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

MARCA = Mutacion(
    "Es una muestra pequeña y no una medición.",
    "Es una muestra pequeña y no una medición. [POR ACLARAR: tamaño]",
)
LINEA_NG_002 = "| NG-002 | Enviar"
FILA_SUP_004 = "| SUP-004 | viabilidad |"


def validar(texto, modo=Modo.NORMAL):
    return validar_documento(parsear(texto), modo)


class TestMarcas(unittest.TestCase):
    def test_modo_estricto_convierte_marcas_en_error(self):
        texto = aplicar(leer_ejemplo(), MARCA)
        normal = validar(texto, Modo.NORMAL)
        self.assertTrue(normal.valido)
        self.assertEqual(normal.marcas_por_aclarar, 1)
        self.assertEqual(codigos(texto, Modo.ESTRICTO), ["ACL-01"])

    def test_estado_aprobado_con_marcas_es_error_en_modo_normal(self):
        texto = aplicar(leer_ejemplo(), MARCA).replace("estado: borrador", "estado: aprobado")
        self.assertEqual(codigos(texto), ["ACL-01"])

    def test_aprobado_sin_marcas_es_valido(self):
        texto = leer_ejemplo().replace("estado: borrador", "estado: aprobado")
        self.assertEqual(codigos(texto, Modo.ESTRICTO), [])

    def test_cada_linea_con_marca_da_su_error(self):
        texto = aplicar(leer_ejemplo(), MARCA) + "\n[POR ACLARAR: otra]\n"
        self.assertEqual(codigos(texto, Modo.ESTRICTO), ["ACL-01", "ACL-01"])

    def test_contar_marcas_cuenta_lineas_con_marca(self):
        texto = aplicar(leer_ejemplo(), MARCA) + "\n[POR ACLARAR] y [POR ACLARAR: x]\n"
        self.assertEqual(contar_marcas(parsear(texto)), 2)

    def test_conteo_y_errores_coinciden(self):
        texto = aplicar(leer_ejemplo(), MARCA) + "\n[POR ACLARAR] y [POR ACLARAR: x]\n"
        resultado = validar(texto, Modo.ESTRICTO)
        self.assertEqual(len(resultado.errores), resultado.marcas_por_aclarar)


class TestIds(unittest.TestCase):
    def test_ids_definidos_incluye_titulos_y_tablas_con_su_linea(self):
        definidos = ids_definidos(parsear(leer_ejemplo()))
        for id_esperado in ("SEG-001", "OBJ-002", "KPI-003", "GUA-002", "NG-001",
                            "US-005", "FR-008", "NFR-003", "RES-001", "SUP-004", "COMP-002"):
            self.assertIn(id_esperado, definidos)
        self.assertEqual(definidos["SEG-001"], 31)
        self.assertEqual(definidos["KPI-001"], 62)

    def test_id_duplicado_conserva_la_primera_linea(self):
        texto = leer_ejemplo().replace(LINEA_NG_002, "| NG-001 | Enviar")
        self.assertEqual(ids_definidos(parsear(texto))["NG-001"], 96)

    def test_prefijo_desconocido_es_mal_formado(self):
        texto = leer_ejemplo().replace(LINEA_NG_002, "| ABC-002 | Enviar")
        self.assertEqual(codigos(texto), ["IDS-01"])

    def test_numero_con_mas_de_tres_digitos_es_mal_formado(self):
        texto = leer_ejemplo().replace(LINEA_NG_002, "| NG-0002 | Enviar")
        self.assertEqual(codigos(texto), ["IDS-01"])

    def test_titulo_de_historia_mal_formado(self):
        texto = leer_ejemplo().replace("### US-005 — Registrar", "### US-5 — Registrar")
        self.assertIn("IDS-01", codigos(texto))

    def test_celdas_de_id_mal_escritas_dan_IDS_01(self):
        for celda in ("ng-002", "NG002", "NG_002", "NG-002.", ""):
            with self.subTest(celda):
                texto = leer_ejemplo().replace(LINEA_NG_002, f"| {celda} | Enviar")
                self.assertIn("IDS-01", codigos(texto))

    def test_titulo_con_dos_puntos_da_IDS_01(self):
        texto = leer_ejemplo().replace("### US-005 — Registrar", "### US-5: Registrar")
        self.assertIn("IDS-01", codigos(texto))

    def test_titulo_bien_formado_con_dos_puntos_es_valido(self):
        texto = leer_ejemplo().replace("### US-005 — Registrar", "### US-005: Registrar")
        self.assertNotIn("IDS-01", codigos(texto))

    def test_subseccion_normal_no_es_un_id(self):
        self.assertNotIn("IDS-01", codigos(leer_ejemplo()))


class TestSupuestos(unittest.TestCase):
    def test_afecta_a_acepta_apetito(self):
        texto = leer_ejemplo().replace("| KPI-003 |\n", "| KPI-003, Apetito |\n")
        elementos = afectados(parsear(texto))["SUP-004"]
        self.assertEqual(elementos, ("KPI-003", "Apetito"))
        self.assertNotIn("SUP-03", codigos(texto))

    def test_afecta_a_acepta_los_datos_de_uso_sin_distinguir_mayusculas(self):
        for dato in ("Uso esperado", "Compatibilidad", "Rendimiento", "Accesibilidad", "uso esperado"):
            with self.subTest(dato):
                texto = leer_ejemplo().replace("| KPI-003 |\n", f"| KPI-003, {dato} |\n")
                self.assertEqual(codigos(texto), [])

    def test_afecta_a_no_acepta_otra_palabra(self):
        for palabra in ("Uso", "Privacidad", "apetito"):
            with self.subTest(palabra):
                texto = leer_ejemplo().replace("| KPI-003 |\n", f"| KPI-003, {palabra} |\n")
                self.assertEqual(codigos(texto), ["SUP-03"])

    def test_afectados_separa_por_comas(self):
        self.assertEqual(
            afectados(parsear(leer_ejemplo()))["SUP-001"], ("OBJ-001", "KPI-001")
        )

    def test_afecta_a_vacio_no_rompe(self):
        texto = leer_ejemplo().replace("| US-001 |\n| SUP-003", "|  |\n| SUP-003")
        self.assertEqual(afectados(parsear(texto))["SUP-002"], ())
        self.assertEqual(codigos(texto), [])

    def test_sin_seccion_8_las_reglas_callan(self):
        # Se quita la sección entera: solo el título dejaría su tabla dentro de la sección 7.
        ejemplo = leer_ejemplo()
        texto = ejemplo[:ejemplo.index("## 8. ")] + ejemplo[ejemplo.index("## 9. "):]
        self.assertEqual(codigos(texto), ["SEC-01"])

    def test_riesgo_vacio_da_SUP_01(self):
        texto = leer_ejemplo().replace(FILA_SUP_004, "| SUP-004 |  |")
        self.assertEqual(codigos(texto), ["SUP-01"])

    def test_cada_riesgo_valido_se_acepta(self):
        for riesgo in ("valor", "usabilidad", "factibilidad", "viabilidad"):
            with self.subTest(riesgo):
                texto = leer_ejemplo().replace(FILA_SUP_004, f"| SUP-004 | {riesgo} |")
                self.assertEqual(codigos(texto), [])


if __name__ == "__main__":
    unittest.main()

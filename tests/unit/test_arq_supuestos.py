"""Los supuestos del PRD sobre uso, compatibilidad, rendimiento o accesibilidad: el RFC dice cómo los trata (AQR-08)."""
import unittest

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo
from tests.unit.test_arq_aplicacion import archivos_del_ejemplo, cambiado
from tests.unit.test_arq_funcionamiento import ConErrores, lineas
from tests.unit.test_arq_impacto import impacto_desde_version, lectura, rutas
from tests.unit.test_arq_listas import sin_seccion
from tests.unit.test_arq_llamadas import ENTRADA, ORDEN, RFC, SIN_DECIDIR, en_borrador
from prd_validador.dominio.tipos import Modo

FILA_SUP = next(f for f in leer_ejemplo().split("\n") if f.startswith("| SUP-005 |"))
LINEA_SUP = next(f for f in archivos_del_ejemplo()[RFC].split("\n") if f.startswith("- SUP-005:"))


def con_linea(linea, archivos=None):
    return cambiado(RFC, LINEA_SUP, linea, archivos)


def prd_con(afecta):
    return leer_ejemplo().replace(FILA_SUP, FILA_SUP.replace("| Accesibilidad |", f"| {afecta} |"))


class SupuestosTest(ConErrores):
    def test_cada_supuesto_de_uso_dice_como_se_trata(self):
        for linea in ("", "- El producto sigue SUP-005.", "- Para SUP-005: se sigue lo recomendado.", *(f"- SUP-005: {nada}" for nada in SIN_DECIDIR)):
            with self.subTest(linea):
                self.assert_error(en_borrador(RFC, con_linea(linea)), RFC, "SUP-005")
        for linea in ("- **SUP-005:** se sigue WCAG 2.2 AA.", "* SUP-005 : se sigue WCAG 2.2 AA.", "SUP-005: se sigue."):
            with self.subTest(linea):
                self.assert_valido(en_borrador(RFC, con_linea(linea)))

    def test_vale_para_los_cuatro_datos_y_solo_para_ellos(self):
        archivos = en_borrador(RFC, con_linea(""))
        for afecta in ("Uso esperado", "compatibilidad", "US-001, Rendimiento", "accesibilidad"):
            with self.subTest(afecta):
                self.assert_error(archivos, RFC, "SUP-005", prd=prd_con(afecta))
        for afecta in ("Apetito", "US-001"):
            with self.subTest(afecta):
                self.assert_valido(archivos, prd=prd_con(afecta))

    def test_en_un_comentario_o_un_bloque_de_codigo_no_cuenta(self):
        for linea in (f"<!-- {LINEA_SUP} -->", f"```\n{LINEA_SUP}\n```"):
            with self.subTest(linea):
                self.assert_error(en_borrador(RFC, con_linea(linea)), RFC, "SUP-005")

    def test_fuera_de_supuestos_no_cuenta(self):
        archivos = cambiado(RFC, "## Supuestos", f"{LINEA_SUP}\n\n## Supuestos", con_linea(""))
        self.assert_error(en_borrador(RFC, archivos), RFC, "SUP-005")

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        archivos = con_linea("- SUP-005: [POR ACLARAR: ¿hace falta más?]")
        self.assert_valido(archivos)
        self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))

    def test_una_orden_en_el_prd_no_llega_al_mensaje(self):
        archivos = en_borrador(RFC, con_linea(""))
        (salida,) = self.assert_error(archivos, RFC, "SUP-005", prd=prd_con(f"Accesibilidad, {ORDEN}"))
        self.assertNotIn("Asistente", salida)

    def test_lo_ya_aprobado_sigue_valido_y_entra_en_el_mismo_aviso(self):
        exito, aviso = lineas(sin_seccion("Medición", RFC, con_linea("")))
        self.assertTrue(exito.startswith("OK:"))
        self.assertIn("rfc.md (Medición, SUP-005)", aviso)

    def test_reabierto_explica_que_la_regla_es_nueva(self):
        self.assert_error(en_borrador(RFC, con_linea("")), RFC, "La regla es nueva")

    def test_aprobado_sin_el_si_se_le_pregunta_a_ella(self):
        sin_si = cambiado(ENTRADA, "¿Apruebas la arquitectura completa?", "¿Otra cosa?", con_linea(""))
        self.assert_error(sin_si, RFC, "pregúntaselo a ella")


class ImpactoTest(unittest.TestCase):
    def test_dice_quien_usa_un_supuesto_un_kpi_o_una_lista(self):
        for objetivo, esperado in (("SUP-005", [RFC]), ("KPI-001", [RFC])):
            with self.subTest(objetivo):
                self.assertEqual(rutas(objetivo), esperado)
        self.assertIn("funcionalidades/F-004-ver-estado/ficha.md", rutas("L-001"))
        self.assertIsNone(rutas("SUP-099"))

    def test_un_supuesto_que_cambia_en_el_prd_lleva_al_rfc(self):
        prd = leer_ejemplo().replace("version: 1", "version: 2").rstrip("\n")
        prd += "\n| 2 | 2026-12-22 | Ana Torres | Cambia la accesibilidad | SUP-005 | prd | |\n"
        self.assertEqual([r.as_posix() for r in impacto_desde_version(1, lectura(prd=prd)).rutas], [RFC])


if __name__ == "__main__":
    unittest.main()

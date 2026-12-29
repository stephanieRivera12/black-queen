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


def prd_v2(*nuevas, ids):
    """El PRD del ejemplo con filas nuevas al lado de SUP-005 y su versión 2 en el historial."""
    prd = leer_ejemplo().replace("version: 1", "version: 2").replace(FILA_SUP, "\n".join((FILA_SUP, *nuevas)))
    return f"{prd.rstrip()}\n| 2 | 2026-12-22 | Ana Torres | Cambia lo que se espera | {ids} | prd | |\n"


PRD_CON_SUP_006 = prd_v2(FILA_SUP.replace("SUP-005", "SUP-006").replace("Accesibilidad", "Uso esperado"), ids="SUP-006")


def con_prd_v2():
    return cambiado(ENTRADA, "version_prd: 1", "version_prd: 2")


def rfc_antiguo(archivos=None):
    """El RFC como se aprobaba antes de la regla: sin sus secciones y sin tratar los supuestos."""
    return sin_seccion("Funcionamiento", RFC, sin_seccion("Medición", RFC, con_linea("", archivos)))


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
        exito, aviso = lineas(rfc_antiguo())
        self.assertTrue(exito.startswith("OK:"))
        self.assertIn("rfc.md (Funcionamiento, Medición, SUP-005)", aviso)

    def test_un_rfc_antiguo_que_nombra_un_supuesto_que_no_es_de_uso_sigue_valido(self):
        nombrado = "- SUP-003: el producto asume que un mensaje de WhatsApp alcanza.\n"
        archivos = cambiado(RFC, "## Supuestos\n\n", f"## Supuestos\n\n{nombrado}", rfc_antiguo())
        exito, aviso = lineas(archivos)
        self.assertTrue(exito.startswith("OK:"))
        self.assertIn("SUP-005", aviso)

    def test_uno_que_llega_despues_no_se_tolera_como_anterior_a_la_regla(self):
        aprobado = con_prd_v2()
        for archivos in (aprobado, en_borrador(RFC, aprobado)):
            (salida,) = self.assert_error(archivos, RFC, "SUP-006", prd=PRD_CON_SUP_006)
            self.assertNotIn("La regla es nueva", salida)
            self.assertIn("reábrelo", salida)
        self.assert_valido(con_linea(f"{LINEA_SUP}\n- SUP-006: se calcula con 50 negocios.", con_prd_v2()), prd=PRD_CON_SUP_006)

    def test_el_primero_que_llega_a_un_rfc_que_no_trataba_ninguno_tampoco_se_tolera(self):
        self.assert_valido(con_linea(""), prd=prd_con("Apetito"))
        self.assert_error(con_linea("", con_prd_v2()), RFC, "reábrelo", prd=prd_v2(ids="SUP-005"))

    def test_uno_nuevo_en_una_arquitectura_anterior_solo_avisa(self):
        exito, aviso = lineas(rfc_antiguo(con_prd_v2()), prd=PRD_CON_SUP_006)
        self.assertTrue(exito.startswith("OK:"))
        self.assertIn("SUP-005, SUP-006)", aviso)

    def test_reabierto_explica_que_la_regla_es_nueva(self):
        salida = self.assert_error(en_borrador(RFC, rfc_antiguo()), RFC, "SUP-005")
        self.assertTrue(all("La regla es nueva" in linea for linea in salida), salida)

    def test_aprobado_sin_el_si_se_le_pregunta_a_ella(self):
        sin_si = cambiado(ENTRADA, "¿Apruebas la arquitectura completa?", "¿Otra cosa?", rfc_antiguo())
        salida = self.assert_error(sin_si, RFC, "SUP-005")
        self.assertTrue(all("pregúntaselo a ella" in linea for linea in salida), salida)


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

    def test_lo_nuevo_que_el_rfc_debe_responder_lleva_al_rfc_aunque_nadie_lo_cite(self):
        fila_kpi = next(f for f in leer_ejemplo().split("\n") if f.startswith("| KPI-003 |"))
        con_kpi = prd_v2(ids="KPI-004").replace(fila_kpi, f"{fila_kpi}\n{fila_kpi.replace('KPI-003', 'KPI-004')}")
        fila_nfr = next(f for f in leer_ejemplo().split("\n") if f.startswith("| NFR-006 |"))
        con_nfr = prd_v2(ids="NFR-007").replace(fila_nfr, f"{fila_nfr}\n{fila_nfr.replace('NFR-006', 'NFR-007')}")
        for prd in (PRD_CON_SUP_006, con_kpi, con_nfr):
            with self.subTest(prd[-60:]):
                self.assertEqual([r.as_posix() for r in impacto_desde_version(1, lectura(prd=prd)).rutas], [RFC])

    def test_un_supuesto_que_el_rfc_no_debe_responder_no_lo_reabre(self):
        prd = PRD_CON_SUP_006.replace("| Uso esperado |", "| Apetito |")
        self.assertEqual(impacto_desde_version(1, lectura(prd=prd)).rutas, ())

    def test_sin_rfc_no_se_inventa_un_documento(self):
        archivos = archivos_del_ejemplo()
        del archivos[RFC]
        self.assertEqual(impacto_desde_version(1, lectura(archivos, PRD_CON_SUP_006)).rutas, ())


if __name__ == "__main__":
    unittest.main()

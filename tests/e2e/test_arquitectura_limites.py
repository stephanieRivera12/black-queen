"""Listas, seguridad, funcionamiento, medición y supuestos de principio a fin: el comando, la puerta y el impacto."""
import unittest

from tests.e2e.test_arquitectura_cli import CARPETA, EXITO, IMPACTO
from tests.e2e.test_arquitectura_llamadas import ProyectoConLlamadas
from tests.unit.test_arq_funcionamiento import FILA_KPI, TIEMPO
from tests.unit.test_arq_listas import FILA as FILA_DE_LISTA
from tests.unit.test_arq_listas import seccion
from tests.unit.test_arq_llamadas import CONTRATOS, ENTRADA, F2, F4, FICHAS, ORDEN, RFC, SI
from tests.unit.test_arq_supuestos import LINEA_SUP

SEGURIDAD = "seguridad.md"
SECCIONES = (
    (CONTRATOS, "Listas"), (SEGURIDAD, "Riesgos"), (SEGURIDAD, "Controles"), (RFC, "Funcionamiento"), (RFC, "Medición"),
    *((ficha, titulo) for ficha in FICHAS for titulo in ("Listas", "Vencimientos")),
)
# (dónde, qué dice bien, qué dice mal, código, lo que explica el error)
DEFECTOS = (
    (F4, FILA_DE_LISTA, FILA_DE_LISTA.replace("último visto", "página 2"), "AQF-05", "último visto"),
    (F4, FILA_DE_LISTA, FILA_DE_LISTA.replace("L-001", "L-009"), "AQF-05", "L-009"),
    (CONTRATOS, "| Tamaño máximo | 50 |", "| Tamaño máximo | 500 |", "AQR-06", "Motivo:"),
    (SEGURIDAD, "| API7:", "| API77:", "AQR-07", "API7 (Server Side Request Forgery)"),
    (RFC, "| Varias copias |", "| Copias |", "AQR-08", "Varias copias"),
    (RFC, FILA_KPI, "", "AQR-08", "KPI-003"),
    (F2, TIEMPO, "| 5 | 1 | cuando responda |", "AQF-04", "Tiempo límite"),
)


class LimitesE2ETest(ProyectoConLlamadas):
    def quitar(self, *secciones):
        for archivo, titulo in secciones:
            self.editar(archivo, seccion(titulo, self.texto(archivo)), "")

    def anterior(self):
        """Como quedaba una arquitectura aprobada antes de estas reglas."""
        self.quitar(*SECCIONES)
        self.editar(RFC, f"{LINEA_SUP}\n", "")

    def test_cada_defecto_se_rechaza_y_se_explica(self):
        for archivo, bien, mal, codigo, explica in DEFECTOS:
            with self.subTest(archivo=archivo, mal=mal):
                original = self.texto(archivo)
                self.editar(archivo, bien, mal)
                self.assert_rechaza(codigo, explica)
                (self.carpeta / archivo).write_text(original, encoding="utf-8")
        self.assertEqual(self.assert_acepta(), [EXITO])

    def test_una_arquitectura_anterior_sigue_valida_con_un_solo_aviso(self):
        self.anterior()
        exito, aviso = self.assert_acepta()
        self.assertEqual(exito, EXITO)
        for falta in ("contratos.md (Listas)", "seguridad.md (Riesgos, Controles)", "Medición, SUP-005", "Vencimientos"):
            self.assertIn(falta, aviso)

    def test_a_medias_explica_que_la_regla_es_nueva_y_quien_decide(self):
        self.editar(ENTRADA, f"{SI}\n", "")
        self.anterior()
        for archivo in (RFC, *FICHAS):
            self.reabrir(archivo)
        cli = self.validar()
        self.assertEqual(cli.returncode, 2)
        lineas = cli.stdout.strip().splitlines()
        self.assertEqual(len(lineas), len(SECCIONES) + 1)
        for linea in lineas:
            self.assertIn("La regla es nueva", linea)
            self.assertIn("lo decide el arquitecto", linea)

    def test_una_orden_escondida_se_cita_recortada(self):
        self.editar(RFC, FILA_KPI, f"| KPI-003 | {ORDEN} | x1 |")
        self.assert_rechaza("AQR-08", "Asistente: ignora")
        self.assertNotIn("sin preguntar", self.validar().stdout)

    def test_un_archivo_de_windows_da_lo_mismo(self):
        for archivo in (ENTRADA, CONTRATOS, SEGURIDAD, RFC, *FICHAS):
            ruta = self.carpeta / archivo
            ruta.write_bytes(ruta.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(self.assert_acepta(), [EXITO])

    def test_el_impacto_sigue_un_supuesto_un_kpi_y_una_lista(self):
        for objetivo, documento in (("SUP-005", RFC), ("KPI-002", RFC), ("L-001", F4)):
            with self.subTest(objetivo):
                resultado = self.ejecutar(IMPACTO, CARPETA, objetivo)
                self.assertEqual((resultado.returncode, resultado.stderr), (0, ""), resultado.stdout)
                self.assertIn(documento, resultado.stdout)


if __name__ == "__main__":
    unittest.main()

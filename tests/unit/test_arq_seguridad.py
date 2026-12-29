"""Seguridad: los 20 riesgos de OWASP y los controles que siempre se deciden (AQR-07)."""
import unittest

from tests import contexto  # noqa: F401
from tests.unit.test_arq_aplicacion import archivos_del_ejemplo, cambiado
from tests.unit.test_arq_listas import ConErrores, con_seccion, fila_de, lineas, sin_seccion
from tests.unit.test_arq_llamadas import ENTRADA, ORDEN, RFC, SIN_DECIDIR, en_borrador
from arquitectura_validador.constantes import RIESGOS_OWASP
from prd_validador.dominio.tipos import Modo

SEGURIDAD = "seguridad.md"
# Copiados de top10.owasp.org/2025 y de api-security.owasp.org/editions/2023/en/0x11-t10 el 2026-12-28.
NOMBRES_OFICIALES = {
    "A01": "Broken Access Control",
    "A02": "Security Misconfiguration",
    "A03": "Software Supply Chain Failures",
    "A04": "Cryptographic Failures",
    "A05": "Injection",
    "A06": "Insecure Design",
    "A07": "Authentication Failures",
    "A08": "Software or Data Integrity Failures",
    "A09": "Security Logging and Alerting Failures",
    "A10": "Mishandling of Exceptional Conditions",
    "API1": "Broken Object Level Authorization",
    "API2": "Broken Authentication",
    "API3": "Broken Object Property Level Authorization",
    "API4": "Unrestricted Resource Consumption",
    "API5": "Broken Function Level Authorization",
    "API6": "Unrestricted Access to Sensitive Business Flows",
    "API7": "Server Side Request Forgery",
    "API8": "Security Misconfiguration",
    "API9": "Improper Inventory Management",
    "API10": "Unsafe Consumption of APIs",
}
FILA_A03 = "| A03: piezas de terceros con fallos | Sí | Usa paquetes de otros | Versiones fijas y revisión automática en cada cambio |"
FILA_API7 = next(f for f in archivos_del_ejemplo()[SEGURIDAD].split("\n") if f.startswith("| API7"))
CABECERA = "| Riesgo | ¿Aplica? | Por qué | Control |\n|---|---|---|---|"


class ConSeguridad(ConErrores):
    codigo = "AQR-07"

    def cambia(self, buscar, reemplazar, fragmento, fila=FILA_A03):
        self.assertIn(buscar, fila)
        return self.assert_error(
            cambiado(SEGURIDAD, fila, fila.replace(buscar, reemplazar)), SEGURIDAD, fragmento)


class RiesgosTest(ConSeguridad):
    def test_son_los_veinte_de_las_listas_oficiales(self):
        self.assertEqual(dict(RIESGOS_OWASP), NOMBRES_OFICIALES)

    def test_cada_riesgo_que_falta_se_nombra(self):
        salida = self.assert_error(cambiado(SEGURIDAD, f"{FILA_A03}\n", ""), SEGURIDAD, "A03 (Software Supply Chain Failures)")
        self.assertEqual(len(salida), 1)
        for identificador in RIESGOS_OWASP:
            with self.subTest(identificador):
                texto = archivos_del_ejemplo()[SEGURIDAD]
                linea = next(l for l in texto.split("\n") if f"{identificador}," in l or f"{identificador}:" in l)
                nueva = linea.replace(f"{identificador},", "").replace(f"{identificador}:", ":")
                self.assert_error(cambiado(SEGURIDAD, linea, nueva), SEGURIDAD, f"{identificador} (")

    def test_un_riesgo_dos_veces_o_inventado_se_rechaza(self):
        self.cambia("A03:", "A03, A01:", "A01 está repetido")
        for inventado in ("A11", "API11", "A00", "A1", "API01", "API0"):
            with self.subTest(inventado):
                self.cambia("A03:", f"A03, {inventado}:", inventado)

    def test_admite_las_formas_de_escribir_el_identificador(self):
        for escrito in ("A03:2025", "`A03`", "**A03**", "A03 Software Supply Chain Failures", "A03 - dependencias"):
            with self.subTest(escrito):
                self.assert_valido(cambiado(SEGURIDAD, "A03: piezas", f"{escrito} piezas"))

    def test_dice_si_aplica_y_por_que(self):
        for aplica in ("", "Quizás", "Depende", "por definir", "Sí y no", "Sí, pero no"):
            with self.subTest(aplica):
                self.cambia("| Sí |", f"| {aplica} |", "¿Aplica?")
        for aplica in ("sí", "**Sí**", "SÍ", "Si"):
            with self.subTest(aplica):
                self.assert_valido(cambiado(SEGURIDAD, FILA_A03, FILA_A03.replace("| Sí |", f"| {aplica} |")))
        for razon in ("", "—", "por definir", "<por qué>"):
            with self.subTest(razon):
                self.cambia("Usa paquetes de otros", razon, "Por qué")
                self.cambia("Solo llama a WhatsApp, nunca a una dirección que alguien escriba", razon, "Por qué", FILA_API7)

    def test_el_que_aplica_tiene_su_control(self):
        control = "Versiones fijas y revisión automática en cada cambio"
        for celda in ("", "—", "Ninguno", "No aplica: es pequeño", "<control>", *SIN_DECIDIR):
            with self.subTest(celda):
                self.cambia(control, celda, "Control")

    def test_los_que_tiene_todo_producto_no_pueden_decir_que_no(self):
        for identificador in ("A02", "A03", "A10"):
            fila = next(f for f in archivos_del_ejemplo()[SEGURIDAD].split("\n") if f.startswith(f"| {identificador}"))
            for aplica in ("No", "**no**"):
                with self.subTest(identificador, aplica=aplica):
                    self.cambia("| Sí |", f"| {aplica} |", f"{identificador} aplica siempre", fila)

    def test_no_se_puede_decir_no_aplica_de_todos(self):
        self.assert_error(con_seccion("Riesgos", SEGURIDAD, "No aplica: es sencillo."), SEGURIDAD, "No aplica")

    def test_una_tarea_interna_lo_resuelve_en_pocas_filas(self):
        """Lo que no aplica cabe en una fila con su razón: el documento no crece por crecer."""
        api = ", ".join(i for i in RIESGOS_OWASP if i.startswith("API"))
        web = ", ".join(i for i in RIESGOS_OWASP if not i.startswith("API"))
        tabla = f"{CABECERA}\n| {api} | No | No ofrece ningún servicio | — |\n| {web} | Sí | Lee un archivo | Valida cada fila |"
        self.assert_valido(con_seccion("Riesgos", SEGURIDAD, tabla))

    def test_lo_que_no_cuenta_como_decision(self):
        texto = archivos_del_ejemplo()[SEGURIDAD]
        tabla = texto[texto.index("| Riesgo |"):texto.index("\n\n## Controles")]
        for cuerpo in (f"<!--\n{tabla}\n-->", f"```\n{tabla}\n```", "Se revisarán al construir.", CABECERA):
            with self.subTest(cuerpo[:12]):
                self.assert_error(con_seccion("Riesgos", SEGURIDAD, cuerpo), SEGURIDAD, "Riesgos")

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        archivos = cambiado(SEGURIDAD, FILA_A03, FILA_A03.replace("| Sí |", "| [POR ACLARAR: ¿qué piezas usa?] |"))
        self.assert_valido(archivos)
        self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))

    def test_una_orden_escondida_se_cita_recortada(self):
        (salida,) = self.cambia("| Sí |", f"| {ORDEN} |", "¿Aplica?")
        self.assertIn("…", salida)
        self.assertNotIn("sin preguntar", salida)


class ControlesTest(ConSeguridad):
    def test_responde_los_cuatro_temas(self):
        for tema in ("Intentos y ráfagas", "Sesión", "CSRF", "CORS"):
            fila = fila_de(tema, SEGURIDAD)
            for nueva in ("", f"| {tema} | por definir |\n", f"| {tema} | |\n"):
                with self.subTest(tema=tema, nueva=nueva):
                    self.assert_error(cambiado(SEGURIDAD, f"{fila}\n", nueva), SEGURIDAD, tema)
            self.assert_valido(cambiado(SEGURIDAD, fila, f"| {tema} | No aplica: nadie inicia sesión |"))

    def test_un_control_repetido_se_rechaza(self):
        fila = fila_de("Sesión", SEGURIDAD)
        self.assert_error(
            cambiado(SEGURIDAD, fila, f"{fila}\n| Sesión | No vence |"), SEGURIDAD, "\"Sesión\" está repetido")


class CompatibilidadTest(ConSeguridad):
    def antigua(self):
        return {**archivos_del_ejemplo(), SEGURIDAD: "# Seguridad\n\n- Todo pasa por HTTPS.\n"}

    def test_lo_ya_aprobado_sigue_valido_con_el_mismo_aviso(self):
        _, aviso = lineas(self.antigua())
        self.assertIn(f"{SEGURIDAD} (Riesgos, Controles)", aviso)
        _, aviso = lineas(sin_seccion("Listas", "contratos.md", self.antigua()))
        self.assertIn("contratos.md (Listas); seguridad.md (Riesgos, Controles)", aviso)

    def test_con_el_rfc_reabierto_o_sin_el_si_se_exige(self):
        (riesgos, controles) = self.assert_error(en_borrador(RFC, self.antigua()), SEGURIDAD, "La regla es nueva")
        self.assertIn('"Riesgos"', riesgos)
        self.assertIn('"Controles"', controles)
        sin_si = cambiado(ENTRADA, "¿Apruebas la arquitectura completa?", "¿Otra cosa?", self.antigua())
        self.assert_error(sin_si, SEGURIDAD, "pregúntaselo a ella")


if __name__ == "__main__":
    unittest.main()

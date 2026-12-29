"""Funcionamiento y medición en el RFC (AQR-08), tiempo límite de cada servicio (AQF-04) y vencimientos (AQF-05)."""
import unittest

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo
from tests.unit.test_arq_aplicacion import F1, ProyectoEnMemoria, LectorEnMemoria, archivos_del_ejemplo, cambiado
from tests.unit.test_arq_listas import ConErrores as ConErroresDeLista
from tests.unit.test_arq_listas import con_seccion, fila_de, sin_seccion
from tests.unit.test_arq_llamadas import ENTRADA, F2, F4, F5, FICHAS, ORDEN, RFC, SIN_DECIDIR, en_borrador
from arquitectura_validador.aplicacion.informe import formatear_arq
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.aplicacion.validar import validar_arquitectura
from arquitectura_validador.dominio.tipos import FaseArquitectura
from prd_validador.dominio.tipos import Modo

FILA_KPI = "| KPI-003 | fuera | El PRD lo mide con una encuesta: el producto no sabe cuánto tiempo dedica el negocio a cobrar |"
FILA_KPI_PRD = next(f for f in leer_ejemplo().split("\n") if f.startswith("| KPI-003 |"))
TIEMPO = "| 5 | 1 | 10 segundos |"


def lineas(archivos, prd=None, modo=Modo.NORMAL, fase=FaseArquitectura.COMPLETA):
    lectura = LecturaArq(LectorEnMemoria(archivos), ProyectoEnMemoria(prd))
    return formatear_arq(validar_arquitectura(lectura, fase, modo))


def sin_tiempo_limite(archivos=None):
    """La tabla de servicios como era antes de esta regla."""
    archivos = cambiado(F2, "| Reintentos | Tiempo límite |\n|---|---|---|---|---|---|", "| Reintentos |\n|---|---|---|---|---|", archivos)
    return cambiado(F2, TIEMPO, "| 5 | 1 |", archivos)


class ConErrores(ConErroresDeLista):
    codigo = "AQR-08"

    def assert_error(self, archivos, archivo, fragmento, codigo=None, **opciones):
        salida = lineas(archivos, **opciones)
        self.assertEqual([l for l in salida if not l.startswith(f"{archivo}: {codigo or self.codigo} ")], [])
        self.assertTrue(any(fragmento in linea for linea in salida), salida)
        return salida

    def assert_valido(self, archivos, **opciones):
        salida = lineas(archivos, **opciones)
        self.assertEqual((salida[0][:3], len(salida)), ("OK:", 1), salida)


class FuncionamientoTest(ConErrores):
    def test_dice_que_va_en_segundo_plano_y_que_pasa_con_varias_copias(self):
        for tema in ("Segundo plano", "Varias copias"):
            fila = fila_de(tema, RFC)
            for nueva in ("", f"| {tema} | por definir |\n", f"| {tema} | cuando convenga |\n", f"| {tema} | |\n"):
                with self.subTest(tema=tema, nueva=nueva):
                    self.assert_error(cambiado(RFC, f"{fila}\n", nueva), RFC, tema)
            self.assert_valido(cambiado(RFC, fila, f"| {tema} | No se usa: todo responde en el momento |"))

    def test_un_tema_repetido_se_rechaza(self):
        fila = fila_de("Varias copias", RFC)
        self.assert_error(cambiado(RFC, fila, f"{fila}\n| Varias copias | Solo una |"), RFC, "\"Varias copias\" está repetido")

    def test_una_seccion_sin_su_tabla_no_decide(self):
        self.assert_error(con_seccion("Funcionamiento", RFC, "Será rápido."), RFC, "Funcionamiento")

    def test_todo_el_apartado_puede_no_aplicar(self):
        self.assert_valido(con_seccion("Funcionamiento", RFC, "No aplica: es una página sin servidor."))


class MedicionTest(ConErrores):
    def cambia(self, buscar, reemplazar, fragmento):
        self.assertIn(buscar, FILA_KPI)
        return self.assert_error(cambiado(RFC, FILA_KPI, FILA_KPI.replace(buscar, reemplazar)), RFC, fragmento)

    def test_cada_kpi_del_prd_tiene_su_fila(self):
        self.assert_error(cambiado(RFC, f"{FILA_KPI}\n", ""), RFC, "KPI-003")
        prd = leer_ejemplo().replace(FILA_KPI_PRD, f"{FILA_KPI_PRD}\n{FILA_KPI_PRD.replace('KPI-003', 'KPI-004')}")
        self.assert_error(archivos_del_ejemplo(), RFC, "KPI-004", prd=prd)

    def test_un_kpi_que_el_prd_no_tiene_o_repetido_se_rechaza(self):
        self.assert_error(cambiado(RFC, FILA_KPI, f"{FILA_KPI}\n{FILA_KPI.replace('KPI-003', 'KPI-009')}"), RFC, "KPI-009")
        self.assert_error(cambiado(RFC, FILA_KPI, f"{FILA_KPI}\n{FILA_KPI}"), RFC, "KPI-003 está repetido")

    def test_dice_donde_se_mide(self):
        for donde in ("", "en la web", "por definir", "producto y fuera"):
            with self.subTest(donde):
                self.cambia("| fuera |", f"| {donde} |", "producto")
        self.assert_valido(cambiado(RFC, FILA_KPI, FILA_KPI.replace("| KPI-003 | fuera |", "| **KPI-003** | `Fuera` |")))

    def test_dice_que_se_registra_o_por_que_fuera(self):
        for detalle in SIN_DECIDIR:
            with self.subTest(detalle):
                self.assert_error(cambiado(RFC, FILA_KPI, f"| KPI-003 | fuera | {detalle} |"), RFC, "Qué se registra o por qué")

    def test_no_aplica_solo_sin_ningun_kpi(self):
        self.assert_error(con_seccion("Medición", RFC, "No aplica: es sencillo."), RFC, "No aplica")
        self.assert_sin_medicion_que_exigir(con_seccion("Medición", RFC, "No aplica: es un pedido sin KPI."))

    def test_un_pedido_sin_prd_puede_medir_lo_suyo(self):
        self.assert_sin_medicion_que_exigir(archivos_del_ejemplo())

    def assert_sin_medicion_que_exigir(self, archivos):
        archivos[ENTRADA] = (
            "---\ntipo: spec\nux: docs/ux/taller\nproyecto: nuevo\nfecha: 2026-12-22\n---\n\n"
            "## Pedido\n- T-001 — Programar\n"
        )
        self.assertFalse([l for l in lineas(archivos) if "AQR-08" in l])

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        archivos = cambiado(RFC, FILA_KPI, "| KPI-003 | [POR ACLARAR: ¿se puede registrar?] | |")
        self.assert_valido(archivos)
        self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))

    def test_una_orden_escondida_se_cita_recortada(self):
        (salida,) = self.cambia("| fuera |", f"| {ORDEN} |", "Dónde se mide")
        self.assertNotIn("sin preguntar", salida)


class TiempoLimiteTest(ConErrores):
    codigo = "AQF-04"

    def test_cada_servicio_tiene_un_tiempo_con_unidad(self):
        for tiempo in ("", "—", "10", "0 segundos", "poco", "por definir", "sin límite", "10 siglos"):
            with self.subTest(tiempo):
                self.assert_error(cambiado(F2, TIEMPO, f"| 5 | 1 | {tiempo} |"), F2, "Tiempo límite")
        for tiempo in ("10 s", "**10 segundos**", "2 min", "1,5 s", "30 segundos.", "500 ms", "800 milisegundos"):
            with self.subTest(tiempo):
                self.assert_valido(cambiado(F2, TIEMPO, f"| 5 | 1 | {tiempo} |"))

    def test_la_tabla_anterior_explica_que_la_regla_es_nueva(self):
        for archivos in (sin_tiempo_limite(), en_borrador(F2, sin_tiempo_limite())):
            (salida,) = self.assert_error(archivos, F2, "La regla es nueva")
            self.assertIn("Tiempo límite", salida)

    def test_en_una_ficha_aprobada_antes_la_tabla_anterior_sigue_valida(self):
        exito, aviso = lineas(sin_tiempo_limite(sin_seccion("Vencimientos", F2)))
        self.assertTrue(exito.startswith("OK:"))
        self.assertIn("F-002 (Vencimientos)", aviso)

    def test_la_tabla_anterior_se_sigue_revisando(self):
        archivos = cambiado(F2, "| 5 | 1 |", "| 5 | 9 |", sin_tiempo_limite(sin_seccion("Vencimientos", F2)))
        self.assertTrue(any("AQF-04" in l and "Reintentos" in l for l in lineas(archivos)))


class VencimientosTest(ConErrores):
    codigo = "AQF-05"

    def test_cada_ficha_los_dice_o_da_su_razon(self):
        for cuerpo in ("No aplica", "No aplica: por definir", "Nada vence.", "| Qué vence | Cuándo |\n|---|---|\n| x | y |"):
            with self.subTest(cuerpo):
                self.assert_error(con_seccion("Vencimientos", F4, cuerpo), F4, "Vencimientos")

    def test_dice_cuando_y_que_pasa(self):
        fila = "| Un recordatorio en Enviando | A los cinco minutos | Pasa a fallido y no se reintenta |"
        for columna, celda in (("Qué vence", "Un recordatorio en Enviando"), ("Cuándo", "A los cinco minutos"),
                               ("Qué pasa", "Pasa a fallido y no se reintenta")):
            for nueva in ("", "por definir", "<x>"):
                with self.subTest(columna=columna, nueva=nueva):
                    self.assert_error(cambiado(F2, fila, fila.replace(celda, nueva)), F2, columna)

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        fila = "| Un recordatorio en Enviando | A los cinco minutos | Pasa a fallido y no se reintenta |"
        archivos = cambiado(F2, fila, "| Un recordatorio en Enviando | [POR ACLARAR: ¿cuánto se espera?] | |")
        self.assert_valido(archivos)
        self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))


class CompatibilidadTest(ConErrores):
    def anterior(self):
        archivos = archivos_del_ejemplo()
        for titulo in ("Funcionamiento", "Medición"):
            archivos = sin_seccion(titulo, RFC, archivos)
        for ficha in FICHAS:
            archivos = sin_seccion("Vencimientos", ficha, archivos)
        return sin_tiempo_limite(archivos)

    def test_lo_ya_aprobado_sigue_valido_con_un_solo_aviso(self):
        exito, aviso = lineas(self.anterior())
        self.assertTrue(exito.startswith("OK:"))
        self.assertIn("rfc.md (Funcionamiento, Medición)", aviso)
        self.assertIn("F-005 (Vencimientos)", aviso)

    def test_reabierto_o_sin_el_si_se_exige(self):
        salida = lineas(en_borrador(RFC, self.anterior()))
        self.assertEqual(len([l for l in salida if l.startswith(f"{RFC}: AQR-08") and "La regla es nueva" in l]), 2, salida)
        sin_si = cambiado(ENTRADA, "¿Apruebas la arquitectura completa?", "¿Otra cosa?", sin_seccion("Vencimientos", F5))
        self.assert_error(sin_si, F5, "pregúntaselo a ella", codigo="AQF-05")

    def test_un_rfc_vacio_se_informa_una_sola_vez(self):
        errores = [l for l in lineas({**archivos_del_ejemplo(), RFC: ""}) if l.startswith(f"{RFC}: AQR-08")]
        self.assertEqual(errores, [])

    def test_en_la_fase_general_no_se_miran_las_fichas(self):
        archivos = en_borrador(F1, sin_seccion("Vencimientos", F1))
        self.assert_valido(archivos, fase=FaseArquitectura.GENERAL)


if __name__ == "__main__":
    unittest.main()

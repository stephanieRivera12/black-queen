"""Cuánto cuesta cada pieza y a partir de qué gasto se avisa (AQR-11)."""
import unittest

from tests import contexto  # noqa: F401
from tests.unit.test_arq_aplicacion import cambiado
from tests.unit.test_arq_funcionamiento import ConErrores as ConErroresDelRfc
from tests.unit.test_arq_funcionamiento import lineas
from tests.unit.test_arq_listas import con_seccion, fila_de
from tests.unit.test_arq_llamadas import ORDEN, RFC, SIN_DECIDIR
from prd_validador.dominio.tipos import Modo

FILA = fila_de("Proceso web", RFC)
FUENTE = "[Render](https://render.com/pricing), 2026-12-29"
AVISO = "Aviso de gasto: 55 USD al mes, a Ana Torres por correo. Al recibirlo, revisa qué pieza subió antes de llegar a los 60."


def con_fila(pieza="Proceso web", inicio="7 USD", crecer="25 USD", fuente=FUENTE):
    return cambiado(RFC, FILA, f"| {pieza} | {inicio} | {crecer} | {fuente} |")


class ConErrores(ConErroresDelRfc):
    codigo = "AQR-11"


class CostosTest(ConErrores):
    def test_cada_costo_es_un_numero_con_su_moneda_o_sin_confirmar(self):
        for costo in ("", "7", "$7", "barato", "por definir", "unos 7 USD", "7 usd", "-7 USD", "7 USD o más", "5-7 USD"):
            with self.subTest(costo):
                self.assertIn("0 USD", self.assert_error(con_fila(inicio=costo), RFC, "Al inicio")[0])
                self.assert_error(con_fila(crecer=costo), RFC, "Al crecer")
        for costo in ("7 USD", "0 USD", "28.000 COP", "1.250,50 EUR", "**7 USD**", "sin confirmar", "Sin confirmar"):
            with self.subTest(costo):
                self.assert_valido(con_fila(inicio=costo))

    def test_un_precio_lleva_enlace_y_fecha(self):
        for fuente in ("", "Render", "Render, 2026-12-29", "[Render](https://render.com/pricing)", "https://render.com/2026-12-29",
                       "[Render](https://render.com/pricing), 2026-02-30",
                       "http://render.com/pricing, 2026-12-29"):
            with self.subTest(fuente):
                self.assert_error(con_fila(fuente=fuente), RFC, "Fuente")
                self.assert_error(con_fila(inicio="sin confirmar", fuente=fuente), RFC, "Fuente")

    def test_sin_ningun_precio_basta_decir_donde_mirarlo(self):
        self.assert_valido(con_fila(inicio="sin confirmar", crecer="sin confirmar", fuente="Página de precios de Render"))
        for nada in ("", "por definir", "—"):
            with self.subTest(nada):
                self.assert_error(con_fila(inicio="sin confirmar", crecer="sin confirmar", fuente=nada), RFC, "Fuente")

    def test_cada_fila_nombra_su_pieza(self):
        for nada in SIN_DECIDIR:
            with self.subTest(nada):
                self.assert_error(con_fila(pieza=nada), RFC, "Pieza")

    def test_dice_desde_que_gasto_se_avisa_y_a_quien(self):
        for aviso in ("", "Se avisa si sube mucho.", f"<!-- {AVISO} -->"):
            with self.subTest(aviso):
                self.assert_error(cambiado(RFC, AVISO, aviso), RFC, "no dice desde qué gasto")
        for aviso in ("Aviso de gasto: por definir", "Aviso de gasto 50 USD al mes, a Ana", "Aviso de gasto: 50 USD al mes, Ana", "Aviso de gasto: 50 al mes, a Ana",
                      "Aviso de gasto: 50 USD al mes", "Aviso de gasto: 50 USD al mes, a", "Aviso de gasto: 50 USD al mes, a por definir"):
            with self.subTest(aviso):
                (salida,) = self.assert_error(cambiado(RFC, AVISO, aviso), RFC, "está mal escrito")
                self.assertIn("Aviso de gasto: 50 USD al mes, a <quién>", salida)
                self.assertNotIn("no dice desde", salida)
        for aviso in ("- **Aviso de gasto:** desde 50 USD al mes, a Ana", "Aviso de gasto: 200.000 COP al mes, a quien lo mantiene",
                      "Aviso de gasto: 50 USD al mes, al equipo", "Aviso de gasto: 50 USD al mes, para Ana"):
            with self.subTest(aviso):
                self.assert_valido(cambiado(RFC, AVISO, aviso))
        fuera = cambiado(RFC, "## Decisiones\n", f"## Decisiones\n\n{AVISO}\n", cambiado(RFC, AVISO, ""))
        self.assert_error(fuera, RFC, "Aviso de gasto")

    def test_un_producto_sin_gasto_lo_dice_con_su_razon(self):
        self.assert_valido(con_seccion("Costos", RFC, "No aplica: corre en su computador y no usa nada de pago."))
        for cuerpo in ("No aplica", "Cuesta poco.", "| Pieza | Costo |\n|---|---|\n| Web | 7 USD |"):
            with self.subTest(cuerpo):
                self.assert_error(con_seccion("Costos", RFC, cuerpo), RFC, "Costos")

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        for archivos in (con_fila(inicio="[POR ACLARAR: ¿qué plan?]", fuente=""),
                         cambiado(RFC, AVISO, "Aviso de gasto: [POR ACLARAR: ¿desde cuánto?]")):
            self.assert_valido(archivos)
            self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))

    def test_una_orden_escondida_se_cita_recortada(self):
        (salida,) = self.assert_error(con_fila(inicio=ORDEN), RFC, "Asistente: ignora")
        self.assertNotIn("sin preguntar", salida)


if __name__ == "__main__":
    unittest.main()

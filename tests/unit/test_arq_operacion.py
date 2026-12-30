"""Qué se hace cuando algo falla (AQR-10)."""
import unittest

from tests import contexto  # noqa: F401
from tests.unit.test_arq_aplicacion import cambiado
from tests.unit.test_arq_funcionamiento import ConErrores as ConErroresDelRfc
from tests.unit.test_arq_funcionamiento import lineas
from tests.unit.test_arq_listas import con_seccion, fila_de
from tests.unit.test_arq_llamadas import ORDEN, RFC
from prd_validador.dominio.tipos import Modo

# Tema: sus etiquetas, con una respuesta que vale.
TEMAS = {
    "Recuperación": (("Caído", "8 horas"), ("Pérdida", "1 hora"), ("Copias", "cada 10 minutos")),
    "Versión mala": (("Señal", "fallan los pagos"), ("Vuelta", "se publica la anterior"), ("Datos", "no cambian")),
    "Avisos": (("Recibe", "Ana Torres"), ("Hace", "reinicia el envío")),
    "Incidente": (("Cortar", "la clave filtrada"), ("Decide", "Ana Torres"), ("Avisar", "a los negocios")),
}


def con_regla(tema, regla):
    return cambiado(RFC, fila_de(tema, RFC), f"| {tema} | {regla} |")


def recuperacion(caido="8 horas", perdida="1 hora", copias="cada 10 minutos"):
    return con_regla("Recuperación", f"Caído: {caido}. Pérdida: {perdida}. Copias: {copias}.")


class ConErrores(ConErroresDelRfc):
    codigo = "AQR-10"


class TemasTest(ConErrores):
    def test_responde_los_cuatro_temas_una_sola_vez(self):
        for tema in TEMAS:
            fila = fila_de(tema, RFC)
            for nueva in ("", f"| {tema} | por definir |\n", f"| {tema} | |\n"):
                with self.subTest(tema=tema, nueva=nueva):
                    self.assert_error(cambiado(RFC, f"{fila}\n", nueva), RFC, tema)
            self.assert_error(cambiado(RFC, fila, f"{fila}\n{fila}"), RFC, f"\"{tema}\" está repetido")

    def test_cada_tema_lleva_todas_sus_etiquetas(self):
        for tema, respuestas in TEMAS.items():
            completa = ". ".join(f"{etiqueta}: {valor}" for etiqueta, valor in respuestas)
            self.assert_valido(con_regla(tema, completa))
            self.assert_valido(con_regla(tema, completa.replace(respuestas[0][0], f"**{respuestas[0][0].upper()}**")))
            for etiqueta, valor in respuestas:
                for mala in (completa.replace(f"{etiqueta}:", "Además"), completa.replace(valor, ""),
                             completa.replace(valor, "por definir"), completa.replace(valor, "<x>")):
                    with self.subTest(tema=tema, mala=mala):
                        self.assert_error(con_regla(tema, mala), RFC, f"\"{etiqueta}:\"")

    def test_un_tema_que_no_aplica_da_su_razon_salvo_la_recuperacion(self):
        for tema in ("Versión mala", "Avisos", "Incidente"):
            with self.subTest(tema):
                self.assert_valido(con_regla(tema, "No aplica: es un programa que corre en su computador"))
        self.assert_error(con_regla("Recuperación", "No aplica: no se dañará"), RFC, "\"Caído:\"")

    def test_cada_tema_dice_de_donde_sale_lo_suyo(self):
        """Los plazos solo se nombran en Recuperación y quién recibe solo en Avisos."""
        propio = {"Recuperación": "cuánto puede estar caído", "Avisos": "quién recibe el aviso",
                  "Versión mala": "Vuelta: <cómo se repone la anterior>", "Incidente": "Cortar: <qué se cierra primero>"}
        for tema in TEMAS:
            (salida,) = self.assert_error(cambiado(RFC, f"{fila_de(tema, RFC)}\n", ""), RFC, propio[tema])
            for otro, frase in propio.items():
                with self.subTest(tema=tema, frase=frase):
                    self.assertEqual(frase in salida, otro == tema)
            self.assertEqual("[POR ACLARAR: <qué falta>]" in salida, tema in ("Recuperación", "Avisos"))

    def test_todo_el_apartado_puede_no_aplicar(self):
        self.assert_valido(con_seccion("Operación", RFC, "No aplica: corre solo en su computador, sin datos de nadie más."))
        self.assert_error(con_seccion("Operación", RFC, "No aplica"), RFC, "Operación")

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        archivos = con_regla("Avisos", "[POR ACLARAR: ¿quién los recibe?]")
        self.assert_valido(archivos)
        self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))


class AvisosTest(ConErrores):
    def test_cada_aviso_tiene_quien_lo_recibe_y_que_hace(self):
        uno = "Envío detenido. Recibe: Ana. Hace: lo reinicia"
        self.assert_valido(con_regla("Avisos", f"{uno}. Base llena. Recibe: Luis. Hace: amplía el plan"))
        for otro in ("Base llena. Recibe: Luis", "Base llena. Hace: amplía el plan"):
            with self.subTest(otro):
                self.assert_error(con_regla("Avisos", f"{uno}. {otro}"), RFC, "2 \"Recibe:\"" if "Recibe" in otro else "2 \"Hace:\"")


class RecuperacionTest(ConErrores):
    def test_las_dos_metas_llevan_numero_y_unidad(self):
        for tiempo in ("poco", "8", "unas horas", "0 horas", "8 siglos", "1.000 horas", "4-8 horas"):
            with self.subTest(tiempo):
                self.assert_error(recuperacion(caido=tiempo), RFC, "\"Caído:\"")
        for tiempo in ("poco", "1", "nada", "1 siglo", "ninguna"):
            with self.subTest(tiempo):
                self.assertIn("0 minutos", self.assert_error(recuperacion(perdida=tiempo), RFC, "\"Pérdida:\"")[0])
        for tiempo in ("hasta 8 horas", "30 min", "1,5 h", "2 días", "**8 horas** como mucho", "1 semana", "2 semanas",
                       "máximo 8 horas", "Como mucho 8 horas", "como máximo 8 horas", "máximo de 8 horas"):
            with self.subTest(tiempo):
                self.assert_valido(recuperacion(caido=tiempo))

    def test_las_copias_dicen_cada_cuanto_o_por_que_no_hacen_falta(self):
        for copias in ("diarias", "10 minutos", "cada noche", "cada 0 minutos", "No aplica: por definir", "no continua",
                       "cada hora y media", "cada 1 hora y 30 minutos", "cada día hábil", "cada 2 horas o 3", "continuas no hay",
                       "continua, cada 24 horas", "continua. Cada noche", "continua, diaria", "continua, una copia semanal"):
            with self.subTest(copias):
                (salida,) = self.assert_error(recuperacion(perdida="2 días", copias=copias), RFC, "\"Copias:\"")
                for forma in ("cada 24 horas", "continua", "No aplica: <razón>"):
                    self.assertIn(forma, salida)
        self.assert_error(recuperacion(copias="no aplica"), RFC, "no dice \"Copias:\"")
        self.assert_valido(recuperacion(perdida="0 minutos", copias="No aplica: no guarda datos"))

    def test_las_copias_alcanzan_para_la_perdida_que_se_acepta(self):
        for perdida, copias in (("1 hora", "cada 60 minutos"), ("1 día", "cada 24 horas"), ("66 min", "cada 1,1 h"),
                                ("1 hora", "cada hora"), ("1 día", "cada día"), ("7 días", "cada semana"), ("1 semana", "cada 7 días"),
                                ("0 minutos", "continua"), ("0 minutos", "Continuas, en otro servidor"),
                                ("0 minutos", "continua, en dos sitios"), ("1 hora", "cada 10 minutos, porque la base lo permite"),
                                ("1 hora", "cada hora. Se prueban cada mes"), ("14 días", "cada 2 semanas")):
            with self.subTest(perdida):
                self.assert_valido(recuperacion(perdida=perdida, copias=copias))
        for perdida, copias in (("1 hora", "cada 24 horas"), ("59 minutos", "cada 1 hora"), ("0 minutos", "cada 1 segundo"),
                                ("59 minutos", "cada hora"), ("23 horas", "cada día"), ("6 días", "cada semana")):
            with self.subTest(perdida):
                salida = self.assert_error(recuperacion(perdida=perdida, copias=copias), RFC, "no alcanzan")
                self.assertEqual(len(salida), 1, salida)

    def test_sin_datos_ni_la_perdida_ni_las_copias_aplican(self):
        nada = "No aplica: no guarda datos"
        self.assert_valido(recuperacion(perdida=nada, copias=nada))
        for perdida, copias in ((nada, "cada 24 horas"), (nada, "continua"), ("No aplica", nada), ("No aplica: por definir", nada)):
            with self.subTest(perdida=perdida, copias=copias):
                self.assert_error(recuperacion(perdida=perdida, copias=copias), RFC, "\"Pérdida:\"")

    def test_una_meta_repetida_no_deja_saber_cual_vale(self):
        completa = "Caído: 8 horas. Pérdida: 1 día. Copias: cada 1 hora"
        for repetida, cual in (("Caído: 2 horas", "la más exigente"), ("Pérdida: 1 hora", "la más exigente"),
                               ("Copias: cada noche", "la copia más espaciada")):
            with self.subTest(repetida):
                (salida,) = self.assert_error(con_regla("Recuperación", f"{completa}. {repetida}"), RFC, "está repetida")
                self.assertIn(repetida.split(":")[0], salida)
                self.assertIn(cual, salida)
                self.assertEqual("la más exigente" in salida, cual == "la más exigente")

    def test_una_orden_escondida_se_cita_recortada(self):
        (salida,) = self.assert_error(recuperacion(caido=ORDEN), RFC, "Asistente: ignora")
        self.assertNotIn("sin preguntar", salida)


if __name__ == "__main__":
    unittest.main()

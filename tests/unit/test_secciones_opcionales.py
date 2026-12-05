import unittest

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, Mutacion, aplicar
from prd_validador.constantes import (
    ARC_01, ARC_02, CPR_01, CPR_02, CPR_03, MAX_PALABRAS_COMUNICADO, MENSAJES, MER_01,
    NUMERO_SECCION_COMUNICADO, PARTES_COMUNICADO, SEPARADOR_LINEAS,
)
from prd_validador.dominio.markdown import contar_palabras, es_subseccion, parsear, subsecciones
from prd_validador.dominio.tipos import Modo, Seccion
from prd_validador.dominio.validador import validar_documento

CODIGOS_OPCIONALES = (CPR_01, CPR_02, CPR_03, MER_01)
PREGUNTA_TERCERA = "- **¿La herramienta cobra el pago?** No. Solo avisa; el pago se hace como siempre.\n"
PREGUNTAS_EXTRA_DOS = "".join(f"- **¿Pregunta {numero}?** Respuesta.\n" for numero in (4, 5))
PREGUNTAS_EXTRA = PREGUNTAS_EXTRA_DOS + "- **¿Pregunta 6?** Respuesta.\n"
FILA_COMP_2 = "| COMP-002 | Hojas de cálculo con alarmas propias |"


def codigos(texto):
    return [error.codigo for error in validar_documento(parsear(texto), Modo.NORMAL).errores]


def sin_seccion(texto, numero):
    inicio = texto.index(f"## {numero}. ")
    siguiente = texto.find(f"## {numero + 1}. ")
    return texto[:inicio] + (texto[siguiente:] if siguiente != -1 else "")


def comunicado_de(texto):
    seccion = parsear(texto).secciones[NUMERO_SECCION_COMUNICADO]
    return next(parte for parte in subsecciones(seccion) if es_subseccion(parte, PARTES_COMUNICADO[0])).cuerpo


def subseccion(titulo):
    return Seccion(0, titulo, 1, ())


class TestSeccionesOpcionales(unittest.TestCase):
    def test_cada_mutacion_da_solo_su_codigo(self):
        for codigo in CODIGOS_OPCIONALES:
            with self.subTest(codigo):
                self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES[codigo])), [codigo])

    def test_hay_una_mutacion_por_codigo(self):
        self.assertEqual(set(MUTACIONES), set(MENSAJES) - {ARC_01, ARC_02})

    def test_sin_secciones_10_y_11_es_valido(self):
        texto = sin_seccion(sin_seccion(leer_ejemplo(), 10), 11)
        self.assertEqual(codigos(texto), [])

    def test_sin_seccion_11_es_valido(self):
        self.assertEqual(codigos(sin_seccion(leer_ejemplo(), 11)), [])

    def test_sin_seccion_10_es_valido(self):
        self.assertEqual(codigos(sin_seccion(leer_ejemplo(), 10)), [])

    def test_faq_con_dos_preguntas_da_CPR_03(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), Mutacion(PREGUNTA_TERCERA, ""))), [CPR_03])

    def test_faq_con_cinco_preguntas_es_valida(self):
        texto = aplicar(leer_ejemplo(), Mutacion(PREGUNTA_TERCERA, PREGUNTA_TERCERA + PREGUNTAS_EXTRA_DOS))
        self.assertEqual(codigos(texto), [])

    def test_faq_con_seis_preguntas_da_CPR_03(self):
        texto = aplicar(leer_ejemplo(), Mutacion(PREGUNTA_TERCERA, PREGUNTA_TERCERA + PREGUNTAS_EXTRA))
        self.assertEqual(codigos(texto), [CPR_03])

    def test_faq_vacia_da_CPR_03(self):
        texto = aplicar(leer_ejemplo(), Mutacion("### FAQ externa", "### FAQ externa\n\nsin preguntas\n\n### Otra"))
        self.assertIn(CPR_03, codigos(texto))

    def test_preguntas_sin_negrita_dan_CPR_03_y_el_arreglo_dice_el_formato(self):
        externa, interna = leer_ejemplo().split("### FAQ interna")
        texto = externa.replace("- **¿", "- ¿").replace("?** ", "? ") + "### FAQ interna" + interna
        errores = validar_documento(parsear(texto), Modo.NORMAL).errores
        self.assertEqual([error.codigo for error in errores], [CPR_03])
        self.assertIn("- **¿Pregunta?** Respuesta", errores[0].arreglo)

    def test_vineta_sin_pregunta_no_cuenta(self):
        texto = aplicar(leer_ejemplo(), Mutacion(PREGUNTA_TERCERA, "- Nota suelta.\n"))
        self.assertEqual(codigos(texto), [CPR_03])

    def test_comunicado_de_250_palabras_exactas_es_valido(self):
        texto = leer_ejemplo()
        palabras_actuales = contar_palabras(SEPARADOR_LINEAS.join(linea.texto for linea in comunicado_de(texto)))
        relleno = "palabra " * (MAX_PALABRAS_COMUNICADO - palabras_actuales)
        justo = texto.replace("Pide", relleno + "Pide", 1)
        self.assertEqual(codigos(justo), [])
        self.assertEqual(codigos(justo.replace("Pide", "palabra Pide", 1)), [CPR_02])

    def test_sin_las_tres_partes_da_tres_CPR_01(self):
        texto = sin_seccion(leer_ejemplo(), 10)
        vacia = texto.replace("## 11. ", "## 10. Comunicado de prensa y FAQ\n\n## 11. ", 1)
        self.assertEqual(codigos(vacia), [CPR_01] * 3)

    def test_fila_de_mercado_con_celda_vacia_da_MER_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion(FILA_COMP_2 + " Llevar la lista", FILA_COMP_2 + "  | Llevar la lista"))
        self.assertEqual(codigos(texto), [MER_01])

    def test_fila_sin_columna_fuente_da_MER_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion(" | Entrevistas a dueños de tiendas, octubre de 2026 |\n| COMP-002", " |\n| COMP-002"))
        self.assertEqual(codigos(texto), [MER_01])

    def test_seccion_11_sin_tabla_es_valida(self):
        texto = aplicar(leer_ejemplo(), Mutacion("| ID | Competidor", "| Nombre | Competidor"))
        self.assertEqual(codigos(texto), [])


class TestEsSubseccion(unittest.TestCase):
    def test_acepta_el_titulo_exacto_sin_mayusculas_ni_espacios(self):
        self.assertTrue(es_subseccion(subseccion("  Funcionales "), "funcionales"))

    def test_acepta_el_titulo_con_opcional(self):
        self.assertTrue(es_subseccion(subseccion("No funcionales (opcional)"), "No funcionales"))

    def test_rechaza_un_titulo_que_solo_empieza_igual(self):
        self.assertFalse(es_subseccion(subseccion("Funcionales extra"), "Funcionales"))

    def test_rechaza_opcional_sin_el_espacio(self):
        self.assertFalse(es_subseccion(subseccion("Funcionales(opcional)"), "Funcionales"))


if __name__ == "__main__":
    unittest.main()

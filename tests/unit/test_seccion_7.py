import unittest

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, Mutacion, aplicar
from prd_validador.constantes import REQ_01, REQ_02, REQ_03, RST_01
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CODIGOS_SECCION_7 = (REQ_01, REQ_02, REQ_03, RST_01)
REQUISITO_SIMPLE = "El sistema debe permitir programar un recordatorio de pago con una fecha futura."
REQUISITO_CON_SI = "Si la fecha elegida ya pasó, entonces el sistema debe rechazar el recordatorio y explicar el motivo."
FILA_RESTRICCION = "| RES-001 | Los mensajes deben enviarse por el canal oficial de empresas de WhatsApp. | Decisión previa de la usuaria |"


def codigos(texto):
    return [error.codigo for error in validar_documento(parsear(texto), Modo.NORMAL).errores]


def sin_seccion(texto, numero):
    inicio = texto.index(f"## {numero}. ")
    return texto[:inicio] + texto[texto.index(f"## {numero + 1}. "):]


def con_requisito(requisito):
    return aplicar(leer_ejemplo(), Mutacion(REQUISITO_SIMPLE, requisito))


class TestSeccion7(unittest.TestCase):
    def test_cada_mutacion_da_solo_su_codigo(self):
        for codigo in CODIGOS_SECCION_7:
            with self.subTest(codigo):
                self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES[codigo])), [codigo])

    def test_si_sin_entonces_da_REQ_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion(REQUISITO_CON_SI, REQUISITO_CON_SI.replace(", entonces", ",")))
        self.assertEqual(codigos(texto), [REQ_01])

    def test_empieza_bien_pero_sin_el_sistema_debe_da_REQ_01(self):
        self.assertEqual(codigos(con_requisito("Cuando llega la fecha, se envía el recordatorio.")), [REQ_01])

    def test_ears_no_distingue_mayusculas(self):
        self.assertEqual(codigos(con_requisito("CUANDO llega la fecha, EL SISTEMA DEBE avisar.")), [])

    def test_cada_inicio_ears_es_valido(self):
        for inicio in ("Mientras haya sesión, el sistema debe", "Donde exista el canal, el sistema debe"):
            with self.subTest(inicio):
                self.assertEqual(codigos(con_requisito(f"{inicio} avisar.")), [])

    def test_requisito_vacio_da_REQ_01(self):
        self.assertEqual(codigos(con_requisito("")), [REQ_01])

    def test_historia_vacia_da_REQ_02(self):
        texto = aplicar(leer_ejemplo(), Mutacion(
            "El sistema debe mostrar el estado de envío de cada recordatorio. | US-004 |",
            "El sistema debe mostrar el estado de envío de cada recordatorio. |  |",
        ))
        self.assertEqual(codigos(texto), [REQ_02])

    def test_sin_seccion_6_req_02_calla(self):
        self.assertNotIn(REQ_02, codigos(sin_seccion(leer_ejemplo(), 6)))

    def test_categoria_se_compara_sin_mayusculas(self):
        texto = aplicar(leer_ejemplo(), Mutacion("| NFR-001 | Privacidad |", "| NFR-001 | PRIVACIDAD |"))
        self.assertEqual(codigos(texto), [])

    def test_restricciones_son_opcionales(self):
        texto = aplicar(leer_ejemplo(), Mutacion(f"### Restricciones dadas\n\n| ID | Restricción | Origen |\n|---|---|---|\n{FILA_RESTRICCION}\n", ""))
        # La sección 8 cita RES-001, así que SUP-03 es esperado; lo que importa es que no haya errores de la sección 7.
        self.assertFalse(set(codigos(texto)) & set(CODIGOS_SECCION_7))

    def test_restriccion_sin_restriccion_da_RST_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion("| Los mensajes deben enviarse por el canal oficial de empresas de WhatsApp. |", "|  |"))
        self.assertEqual(codigos(texto), [RST_01])

    def test_sin_seccion_7_las_reglas_callan(self):
        self.assertFalse(set(codigos(sin_seccion(leer_ejemplo(), 7))) & set(CODIGOS_SECCION_7))

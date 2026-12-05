import unittest

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, Mutacion, aplicar
from prd_validador.constantes import HIS_01, HIS_02, HIS_03, HIS_04, HIS_05, HIS_06, HIS_07
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.historias import historias_definidas
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CODIGOS_HIS = (HIS_01, HIS_02, HIS_03, HIS_04, HIS_05, HIS_06, HIS_07)
CRITERIO_UNICO_P2 = "- **CA-1** Dado que hay recordatorios enviados"


def codigos(texto):
    return [e.codigo for e in validar_documento(parsear(texto), Modo.NORMAL).errores]


def codigos_de_historias(texto):
    """Solo los HIS-*: quitar la sección 6 o las historias deja a la sección 8 apuntando a US inexistentes."""
    return [codigo for codigo in codigos(texto) if codigo in CODIGOS_HIS]


def sin_seccion(texto, numero):
    inicio = texto.index(f"## {numero}. ")
    return texto[:inicio] + texto[texto.index(f"## {numero + 1}. "):]


class TestHistorias(unittest.TestCase):
    def test_historias_definidas_devuelve_los_ids_de_la_seccion_6(self):
        self.assertEqual(
            historias_definidas(parsear(leer_ejemplo())),
            ("US-001", "US-002", "US-003", "US-004", "US-005"),
        )

    def test_sin_seccion_6_no_hay_historias(self):
        self.assertEqual(historias_definidas(parsear(sin_seccion(leer_ejemplo(), 6))), ())

    def test_cada_mutacion_da_solo_su_codigo(self):
        for codigo in CODIGOS_HIS:
            with self.subTest(codigo):
                self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES[codigo])), [codigo])

    def test_p2_con_un_criterio_es_valida(self):
        self.assertIn(CRITERIO_UNICO_P2, leer_ejemplo())
        self.assertEqual(codigos(leer_ejemplo()), [])

    def test_titulo_con_raya_corta_da_his_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion("— Ver el estado", "- Ver el estado"))
        self.assertEqual(codigos(texto), [HIS_01])

    def test_titulo_sin_prioridad_da_his_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion(" (P2)\n\nComo dueño de un negocio, quiero ver", "\n\nComo dueño de un negocio, quiero ver"))
        self.assertEqual(codigos(texto), [HIS_01])

    def test_p1_con_titulo_malo_no_da_his_07_ni_his_05(self):
        texto = leer_ejemplo().replace("(P1)", "(P0)")
        self.assertEqual(sorted(set(codigos_de_historias(texto))), [HIS_01, HIS_05])

    def test_como_quiero_para_sin_para_da_his_02(self):
        texto = aplicar(leer_ejemplo(), Mutacion(", para saber a quién debo llamar.", "."))
        self.assertEqual(codigos(texto), [HIS_02])

    def test_sin_linea_de_traza_da_his_03(self):
        texto = aplicar(leer_ejemplo(), Mutacion("Segmento: SEG-001 · Objetivo: OBJ-002\nPor qué esta prioridad: ahorra", "Por qué esta prioridad: ahorra"))
        self.assertEqual(codigos(texto), [HIS_03])

    def test_objetivo_inexistente_da_his_03(self):
        texto = aplicar(leer_ejemplo(), Mutacion("Segmento: SEG-001 · Objetivo: OBJ-002\nPor qué esta prioridad: ahorra", "Segmento: SEG-001 · Objetivo: OBJ-009\nPor qué esta prioridad: ahorra"))
        self.assertEqual(codigos(texto), [HIS_03])

    def test_sin_seccion_3_la_traza_no_se_valida_contra_segmentos(self):
        self.assertNotIn(HIS_03, codigos(sin_seccion(leer_ejemplo(), 3)))

    def test_objetivo_sin_historia_da_his_04(self):
        texto = leer_ejemplo().replace("Objetivo: OBJ-002", "Objetivo: OBJ-001")
        self.assertEqual(codigos(texto), [HIS_04])

    def test_sin_historias_da_his_04_y_his_05(self):
        texto = leer_ejemplo()
        sin_historias = texto[:texto.index("### US-001")] + texto[texto.index("## 7. "):]
        self.assertEqual(sorted(codigos_de_historias(sin_historias)), [HIS_04, HIS_04, HIS_04, HIS_04, HIS_05])

    def test_sin_seccion_6_no_da_errores_de_historias(self):
        self.assertEqual(codigos_de_historias(sin_seccion(leer_ejemplo(), 6)), [])

    def test_criterio_sin_punto_final_da_his_06(self):
        texto = aplicar(leer_ejemplo(), Mutacion("la lista, entonces ve cada cliente con su estado de envío.", "la lista, entonces ve cada cliente con su estado de envío"))
        self.assertEqual(codigos(texto), [HIS_06])

    def test_p1_con_criterio_mal_formado_no_suma_his_07(self):
        texto = aplicar(leer_ejemplo(), Mutacion("cuando llega la hora de envío, entonces", "cuando llega la hora de envío,"))
        self.assertEqual(codigos(texto), [HIS_06])

    def test_p1_con_cero_criterios_da_his_07(self):
        texto = leer_ejemplo()
        inicio = texto.index("Criterios de aceptación:\n- **CA-1** Dado que el cliente recibió")
        fin = texto.index("### US-004")
        self.assertEqual(codigos(texto[:inicio] + texto[fin:]), [HIS_07])

    def test_vineta_que_no_es_criterio_da_his_06(self):
        texto = aplicar(
            leer_ejemplo(),
            Mutacion("Criterios de aceptación:\n- **CA-1** Dado que hay recordatorios enviados", "Criterios de aceptación:\n- Nota suelta\n- **CA-1** Dado que hay recordatorios enviados"),
        )
        self.assertEqual(codigos(texto), [HIS_06])

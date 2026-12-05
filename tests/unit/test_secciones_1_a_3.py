import unicodedata
import unittest

from tests.ayudas import codigos
from tests.contexto import leer_ejemplo
from tests.mutaciones import Mutacion, aplicar
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.segmentos import segmentos_definidos
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

PARRAFO_RESUMEN = (
    "Una herramienta para que los dueños de negocios pequeños que venden a crédito envíen "
    "recordatorios de pago por WhatsApp sin escribirlos a mano. Sus clientes dejan de olvidar "
    "las fechas y el negocio cobra a tiempo. Ahora importa porque cobrar tarde ahoga su flujo "
    "de caja."
)
PALABRAS_MAXIMAS = 60
CANTIDAD_DE_HISTORIAS = 5  # sin segmentos, cada historia del ejemplo nombra un SEG inexistente (HIS-03)


def con_resumen(palabras):
    texto = " ".join(["palabra"] * palabras)
    return aplicar(leer_ejemplo(), Mutacion(PARRAFO_RESUMEN, texto))


class TestResumen(unittest.TestCase):
    def test_resumen_de_60_palabras_es_valido(self):
        self.assertEqual(codigos(con_resumen(PALABRAS_MAXIMAS)), [])

    def test_resumen_de_61_palabras_da_rsm_02(self):
        self.assertEqual(codigos(con_resumen(PALABRAS_MAXIMAS + 1)), ["RSM-02"])

    def test_resumen_solo_con_espacios_da_rsm_01(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), Mutacion(PARRAFO_RESUMEN, "   "))), ["RSM-01"])

    def test_resumen_con_viñetas_da_rsm_03_sin_rsm_02(self):
        texto = aplicar(leer_ejemplo(), Mutacion(PARRAFO_RESUMEN, "- uno\n- dos"))
        self.assertEqual(codigos(texto), ["RSM-03"])

    def test_sin_seccion_1_no_da_errores_de_resumen(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), Mutacion("## 1. Resumen\n", ""))), ["SEC-01"])


class TestProblema(unittest.TestCase):
    def test_falta_una_subseccion_da_prb_01(self):
        texto = aplicar(leer_ejemplo(), Mutacion("### Evidencia", "### Otra cosa"))
        self.assertEqual(codigos(texto), ["PRB-01"])

    def test_titulo_de_subseccion_no_distingue_mayusculas(self):
        texto = aplicar(leer_ejemplo(), Mutacion("### Por qué ahora", "### Por Qué Ahora"))
        self.assertEqual(codigos(texto), [])

    def test_cada_subseccion_vacia_da_su_error(self):
        texto = leer_ejemplo()
        for titulo in ("Problema", "Evidencia", "Por qué ahora"):
            texto = texto.replace("### " + titulo, "### " + titulo + "\n\n### Relleno" + titulo, 1)
        self.assertEqual(codigos(texto), ["PRB-01"] * 3)


class TestSegmentos(unittest.TestCase):
    def test_segmentos_definidos_devuelve_los_ids_de_la_seccion_3(self):
        self.assertEqual(segmentos_definidos(parsear(leer_ejemplo())), ("SEG-001", "SEG-002"))

    def test_una_parte_vacia_cuenta_como_faltante(self):
        texto = aplicar(leer_ejemplo(), Mutacion("- **Qué cambia:** Menos pagos atrasados y menos tiempo dedicado a cobrar.", "- **Qué cambia:**"))
        self.assertEqual(codigos(texto), ["SEG-02"])

    def test_sin_segmentos_da_seg_01(self):
        texto = leer_ejemplo()
        inicio = texto.index("### SEG-001")
        fin = texto.index("## 4. ")
        # Los dos objetivos del ejemplo citan segmentos que ya no existen.
        self.assertEqual(codigos(texto[:inicio] + texto[fin:]), ["SEG-01", "OBJ-02", "OBJ-02"] + ["HIS-03"] * CANTIDAD_DE_HISTORIAS)

    def test_id_con_dos_puntos_en_el_titulo_se_reconoce(self):
        texto = leer_ejemplo().replace("### SEG-001 —", "### SEG-001: Dueños —", 1)
        self.assertEqual(segmentos_definidos(parsear(texto)), ("SEG-001", "SEG-002"))
        self.assertEqual(codigos(texto), [])

    def test_segmento_con_id_mal_formado_cuenta_para_seg_01_y_no_se_devuelve(self):
        texto = leer_ejemplo().replace("### SEG-002", "### SEG-2", 1)
        self.assertEqual(segmentos_definidos(parsear(texto)), ("SEG-001",))
        self.assertNotIn("SEG-01", codigos(texto))

    def test_acento_descompuesto_se_acepta(self):
        texto = unicodedata.normalize("NFD", leer_ejemplo())
        self.assertEqual(codigos(texto), [])

    def test_etiqueta_con_dos_puntos_fuera_de_negrita_da_seg_02(self):
        texto = leer_ejemplo().replace("- **Quién:** Personas que dirigen", "- **Quién**: Personas que dirigen", 1)
        self.assertEqual(codigos(texto), ["SEG-02"])

    def test_texto_en_la_linea_siguiente_da_seg_02(self):
        texto = leer_ejemplo().replace("- **Quién:** Personas que dirigen", "- **Quién:**\n  Personas que dirigen", 1)
        self.assertEqual(codigos(texto), ["SEG-02"])

    def test_seg_02_indica_la_forma_exacta(self):
        texto = leer_ejemplo().replace("- **Quién:** Personas que dirigen", "- **Quién**: Personas que dirigen", 1)
        arreglo = validar_documento(parsear(texto), Modo.NORMAL).errores[0].arreglo
        self.assertIn("- **Quién:** …", arreglo)

    def test_sin_seccion_3_no_da_errores_de_segmentos(self):
        texto = aplicar(leer_ejemplo(), Mutacion("## 3. Usuarios y propuesta de valor\n", ""))
        self.assertNotIn("SEG-01", codigos(texto))
        self.assertEqual(segmentos_definidos(parsear(texto)), ())


if __name__ == "__main__":
    unittest.main()

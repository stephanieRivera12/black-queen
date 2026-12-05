import unittest

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, Mutacion, aplicar
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.alcance import capacidades_dentro
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CUBRE_APETITO = Mutacion("| KPI-003 |\n", "| KPI-003, Apetito |\n")
SEGUNDA_CAPACIDAD_DEL_RECORTE = "Enviar el recordatorio por WhatsApp en la fecha programada"


def codigos(texto):
    return [e.codigo for e in validar_documento(parsear(texto), Modo.NORMAL).errores]


class TestAlcance(unittest.TestCase):
    def test_capacidades_dentro_devuelve_una_por_vineta(self):
        capacidades = capacidades_dentro(parsear(leer_ejemplo()))
        self.assertEqual(len(capacidades), 6)
        self.assertEqual(capacidades[0], "Programar un recordatorio de pago para un cliente")

    def test_sin_seccion_5_no_hay_capacidades(self):
        texto = aplicar(leer_ejemplo(), Mutacion("## 5. Alcance\n", ""))
        self.assertEqual(capacidades_dentro(parsear(texto)), ())

    def test_sin_lista_dentro_da_alc_01(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["ALC-01"])), ["ALC-01"])

    def test_lista_dentro_sin_vinetas_da_alc_01(self):
        texto = leer_ejemplo()
        inicio = texto.index("- Programar un recordatorio de pago")
        fin = texto.index("### No-objetivos")
        self.assertEqual(codigos(texto[:inicio] + texto[fin:]), ["ALC-01"])

    def test_titulo_dentro_se_reconoce_sin_importar_mayusculas_ni_espacios(self):
        texto = leer_ejemplo().replace("### Dentro de la primera versión", "### DENTRO DE LA PRIMERA VERSIÓN  ", 1)
        self.assertEqual(codigos(texto), [])

    def test_no_objetivo_sin_por_que_da_alc_02(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["ALC-02"])), ["ALC-02"])

    def test_sin_no_objetivos_da_alc_02(self):
        texto = leer_ejemplo()
        inicio = texto.index("| NG-001")
        fin = texto.index("**Apetito:**")
        self.assertEqual(codigos(texto[:inicio] + texto[fin:]), ["ALC-02"])

    def test_sin_subseccion_no_objetivos_da_alc_02(self):
        texto = aplicar(leer_ejemplo(), Mutacion("### No-objetivos\n", ""))
        self.assertEqual(codigos(texto), ["ALC-02"])

    def test_sin_seccion_5_no_da_errores_de_alcance(self):
        texto = leer_ejemplo()
        sin_seccion = texto[:texto.index("## 5. ")] + texto[texto.index("## 6. "):]
        self.assertEqual(codigos(sin_seccion), ["SEC-01"])


class TestApetito(unittest.TestCase):
    def test_sin_apetito_da_ape_01(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["APE-01"])), ["APE-01"])

    def test_apetito_sin_valor_da_ape_01(self):
        texto = leer_ejemplo().replace("**Apetito:** 6 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.", "**Apetito:**   ", 1)
        self.assertIn("APE-01", codigos(texto))

    def test_sin_definir_sin_supuesto_da_ape_02(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["APE-02"])), ["APE-02"])

    def test_sin_definir_con_supuesto_es_valido(self):
        texto = aplicar(aplicar(leer_ejemplo(), MUTACIONES["APE-02"]), CUBRE_APETITO)
        self.assertEqual(codigos(texto), [])

    def test_sin_definir_se_reconoce_sin_importar_mayusculas_ni_complemento(self):
        texto = leer_ejemplo().replace("**Apetito:** 6 semanas", "**Apetito:** Sin Definir ", 1)
        self.assertEqual(codigos(texto), ["APE-02"])

    def test_sin_seccion_8_no_da_ape_02(self):
        texto = aplicar(aplicar(leer_ejemplo(), MUTACIONES["APE-02"]), Mutacion("## 8. Supuestos, riesgos y preguntas abiertas\n", ""))
        self.assertNotIn("APE-02", codigos(texto))


class TestRecorte(unittest.TestCase):
    def test_capacidad_inexistente_da_rec_01(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["REC-01"])), ["REC-01"])

    def test_recorte_compara_sin_mayusculas_ni_espacios_extremos(self):
        texto = leer_ejemplo().replace(SEGUNDA_CAPACIDAD_DEL_RECORTE, "  ENVIAR EL RECORDATORIO POR WHATSAPP EN LA FECHA PROGRAMADA  ", 1)
        self.assertEqual(codigos(texto), [])

    def test_cada_capacidad_inexistente_da_su_error(self):
        texto = leer_ejemplo().replace("Reintentar un envío fallido una vez, Ver el estado", "Algo uno, Algo dos", 1)
        self.assertEqual(codigos(texto), ["REC-01", "REC-01"])

    def test_la_flecha_separa_la_version_reducida_de_la_capacidad(self):
        texto = leer_ejemplo().replace("→ una marca manual sin fecha de pago", "→ otra cosa que no es capacidad", 1)
        self.assertEqual(codigos(texto), [])

    def test_capacidad_inexistente_antes_de_la_flecha_da_rec_01(self):
        texto = leer_ejemplo().replace("Registrar si un cliente pagó →", "Registrar cobros →", 1)
        self.assertEqual(codigos(texto), ["REC-01"])

    def test_capacidad_con_comas_se_acepta_si_esta_en_dentro(self):
        texto = leer_ejemplo().replace("Ver el estado de los recordatorios enviados", "Ver estados, fechas y montos")
        texto = texto.replace("Reintentar un envío fallido una vez, Ver estados", "Ver estados")
        self.assertEqual(codigos(texto), [])

    def test_el_recorte_es_opcional(self):
        texto = leer_ejemplo()
        sin_recorte = texto[:texto.index("### Orden de recorte")] + texto[texto.index("### Rabbit holes"):]
        self.assertEqual(codigos(sin_recorte), [])

    def test_los_rabbit_holes_son_opcionales(self):
        texto = leer_ejemplo()
        sin_rabbit_holes = texto[:texto.index("### Rabbit holes")] + texto[texto.index("## 6. "):]
        self.assertEqual(codigos(sin_rabbit_holes), [])

    def test_etiqueta_desconocida_en_el_recorte_se_ignora(self):
        texto = leer_ejemplo().replace("- **Se corta primero:**", "- **Otra cosa:**", 1)
        self.assertEqual(codigos(texto), [])

    def test_sin_lista_dentro_el_recorte_no_da_rec_01(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["ALC-01"])), ["ALC-01"])

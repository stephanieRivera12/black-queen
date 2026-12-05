import unittest

from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, Mutacion, aplicar
from prd_validador.constantes import HIS_03, HIS_04, SUP_03
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.objetivos import objetivos_definidos
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CODIGOS_POR_REFERENCIA_ROTA = (SUP_03, HIS_03, HIS_04)
FILA_KPI = "| KPI-{n:03d} | Medida {n} | 1% | 2% | 30 días | Conteo |"
TABLA_KPI = "| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |\n|---|---|---|---|---|---|\n"
SUPUESTO_KPI_002 = Mutacion("| OBJ-001, KPI-001 |", "| OBJ-001, KPI-001, KPI-002 |")


def codigos(texto):
    return [e.codigo for e in validar_documento(parsear(texto), Modo.NORMAL).errores]


def codigos_sin_referencias_rotas(texto):
    """Quita SUP-03 y HIS-03/HIS-04: al reemplazar los objetivos, las secciones 6 y 8 apuntan a IDs que ya no existen."""
    return [codigo for codigo in codigos(texto) if codigo not in CODIGOS_POR_REFERENCIA_ROTA]


def objetivo(numero, cantidad_kpi, segmentos="SEG-001"):
    filas = "\n".join(FILA_KPI.format(n=100 + numero * 10 + i) for i in range(cantidad_kpi))
    return f"### OBJ-{numero:03d} — Objetivo {numero}\n\nPor qué importa: razón.\nSegmentos: {segmentos}\n\n{TABLA_KPI}{filas}\n\n"


def con_objetivos(*bloques):
    """Reemplaza los dos objetivos del ejemplo por los bloques dados."""
    texto = leer_ejemplo()
    inicio = texto.index("### OBJ-001")
    fin = texto.index("### Métricas de guarda")
    return texto[:inicio] + "".join(bloques) + texto[fin:]


class TestObjetivos(unittest.TestCase):
    def test_objetivos_definidos_devuelve_los_ids_de_la_seccion_4(self):
        self.assertEqual(objetivos_definidos(parsear(leer_ejemplo())), ("OBJ-001", "OBJ-002"))

    def test_la_guarda_no_es_un_objetivo(self):
        self.assertNotIn("Métricas de guarda", objetivos_definidos(parsear(leer_ejemplo())))

    def test_id_mal_formado_cuenta_para_obj_01_y_no_se_devuelve(self):
        texto = leer_ejemplo().replace("### OBJ-002", "### OBJ-2", 1)
        self.assertEqual(objetivos_definidos(parsear(texto)), ("OBJ-001",))
        self.assertNotIn("OBJ-01", codigos(texto))

    def test_tres_objetivos_son_validos(self):
        self.assertEqual(codigos_sin_referencias_rotas(con_objetivos(objetivo(1, 1), objetivo(2, 1), objetivo(3, 1))), [])

    def test_cuatro_objetivos_dan_obj_01(self):
        texto = con_objetivos(*(objetivo(n, 1) for n in range(1, 5)))
        self.assertEqual(codigos_sin_referencias_rotas(texto), ["OBJ-01"])

    def test_cero_objetivos_dan_obj_01(self):
        self.assertEqual(codigos_sin_referencias_rotas(con_objetivos()), ["OBJ-01"])

    def test_sin_linea_de_segmentos_da_obj_02(self):
        texto = leer_ejemplo().replace("Segmentos: SEG-001, SEG-002\n", "", 1)
        self.assertEqual(codigos(texto), ["OBJ-02"])

    def test_linea_de_segmentos_vacia_da_obj_02(self):
        texto = leer_ejemplo().replace("Segmentos: SEG-001, SEG-002", "Segmentos:", 1)
        self.assertEqual(codigos(texto), ["OBJ-02"])

    def test_un_segmento_inexistente_entre_varios_da_un_obj_02(self):
        self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES["OBJ-02"])), ["OBJ-02"])

    def test_sin_seccion_3_no_da_obj_02_por_ids_inexistentes(self):
        texto = aplicar(leer_ejemplo(), Mutacion("## 3. Usuarios y propuesta de valor\n", ""))
        self.assertNotIn("OBJ-02", codigos(texto))

    def test_sin_seccion_4_no_da_errores_de_la_seccion(self):
        texto = leer_ejemplo()
        sin_seccion = texto[:texto.index("## 4. ")] + texto[texto.index("## 5. "):]
        self.assertEqual(codigos_sin_referencias_rotas(sin_seccion), ["SEC-01"])
        self.assertEqual(objetivos_definidos(parsear(sin_seccion)), ())


class TestKpi(unittest.TestCase):
    def test_tres_kpi_son_validos(self):
        self.assertEqual(codigos_sin_referencias_rotas(con_objetivos(objetivo(1, 3))), [])

    def test_cuatro_kpi_dan_kpi_01(self):
        self.assertEqual(codigos_sin_referencias_rotas(con_objetivos(objetivo(1, 4))), ["KPI-01"])

    def test_objetivo_sin_kpi_da_kpi_01(self):
        self.assertEqual(codigos_sin_referencias_rotas(con_objetivos(objetivo(1, 0))), ["KPI-01"])

    def test_columna_vacia_da_kpi_02_por_columna(self):
        texto = leer_ejemplo().replace("| 55% | 75% |", "|  |  |", 1)
        self.assertEqual(codigos(texto), ["KPI-02", "KPI-02"])

    def test_fila_con_menos_celdas_da_kpi_02(self):
        texto = leer_ejemplo().replace("| 90 días tras el lanzamiento | Promedio de días entre el vencimiento y el pago |", "|", 1)
        self.assertEqual(codigos(texto), ["KPI-02", "KPI-02"])

    def test_sin_dato_con_supuesto_es_valido(self):
        texto = aplicar(aplicar(leer_ejemplo(), MUTACIONES["KPI-03"]), SUPUESTO_KPI_002)
        self.assertEqual(codigos(texto), [])

    def test_sin_dato_se_reconoce_sin_importar_mayusculas(self):
        texto = leer_ejemplo().replace("| 12 días |", "| Sin Dato |", 1)
        self.assertEqual(codigos(texto), ["KPI-03"])

    def test_sin_dato_fuera_de_la_linea_base_no_da_kpi_03(self):
        texto = leer_ejemplo().replace("| 6 días |", "| sin dato |", 1)
        self.assertEqual(codigos(texto), [])

    def test_tabla_sin_una_columna_requerida_da_kpi_02(self):
        texto = leer_ejemplo().replace("| Plazo ", "| Otro ", 1)
        self.assertEqual(codigos(texto), ["KPI-02"] * 2)

    def test_sin_seccion_8_no_da_kpi_03(self):
        texto = aplicar(aplicar(leer_ejemplo(), MUTACIONES["KPI-03"]), Mutacion("## 8. Supuestos, riesgos y preguntas abiertas\n", ""))
        self.assertNotIn("KPI-03", codigos(texto))


class TestGuarda(unittest.TestCase):
    def test_titulo_de_guarda_se_reconoce_sin_importar_mayusculas_ni_espacios(self):
        texto = leer_ejemplo().replace("### Métricas de guarda", "### MÉTRICAS DE GUARDA  ", 1)
        self.assertEqual(codigos(texto), [])
        self.assertEqual(objetivos_definidos(parsear(texto)), ("OBJ-001", "OBJ-002"))

    def test_sin_subseccion_de_guarda_da_gua_01(self):
        texto = leer_ejemplo()
        sin_guarda = texto[:texto.index("### Métricas de guarda")] + texto[texto.index("## 5. "):]
        self.assertEqual(codigos(sin_guarda), ["GUA-01"])

    def test_subseccion_de_guarda_sin_filas_da_gua_01(self):
        texto = aplicar(leer_ejemplo(), MUTACIONES["GUA-01"])
        self.assertEqual(codigos(texto), ["GUA-01"])

    def test_una_sola_metrica_de_guarda_es_valida(self):
        texto = leer_ejemplo().replace("| GUA-002 | Mensajes enviados que fallan | No supera el 5% |\n", "", 1)
        self.assertEqual(codigos(texto), [])


if __name__ == "__main__":
    unittest.main()

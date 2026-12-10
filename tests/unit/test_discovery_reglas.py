import unittest
from datetime import date

from tests.contexto import leer_ejemplo_discovery
from discovery_validador.constantes import MAX_CARACTERES_CITA
from discovery_validador.dominio.contexto import ContextoValidacion
from discovery_validador.dominio.tipos import Investigador, Terminos
from discovery_validador.dominio.validador import validar_hallazgos
from prd_validador.dominio.markdown import parsear, tablas
from tests.mutaciones import aplicar
from tests.mutaciones_discovery import MUTACIONES_DISCOVERY, PREGUNTA, SIN_DATOS_QUEJAS, TERCERA_BUSQUEDA

HOY = date(2026, 12, 7)
TERMINOS = Terminos(("taller mecánico",), ("Los Olivos",))
CITA_MERCADO = '"Siete de cada diez talleres pequeños avisan por llamada y pierden varios minutos en cada aviso."'


def contexto(investigador):
    return ContextoValidacion(investigador, TERMINOS, HOY)


def ejemplo(investigador):
    return leer_ejemplo_discovery(investigador.name.lower())


def codigos(texto, investigador):
    return [e.codigo for e in validar_hallazgos(texto, contexto(investigador)).errores]


class TestEjemplos(unittest.TestCase):
    def test_ejemplos_validos(self):
        for investigador in Investigador:
            with self.subTest(investigador=investigador):
                resultado = validar_hallazgos(ejemplo(investigador), contexto(investigador))
                self.assertEqual(resultado.errores, ())
                self.assertEqual(resultado.marcas_por_aclarar, 0)

    def test_ejemplos_usan_las_columnas_de_las_constantes(self):
        for investigador in Investigador:
            with self.subTest(investigador=investigador):
                primera = tablas(parsear(ejemplo(investigador)).lineas)[0]
                self.assertEqual(primera.encabezados, investigador.columnas)


class TestTituloRepetido(unittest.TestCase):
    def test_un_segundo_hallazgos_es_dsc_13(self):
        texto = ejemplo(Investigador.QUEJAS) + "\n## Hallazgos\n\nsin tabla\n"
        errores = [e for e in validar_hallazgos(texto, contexto(Investigador.QUEJAS)).errores if e.codigo == "DSC-13"]
        self.assertEqual(1, len(errores))
        self.assertEqual(texto.count("\n", 0, texto.rindex("## Hallazgos")) + 1, errores[0].linea)
        self.assertIn("Hallazgos", errores[0].mensaje)
        self.assertTrue(errores[0].arreglo)

    def test_el_ejemplo_no_repite_titulos(self):
        for investigador in Investigador:
            self.assertNotIn("DSC-13", codigos(ejemplo(investigador), investigador))


class TestMutaciones(unittest.TestCase):
    def test_hay_al_menos_una_por_codigo(self):
        esperados = {f"DSC-{n:02d}" for n in range(1, 11)}
        self.assertEqual({m.codigo for m in MUTACIONES_DISCOVERY}, esperados)

    def test_mutaciones(self):
        for m in MUTACIONES_DISCOVERY:
            with self.subTest(codigo=m.codigo, buscar=m.mutaciones[0].buscar[:40]):
                texto = ejemplo(m.investigador)
                for mutacion in m.mutaciones:
                    texto = aplicar(texto, mutacion)
                self.assertIn(m.codigo, codigos(texto, m.investigador))

    def test_la_mutacion_solo_dispara_su_codigo(self):
        for m in MUTACIONES_DISCOVERY:
            with self.subTest(codigo=m.codigo, buscar=m.mutaciones[0].buscar[:40]):
                texto = ejemplo(m.investigador)
                for mutacion in m.mutaciones:
                    texto = aplicar(texto, mutacion)
                self.assertEqual(set(codigos(texto, m.investigador)), {m.codigo})


class TestCasosFrontera(unittest.TestCase):
    def test_cita_con_barra_escapada_y_300_caracteres_valida(self):
        cita = "a\\|" * 150  # 450 caracteres escritos, 300 reales
        texto = ejemplo(Investigador.MERCADO).replace(CITA_MERCADO, cita)
        self.assertEqual(len(cita.replace("\\|", "|")), MAX_CARACTERES_CITA)
        self.assertEqual(codigos(texto, Investigador.MERCADO), [])

    def test_cita_de_300_exactos_valida_y_301_no(self):
        valida = ejemplo(Investigador.MERCADO).replace(CITA_MERCADO, "a" * MAX_CARACTERES_CITA)
        larga = ejemplo(Investigador.MERCADO).replace(CITA_MERCADO, "a" * (MAX_CARACTERES_CITA + 1))
        self.assertEqual(codigos(valida, Investigador.MERCADO), [])
        self.assertEqual(codigos(larga, Investigador.MERCADO), ["DSC-04"])

    def test_sin_hallazgos_con_sin_datos_valida(self):
        texto = "# Quejas\n\n## Hallazgos\n\n| ID | Dato | Cita | Fuente | Fecha de la fuente |\n|---|---|---|---|---|\n\n" \
                "## Búsquedas\n\n| Consulta | Pregunta que investigaba |\n|---|---|\n| a b | c |\n\n" \
                "## Sin datos públicos\n\n- Nada público sobre el tema.\n"
        self.assertEqual(codigos(texto, Investigador.QUEJAS), [])

    def test_fecha_de_hoy_y_anio_solo_son_validas(self):
        texto = ejemplo(Investigador.MERCADO).replace("| 2026-01-15 |", "| 2026-12-07 |").replace("| 2025-03 |", "| 2025 |")
        self.assertEqual(codigos(texto, Investigador.MERCADO), [])

    def test_termino_prohibido_con_tilde_url_y_mayusculas(self):
        for consulta in ("LOS OLIVOS", "los%20olivos", "los+olivos"):
            with self.subTest(consulta=consulta):
                texto = ejemplo(Investigador.QUEJAS).replace("quejas taller no avisa vehículo listo", consulta)
                self.assertEqual(codigos(texto, Investigador.QUEJAS), ["DSC-08"])

    def test_el_mensaje_nombra_el_termino_prohibido(self):
        texto = ejemplo(Investigador.QUEJAS).replace("quejas taller no avisa vehículo listo", "los-olivos")
        errores = validar_hallazgos(texto, contexto(Investigador.QUEJAS)).errores
        self.assertIn("Los Olivos", errores[0].mensaje)

    def test_errores_ordenados_por_linea(self):
        texto = ejemplo(Investigador.MERCADO).replace("| 2025-03 |", "| 2027 |").replace("| 2026-01-15 |", "| 2027 |")
        lineas = [e.linea for e in validar_hallazgos(texto, contexto(Investigador.MERCADO)).errores]
        self.assertEqual(lineas, sorted(lineas))
        self.assertEqual(len(lineas), 2)

    def test_hallazgos_con_filas_y_sin_vinetas_valida(self):
        texto = aplicar(ejemplo(Investigador.QUEJAS), SIN_DATOS_QUEJAS)
        self.assertEqual(codigos(texto, Investigador.QUEJAS), [])

    def test_tres_consultas_por_pregunta_validas(self):
        texto = ejemplo(Investigador.MERCADO).replace(TERCERA_BUSQUEDA, f"| a | {PREGUNTA} |")
        self.assertEqual(codigos(texto, Investigador.MERCADO), [])

    def test_cuatro_consultas_por_pregunta_dan_un_solo_error(self):
        texto = ejemplo(Investigador.MERCADO).replace(TERCERA_BUSQUEDA, f"| a | {PREGUNTA} |\n| b | {PREGUNTA} |")
        self.assertEqual(codigos(texto, Investigador.MERCADO), ["DSC-09"])

    def test_texto_vacio_no_revienta(self):
        self.assertEqual(
            codigos("", Investigador.MERCADO), ["DSC-01", "DSC-01", "DSC-01"]
        )


if __name__ == "__main__":
    unittest.main()

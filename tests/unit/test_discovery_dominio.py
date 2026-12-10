import unittest
from datetime import date
from urllib.parse import quote

from tests import contexto  # noqa: F401
from discovery_validador.constantes import MAX_RONDAS_DECODIFICACION
from discovery_validador.dominio.busqueda import normalizar_busqueda, prohibido_presente
from discovery_validador.dominio.fecha import es_futura, leer_fecha_fuente
from discovery_validador.dominio.secciones import secciones_por_titulo
from discovery_validador.dominio.tipos import Investigador, Terminos
from prd_validador.dominio.markdown import parsear

PROHIBIDOS = ("Los Olivos", "aviso cuando el auto está listo")
HOY = date(2026, 12, 7)


class ProhibidoPresenteTest(unittest.TestCase):
    def test_encuentra_el_termino_en_cualquier_forma(self):
        textos = (
            "taller LOS OLÍVOS opiniones",
            "https://x.com/s?q=Los%20Olivos",
            "https://x.com/s?q=los+olivos",
            "https://x.com/los-olivos/resenas",
        )
        for texto in textos:
            with self.subTest(texto=texto):
                self.assertEqual("Los Olivos", prohibido_presente(texto, PROHIBIDOS))

    def test_encuentra_el_termino_partido_por_separadores(self):
        casos = (
            ("Taller Ya opiniones", "TallerYa"),
            ("https://taller-ya.com", "TallerYa"),
            ("https://x.com/s?q=Taller%2BYa", "TallerYa"),
            ("T.a.l.l.e.r.Y.a", "TallerYa"),
            ("taller LosOlivos", "Los Olivos"),
            ("tallerya", "TallerYa"),
        )
        for texto, termino in casos:
            with self.subTest(texto=texto):
                self.assertEqual(termino, prohibido_presente(texto, (termino,)))

    def test_la_forma_compacta_no_bloquea_terminos_cortos(self):
        self.assertIsNone(prohibido_presente("about us", ("ab",)))
        self.assertIsNone(prohibido_presente("a b c", ("abc",)))

    def test_devuelve_el_segundo_termino(self):
        self.assertEqual(PROHIBIDOS[1], prohibido_presente("Aviso cuando el AUTO esta listo app", PROHIBIDOS))

    def test_exige_palabras_completas(self):
        for texto in ("olivoso taller", "software gestión taller"):
            with self.subTest(texto=texto):
                self.assertIsNone(prohibido_presente(texto, PROHIBIDOS))

    def test_ignora_terminos_que_normalizados_quedan_vacios(self):
        for vacio in ("!!", "  ", "", "-_-"):
            with self.subTest(vacio=vacio):
                self.assertIsNone(prohibido_presente("taller cualquiera", (vacio,)))
                self.assertIsNone(prohibido_presente("???", (vacio,)))
                self.assertEqual("Los Olivos", prohibido_presente("taller los olivos", (vacio, "Los Olivos")))

    def test_encuentra_el_termino_con_codificacion_repetida(self):
        textos = (
            "https://x.com/s?q=Los%2520Olivos",
            "https://x.com/s?q=Los%25%32%30Olivos",
            "https://x.com/Los%252FOlivos",
            "https://x.com/s?q=Los%252bOlivos",
        )
        for texto in textos:
            with self.subTest(texto=texto):
                self.assertEqual("Los Olivos", prohibido_presente(texto, PROHIBIDOS))

    def test_la_decodificacion_repetida_tiene_tope(self):
        espacio = " "
        for _ in range(MAX_RONDAS_DECODIFICACION + 1):
            espacio = quote(espacio)
        profundo = f"Los{espacio}Olivos"
        self.assertIsNone(prohibido_presente(profundo, PROHIBIDOS))

    def test_normalizar_busqueda(self):
        self.assertEqual("taller olivos", normalizar_busqueda("  Taller--OLÍVOS!! "))


class FechaTest(unittest.TestCase):
    def test_lee_el_primer_dia_del_periodo(self):
        self.assertEqual(date(2025, 1, 1), leer_fecha_fuente("2025"))
        self.assertEqual(date(2025, 3, 1), leer_fecha_fuente("2025-03"))
        self.assertEqual(date(2024, 2, 29), leer_fecha_fuente("2024-02-29"))

    def test_rechaza_fechas_invalidas(self):
        for texto in ("2026-13", "2026-02-30", "s/f", "", "03/2025"):
            with self.subTest(texto=texto):
                self.assertIsNone(leer_fecha_fuente(texto))

    def test_es_futura(self):
        self.assertFalse(es_futura("2026-12", HOY))
        self.assertTrue(es_futura("2026-12-08", HOY))
        self.assertTrue(es_futura("2027", HOY))

    def test_fecha_ilegible_no_es_futura(self):
        self.assertFalse(es_futura("s/f", HOY))


class InvestigadorTest(unittest.TestCase):
    def test_desde_agente_por_sufijo(self):
        self.assertIs(Investigador.QUEJAS, Investigador.desde_agente("black-queen:investigador-quejas"))
        self.assertIs(Investigador.MERCADO, Investigador.desde_agente("investigador-mercado"))
        self.assertIsNone(Investigador.desde_agente("black-queen:redactor-prd"))

    def test_desde_archivo(self):
        self.assertIs(Investigador.COMPETENCIA, Investigador.desde_archivo("competencia.md"))
        self.assertIsNone(Investigador.desde_archivo("otro.md"))

    def test_propiedades(self):
        self.assertEqual("investigador-mercado", Investigador.MERCADO.agente)
        self.assertEqual("mercado.md", Investigador.MERCADO.archivo)
        self.assertEqual("MER", Investigador.MERCADO.prefijo)
        self.assertEqual("QUE", Investigador.QUEJAS.prefijo)
        self.assertEqual("COMP", Investigador.COMPETENCIA.prefijo)
        self.assertEqual(("ID", "Tipo", "Dato", "Cita", "Fuente", "Fecha de la fuente"), Investigador.MERCADO.columnas)

    def test_terminos_es_inmutable(self):
        terminos = Terminos(("a",), ("b",))
        with self.assertRaises(AttributeError):
            terminos.categoria = ()


class SeccionesPorTituloTest(unittest.TestCase):
    TEXTO = "# Doc\n\n## Hallazgos\nuno\ndos\n## búsquedas\ntres\n## Sin datos públicos\ncuatro"

    def test_agrupa_el_cuerpo_de_cada_seccion(self):
        secciones = secciones_por_titulo(parsear(self.TEXTO))
        self.assertEqual({"hallazgos", "búsquedas", "sin datos públicos"}, set(secciones))
        self.assertEqual(("uno", "dos"), tuple(l.texto for l in secciones["hallazgos"]))
        self.assertEqual(("tres",), tuple(l.texto for l in secciones["búsquedas"]))
        self.assertEqual(("cuatro",), tuple(l.texto for l in secciones["sin datos públicos"]))


if __name__ == "__main__":
    unittest.main()

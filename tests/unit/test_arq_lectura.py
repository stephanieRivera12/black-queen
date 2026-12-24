import unittest
from pathlib import Path

import tests.contexto  # noqa: F401
from arquitectura_validador.dominio.errores import ErrorArq, error_arq
from arquitectura_validador.dominio.lectura import bloques_de_codigo, leer_documento, lista_de, sin_codigo

RUTA = Path("docs/arquitectura/taller/rfc.md")
TEXTO = "---\nestado: borrador\nadr: ADR-001, ADR-002\n---\n# Taller\n\n## Resumen\nUn taller.\n"


class LeerDocumentoTest(unittest.TestCase):
    def test_lee_campos_secciones_y_todas_las_lineas(self):
        documento = leer_documento(RUTA, TEXTO)
        self.assertEqual(documento.ruta, RUTA)
        self.assertEqual(documento.campos, {"estado": "borrador", "adr": "ADR-001, ADR-002"})
        self.assertEqual(documento.secciones["resumen"].linea, 7)
        self.assertEqual(documento.lineas[0].texto, "---")

    def test_sin_encabezado_no_hay_campos(self):
        documento = leer_documento(RUTA, "## Resumen\nx")
        self.assertEqual(documento.campos, {})
        self.assertIn("resumen", documento.secciones)

    def test_normaliza_crlf_y_tildes_descompuestas(self):
        documento = leer_documento(RUTA, "## Decisio\u0301n\r\nx\r\n")
        self.assertEqual(documento.secciones["decisi\u00f3n"].cuerpo[0].texto, "x")

    def test_un_retorno_de_carro_suelto_tambien_corta_la_linea(self):
        documento = leer_documento(RUTA, "## Resumen\rx\r\ry\r\nz")
        self.assertEqual([linea.texto for linea in documento.lineas], ["## Resumen", "x", "", "y", "z"])


class ListaDeTest(unittest.TestCase):
    def test_separa_por_comas(self):
        self.assertEqual(lista_de({"adr": "ADR-001 , ADR-002,"}, "adr"), ("ADR-001", "ADR-002"))

    def test_lista_de_campo_vacio(self):
        self.assertEqual(lista_de({"adr": ""}, "adr"), ())

    def test_lista_de_campo_ausente(self):
        self.assertEqual(lista_de({}, "adr"), ())


class BloquesDeCodigoTest(unittest.TestCase):
    def bloques(self, texto):
        return [
            (b.lenguaje, b.linea, [l.texto for l in b.lineas], b.cerrado)
            for b in bloques_de_codigo(leer_documento(RUTA, texto).lineas)
        ]

    def test_una_cerca_mas_larga_contiene_a_una_mas_corta(self):
        self.assertEqual(
            self.bloques("````markdown\n```python\nx\n```\n````"),
            [("markdown", 1, ["```python", "x", "```"], True)],
        )

    def test_una_cerca_mermaid_abre_siempre_aunque_este_dentro_de_otra(self):
        self.assertEqual(
            self.bloques("````markdown\n```mermaid\nx\n```\n````"),
            [("markdown", 1, ["```mermaid", "x", "```"], True), ("mermaid", 2, ["x"], True)],
        )

    def test_mermaid_abre_a_cualquier_sangria(self):
        self.assertEqual(self.bloques("        ~~~mermaid\n a\n~~~"), [("mermaid", 1, [" a"], True)])

    def test_el_cierre_admite_hasta_tres_espacios(self):
        for apertura in ("```mermaid", "  ```mermaid"):
            with self.subTest(apertura):
                self.assertEqual(self.bloques(f"{apertura}\n    ```\n   ````"), [("mermaid", 1, ["    ```"], True)])
        self.assertEqual(self.bloques("```mermaid\n\t```"), [("mermaid", 1, ["\t```"], False)])

    def test_otra_cerca_con_cuatro_espacios_no_abre_ni_cierra(self):
        self.assertEqual(self.bloques("    ```\ntexto"), [])
        self.assertEqual(self.bloques("```\n    ```\n```"), [("", 1, ["    ```"], True)])

    def test_virgulillas_sangria_cita_y_vineta(self):
        self.assertEqual(self.bloques("~~~Mermaid\na\n~~~"), [("mermaid", 1, ["a"], True)])
        self.assertEqual(self.bloques("    ```mermaid\n    a\n```"), [("mermaid", 1, ["    a"], True)])
        self.assertEqual(self.bloques("> ```mermaid\n> a\n> ```"), [("mermaid", 1, ["a"], True)])
        self.assertEqual(self.bloques("- ```mermaid {x}\n  a\n  ```"), [("mermaid", 1, ["  a"], True)])

    def test_una_cita_termina_su_bloque_sin_tragarse_lo_siguiente(self):
        self.assertEqual(
            self.bloques("> ```\n> a\n\n```mermaid\nb\n```"),
            [("", 1, ["a"], False), ("mermaid", 4, ["b"], True)],
        )

    def test_el_codigo_en_linea_no_abre_un_bloque(self):
        self.assertEqual(self.bloques("```a``` y sigue\ntexto"), [])

    def test_sin_cerrar_llega_hasta_el_final(self):
        self.assertEqual(self.bloques("```mermaid\na\nb"), [("mermaid", 1, ["a", "b"], False)])


class SinCodigoTest(unittest.TestCase):
    def test_vacia_cercas_y_cuerpo_sin_mover_las_demas_lineas(self):
        texto = "a\n```\nb\n```\nc\n> ~~~\n> d\n> ~~~\ne\n```mermaid\nf"
        lineas = sin_codigo(leer_documento(RUTA, texto).lineas)
        self.assertEqual(["a", "", "", "", "c", "", "", "", "e", "", ""], [linea.texto for linea in lineas])
        self.assertEqual(list(range(1, 12)), [linea.numero for linea in lineas])


class ErrorArqTest(unittest.TestCase):
    def test_arma_el_error_con_su_archivo_y_mensaje(self):
        error = error_arq(RUTA, "AQR-02", 4, id="NFR-001")
        self.assertIsInstance(error, ErrorArq)
        self.assertEqual((error.ruta, error.error.codigo, error.error.linea), (RUTA, "AQR-02", 4))
        self.assertIn("NFR-001", error.error.mensaje)


if __name__ == "__main__":
    unittest.main()

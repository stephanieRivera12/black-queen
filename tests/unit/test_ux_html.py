import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from ux_validador.dominio.html import (
    BloqueEstilo, Enlace, Recurso, leer_pagina, separar_cubre,
)

RUTA = Path("pantalla.html")


def pagina(texto: str):
    return leer_pagina(RUTA, texto)


class SepararCubreTest(unittest.TestCase):
    def test_separa_por_comas_y_espacios_sin_repetidos(self):
        self.assertEqual(("US-001", "US-002"), separar_cubre("US-001,US-002  US-001"))

    def test_valor_vacio_da_tupla_vacia(self):
        self.assertEqual((), separar_cubre("  , "))


class CabeceraTest(unittest.TestCase):
    def test_lee_data_cubre_del_body(self):
        self.assertEqual(("US-001", "FR-004"), pagina('<body data-cubre="US-001 FR-004">').cubre)

    def test_sin_data_cubre_es_none(self):
        self.assertIsNone(pagina("<body></body>").cubre)

    def test_detecta_viewport(self):
        self.assertTrue(pagina('<meta name="viewport" content="width=device-width">').viewport)
        self.assertFalse(pagina("<p>hola</p>").viewport)

    def test_lee_estado(self):
        self.assertEqual("aprobado", pagina('<meta name="estado" content="aprobado">').estado)
        self.assertIsNone(pagina("<p>x</p>").estado)

    def test_conserva_la_ruta(self):
        self.assertEqual(RUTA, pagina("").ruta)


class RecursosTest(unittest.TestCase):
    def test_junta_los_recursos_de_cada_etiqueta(self):
        texto = (
            '<script src="a.js"></script><link rel="stylesheet" href="b.css">'
            '<img src="c.png"><video src="d.mp4"></video><audio src="e.mp3"></audio>'
            '<iframe src="f.html"></iframe><video><source src="g.webm"></video>'
        )
        recursos = {(r.etiqueta, r.url) for r in pagina(texto).recursos}
        self.assertEqual({
            ("script", "a.js"), ("link", "b.css"), ("img", "c.png"), ("video", "d.mp4"),
            ("audio", "e.mp3"), ("iframe", "f.html"), ("source", "g.webm"),
        }, recursos)

    def test_link_conserva_su_rel(self):
        recurso = pagina('<link rel="Stylesheet" href="b.css">').recursos[0]
        self.assertEqual("stylesheet", recurso.rel)

    def test_etiqueta_en_mayusculas_y_url_con_espacios(self):
        recurso = pagina('<IMG SRC="  //x.com/a.png ">').recursos[0]
        self.assertEqual(("img", "//x.com/a.png"), (recurso.etiqueta, recurso.url))

    def test_atributo_sin_valor_se_ignora(self):
        self.assertEqual((), pagina("<img src>").recursos)

    def test_enlaces_son_navegacion_y_no_recursos(self):
        resultado = pagina('<a href="#paso-2">x</a><a href="otra.html">y</a>')
        self.assertEqual(("#paso-2", "otra.html"), tuple(e.url for e in resultado.enlaces))
        self.assertEqual((), resultado.recursos)


class EstilosTest(unittest.TestCase):
    def test_separa_style_de_atributo(self):
        texto = '<style>a { color: red }</style><p style="color: blue">x</p>'
        bloque, atributo = pagina(texto).estilos
        self.assertEqual(("a { color: red }", False), (bloque.texto, bloque.en_atributo))
        self.assertEqual(("color: blue", True), (atributo.texto, atributo.en_atributo))

    def test_style_con_import_conserva_el_texto_completo(self):
        texto = '<style>@import url("https://x.com/a.css");\na{}</style>'
        self.assertIn('@import url("https://x.com/a.css")', pagina(texto).estilos[0].texto)

    def test_style_en_varias_porciones_se_junta(self):
        self.assertEqual("a{}\nb{}", pagina("<style>a{}\nb{}</style>").estilos[0].texto)


class LineasTest(unittest.TestCase):
    def test_numeros_de_linea(self):
        texto = '<html>\n<head>\n<script src="a.js"></script>\n<style>\na{}\n</style>\n</head>\n<body>\n<a href="x.html">x</a>\n<p style="color:red">y</p>\n'
        resultado = pagina(texto)
        self.assertEqual(3, resultado.recursos[0].linea)
        self.assertEqual(4, resultado.estilos[0].linea)
        self.assertEqual(9, resultado.enlaces[0].linea)
        self.assertEqual(10, resultado.estilos[1].linea)


class HtmlMalFormadoTest(unittest.TestCase):
    def test_html_cortado_no_lanza_y_devuelve_lo_leido(self):
        resultado = pagina('<body data-cubre="US-001"><img src="a.png"><a href="x.html')
        self.assertEqual(("US-001",), resultado.cubre)
        self.assertEqual("a.png", resultado.recursos[0].url)

    def test_basura_no_lanza(self):
        for texto in ("", "<<<>>>", "<script", "<style>a{", "<!--", "<a href=>", "\x00<img src='"):
            with self.subTest(texto):
                self.assertEqual(RUTA, pagina(texto).ruta)

    def test_resultado_es_inmutable(self):
        resultado = pagina('<img src="a.png">')
        with self.assertRaises(Exception):
            resultado.viewport = True
        self.assertIsInstance(resultado.recursos, tuple)
        self.assertEqual(Recurso("img", "a.png", 1, ""), resultado.recursos[0])
        self.assertEqual(Enlace("x", 1), pagina('<a href="x">').enlaces[0])
        self.assertEqual(BloqueEstilo("a{}", False, 1), pagina("<style>a{}</style>").estilos[0])


class RecursosOcultosTest(unittest.TestCase):
    def test_object_embed_poster_y_base(self):
        texto = '<base href="//x.com/"><object data="a.swf"></object><embed src="b.swf"><video poster="c.png"></video>'
        recursos = {(r.etiqueta, r.url) for r in pagina(texto).recursos}
        self.assertEqual({("base", "//x.com/"), ("object", "a.swf"), ("embed", "b.swf"), ("video", "c.png")}, recursos)

    def test_srcset_de_img_y_source_se_parte_por_candidato(self):
        texto = '<img srcset="a.png 1x, //x.com/b.png 2x,c.png"><source srcset="d.webp 480w">'
        urls = [(r.etiqueta, r.url) for r in pagina(texto).recursos]
        self.assertEqual([("img", "a.png"), ("img", "//x.com/b.png"), ("img", "c.png"), ("source", "d.webp")], urls)

    def test_meta_refresh_aporta_la_url_de_content(self):
        for contenido in ("0;url=https://x.com/a", "5; URL = 'https://x.com/a'"):
            with self.subTest(contenido):
                recurso = pagina(f'<meta http-equiv="Refresh" content="{contenido}">').recursos[0]
                self.assertEqual(("meta-refresh", "https://x.com/a"), (recurso.etiqueta, recurso.url))

    def test_meta_refresh_sin_url_no_aporta_recurso(self):
        self.assertEqual((), pagina('<meta http-equiv="refresh" content="30">').recursos)


class ScriptsEnLineaTest(unittest.TestCase):
    def test_script_sin_src_o_con_contenido(self):
        texto = '<script>a()</script>\n<script src="a.js"></script>\n<script src="b.js">x()</script>\n<script></script>'
        self.assertEqual((1, 3, 4), pagina(texto).scripts_en_linea)

    def test_atributos_on_en_cualquier_etiqueta(self):
        texto = '<body onload="a()">\n<a href="x" OnClick="b()">y</a>\n<p onmouseover=c()>z</p>'
        self.assertEqual((1, 2, 3), pagina(texto).scripts_en_linea)

    def test_pagina_limpia_no_tiene_scripts_en_linea(self):
        self.assertEqual((), pagina('<script src="a.js"></script><p class="one">x</p>').scripts_en_linea)

    def test_script_sin_cerrar_cuenta(self):
        self.assertEqual((1,), pagina("<script>alert(1)").scripts_en_linea)


class MenoresTest(unittest.TestCase):
    def test_linea_de_etiqueta_en_varias_lineas(self):
        self.assertEqual(2, pagina('<p>\n<img\n  alt="x"\n  src="a.png">').recursos[0].linea)

    def test_atributo_style_en_mayusculas(self):
        self.assertEqual("color:red", pagina('<P STYLE="color:red">').estilos[0].texto)

    def test_body_duplicado_conserva_el_ultimo_data_cubre(self):
        self.assertEqual(("US-002",), pagina('<body data-cubre="US-001"><body data-cubre="US-002">').cubre)


if __name__ == "__main__":
    unittest.main()

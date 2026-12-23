import unittest
from pathlib import Path, PureWindowsPath

from tests import contexto  # noqa: F401
from tests.contexto import RUTA_EJEMPLOS_UX, leer_ejemplo_ux
from tests.mutaciones import aplicar
from tests.mutaciones_ux import CASOS_UXP, CUALQUIER_LINEA, PRIMERA_LINEA
from ux_validador.dominio.design import leer_diseno
from ux_validador.dominio.html import (
    BloqueEstilo, Enlace, Recurso, leer_pagina, separar_cubre,
)
from ux_validador.dominio.reglas.html import reglas_pagina
from ux_validador.dominio.tokens_css import generar_tokens_css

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

    def test_url_con_espacios_internos_se_lee_entera(self):
        recurso = pagina('<img src="ht&#9;tps://x.com/a.png">').recursos[0]
        self.assertEqual("ht\ttps://x.com/a.png", recurso.url)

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


CARPETA = Path("docs/ux/taller")
PAGINAS_EJEMPLO = ("prototipo/index.html", "prototipo/inicio.html", "prototipo/aviso.html", "sistema-de-diseno.html")
EXISTENTES = frozenset(CARPETA / nombre for nombre in PAGINAS_EJEMPLO + ("tokens.css",))
CABECERA = '<meta name="viewport" content="width=device-width"><link rel="stylesheet" href="../tokens.css">'
PANTALLA = CARPETA / "prototipo" / "p.html"


def errores_del_texto(texto, ruta=PANTALLA, existentes=EXISTENTES):
    return reglas_pagina(leer_pagina(ruta, texto), CARPETA, lambda destino: destino in existentes)


def codigos_de(cuerpo, ruta=PANTALLA):
    return {e.codigo for e in errores_del_texto(CABECERA + cuerpo, ruta)}


def errores_del_ejemplo(nombre, texto):
    return reglas_pagina(leer_pagina(CARPETA / nombre, texto), CARPETA, lambda destino: destino in EXISTENTES)


def linea_con(texto, marca):
    return next(i for i, linea in enumerate(texto.split("\n"), 1) if marca in linea)


class EjemploValidoTest(unittest.TestCase):
    def test_cada_pagina_del_ejemplo_da_cero_errores(self):
        for nombre in PAGINAS_EJEMPLO:
            with self.subTest(nombre):
                self.assertEqual((), errores_del_ejemplo(nombre, leer_ejemplo_ux(nombre)))

    def test_ejemplo_tokens_css_al_dia(self):
        esperado = generar_tokens_css(leer_diseno(leer_ejemplo_ux("DESIGN.md")))
        guardado = (RUTA_EJEMPLOS_UX / "tokens.css").read_bytes().decode("utf-8")
        self.assertEqual(esperado, guardado)

    def test_ejemplo_no_usa_scripts_ni_mas_hosts_que_las_fuentes(self):
        for nombre in PAGINAS_EJEMPLO:
            with self.subTest(nombre):
                pagina_leida = leer_pagina(Path(nombre), leer_ejemplo_ux(nombre))
                self.assertEqual((), pagina_leida.scripts_en_linea)
                self.assertTrue(pagina_leida.viewport)

    def test_pantallas_del_ejemplo_cubren_las_historias(self):
        cubiertas = {
            historia
            for nombre in PAGINAS_EJEMPLO
            for historia in (leer_pagina(Path(nombre), leer_ejemplo_ux(nombre)).cubre or ())
        }
        self.assertEqual({f"US-00{n}" for n in range(1, 6)}, cubiertas)

    def test_index_y_catalogo_no_llevan_data_cubre(self):
        for nombre in ("prototipo/index.html", "sistema-de-diseno.html"):
            self.assertIsNone(leer_pagina(Path(nombre), leer_ejemplo_ux(nombre)).cubre)


class MutacionesHtmlTest(unittest.TestCase):
    def test_cada_mutacion_da_su_codigo_y_su_linea(self):
        for clave, caso in CASOS_UXP.items():
            with self.subTest(clave):
                texto = aplicar(leer_ejemplo_ux(caso.pagina), caso.mutacion)
                errores = errores_del_ejemplo(caso.pagina, texto)
                self.assertEqual(set(caso.esperado), {e.codigo for e in errores})
                for codigo, donde in caso.esperado.items():
                    esperada = 1 if donde == PRIMERA_LINEA else linea_con(texto, donde[0]) + donde[1]
                    self.assertIn(esperada, [e.linea for e in errores if e.codigo == codigo])

    def test_hay_mutacion_para_cada_codigo(self):
        codigos = {codigo for caso in CASOS_UXP.values() for codigo in caso.esperado}
        self.assertEqual({f"UXP-0{n}" for n in range(1, 7)}, codigos)


class ViewportYTokensTest(unittest.TestCase):
    def test_sin_viewport_es_uxp_01(self):
        texto = '<link rel="stylesheet" href="../tokens.css">'
        self.assertEqual({"UXP-01"}, {e.codigo for e in errores_del_texto(texto)})

    def test_sin_tokens_es_uxp_02_y_pide_la_ruta_que_toca(self):
        (error,) = errores_del_texto('<meta name="viewport" content="x">')
        self.assertEqual("UXP-02", error.codigo)
        self.assertIn("../tokens.css", error.arreglo)

    def test_el_catalogo_enlaza_tokens_css_sin_subir(self):
        catalogo = CARPETA / "sistema-de-diseno.html"
        bien = '<meta name="viewport" content="x"><link rel="stylesheet" href="tokens.css">'
        mal = '<meta name="viewport" content="x"><link rel="stylesheet" href="../tokens.css">'
        self.assertEqual((), errores_del_texto(bien, catalogo))
        self.assertIn("UXP-02", {e.codigo for e in errores_del_texto(mal, catalogo)})

    def test_enlazar_otro_tokens_css_no_cuenta(self):
        for href in ("otro/tokens.css", "https://fonts.googleapis.com/tokens.css", "../../tokens.css"):
            with self.subTest(href):
                texto = f'<meta name="viewport" content="x"><link rel="stylesheet" href="{href}">'
                self.assertIn("UXP-02", {e.codigo for e in errores_del_texto(texto)})

    def test_tokens_con_consulta_o_ruta_con_puntos_cuenta(self):
        texto = '<meta name="viewport" content="x"><link rel="stylesheet" href="./../prototipo/../tokens.css?v=2">'
        self.assertEqual((), errores_del_texto(texto))


class RecursosExternosTest(unittest.TestCase):
    def test_recursos_disfrazados_se_rechazan(self):
        casos = (
            '<script src="//cdn.x.com/a.js"></script>',
            '<link rel="stylesheet" href="HTTPS://evil.com/a.css">',
            '<style>@import url("https://x.com/a.css");</style>',
            '<style>@import "https://x.com/a.css";</style>',
            '<style>@IMPORT URL( https://x.com/a.css );</style>',
            '<p style="background: url(https://x.com/i.png)"></p>',
            "<p style=\"background: URL('//x.com/i.png')\"></p>",
            '<style>a { background: u\\72l(https://x.com/a.png) }</style>',
            '<style>a { background: /* x */ url(http://x.com/a.png) }</style>',
            '<img src="http://x.com/a.png">',
            '<img src="\\\\x.com/a.png">',
            '<img src="ht&#9;tps://x.com/a.png">',
            '<img srcset="https://x.com/b.png 2x">',
            '<link rel="icon" href="https://evil.com/x.ico">',
            '<link rel="preload" href="https://fonts.googleapis.com.evil.com/a">',
            '<link rel="stylesheet" href="https://fonts.googleapis.com@evil.com/a.css">',
            '<video poster="https://x.com/p.png"></video>',
            '<base href="https://evil.com/">',
            '<meta http-equiv="refresh" content="0; url=https://evil.com">',
            '<object data="https://evil.com/x"></object>',
            '<embed src="https://evil.com/x">',
            '<iframe src="https://fonts.googleapis.com/x"></iframe>',
            '<img src="ftp://x.com/a.png">',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual({"UXP-04"}, codigos_de(caso))

    def test_fuentes_permitidas_pasan(self):
        casos = (
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">',
            '<link rel="preconnect" href="https://fonts.gstatic.com">',
            '<link href="//fonts.bunny.net/css?family=Inter" rel="stylesheet">',
            '<style>@import url("https://fonts.googleapis.com/css2?family=Inter");</style>',
            '<style>@font-face { src: url(https://fonts.gstatic.com/s/inter.woff2) }</style>',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(set(), codigos_de(caso))

    def test_recursos_locales_pasan(self):
        casos = ('<style>a { background: url(fondo.png) }</style>',
                 '<iframe src="inicio.html"></iframe>', '<p style="color: var(--color-ink)">x</p>')
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(set(), codigos_de(caso))

    def test_todo_script_con_src_se_rechaza_aunque_sea_local(self):
        self.assertEqual({"UXP-04"}, codigos_de('<script src="app.js"></script>'))

    def test_scripts_en_linea_y_manejadores_se_rechazan_en_su_linea(self):
        texto = CABECERA + '\n<script>alert(1)</script>\n<button onclick="x()">a</button>'
        errores = [e for e in errores_del_texto(texto) if e.codigo == "UXP-04"]
        self.assertEqual([2, 3], [e.linea for e in errores])

    def test_el_mensaje_nombra_el_recurso(self):
        (error,) = (e for e in errores_del_texto(CABECERA + '<img src="http://x.com/a.png">'))
        self.assertIn("http://x.com/a.png", error.mensaje)


class CargasExternasRestantesTest(unittest.TestCase):
    def test_lector_captura_los_atributos_que_cargan_o_envian(self):
        texto = (
            '<form action="https://x.com/a"></form><button formaction="//x.com/b"></button>'
            '<input formaction="https://x.com/c"><svg><use href="https://x.com/d#i"></use>'
            '<use xlink:href="https://x.com/e#i"></use></svg><a href="ok.html" ping="https://x.com/p https://y.com/q">x</a>'
        )
        urls = {(r.etiqueta, r.url) for r in pagina(texto).recursos}
        self.assertEqual({
            ("form", "https://x.com/a"), ("button", "//x.com/b"), ("input", "https://x.com/c"),
            ("use", "https://x.com/d#i"), ("use", "https://x.com/e#i"),
            ("a", "https://x.com/p"), ("a", "https://y.com/q"),
        }, urls)

    def test_esos_atributos_externos_son_uxp_04(self):
        casos = (
            '<form action="https://x.com/a"></form>',
            '<button formaction="//x.com/b"></button>',
            '<input formaction="https://x.com/c">',
            '<svg><use href="https://x.com/d#i"></use></svg>',
            '<svg><use xlink:href="https://x.com/e#i"></use></svg>',
            '<a href="inicio.html" ping="https://x.com/p">x</a>',
            '<form action="https://fonts.googleapis.com/x"></form>',
        )
        existentes = EXISTENTES | {PANTALLA.parent / "inicio.html"}
        for caso in casos:
            with self.subTest(caso):
                errores = errores_del_texto(CABECERA + caso, existentes=existentes)
                self.assertEqual({"UXP-04"}, {e.codigo for e in errores})

    def test_form_y_use_locales_pasan(self):
        casos = ('<form action=""></form>', '<form action="#"></form>', '<svg><use href="#icono"></use></svg>')
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(set(), codigos_de(caso))

    def test_formaction_con_javascript_es_uxp_05(self):
        self.assertEqual({"UXP-05"}, codigos_de('<button formaction="javascript:alert(1)"></button>'))

    def test_image_set_con_cadenas_sueltas_es_uxp_04(self):
        casos = (
            '<style>a { background: image-set("https://x.com/a.png" 1x) }</style>',
            "<style>a { background: image-set('//x.com/a.png' 1x, 'b.png' 2x) }</style>",
            '<style>a { background: -webkit-image-set(url(a.png) 1x, "http://x.com/b.png" 2x) }</style>',
            '<p style="background: image-set(\'https://x.com/a.png\' 1x)"></p>',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual({"UXP-04"}, codigos_de(caso))

    def test_image_set_local_pasa(self):
        self.assertEqual(set(), codigos_de('<style>a { background: image-set("a.png" 1x, "b.png" 2x) }</style>'))

    def test_recurso_local_inexistente_o_fuera_es_uxp_06(self):
        casos = (
            '<img src="falta.png">', '<link rel="stylesheet" href="falta.css">', '<picture><source src="falta.webp"></picture>',
            '<img src="../../fuera.png">', '<img src="/etc/passwd">', '<img srcset="falta.png 1x">',
            '<link rel="icon" href="..%2f..%2ffuera.ico">',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual({"UXP-06"}, codigos_de(caso))

    def test_recurso_local_existente_pasa(self):
        existentes = EXISTENTES | {PANTALLA.parent / "foto.png"}
        texto = CABECERA + '<img src="foto.png"><img src="foto.png?v=2"><img src="#"><a href="foto.png">x</a>'
        self.assertEqual((), errores_del_texto(texto, existentes=existentes))

    def test_el_enlace_a_tokens_no_se_comprueba_dos_veces(self):
        sin_tokens = EXISTENTES - {CARPETA / "tokens.css"}
        self.assertEqual((), errores_del_texto(CABECERA, existentes=sin_tokens))

    def test_recurso_externo_no_duplica_con_uxp_06(self):
        self.assertEqual({"UXP-04"}, codigos_de('<img src="data:image/png;base64,AAAA">'))
        self.assertEqual({"UXP-04"}, codigos_de('<img src="blob:https://x.com/1">'))


class EnlacesTest(unittest.TestCase):
    def test_enlaces_que_salen_o_no_existen_son_uxp_06(self):
        casos = (
            '<a href="../../prd/taller/prd.md">x</a>',
            '<a href="../../../etc/passwd">x</a>',
            '<a href="/etc/passwd">x</a>',
            '<a href="..%2f..%2fprd.md">x</a>',
            '<a href="..\\..\\prd.md">x</a>',
            '<a href="pantalla-que-no-existe.html">x</a>',
            '<a href="file:///etc/passwd">x</a>',
            '<a href="data:text/html,hola">x</a>',
            '<a href="./../../x.html">x</a>',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual({"UXP-06"}, codigos_de(caso))

    def test_enlace_a_archivo_existente_fuera_de_la_carpeta_es_uxp_06(self):
        errores = reglas_pagina(
            leer_pagina(PANTALLA, CABECERA + '<a href="../../otro.html">x</a>'), CARPETA, lambda destino: True
        )
        self.assertEqual(["UXP-06"], [e.codigo for e in errores])

    def test_javascript_es_uxp_05_en_cualquier_url(self):
        casos = (
            '<a href="javascript:alert(1)">x</a>',
            '<a href="JaVaScRiPt:alert(1)">x</a>',
            '<a href="  javascript:alert(1)">x</a>',
            '<a href="java&#9;script:alert(1)">x</a>',
            '<a href="&#106;avascript:alert(1)">x</a>',
            '<iframe src="javascript:alert(1)"></iframe>',
            '<p style="background: url(javascript:alert(1))">x</p>',
            '<meta http-equiv="refresh" content="0; url=javascript:alert(1)">',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual({"UXP-05"}, codigos_de(caso))

    def test_enlaces_permitidos_pasan(self):
        casos = (
            '<a href="#paso-2">x</a>', '<a href="">x</a>', '<a href="https://ejemplo.com">x</a>',
            '<a href="//ejemplo.com/a">x</a>', '<a href="mailto:ana@ejemplo.com">x</a>',
            '<a href="tel:+34600000000">x</a>', '<a href="inicio.html"></a>',
            '<a href="index.html#arriba">x</a>', '<a href="index.html?x=1">x</a>',
            '<a href="../sistema-de-diseno.html">x</a>', '<a href="?solo=consulta">x</a>',
        )
        existentes = EXISTENTES | {PANTALLA.parent / "inicio.html"}
        for caso in casos:
            with self.subTest(caso):
                errores = errores_del_texto(CABECERA + caso, existentes=existentes | {PANTALLA.parent / "index.html"})
                self.assertEqual([], [e.codigo for e in errores])

    def test_el_mensaje_dice_cual_enlace_y_por_que(self):
        (error,) = errores_del_texto(CABECERA + '<a href="nada.html">x</a>')
        self.assertIn("nada.html", error.mensaje)
        self.assertIn("no existe", error.mensaje)
        (error,) = errores_del_texto(CABECERA + '<a href="../../x.md">x</a>')
        self.assertIn("sale de la carpeta", error.mensaje)

    def test_el_destino_no_toca_el_disco(self):
        vistos = []
        reglas_pagina(
            leer_pagina(PANTALLA, CABECERA + '<a href="a.html">x</a>'), CARPETA, lambda d: vistos.append(d) or True
        )
        self.assertEqual([PANTALLA.parent / "a.html"], vistos)


class ColoresSueltosTest(unittest.TestCase):
    def test_colores_sueltos_se_rechazan_en_style_y_en_atributo(self):
        valores = (
            "#fff", "#FFF", "#ffff", "#FFFFFF", "#FFFFFF80", "rgb(0 0 0 / 50%)", "RGB(0,0,0)", "rgba(0,0,0,.5)",
            "hsl(10,20%,30%)", "HSLA(10 20% 30% / 1)", "var(--color-ink, #fff)",
        )
        for valor in valores:
            with self.subTest(valor):
                self.assertEqual({"UXP-03"}, codigos_de(f'<p style="color: {valor}">x</p>'))
                self.assertEqual({"UXP-03"}, codigos_de(f"<style>.a {{ color: {valor}; }}</style>"))

    def test_color_dentro_de_media_fuera_de_root_se_rechaza(self):
        texto = "<style>@media (min-width: 1024px) { .a { color: #fff } }</style>"
        self.assertEqual({"UXP-03"}, codigos_de(texto))

    def test_root_pegado_a_otra_regla_no_oculta_el_color(self):
        texto = "<style>:root { --a: #fff } .a { color: #000 }</style>"
        errores = [e for e in errores_del_texto(CABECERA + texto) if e.codigo == "UXP-03"]
        self.assertEqual(1, len(errores))
        self.assertIn("#000", errores[0].mensaje)

    def test_permitidos_pasan(self):
        casos = (
            '<p style="color: var(--color-primary)">x</p>',
            "<style>.a { color: var(--color-primary); } #abc { margin: 0 }</style>",
            '<a href="#fff">#fff</a>',
            "<p>#1 en ventas</p>",
            "<p>Usa el color #FFFFFF o rgb(0,0,0)</p>",
            "<style>:root { --x: #fff; --y: rgb(0 0 0); }</style>",
            "<style>/* #fff */ .a { margin: 0 }</style>",
            '<p style="margin: 0">x</p>',
            '<p style="background: url(#grad)">x</p>',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(set(), codigos_de(caso))

    def test_el_error_nombra_el_color(self):
        (error,) = (e for e in errores_del_texto(CABECERA + '<p style="color:#FFFFFF80">x</p>'))
        self.assertIn("#FFFFFF80", error.mensaje)


class PaginaVaciaTest(unittest.TestCase):
    def test_pagina_vacia_da_viewport_y_tokens(self):
        self.assertEqual(["UXP-01", "UXP-02"], sorted(e.codigo for e in errores_del_texto("")))

    def test_html_roto_no_revienta(self):
        self.assertIsInstance(errores_del_texto(CABECERA + "<a href=<<>"), tuple)


class ViasIndirectasTest(unittest.TestCase):
    """El spec 5.6 prohíbe todo recurso de otro dominio, lo cargue la etiqueta que lo cargue."""

    def test_toda_etiqueta_que_carga_de_fuera_es_uxp_04(self):
        casos = (
            '<input type="image" src="https://x.com/a.png">',
            '<svg><image href="https://x.com/a.png"/></svg>',
            '<svg><image xlink:href="https://x.com/a.png"/></svg>',
            '<svg><feImage href="https://x.com/a.png"/></svg>',
            '<video><track src="https://x.com/a.vtt"></video>',
            '<frame src="https://x.com/a.html">',
            '<body background="https://x.com/a.png">',
            '<link rel="preload" as="image" imagesrcset="https://x.com/a.png 1x">',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual({"UXP-04"}, codigos_de(caso))

    def test_un_documento_incrustado_en_srcdoc_es_uxp_04(self):
        self.assertEqual({"UXP-04"}, codigos_de('<iframe srcdoc="&lt;script&gt;1&lt;/script&gt;"></iframe>'))

    def test_javascript_en_enlaces_de_svg_y_de_mapa_es_uxp_05(self):
        for caso in ('<svg><a xlink:href="javascript:x()">a</a></svg>', '<area href="javascript:x()">'):
            with self.subTest(caso):
                self.assertEqual({"UXP-05"}, codigos_de(caso))

    def test_el_arreglo_nombra_la_carpeta_con_barras_normales_en_windows(self):
        pagina_rota = leer_pagina(PANTALLA, CABECERA + '<a href="no-existe.html">x</a>')
        errores = reglas_pagina(pagina_rota, PureWindowsPath("docs/ux/taller"), lambda _destino: False)
        self.assertIn("docs/ux/taller", next(e.arreglo for e in errores if e.codigo == "UXP-06"))

    def test_enlace_roto_de_un_mapa_es_uxp_06(self):
        self.assertEqual({"UXP-06"}, codigos_de('<area href="no-existe.html">'))

    def test_url_externa_en_un_atributo_de_svg_es_uxp_04(self):
        self.assertEqual({"UXP-04"}, codigos_de('<svg><rect fill="url(https://x.com/a.svg#b)"/></svg>'))

    def test_color_suelto_en_un_atributo_de_svg_es_uxp_03(self):
        self.assertEqual({"UXP-03"}, codigos_de('<svg><rect fill="#ff0000"/></svg>'))

    def test_svg_con_tokens_y_referencias_propias_pasa(self):
        casos = (
            '<svg><rect fill="var(--color-ink)" stroke="currentColor"/></svg>',
            '<svg><rect fill="url(#trama)" mask="url(#recorte)"/></svg>',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(set(), codigos_de(caso))


if __name__ == "__main__":
    unittest.main()

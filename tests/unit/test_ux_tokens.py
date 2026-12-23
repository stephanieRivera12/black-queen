import unittest

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo_ux
from tests.mutaciones import Mutacion, aplicar
from tests.mutaciones_ux import CASOS_UX, CODIGOS_EN_MODO_EXISTENTE, CUALQUIER_LINEA, PRIMERA_LINEA
from ux_validador.dominio.design import leer_diseno
from ux_validador.dominio.reglas.design import reglas_design
from ux_validador.dominio.tipos import TipoProyecto
from ux_validador.dominio.tokens_css import colores_de_tokens, generar_tokens_css

NOMBRE_EJEMPLO = "DESIGN.md"


def errores_de(texto: str, proyecto: TipoProyecto):
    return reglas_design(leer_diseno(texto), proyecto)


def linea_de(texto: str, marca: str) -> int:
    return next(i for i, linea in enumerate(texto.split("\n"), 1) if marca in linea)


class EjemploValidoTest(unittest.TestCase):
    def test_ejemplo_valido_en_los_dos_modos(self):
        texto = leer_ejemplo_ux(NOMBRE_EJEMPLO)
        for proyecto in TipoProyecto:
            with self.subTest(proyecto):
                self.assertEqual((), errores_de(texto, proyecto))


class MutacionesTest(unittest.TestCase):
    def test_mutaciones_dan_su_codigo_y_su_linea(self):
        for clave, caso in CASOS_UX.items():
            with self.subTest(clave):
                texto = aplicar(leer_ejemplo_ux(NOMBRE_EJEMPLO), caso.mutacion)
                errores = errores_de(texto, TipoProyecto.NUEVO)
                self.assertEqual(set(caso.esperado), {e.codigo for e in errores})
                for codigo, donde in caso.esperado.items():
                    self.assertIn(_linea_esperada(texto, donde), _lineas(errores, codigo, donde))

    def test_modo_existente_exige_solo_su_subconjunto(self):
        for clave, caso in CASOS_UX.items():
            with self.subTest(clave):
                texto = aplicar(leer_ejemplo_ux(NOMBRE_EJEMPLO), caso.mutacion)
                codigos = {e.codigo for e in errores_de(texto, TipoProyecto.EXISTENTE)}
                self.assertEqual(set(caso.esperado) & set(CODIGOS_EN_MODO_EXISTENTE), codigos)

    def test_cada_codigo_tiene_su_mutacion(self):
        codigos = {codigo for caso in CASOS_UX.values() for codigo in caso.esperado}
        self.assertTrue({f"UXD-0{n}" for n in range(1, 7)} <= codigos)

    def test_mensaje_de_referencia_dice_cual_falta(self):
        texto = aplicar(leer_ejemplo_ux(NOMBRE_EJEMPLO), CASOS_UX["UXD-05"].mutacion)
        (error,) = errores_de(texto, TipoProyecto.NUEVO)
        self.assertIn("{colors.info-edge}", error.mensaje)


def _linea_esperada(texto, donde):
    if donde == PRIMERA_LINEA:
        return 1
    if donde == CUALQUIER_LINEA:
        return None
    marca, desplazamiento = donde
    return linea_de(texto, marca) + desplazamiento


def _lineas(errores, codigo, donde):
    lineas = [e.linea for e in errores if e.codigo == codigo]
    return lineas + [None] if donde == CUALQUIER_LINEA else lineas


class ExistenteNoExigeObligatoriosTest(unittest.TestCase):
    def sin_toast_ni_warning(self) -> str:
        texto = leer_ejemplo_ux(NOMBRE_EJEMPLO)
        for tres in ("warning", "warning-bg", "warning-border"):
            texto = aplicar(texto, Mutacion(_fila_de_color(texto, tres), ""))
        return aplicar(texto, Mutacion("### toast\n", "### toasts\n"))

    def test_existente_da_cero_errores(self):
        self.assertEqual((), errores_de(self.sin_toast_ni_warning(), TipoProyecto.EXISTENTE))

    def test_nuevo_pide_el_token_y_el_componente(self):
        codigos = {e.codigo for e in errores_de(self.sin_toast_ni_warning(), TipoProyecto.NUEVO)}
        self.assertEqual({"UXD-03", "UXD-04"}, codigos)


def _fila_de_color(texto: str, nombre: str) -> str:
    return next(l for l in texto.split("\n") if l.startswith(f"| {nombre} |")) + "\n"


class TokensCssTest(unittest.TestCase):
    def setUp(self):
        self.diseno = leer_diseno(leer_ejemplo_ux(NOMBRE_EJEMPLO))
        self.css = generar_tokens_css(self.diseno)

    def test_contiene_un_color_con_su_valor(self):
        self.assertIn("--color-primary: #5B6B2F;", self.css)

    def test_una_fila_de_la_escala_da_tres_variables(self):
        for sufijo, valor in (("size", "16px"), ("line-height", "24px"), ("letter-spacing", "0")):
            self.assertIn(f"--type-body-md-{sufijo}: {valor};", self.css)

    def test_es_un_solo_bloque_root_que_termina_en_salto_de_linea(self):
        self.assertTrue(self.css.startswith(":root {\n"))
        self.assertTrue(self.css.endswith("}\n"))
        self.assertEqual(1, self.css.count(":root"))

    def test_sigue_el_orden_del_archivo(self):
        self.assertLess(self.css.index("--color-primary:"), self.css.index("--type-display-lg-size:"))
        self.assertLess(self.css.index("--type-display-lg-size:"), self.css.index("--space-xs:"))

    def test_determinista(self):
        self.assertEqual(self.css, generar_tokens_css(leer_diseno(leer_ejemplo_ux(NOMBRE_EJEMPLO))))

    def test_sin_tokens_da_un_bloque_vacio(self):
        self.assertEqual(":root {\n}\n", generar_tokens_css(leer_diseno("")))

    def test_colores_de_tokens_en_minuscula(self):
        colores = colores_de_tokens(self.diseno)
        self.assertIn("#5b6b2f", colores)
        self.assertIn("rgba(38, 48, 26, 0.5)", colores)
        self.assertNotIn("16px", colores)


VALOR_INYECTADO = "red;} @import url(https://evil.example/x.css);:root{a:b"


class TokensPeligrososTest(unittest.TestCase):
    def test_el_generador_omite_los_valores_que_no_caben_en_css(self):
        texto = leer_ejemplo_ux(NOMBRE_EJEMPLO).replace("#5B6B2F", VALOR_INYECTADO)
        generado = generar_tokens_css(leer_diseno(texto))
        self.assertNotIn("evil.example", generado)
        self.assertNotIn("--color-primary:", generado)
        self.assertIn("--color-ink:", generado)
        self.assertIn("UXD-02", [e.codigo for e in errores_de(texto, TipoProyecto.NUEVO)])

    def test_el_generador_omite_la_fila_de_escala_con_valor_peligroso(self):
        texto = leer_ejemplo_ux(NOMBRE_EJEMPLO)
        base = generar_tokens_css(leer_diseno(texto))
        self.assertIn("-size:", base)
        fila = next(l for l in texto.split("\n") if l.startswith("|") and "--type-" in l)
        peligrosa = fila.replace(fila.split("|")[2].strip(), "1rem; } a {", 1)
        generado = generar_tokens_css(leer_diseno(texto.replace(fila, peligrosa)))
        self.assertNotIn("a {", generado)

    def test_el_ejemplo_sigue_igual_a_su_tokens_css(self):
        generado = generar_tokens_css(leer_diseno(leer_ejemplo_ux(NOMBRE_EJEMPLO)))
        self.assertEqual(generado, leer_ejemplo_ux("tokens.css"))

    def test_un_token_no_puede_cargar_un_recurso(self):
        for valor in ("url(https://evil.example/a)", "URL(//evil.example/a)", "image-set('https://evil.example/a' 1x)"):
            with self.subTest(valor):
                texto = leer_ejemplo_ux(NOMBRE_EJEMPLO).replace("#5B6B2F", valor)
                self.assertNotIn("evil.example", generar_tokens_css(leer_diseno(texto)))
                self.assertIn("UXD-02", [e.codigo for e in errores_de(texto, TipoProyecto.NUEVO)])


if __name__ == "__main__":
    unittest.main()

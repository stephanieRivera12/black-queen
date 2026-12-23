import unittest

from tests import contexto  # noqa: F401
from prd_validador.dominio.markdown import FilaTabla
from ux_validador.dominio.design import leer_diseno, referencias_de
from ux_validador.dominio.tipos import (
    Componente, EscalaTipografica, TipoEntrada, TipoProyecto, Token,
)

DISENO = """---
estado: aprobado
fecha: 2026-12-09
---

# Taller Los Olivos

## Tokens — Colors

| Name | Value | Token | Role |
|---|---|---|---|
| primary | #8A4B2A | --color-primary | Acción principal |
| surface | #FFFFFF | --color-surface | Fondo |

## Tokens — Semantic

| Name | Value | Token | Role |
|---|---|---|---|
| success-bg | #E6F4EA | --color-success-bg | Fondo de éxito |

## Tokens — Typography

### Inter

- **Substitute:** Inter

### Type Scale

| Role | Size | Line Height | Letter Spacing | Token |
|---|---|---|---|---|
| body-md | 16px | 24px | 0 | --type-body-md |

## Tokens — Spacing & Shapes

### Spacing Scale

| Name | Value | Token | Role |
|---|---|---|---|
| sm | 8px | --space-sm | Separación corta |

### Border Radius

| Name | Value | Token | Role |
|---|---|---|---|
| sm | 4px | --radius-sm | Campos |

## Components

### button-primary

- **backgroundColor:** `{colors.primary}`
- **rounded:** `{rounded.sm}`

### toast (nuevo)

- **backgroundColor:** `{colors.success-bg}`

## Do's and Don'ts

- Usa los tokens.

## Layout

| Name | Value | Token | Role |
|---|---|---|---|
| breakpoint-mobile | 640px | --bp-mobile | Mobile |

## States

| Component | State | Changes |
|---|---|---|
| button-primary | hover | Más oscuro |
"""


class LeerDisenoTest(unittest.TestCase):
    def setUp(self):
        self.diseno = leer_diseno(DISENO)

    def test_lee_el_estado_del_frontmatter(self):
        self.assertEqual("aprobado", self.diseno.estado)

    def test_agrupa_colors_y_semantic_en_colors(self):
        nombres = [token.nombre for token in self.diseno.tokens["colors"]]
        self.assertEqual(["primary", "surface", "success-bg"], nombres)

    def test_el_token_trae_valor_variable_y_linea(self):
        primero = self.diseno.tokens["colors"][0]
        self.assertEqual(Token("primary", "#8A4B2A", "--color-primary", 12), primero)

    def test_agrupa_espaciado_formas_y_layout(self):
        self.assertEqual(["sm"], [t.nombre for t in self.diseno.tokens["spacing"]])
        self.assertEqual(["sm"], [t.nombre for t in self.diseno.tokens["rounded"]])
        self.assertEqual(["breakpoint-mobile"], [t.nombre for t in self.diseno.tokens["layout"]])

    def test_lee_la_escala_tipografica_con_sus_cinco_columnas(self):
        self.assertEqual(
            (EscalaTipografica("body-md", "16px", "24px", "0", "--type-body-md", 31),),
            self.diseno.escala,
        )

    def test_componente_nuevo(self):
        toast = self.diseno.componentes[1]
        self.assertEqual("toast", toast.nombre)
        self.assertTrue(toast.nuevo)

    def test_componente_existente_y_propiedades(self):
        boton = self.diseno.componentes[0]
        self.assertFalse(boton.nuevo)
        self.assertEqual(
            {"backgroundColor": "{colors.primary}", "rounded": "{rounded.sm}"}, dict(boton.propiedades)
        )
        self.assertIsInstance(boton, Componente)

    def test_lee_los_estados(self):
        self.assertEqual(1, len(self.diseno.estados))
        self.assertIsInstance(self.diseno.estados[0], FilaTabla)
        self.assertEqual("hover", self.diseno.estados[0].celdas["State"])

    def test_las_secciones_se_indexan_por_titulo_normalizado(self):
        self.assertIn("tokens — colors", self.diseno.secciones)
        self.assertIn("do's and don'ts", self.diseno.secciones)

    def test_titulos_en_otra_capitalizacion(self):
        diseno = leer_diseno(DISENO.replace("## Tokens — Colors", "## TOKENS — colors"))
        self.assertEqual(3, len(diseno.tokens["colors"]))

    def test_texto_con_crlf(self):
        diseno = leer_diseno(DISENO.replace("\n", "\r\n"))
        self.assertEqual("aprobado", diseno.estado)
        self.assertEqual("--color-primary", diseno.tokens["colors"][0].variable)
        self.assertEqual("{colors.primary}", diseno.componentes[0].propiedades["backgroundColor"])

    def test_sin_frontmatter_el_estado_queda_vacio(self):
        self.assertEqual("", leer_diseno("## States\n").estado)

    def test_texto_vacio(self):
        diseno = leer_diseno("")
        self.assertEqual((), diseno.componentes)
        self.assertEqual({}, dict(diseno.tokens))


class TablasSinGrupoTest(unittest.TestCase):
    def test_el_ejemplo_normal_no_tiene_tablas_sin_grupo(self):
        self.assertEqual((), leer_diseno(DISENO).tablas_sin_grupo)

    def test_tabla_directa_bajo_elevation_and_motion(self):
        texto = (
            "## Tokens — Elevation & Motion\n\n"
            "| Name | Value | Token | Role |\n|---|---|---|---|\n| sm | 0 1px | --shadow-sm | Tarjeta |\n"
        )
        diseno = leer_diseno(texto)
        self.assertEqual((3,), diseno.tablas_sin_grupo)
        self.assertEqual({}, dict(diseno.tokens))

    def test_tabla_en_el_preambulo_de_una_seccion_con_subsecciones_por_grupo(self):
        texto = (
            "## Tokens — Spacing & Shapes\n"
            "| Name | Value | Token | Role |\n|---|---|---|---|\n| x | 1px | --x | r |\n"
            "### Spacing Scale\n"
            "| Name | Value | Token | Role |\n|---|---|---|---|\n| sm | 8px | --space-sm | r |\n"
        )
        diseno = leer_diseno(texto)
        self.assertEqual((2,), diseno.tablas_sin_grupo)
        self.assertEqual(["sm"], [t.nombre for t in diseno.tokens["spacing"]])

    def test_tabla_de_escala_fuera_de_type_scale(self):
        texto = (
            "## Tokens — Typography\n"
            "| Role | Size | Line Height | Letter Spacing | Token |\n|---|---|---|---|---|\n"
            "| h1 | 2rem | 1.2 | 0 | --type-h1 |\n"
        )
        diseno = leer_diseno(texto)
        self.assertEqual((2,), diseno.tablas_sin_grupo)
        self.assertEqual((), diseno.escala)

    def test_colors_con_subseccion_conserva_su_grupo_en_el_preambulo(self):
        texto = (
            "## Tokens — Colors\n"
            "| Name | Value | Token | Role |\n|---|---|---|---|\n| primary | #111111 | --color-primary | r |\n"
            "### Brand\n"
            "| Name | Value | Token | Role |\n|---|---|---|---|\n| accent | #222222 | --color-accent | r |\n"
        )
        diseno = leer_diseno(texto)
        self.assertEqual(["primary", "accent"], [t.nombre for t in diseno.tokens["colors"]])
        self.assertEqual((), diseno.tablas_sin_grupo)


    def test_tabla_de_tokens_bajo_type_scale(self):
        texto = (
            "## Tokens — Typography\n\n### Type Scale\n\n"
            "| Name | Value | Token | Role |\n|---|---|---|---|\n| h1 | 2rem | --type-h1 | r |\n"
        )
        diseno = leer_diseno(texto)
        self.assertEqual((5,), diseno.tablas_sin_grupo)
        self.assertEqual((), diseno.escala)


class TablasInvalidasTest(unittest.TestCase):
    def test_el_ejemplo_normal_no_tiene_tablas_invalidas(self):
        self.assertEqual((), leer_diseno(DISENO).tablas_invalidas)

    def test_columnas_distintas_en_una_tabla_de_grupo(self):
        texto = DISENO.replace("| Name | Value | Token | Role |\n|---|---|---|---|\n| sm | 8px", (
            "| Name | Valor | Token | Role |\n|---|---|---|---|\n| sm | 8px"))
        self.assertEqual((37,), leer_diseno(texto).tablas_invalidas)

    def test_layout_no_exige_columnas(self):
        texto = "## Layout\n\n| A | B |\n|---|---|\n| 1 | 2 |\n"
        self.assertEqual((), leer_diseno(texto).tablas_invalidas)


class FamiliasTest(unittest.TestCase):
    def test_lee_las_familias_y_su_substitute(self):
        (familia,) = leer_diseno(DISENO).familias
        self.assertEqual(("Inter", "Inter"), (familia.nombre, familia.substitute))

    def test_familia_sin_substitute(self):
        texto = "## Tokens — Typography\n\n### Lora\n\n- **Role:** Títulos\n"
        self.assertEqual("", leer_diseno(texto).familias[0].substitute)

    def test_type_scale_no_es_una_familia(self):
        texto = "## Tokens — Typography\n\n### Type Scale\n"
        self.assertEqual((), leer_diseno(texto).familias)


class ReferenciasTest(unittest.TestCase):
    def test_devuelve_los_pares_grupo_nombre(self):
        self.assertEqual(
            (("colors", "primary"), ("rounded", "sm")), referencias_de("{colors.primary} {rounded.sm}")
        )

    def test_sin_referencias(self):
        self.assertEqual((), referencias_de("16px"))


class TiposTest(unittest.TestCase):
    def test_tipos_de_entrada_y_de_proyecto(self):
        self.assertEqual(["prd", "spec", "tarea"], [t.value for t in TipoEntrada])
        self.assertEqual(["nuevo", "existente"], [t.value for t in TipoProyecto])


if __name__ == "__main__":
    unittest.main()

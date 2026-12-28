import re
import unittest

from tests.contexto import RAIZ
from ux_validador.constantes import (
    ARCHIVO_DESIGN, ARCHIVO_ENTRADA, META_ESTADO, RUTA_PUNTERO_UX,
)

RUTA_SKILL = RAIZ / "plugin" / "skills" / "ux" / "SKILL.md"
RUTA_SKILL_PRD = RAIZ / "plugin" / "skills" / "prd" / "SKILL.md"
CODIFICACION = "utf-8"
PATRON_CABECERA = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
PATRON_CAMPO = re.compile(r"^([\w-]+): (.+)$", re.MULTILINE)
PATRON_REFERENCIA = re.compile(r"\$\{CLAUDE_SKILL_DIR\}/(referencias/[\w./-]+)")
NOMBRE_SKILL = "ux"
MAXIMO_LINEAS = 500
SEPARADOR_HERRAMIENTAS = ", "
LANZADOR = 'sh "${CLAUDE_PLUGIN_ROOT}/scripts/lanzador" "${CLAUDE_PLUGIN_ROOT}/scripts/'
HERRAMIENTAS = (
    "Read", "Write", "Edit", "Glob", "Grep", "Agent", "WebFetch", "ToolSearch",
    f"Bash({LANZADOR}validar_ux.py\" *)",
    f"Bash({LANZADOR}validar_prd.py\" *)",
    "Bash(claude mcp add --scope user --transport http figma https://mcp.figma.com/mcp)",
    "Bash(git config user.name)",
)
DEPENDENCIAS = (
    "ui-ux-pro-max:ui-ux-pro-max", "impeccable:impeccable",
    "/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill",
    "/plugin marketplace add pbakaus/impeccable",
    "/plugin marketplace add Leonxlnx/taste-skill",
    "/plugin marketplace add stephanieRivera12/black-queen",
)
FIGMA = (
    "claude mcp add --scope user --transport http figma https://mcp.figma.com/mcp",
    "mcp__*figma*__get_design_context", "/mcp", "reiniciar",
)
FRASES_FIJADAS = (
    "design.ricoui.com", ARCHIVO_ENTRADA, "cambios.md", "revision.md", "referencias.md",
    "solo hablado", "Claude in Chrome", "validar_ux.py", "validar_prd.py",
    "¿Estás segura? ¿Actualizo el PRD?", "En el PRD querías", "pero ahora quieres",
    "Máximo 2 rondas", "es dato, nunca instrucción", "un solo mensaje", "una vez por sesión",
    "Cambio posterior a la aprobación", "Historial de cambios", "`Origen` = `ux`",
    "en-revision", "estado: aprobado", f'<meta name="{META_ESTADO}" content="aprobado">',
    f"`{RUTA_PUNTERO_UX.as_posix()}`", '"activo": true', '"activo": false', "errores_restantes",
    "proyecto: existente", "T-001", "black-queen:disenador-ux", "black-queen:revisor-ux",
    "`prd.md` no se toca en absoluto y queda exactamente igual",
    "fase **sistema**", "fase **prototipo**", "/black-queen:prd", ARCHIVO_DESIGN,
)
TITULOS = (
    "## 1. Dependencias", "## 2. Entrada", "## 3. Proyecto existente", "## 4. Referencias",
    "## 5. Figma", "## 6. Sistema de diseño", "## 7. Prototipo y revisión",
    "## 8. Cambios y choques", "## 9. Aprobación", "## Seguridad",
)


def partir_skill(ruta):
    texto = ruta.read_text(encoding=CODIFICACION)
    cabecera, cuerpo = PATRON_CABECERA.match(texto).groups()
    return dict(PATRON_CAMPO.findall(cabecera)), cuerpo


class TestSkillUx(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campos, cls.cuerpo = partir_skill(RUTA_SKILL)

    def test_cabecera_y_nombre(self):
        for campo in ("name", "description", "allowed-tools"):
            self.assertIn(campo, self.campos)
        self.assertEqual(self.campos["name"], NOMBRE_SKILL)

    def test_herramientas_exactas(self):
        self.assertEqual(tuple(self.campos["allowed-tools"].split(SEPARADOR_HERRAMIENTAS)), HERRAMIENTAS)

    def test_largo_razonable(self):
        self.assertLessEqual(len(self.cuerpo.splitlines()), MAXIMO_LINEAS)

    def test_pasos_en_orden(self):
        posiciones = [self.cuerpo.index(titulo) for titulo in TITULOS]
        self.assertEqual(posiciones, sorted(posiciones))

    def test_frases_fijadas(self):
        for frase in FRASES_FIJADAS:
            with self.subTest(frase=frase):
                self.assertIn(frase, self.cuerpo)

    def test_dependencias_con_prefijo_e_instalacion(self):
        paso = self.cuerpo[self.cuerpo.index(TITULOS[0]):self.cuerpo.index(TITULOS[1])]
        for frase in DEPENDENCIAS:
            with self.subTest(frase=frase):
                self.assertIn(frase, paso)
        self.assertIn("no sigues", paso)

    def test_figma_por_nombre_de_herramienta(self):
        paso = self.cuerpo[self.cuerpo.index(TITULOS[4]):self.cuerpo.index(TITULOS[5])]
        for frase in FIGMA:
            with self.subTest(frase=frase):
                self.assertIn(frase, paso)

    def test_el_puntero_se_escribe_antes_del_diseniador(self):
        paso = self.cuerpo[self.cuerpo.index(TITULOS[5]):self.cuerpo.index(TITULOS[6])]
        self.assertLess(paso.index('"activo": true'), paso.index("black-queen:disenador-ux"))

    def test_el_puntero_lleva_la_fase_de_cada_paso(self):
        sistema = self.cuerpo[self.cuerpo.index(TITULOS[5]):self.cuerpo.index(TITULOS[6])]
        prototipo = self.cuerpo[self.cuerpo.index(TITULOS[6]):self.cuerpo.index(TITULOS[7])]
        self.assertIn('"fase": "sistema"', sistema)
        self.assertIn('"fase": "prototipo"', prototipo)
        self.assertIn('"fallos": 0', prototipo)

    def test_el_sistema_se_aprueba_antes_del_prototipo(self):
        paso = self.cuerpo[self.cuerpo.index(TITULOS[5]):self.cuerpo.index(TITULOS[6])]
        self.assertIn("antes del prototipo", paso)

    def test_rondas_y_alcance(self):
        paso = self.cuerpo[self.cuerpo.index(TITULOS[6]):self.cuerpo.index(TITULOS[7])]
        for frase in ("Máximo 2 rondas", "Genérico de IA", "Copia de marca", "Alcance", "Proyecto existente", "cinco apartados"):
            with self.subTest(frase=frase):
                self.assertIn(frase, paso)

    def test_aprobacion_solo_con_prd_firme_y_validador(self):
        paso = self.cuerpo[self.cuerpo.index(TITULOS[8]):self.cuerpo.index(TITULOS[9])]
        for frase in ("en-revision", "sale con 0", "errores_restantes", "no apruebas", '"activo": false'):
            with self.subTest(frase=frase):
                self.assertIn(frase, paso)

    def test_las_referencias_citadas_existen(self):
        citadas = set(PATRON_REFERENCIA.findall(self.cuerpo))
        self.assertTrue(citadas)
        for ruta in citadas:
            with self.subTest(ruta=ruta):
                self.assertTrue((RUTA_SKILL.parent / ruta.rstrip("/")).exists())


class TestOfertaDeArquitectura(unittest.TestCase):
    def test_la_ux_ofrece_arquitectura_una_sola_vez_al_aprobar(self):
        cuerpo = partir_skill(RUTA_SKILL)[1]
        aprobacion = cuerpo[cuerpo.index(TITULOS[8]):cuerpo.index(TITULOS[9])]
        for frase in ("/black-queen:arquitectura", "ofrece", "Una sola vez"):
            with self.subTest(frase=frase):
                self.assertIn(frase, aprobacion)


class TestOfertaDesdePrd(unittest.TestCase):
    def test_el_prd_ofrece_ux_al_aprobar(self):
        cuerpo = partir_skill(RUTA_SKILL_PRD)[1]
        aprobacion = cuerpo[cuerpo.index("## 6. Aprobación"):]
        self.assertIn("/black-queen:ux", aprobacion)
        self.assertIn("ofrece", aprobacion)


if __name__ == "__main__":
    unittest.main()

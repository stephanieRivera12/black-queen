"""Lo que dicen la guía, el skill, los agentes, el ejemplo y el diseño sobre las listas que crecen."""
import re
import unittest

from tests.contexto import RAIZ, leer_ejemplo_ux
from ux_validador.constantes import (
    ATRIBUTO_CONTROL_LISTA, ATRIBUTO_ESTADO_LISTA, ATRIBUTO_LISTA, AVISO_LISTAS_SIN_DECLARAR, COLUMNAS_LISTAS,
    CONTROL_REINTENTAR, ESTADOS_DE_LISTA, FORMAS_DE_PEDIR_MAS, TITULO_LISTAS,
)
from ux_validador.dominio.listas import leer_listas

UX = RAIZ / "plugin" / "skills" / "ux"
RUTA_GUIA = UX / "referencias" / "listas-que-crecen.md"
RUTA_SKILL = UX / "SKILL.md"
RUTA_DISENADOR = RAIZ / "plugin" / "agents" / "disenador-ux.md"
RUTA_REVISOR = RAIZ / "plugin" / "agents" / "revisor-ux.md"
RUTA_DISENO = RAIZ / "docs" / "design" / "2026-12-09-ux-diseno.md"
RUTA_README = RAIZ / "plugin" / "README.md"
CITA_DE_LA_GUIA = "listas-que-crecen.md"
ENCABEZADO_LISTAS = f"## {TITULO_LISTAS}"
ENCABEZADO_TABLA = "| " + " | ".join(COLUMNAS_LISTAS) + " |"
PATRON_FILA = re.compile(r"^\| `([a-z-]+)` \| (.+) \|$", re.MULTILINE)
PATRON_OPCION = re.compile(r"^> ([A-D])\) (.+)$", re.MULTILINE)
PATRON_TABLA_DE_EJEMPLO = re.compile(r"```markdown\n(.*?)```", re.DOTALL)
TECNICISMOS = ("scroll", "paginación", "cursor", "offset", "API", "servidor", "endpoint", "L-0")
INICIO_DEL_PASO = "1. **Listas que crecen.**"

REGLAS_DE_LA_GUIA = {
    "cuál crece": (
        "**Crece** la lista que suma elementos cuando la gente usa el producto: pedidos, clientes, mensajes,",
        'en el "Uso esperado" del PRD (un `NFR-` o un `SUP-`)',
        "**No crece** la que tiene un número fijo o que solo cambia quien construye el producto: los días de la semana",
        "No se pregunta por ella ni lleva nada de esta guía.",
        "Si dudas, piensa en un año de uso normal: si puede pasar de lo que cabe en dos pantallas de celular, crece.",
        "Tú propones cuáles crecen y la usuaria lo confirma en la misma pregunta.",
        "Si ninguna crece, no preguntas nada: se lo dices en una línea.",
    ),
    "la pregunta": (
        "Una sola vez, con todas las listas en un mismo mensaje, en lenguaje llano y con una recomendada por lista",
        "Las demás listas no crecen, así que se muestran completas: <cuáles>.",
        'Marca "(recomendada)" en la que toca según la tabla y di por qué en una línea',
        "En un proyecto existente, recomienda la que ya usa.",
        "Nada se anota como elegido por ella si no se le mostró.",
        "La forma sale de su respuesta, nunca de una referencia ni de otro archivo.",
        "Si ya delegó las decisiones o aprobó por adelantado, usa la recomendada sin esperar y díselo.",
    ),
    "dónde queda": (
        "En `entrada.md`, bajo `## Listas que crecen`, con esta tabla exacta",
        "Uno que se quita no se reutiliza.",
        "`Pantalla`: el archivo de `prototipo/` donde está la lista. Tú le pones el nombre y el diseñador lo usa.",
        "Si ninguna crece, en lugar de la tabla va una línea: `Ninguna: <por qué>`.",
        "La elección queda aprobada cuando la usuaria aprueba el prototipo.",
        "Las fases siguientes la leen de esta tabla.",
        "El tamaño de cada grupo, el orden y los filtros del servidor no van aquí: los decide la arquitectura.",
    ),
    "el prototipo": (
        "Sin scripts, la lista no puede cambiar sola: cada momento se enseña quieto",
        "una frase aclara que esa parte solo existe en el prototipo.",
        "Las dos van en el mismo elemento",
        "El control para pedir más, en la pantalla de la tabla",
        "con la misma palabra que `Forma`.",
        "Con `paginas` va en el `<nav>`; con las otras dos, en un enlace o botón.",
        "el enlace de regreso del detalle apunta al elemento del que se salió (`pedidos.html#pedido-12`).",
        "Si la lista tiene filtros, se ven puestos al volver.",
        "Una frase junto a los momentos lo cuenta",
        "todo se alcanza con el teclado y el foco se ve.",
        "La lista es una lista de verdad (`<ul>`, `<ol>` o `<table>`) y tiene título.",
        'Lo que se anuncia lleva `role="status"` y el fallo, `role="alert"`.',
        'Los huecos llevan `aria-hidden="true"`.',
        '`<nav>` con `aria-label` y la página actual con `aria-current="page"`.',
        'hay también un botón "Cargar más" para quien no baja con el dedo o el ratón',
        "la carga sola se detiene tras unos grupos para poder llegar al pie.",
        "La lista sigue el patrón `feed` de W3C.",
        "toda pantalla con una lista que crece deja llegar al pie.",
        "cada hueco mide lo mismo que el elemento que llega y las imágenes tienen medidas, para que nada salte.",
        "https://www.nngroup.com/articles/infinite-scrolling-tips/",
        "https://www.w3.org/WAI/ARIA/apg/patterns/feed/",
    ),
}
FILAS_DE_FORMA = {
    "cargar-mas": "Explorar un catálogo o mirar lo más reciente. Es la opción habitual",
    "paginas": "Buscar, comparar o administrar; hay que volver a un punto exacto",
    "automatico": "Contenido que se mira sin buscar algo concreto; nunca si tapa el pie de página",
}
FILAS_DE_ESTADO = {
    "cargando": "La primera carga: huecos con la forma de los elementos",
    "cargando-mas": "Lo ya cargado sigue visible y debajo, huecos para lo que llega. Con páginas, los huecos ocupan el "
                    "lugar de la página que se pide",
    "vacio": "Qué falta y qué puede hacer la persona",
    "fallo": 'Lo ya cargado sigue visible, un aviso y "Reintentar", que pide solo el grupo que falló',
    "fin": "El final de la lista: se dice que no hay más y ya no se ofrece pedir más",
}
OPCIONES = {
    "A": 'Un botón "Cargar más" al final: sigues donde estás y ves más cuando quieras.',
    "B": "Páginas con número: 1, 2, 3… Puedes volver a una página exacta.",
    "C": "Se carga sola al bajar: no pulsas nada mientras miras.",
    "D": "No lo sé todavía: uso la recomendada y la ves en el prototipo.",
}
REGLAS_DEL_PASO = (
    "Antes del prototipo, sigue `${CLAUDE_SKILL_DIR}/referencias/listas-que-crecen.md`",
    "cómo preguntarlo en lenguaje llano con una recomendada",
    "Pregunta y espera su respuesta; después escribe `## Listas que crecen` en `entrada.md`.",
    "Si ninguna crece, no preguntas: escribes `Ninguna: <por qué>`, se lo dices en una línea y sigues.",
)
REGLAS_DEL_SKILL = (
    "con cinco apartados: Genérico de IA, Copia de marca, Alcance, Proyecto existente y Listas que crecen.",
    "La sección `## Listas que crecen` se agrega en el paso 7, no antes: la decide la usuaria.",
    "`DESIGN.md` ya aprobado y `${CLAUDE_SKILL_DIR}/referencias/listas-que-crecen.md`.",
    "`${CLAUDE_SKILL_DIR}/referencias/listas-que-crecen.md` y, desde la ronda 2, el `revision.md` anterior.",
    "si una lista falta o sobra en la tabla, se lo preguntas a la usuaria como en el punto 1 y corriges la tabla "
    "antes de relanzar. Lo demás vuelve al diseñador junto con lo genérico.",
    "En ese mismo mensaje le dices, por cada lista que crece, cómo se ve más, en qué pantalla están sus momentos y que "
    "al volver de un detalle queda donde estaba y con sus filtros.",
    "Si elige otra forma, cambias primero la tabla de `entrada.md`.",
)
REGLAS_DE_LA_APROBACION = (
    "Solo apruebas si se cumplen las tres cosas:",
    "Esa salida no trae una línea `AVISO`. Si dice que faltan las listas que crecen, vuelves al punto 1 del paso 7.",
    "Una UX aprobada antes de esta regla sigue siendo válida: no se reabre por ese aviso.",
    "Con las tres y el sí explícito de la usuaria",
)
REGLAS_DEL_DISENADOR = (
    "por cada fila de `## Listas que crecen` de `entrada.md`, usa el nombre de archivo de su `Pantalla`, la forma de "
    "pedir más que dice y enseña sus cinco momentos como fija `listas-que-crecen.md`, con lo ya cargado visible "
    "cuando falla.",
    "Con `Ninguna`, no agregues nada de esto.",
    "Esa sección es la decisión de la usuaria: nunca la cambies; si no cuadra o ves otra lista que crece, dilo en tu "
    "lista final.",
)
HALLAZGOS_DEL_REVISOR = (
    "una lista que se acumula con el uso y no está en la tabla, o que falte la sección entera;",
    "una fija, como los días de la semana, tratada como si creciera;",
    "un control que no corresponde a la `Forma`, o una `Forma` que no encaja con para qué se usa la lista;",
    "un momento marcado pero vacío o que no enseña lo que dice;",
    "un fallo que borra lo ya cargado o no ofrece reintentar;",
    "un detalle cuyo regreso no lleva al elemento del que se salió, o que pierde los filtros;",
    "algo que no se alcanza con el teclado o que un lector de pantalla no anuncia;",
    "una carga automática sin botón o que no deja llegar al pie de página;",
    "huecos de otro tamaño que el elemento que llega, o imágenes sin medidas.",
)
REGLAS_DEL_REVISOR = (
    "compara el prototipo con `## Listas que crecen` de `entrada.md` y con `listas-que-crecen.md`.",
    "El script ya cuenta las marcas; tú miras lo que se ve. Es hallazgo:",
    'Si no hay listas que crezcan, escribe "No aplica".',
    "En listas que crecen, va a la usuaria la que no está en la tabla o sobra en ella; lo demás, al diseñador.",
)
REGLAS_DEL_DISENO = (
    "El skill propone cuáles crecen y recomienda una forma;",
    "la tabla de `entrada.md` está bien escrita (UXE-05) y el prototipo enseña cada lista con su forma, sus cinco "
    "momentos y un control para reintentar (UXP-09).",
    "y momentos, regreso, teclado, pie de página o espacio reservado mal resueltos, que vuelven al diseñador.",
    "la fase decide con la usuaria cómo se recorre cada lista que se acumula con el uso",
    "ella elige y lo aprueba al aprobar el prototipo. Una lista fija no se pregunta.",
    "o en una línea `Ninguna: <por qué>`. Es el único lugar que leen las fases siguientes.",
    "Si `entrada.md` no trae la sección, avisa sin bloquear, para que las UX aprobadas antes sigan siendo válidas.",
    "El script cuenta marcas; si lo que se ve es correcto lo juzga el revisor.",
    "El tamaño de cada grupo, el orden y los filtros del servidor son de la arquitectura.",
    "una lista que crece sin declarar o una fija tratada como si creciera, que van a la usuaria",
)


def leer(ruta):
    return ruta.read_text(encoding="utf-8")


def tramo(texto, inicio, fin):
    desde = texto.index(inicio)
    return texto[desde:texto.index(fin, desde + len(inicio))]


class ConFrases(unittest.TestCase):
    def assert_frases(self, frases, texto):
        for frase in frases:
            with self.subTest(frase):
                self.assertIn(frase, texto)


class TestGuia(ConFrases):
    @classmethod
    def setUpClass(cls):
        cls.guia = leer(RUTA_GUIA)
        cls.filas = dict(PATRON_FILA.findall(cls.guia))

    def test_dice_cada_regla(self):
        for tema, reglas in REGLAS_DE_LA_GUIA.items():
            with self.subTest(tema):
                self.assert_frases(reglas, self.guia)

    def test_explica_cada_forma_y_cada_momento_del_validador_y_ninguno_mas(self):
        self.assertEqual(self.filas, {**FILAS_DE_FORMA, **FILAS_DE_ESTADO})
        self.assertEqual(set(FILAS_DE_FORMA), set(FORMAS_DE_PEDIR_MAS))
        self.assertEqual(tuple(FILAS_DE_ESTADO), ESTADOS_DE_LISTA)

    def test_su_tabla_de_muestra_la_acepta_el_validador(self):
        declaracion, errores = leer_listas(PATRON_TABLA_DE_EJEMPLO.search(self.guia).group(1))
        self.assertEqual((len(declaracion.listas), errores), (1, ()))

    def test_nombra_las_marcas_que_lee_el_validador(self):
        for atributo, valor in (
            (ATRIBUTO_ESTADO_LISTA, "fallo"), (ATRIBUTO_CONTROL_LISTA, "cargar-mas"),
            (ATRIBUTO_CONTROL_LISTA, CONTROL_REINTENTAR),
        ):
            with self.subTest(valor):
                self.assertIn(f'`{ATRIBUTO_LISTA}="L-001" {atributo}="{valor}"`', self.guia)

    def test_la_pregunta_ofrece_las_tres_formas_y_no_lo_se_en_lenguaje_llano(self):
        self.assertEqual(dict(PATRON_OPCION.findall(self.guia)), OPCIONES)
        pregunta = tramo(self.guia, "> **<Lista>**", "| Forma |")
        for tecnicismo in TECNICISMOS:
            with self.subTest(tecnicismo):
                self.assertNotIn(tecnicismo, pregunta)


class TestSkill(ConFrases):
    @classmethod
    def setUpClass(cls):
        cls.skill = leer(RUTA_SKILL)

    def test_se_decide_antes_de_lanzar_al_disenador_del_prototipo(self):
        paso = tramo(self.skill, "## 7. Prototipo", "## 8. ")
        self.assertLess(paso.index(INICIO_DEL_PASO), paso.index("black-queen:disenador-ux"))
        self.assert_frases(REGLAS_DEL_PASO, tramo(paso, INICIO_DEL_PASO, "\n2. "))

    def test_dice_cada_regla(self):
        self.assert_frases(REGLAS_DEL_SKILL, self.skill)

    def test_la_plantilla_de_entrada_no_trae_la_seccion_sin_decidir(self):
        self.assertNotIn(ENCABEZADO_LISTAS, PATRON_TABLA_DE_EJEMPLO.search(self.skill).group(1))

    def test_no_aprueba_con_el_aviso_del_validador(self):
        self.assert_frases(REGLAS_DE_LA_APROBACION, tramo(self.skill, "## 9. ", "## Seguridad"))
        self.assertTrue(AVISO_LISTAS_SIN_DECLARAR.startswith("AVISO"))
        self.assertIn("No invalida una UX ya aprobada", AVISO_LISTAS_SIN_DECLARAR)


class TestAgentes(ConFrases):
    def test_los_dos_reciben_la_guia(self):
        for ruta in (RUTA_DISENADOR, RUTA_REVISOR):
            with self.subTest(ruta.name):
                self.assertIn(CITA_DE_LA_GUIA, tramo(leer(ruta), "## Entradas", "\n## "))

    def test_disenador(self):
        self.assert_frases(REGLAS_DEL_DISENADOR, leer(RUTA_DISENADOR))

    def test_revisor(self):
        texto = leer(RUTA_REVISOR)
        self.assert_frases(HALLAZGOS_DEL_REVISOR, tramo(texto, "**Listas que crecen:**", "\n4. "))
        self.assert_frases(REGLAS_DEL_REVISOR, texto)

    def test_nadie_habla_de_cuatro_apartados(self):
        for ruta in (RUTA_REVISOR, RUTA_SKILL):
            with self.subTest(ruta.name):
                self.assertNotIn("cuatro apartados", leer(ruta))
        self.assertEqual(leer(RUTA_REVISOR).count("cinco apartados"), 2)


class TestDisenoYReadme(ConFrases):
    def test_el_diseno_dice_lo_mismo(self):
        diseno = leer(RUTA_DISENO)
        self.assert_frases(REGLAS_DEL_DISENO, diseno)
        self.assertIn(f"`{ENCABEZADO_TABLA}`", diseno)
        self.assertIn(ENCABEZADO_TABLA, leer(RUTA_GUIA))
        for palabra in (*FORMAS_DE_PEDIR_MAS, *ESTADOS_DE_LISTA, ATRIBUTO_LISTA, ATRIBUTO_ESTADO_LISTA, ATRIBUTO_CONTROL_LISTA):
            with self.subTest(palabra):
                self.assertIn(f"`{palabra}`", diseno)

    def test_el_readme_dice_donde_queda(self):
        self.assertIn('pregunta cómo se ve más (páginas con número, botón "Cargar más" o sola al bajar), lo enseña en el '
                      "prototipo y lo anota en `entrada.md`, bajo `## Listas que crecen`.", leer(RUTA_README))


def momento(html, estado):
    return tramo(html, f'data-estado="{estado}"', "\n      </div>")


class TestEjemplo(unittest.TestCase):
    """Lo que el validador no puede ver y la guía pide."""

    @classmethod
    def setUpClass(cls):
        cls.inicio = leer_ejemplo_ux("prototipo/inicio.html")

    def test_si_falla_lo_ya_cargado_sigue_visible_junto_a_reintentar(self):
        fallo = momento(self.inicio, "fallo")
        for parte in ("Luis Pardo", 'role="alert"', ">Reintentar</a>"):
            with self.subTest(parte):
                self.assertIn(parte, fallo)

    def test_los_huecos_repiten_las_piezas_del_elemento_y_no_se_leen(self):
        cargado = momento(self.inicio, "fin")
        for estado in ("cargando", "cargando-mas"):
            bloque = momento(self.inicio, estado)
            with self.subTest(estado):
                self.assertIn('aria-hidden="true"', bloque)
                self.assertIn('role="status"', bloque)
                hueco = bloque[bloque.index("card hueco"):]
                for pieza in ("<strong>", 'class="etiqueta', 'class="ayuda"', 'class="btn btn-terciario"'):
                    self.assertIn(pieza, cargado)
                    self.assertIn(pieza, hueco)
        self.assertIn("Luis Pardo", momento(self.inicio, "cargando-mas"))

    def test_al_final_no_se_ofrece_pedir_mas(self):
        self.assertNotIn("Cargar más", momento(self.inicio, "fin"))
        self.assertIn("todos los recordatorios", momento(self.inicio, "fin"))

    def test_volver_del_detalle_lleva_al_elemento_del_que_se_salio(self):
        regresos = re.findall(r'href="inicio\.html([^"]*)"', leer_ejemplo_ux("prototipo/aviso.html"))
        self.assertEqual(set(regresos), {"#recordatorio-marta"})
        elemento = tramo(self.inicio, 'id="recordatorio-marta"', "</li>")
        self.assertIn('href="aviso.html"', elemento)

    def test_es_una_lista_con_titulo_y_hay_pie_de_pagina(self):
        self.assertIn('<section aria-labelledby="titulo-lista">\n      <h2 id="titulo-lista">', self.inicio)
        self.assertIn('<ul class="lista">', self.inicio)
        self.assertGreater(self.inicio.index("<footer>"), self.inicio.index('data-estado="fin"'))

    def test_la_forma_del_ejemplo_se_apoya_en_el_uso_esperado_del_prd(self):
        self.assertIn("NFR-004", tramo(leer_ejemplo_ux("entrada.md") + "\n## ", ENCABEZADO_LISTAS, "\n## "))


if __name__ == "__main__":
    unittest.main()

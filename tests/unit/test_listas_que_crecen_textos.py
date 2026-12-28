"""Lo que dicen la guía, el skill, los agentes, el ejemplo y el diseño sobre las listas que crecen."""
import re
import unittest

from tests.contexto import RAIZ, leer_ejemplo, leer_ejemplo_ux
from ux_validador.constantes import (
    ATRIBUTO_CONTROL_LISTA, ATRIBUTO_ESTADO_LISTA, ATRIBUTO_LISTA, AVISO_LISTAS_SIN_DECLARAR, COLUMNAS_LISTAS,
    CONTROL_REINTENTAR, ESTADOS_DE_LISTA, FASE_SISTEMA, FORMAS_DE_PEDIR_MAS, OPCION_FASE, TITULO_LISTAS,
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
        "Si contestó \"No lo sé\" o delegó, `Por qué` empieza así: `recomendada, ella no eligió: <motivo>`.",
    ),
    "dónde queda": (
        "En `entrada.md`, bajo `## Listas que crecen`, con esta tabla exacta",
        "Uno que se quita no se reutiliza.",
        "`Pantalla`: el archivo de `prototipo/` donde está la lista. Tú le pones el nombre y el diseñador lo usa.",
        "`Crece con`: qué la hace crecer y cuánto en una sola lista, no en todo el producto.",
        "Lo que va en un comentario o en un bloque de código no cuenta.",
        "Una UX sin aprobar no pasa el validador sin esta sección.",
        "Si ninguna crece, en lugar de la tabla va una línea: `Ninguna: <por qué>`. Pon el motivo real.",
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
        "Nada de esto lleva `hidden`: lo oculto no cuenta.",
        "el enlace de regreso del detalle apunta al elemento del que se salió (`pedidos.html#pedido-12`).",
        "Si la lista tiene filtros, se ven puestos al volver.",
        "Una frase junto a los momentos lo cuenta",
        "todo se alcanza con el teclado y el foco se ve.",
        "La lista tiene título. Con `cargar-mas` y `paginas` es una lista de verdad (`<ul>`, `<ol>` o `<table>`); con "
        "`automatico` va el patrón `feed` de W3C: un contenedor con `role=\"feed\"` y cada elemento en un `<article>`.",
        'Lo que se anuncia lleva `role="status"` y el fallo, `role="alert"`.',
        'Los huecos llevan `aria-hidden="true"`.',
        '`<nav>` con `aria-label` y la página actual con `aria-current="page"`.',
        'hay también un botón "Cargar más" para quien no baja con el dedo o el ratón',
        "la carga sola se detiene tras unos grupos para poder llegar al pie.",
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
    "debe salir con 0. Si sale con 2, lo corriges tú y, si falta una decisión, se la preguntas: el diseñador no puede "
    "arreglarlo y gastaría sus 3 intentos.",
    "Con `--fase sistema` no avisa si la sección falta, así que confirma también que `entrada.md` tiene una línea que es "
    "exactamente `## Listas que crecen`, sin nada más en el título. Si no está, no lo lanzas: la escribes o corriges.",
    "Repites las dos comprobaciones cada vez que cambies la tabla.",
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
    "Si una es la recomendada y ella no la eligió, se lo recuerdas.",
    "Si elige otra forma, cambias primero la tabla de `entrada.md`.",
)
REGLAS_DE_LA_APROBACION = (
    "Solo apruebas si se cumplen las dos cosas:",
    "Con `DESIGN.md` todavía en `estado: borrador`, `sh ",
    "Si ya dice `aprobado`, lo pasas a `borrador` antes de validar: con `aprobado` puesto, el validador solo avisa si "
    "faltan las listas que crecen.",
    "Si faltan, vuelves al punto 1 del paso 7.",
    "**Reabrir una UX aprobada.** Si la usuaria pide cambiarla, primero vuelves a `estado: borrador` en `DESIGN.md` y a "
    '`<meta name="estado" content="borrador">` en `prototipo/index.html`.',
    "Si `entrada.md` no trae `## Listas que crecen`, le explicas en una línea que esa UX es anterior a la pregunta y "
    "haces el punto 1 del paso 7.",
    "Si no la cambia, sigue siendo válida aunque el validador muestre un `AVISO`: no se reabre por eso.",
)
REGLAS_DEL_DISENADOR = (
    "por cada fila de `## Listas que crecen` de `entrada.md`, usa el nombre de archivo de su `Pantalla`, la forma de "
    "pedir más que dice y enseña sus cinco momentos como fija `listas-que-crecen.md`, con lo ya cargado visible "
    "cuando falla.",
    "Con `Ninguna`, no agregues nada de esto.",
    "Esa sección no es tuya: nunca la cambies; si no cuadra o ves otra lista que crece, dilo en tu lista final.",
    "Si `Por qué` dice que ella no eligió, no la llames decisión suya.",
    "Su `estado` siempre queda en `borrador`, aunque el ejemplo diga `aprobado`: solo el skill lo cambia, cuando la usuaria "
    "aprueba.",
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
    "Si `entrada.md` no trae la sección, una UX con `DESIGN.md` sin aprobar no pasa en la fase prototipo; una ya "
    "aprobada solo recibe un aviso y sigue siendo válida.",
    "La fase sistema no la pide, porque la pregunta llega después.",
    "El paso de aprobación valida con `estado: borrador` y solo después pone `aprobado`; reabrir una UX la devuelve a "
    "`borrador`, y ahí se pide la decisión.",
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

    def test_valida_en_borrador_y_solo_despues_pone_aprobado(self):
        paso = tramo(self.skill, "## 9. ", "## Seguridad")
        self.assert_frases(REGLAS_DE_LA_APROBACION, paso)
        en_borrador, valida, aprueba, reabrir = map(paso.index, (
            "todavía en `estado: borrador`", "validar_ux.py", "pones `estado: aprobado`", "**Reabrir"))
        self.assertEqual(sorted((en_borrador, valida, aprueba, reabrir)), [en_borrador, valida, aprueba, reabrir])
        self.assertTrue(AVISO_LISTAS_SIN_DECLARAR.startswith("AVISO"))

    def test_comprueba_la_tabla_antes_de_lanzar_al_disenador(self):
        paso = tramo(self.skill, "## 7. Prototipo", "## 8. ")
        comando = f'validar_ux.py" docs/ux/<nombre> {OPCION_FASE} {FASE_SISTEMA}`'
        self.assertIn(comando, paso)
        self.assertLess(paso.index(comando), paso.index("black-queen:disenador-ux"))
        self.assertLess(paso.index("exactamente `## Listas que crecen`"), paso.index("black-queen:disenador-ux"))
        self.assertLess(paso.index("escribe `## Listas que crecen`"), paso.index(comando))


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
        self.assertIn("y los `ux-lista-*` también `--scaffold`", leer(RUTA_README))


PATRON_TARJETA = re.compile(r'<li class="card">(.*?)</li>', re.DOTALL)
PATRON_HUECO = re.compile(r'<li class="card hueco">(.*?)</li>', re.DOTALL)
PATRON_REGLA_DE_HUECO = re.compile(r"\.hueco[^{]*\{([^}]*)\}")
PATRON_PIEZA = re.compile(r'<(strong)>|class="(etiqueta|ayuda|btn btn-terciario)[^"]*"')


def piezas(tarjeta):
    return ["".join(pieza) for pieza in PATRON_PIEZA.findall(tarjeta)]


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
        esperadas = piezas(PATRON_TARJETA.search(momento(self.inicio, "fin")).group(1))
        self.assertEqual(esperadas, ["strong", "etiqueta", "ayuda", "btn btn-terciario"])
        for estado in ("cargando", "cargando-mas"):
            bloque = momento(self.inicio, estado)
            with self.subTest(estado):
                self.assertIn('<ul class="lista" aria-hidden="true">', bloque)
                self.assertIn('role="status"', bloque)
                huecos = PATRON_HUECO.findall(bloque)
                self.assertEqual([piezas(hueco) for hueco in huecos], [esperadas] * 2)
        self.assertIn("Luis Pardo", momento(self.inicio, "cargando-mas"))

    def test_el_estilo_del_hueco_solo_cambia_colores_para_que_mida_lo_mismo(self):
        # Medido en Chromium: con `display: inline-block` el hueco perdía hasta 63 px frente a la tarjeta.
        reglas = PATRON_REGLA_DE_HUECO.findall(self.inicio)
        self.assertEqual(len(reglas), 1)
        propiedades = {declaracion.split(":")[0].strip() for declaracion in reglas[0].split(";") if declaracion.strip()}
        self.assertEqual(propiedades, {"background", "color", "border-color", "border-radius"})

    def test_ninguna_etiqueta_hereda_el_borde_y_el_margen_de_una_alerta(self):
        self.assertNotRegex(self.inicio, r'class="etiqueta alerta"')
        regla = re.search(r"\.etiqueta-info \{([^}]*)\}", self.inicio).group(1)
        self.assertEqual({parte.split(":")[0].strip() for parte in regla.split(";") if parte.strip()}, {"background", "color"})

    def test_los_momentos_quedan_separados_del_boton_de_cargar_mas(self):
        self.assertIn("section + section { margin-top: var(--space-xl); }", self.inicio)

    def test_el_foco_se_ve_en_los_botones_y_nada_esta_oculto(self):
        self.assertIn(".btn:focus-visible { outline: 2px solid var(--color-focus); outline-offset: 2px; }", self.inicio)
        self.assertNotRegex(self.inicio, r"outline:\s*(?:0|none)|display:\s*none|visibility:\s*hidden")
        self.assertNotRegex(self.inicio, r"<[^>]*\shidden\b")

    def test_el_vacio_dice_que_falta_y_que_hacer(self):
        self.assertIn("Todavía no hay recordatorios. Programa el primero en el formulario de arriba.",
                      momento(self.inicio, "vacio"))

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

    def test_la_forma_del_ejemplo_se_apoya_en_el_uso_esperado_de_un_solo_negocio(self):
        # NFR-004 del PRD: 50 negocios y 2.000 recordatorios al mes entre todos; cada lista es de uno solo.
        self.assertIn("atender a 50 negocios y 2.000 recordatorios al mes", leer_ejemplo())
        seccion = tramo(leer_ejemplo_ux("entrada.md") + "\n## ", ENCABEZADO_LISTAS, "\n## ")
        self.assertIn("unos 40 al mes por negocio (NFR-004: 2.000 al mes entre 50 negocios)", seccion)


if __name__ == "__main__":
    unittest.main()

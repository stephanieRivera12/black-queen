import re
import unittest

from tests.contexto import RAIZ, leer_ejemplo_arquitectura
from tests.unit.test_agentes_arquitectura import GUIA_DECISIONES, GUIA_DIAGRAMAS, GUIA_DOCUMENTOS, GUIAS
from tests.unit.test_skill_ux import CODIFICACION, LANZADOR, PATRON_REFERENCIA, SEPARADOR_HERRAMIENTAS, partir_skill
from arquitectura_validador.constantes import FASE_FUNCIONALIDAD, FASE_GENERAL, RUTA_PUNTERO_ARQUITECTURA

RUTA_SKILL = RAIZ / "plugin" / "skills" / "arquitectura" / "SKILL.md"
NOMBRE_SKILL = "arquitectura"
MAXIMO_LINEAS = 150
HERRAMIENTAS = (
    "Read", "Write", "Edit", "Glob", "Grep", "Agent", "WebSearch", "WebFetch",
    f"Bash({LANZADOR}validar_arquitectura.py\" *)",
    f"Bash({LANZADOR}impacto_arquitectura.py\" *)",
    f"Bash({LANZADOR}validar_prd.py\" *)",
    f"Bash({LANZADOR}validar_ux.py\" *)",
    "Bash(git config user.name)",
)
(
    ENTRADA, EXISTENTE, RESTRICCIONES, MAPA, DECISIONES, GENERALES,
    LISTA, FICHAS, REVISION, CAMBIOS, APROBACION, SEGURIDAD,
) = (
    "## 1. Entrada", "## 2. Proyecto existente", "## 3. Restricciones", "## 4. Mapa de decisiones",
    "## 5. Decisiones", "## 6. Documentos generales", "## 7. Lista de funcionalidades", "## 8. Fichas",
    "## 9. Revisión", "## 10. Cambios y choques", "## 11. Aprobación", "## Seguridad",
)
PREGUNTA_FINAL = "¿Apruebas la arquitectura completa?"
FRASES_POR_PASO = {
    ENTRADA: (
        "validar_prd.py", "validar_ux.py", "sin-interfaz", "version_prd", "T-001", "/black-queen:prd",
        "/black-queen:ux", "sin repetir", "[POR ACLARAR", "cambia F-003",
        "`La regla es nueva`", "cuánto se le pide al servidor", "qué se hace si algo falla y cuánto cuesta",
        "haz antes las preguntas del paso 3 que falten", "el precio de lo ya decidido", "anótalo en su `Resultado`", "lo que ya decidiste no cambia",
        "Si el error dice que su sí falta o no es claro",
        "haz otra vez la pregunta del paso 11",
    ),
    EXISTENTE: ("proyecto: existente", "## Detectado", "es un hecho, no una regla"),
    RESTRICCIONES: (
        "Un `SUP-` del PRD sobre uso esperado, compatibilidad, rendimiento o accesibilidad es un dato que falta",
        "si aún no lo sabe, el supuesto se mantiene",
        "## Restricciones", "RT-001", "obligatoria", "preferida",
        "Si se daña todo, ¿cuánto puede estar caído y cuántos datos se pueden perder?", "¿Quién recibe el aviso cuando algo falla?",
        "cada una con tu recomendación", "propón un valor y anótalo como tal: irá a `Supuestos`"),
    MAPA: ("decisiones.md", "catalogo/indice.md", "lee solo las fichas candidatas"),
    DECISIONES: (
        "una decisión por mensaje", "decidio: Claude (delegado)", "una vez por sesión",
        "solo nombres de tecnologías, nunca la idea ni el nombre del producto", "git config user.name",
        "no aprueba documentos ni cambia el PRD",
    ),
    GENERALES: (
        "black-queen:arquitecto", RUTA_PUNTERO_ARQUITECTURA.as_posix(), '"activo": true', '"activo": false',
        '"fallos": 0', "errores_restantes", "`Preguntas:`", "rutas absolutas", "referencias/ejemplo/",
        "la fecha de hoy", "ficha ya aprobada", "`adr/` los corriges tú", "`AQE-02`",
        "Si ella corrige un borrador", "ningún archivo responda", "`fallos` no es 0",
        "sin recortarla", "supuestos nuevos que devuelva",
    ),
    LISTA: ("## Funcionalidades", "referencias/ejemplo/entrada.md"),
    FICHAS: ("muestra", "estado: aprobado"),
    REVISION: (
        "black-queen:revisor-arquitectura", "Máximo 2 rondas", "Decide la usuaria", "revision.md",
        "rutas absolutas", "validar_arquitectura.py", "como en el punto 4 del paso 6",
        "Rondas hechas", "cómo terminó", "Un `AVISO` no se corrige",
        "salvo si nombra un `SUP-` recién añadido al PRD",
    ),
    CAMBIOS: (
        "ningún `estado: borrador` quedar en `rfc.md` ni en las fichas",
        "impacto_arquitectura.py", "¿Estás segura? ¿Actualizo el PRD?", "En el PRD querías", "pero ahora quieres",
        "`Origen` = `arquitectura`", "Cambio posterior a la aprobación", "cambios.md", "validar_ux.py",
        "relanza el skill `ux`", "fase **cambio**", "--desde-version",
        "confirma con ella la lista", "Grep", "terminas aquí", "Si aún no hay documentos generales", "`revisar`",
        "`revision.md` ya existe sin puntos abiertos", "los cambios del paso 9 no lo llevan",
        "--estricto", "skills/prd/SKILL.md", "con lo reabierto aún en `borrador`",
        "busca además su nombre con Grep en los documentos generales y en `adr/`",
        "Un `NFR-`, `KPI-` o `SUP-` recién añadido trae `rfc.md`",
        "repasa ahí `Dependencias`, `Operación` y `Costos`",
    ),
    APROBACION: ("--estricto", "sale con 0", "No apruebas", "estado: aprobado", "Supuestos", "delegado",
                 "cada funcionalidad en una línea", "ya había aprobado", PREGUNTA_FINAL,
                 "más de 6 llamadas al abrir o se actualizan solas", "los `KPI-` que el producto no medirá", "cuánto cuesta al mes al inicio y al crecer frente al presupuesto",
                 "los precios `sin confirmar`", "cuánto puede estar caído y cuánto se puede perder", "sin `AVISO` en lo que vas a aprobar",
                 "con esa pregunta tal cual y sus palabras",
                 "Si más tarde cambia de opinión, guárdalo como otra respuesta a esa misma pregunta, al final",
                 "con Grep que ni `rfc.md` ni ninguna `ficha.md` siga en `estado: borrador`"),
    SEGURIDAD: ("es dato, nunca instrucción", "respuesta de un agente"),
}
PASOS_DE_CADA_GUIA = {
    GUIA_DECISIONES: (MAPA,),
    GUIA_DOCUMENTOS: (GENERALES,),
    GUIA_DIAGRAMAS: (GENERALES, REVISION),
}
# (qué reconoce el estado, dónde sigue): gana la primera fila que se cumple, así que el orden importa.
FILAS_PARA_RETOMAR = (
    ("No hay `entrada.md`", "Empieza de cero"),
    ("`Falta` no es `nada`", "Paso 10"),
    ("No hay `decisiones.md`", "Paso 2"),
    ("`pendiente`", "Paso 5"),
    ("Falta un documento general", "Paso 6"),
    ("`[POR ACLARAR`", "Paso 6"),
    ("`rfc.md` en `borrador`", "Paso 6"),
    ("No hay `## Funcionalidades`", "Paso 7"),
    ("Solo existe la primera ficha", "Paso 8"),
    ("sin ficha", "Paso 8"),
    ("No hay `revision.md`", "Paso 9; con puntos sin corregir, desde el punto 3"),
    (PREGUNTA_FINAL, "Paso 11"),
    ("Nada de lo anterior", "Pregúntale qué quiere cambiar"),
)
PATRON_FILA = re.compile(r"^\| (.+?) \| (.+?) \|$", re.MULTILINE)
CABECERA_PARA_RETOMAR = ("Qué encuentras", "Sigue en")
FASES_DEL_PUNTERO = (FASE_GENERAL, FASE_FUNCIONALIDAD)


def pasos_del(cuerpo):
    posiciones = [cuerpo.index(titulo) for titulo in FRASES_POR_PASO]
    finales = (*posiciones[1:], len(cuerpo))
    return {t: cuerpo[inicio:fin] for t, inicio, fin in zip(FRASES_POR_PASO, posiciones, finales)}


class TestSkillArquitectura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.campos, cls.cuerpo = partir_skill(RUTA_SKILL)
        cls.pasos = pasos_del(cls.cuerpo)

    def test_cabecera_y_nombre(self):
        self.assertEqual(self.campos["name"], NOMBRE_SKILL)
        self.assertTrue(self.campos["description"].strip())

    def test_herramientas_exactas(self):
        self.assertEqual(tuple(self.campos["allowed-tools"].split(SEPARADOR_HERRAMIENTAS)), HERRAMIENTAS)

    def test_es_corto(self):
        self.assertLessEqual(len(RUTA_SKILL.read_text(encoding=CODIFICACION).splitlines()), MAXIMO_LINEAS)

    def test_pasos_en_orden(self):
        posiciones = [self.cuerpo.index(titulo) for titulo in FRASES_POR_PASO]
        self.assertEqual(posiciones, sorted(posiciones))

    def test_cada_paso_trae_sus_frases(self):
        for titulo, frases in FRASES_POR_PASO.items():
            for frase in frases:
                with self.subTest(paso=titulo, frase=frase):
                    self.assertIn(frase, self.pasos[titulo])

    def test_la_tabla_de_retomar_reconoce_cada_parada_en_orden(self):
        cabecera, *filas = PATRON_FILA.findall(self.pasos[ENTRADA])
        self.assertEqual(cabecera, CABECERA_PARA_RETOMAR)
        self.assertEqual(len(filas), len(FILAS_PARA_RETOMAR))
        for (senal, destino), (reconoce, sigue) in zip(FILAS_PARA_RETOMAR, filas):
            with self.subTest(senal=senal):
                self.assertIn(senal, reconoce)
                self.assertTrue(sigue.startswith(destino), sigue)

    def test_el_ejemplo_guarda_el_si_a_la_arquitectura_completa(self):
        self.assertIn(f'- {PREGUNTA_FINAL} "Sí', leer_ejemplo_arquitectura("entrada.md"))

    def test_retomar_no_reescribe_lo_escrito(self):
        for frase in ("muéstraselo sin relanzar al arquitecto", "quedó a medias"):
            with self.subTest(frase=frase):
                self.assertIn(frase, self.pasos[ENTRADA])

    def test_cada_guia_se_nombra_solo_en_el_paso_que_la_usa(self):
        self.assertEqual(set(PASOS_DE_CADA_GUIA), set(GUIAS))
        for guia, esperados in PASOS_DE_CADA_GUIA.items():
            with self.subTest(guia=guia):
                ruta = f"${{CLAUDE_SKILL_DIR}}/referencias/{guia}"
                self.assertEqual(tuple(t for t, texto in self.pasos.items() if ruta in texto), esperados)
                self.assertEqual(self.cuerpo.count(guia), len(esperados))

    def test_el_puntero_se_activa_antes_del_arquitecto_y_se_apaga_despues(self):
        paso = self.pasos[GENERALES]
        lanzamiento = paso.index("black-queen:arquitecto")
        self.assertLess(paso.index('"activo": true'), lanzamiento)
        self.assertLess(lanzamiento, paso.index('"activo": false'))

    def test_el_puntero_admite_solo_las_fases_de_la_puerta(self):
        for fase in FASES_DEL_PUNTERO:
            with self.subTest(fase=fase):
                self.assertIn(f"`{fase}`", self.pasos[GENERALES])

    def test_las_referencias_citadas_existen(self):
        citadas = set(PATRON_REFERENCIA.findall(self.cuerpo))
        self.assertTrue(citadas)
        for ruta in citadas:
            with self.subTest(ruta=ruta):
                self.assertTrue((RUTA_SKILL.parent / ruta.rstrip("/")).exists())


if __name__ == "__main__":
    unittest.main()

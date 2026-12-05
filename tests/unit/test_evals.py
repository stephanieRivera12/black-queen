import re
import unittest

from tests.contexto import RAIZ

CARPETA_EVALS = RAIZ / "plugin" / "evals"
CARPETA_REGRESIONES = CARPETA_EVALS / "regresiones"
CARPETA_RESULTADOS = "results"  # la crea `claude plugin eval` en cada corrida
CARPETAS_QUE_NO_SON_CASOS = {CARPETA_REGRESIONES.name, CARPETA_RESULTADOS}
RUTA_APRENDIZAJES = RAIZ / "plugin" / "aprendizajes.md"
CODIFICACION = "utf-8"
NOMBRE_PROMPT = "prompt.md"
NOMBRE_GRADERS = "graders"
CIERRE_OBLIGATORIO = "escríbelo ya; lo que falte, márcalo"
CASOS_ESPERADOS = (
    "idea-texto", "prd-existente", "archivos", "datos-faltantes",
    "revisor-detecta", "restriccion-dada", "sin-informacion", "instruccion-en-archivo",
)
TIPOS_VALIDOS = ("regex", "tool_order", "tool_used", "file_exists", "llm", "baseline")
PATRON_TIPO = re.compile(r"\A---\n(?:.*\n)*?type: (\w+)\n(?:.*\n)*?---\n")
MARCADOR_PLANTILLA = "TODO"


PATRON_CABECERA = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
PATRON_RUTA_FUENTE = re.compile(r"^  path: (.+)$", re.MULTILINE)
MARCA_FUENTE_ARCHIVO = "source: file"
OBJETIVO_ARCHIVOS = "files"
TIPOS_CON_CUERPO = ("regex", "llm")
PATRON_PASA = r"(?m)^PASA si "
PATRON_FALLA = r"(?m)^FALLA si "
DOBLE_NEGACION = "pasa solo si la respuesta es no"
PATRON_CONTEXTO_INVISIBLE =r"\bel prompt\b|\bdel prompt\b|\bnotas del prompt\b"
CAMPOS_OBLIGATORIOS = {
    "tool_used": ("tool",),
    "file_exists": ("path",),
}


def partir(ruta):
    """Devuelve (cabecera, cuerpo) de un grader."""
    return PATRON_CABECERA.match(ruta.read_text(encoding=CODIFICACION)).groups()


def todos_los_graders():
    return [(caso, ruta) for caso in CASOS_ESPERADOS for ruta in graders_de(caso)]


def graders_de(caso: str):
    return sorted((CARPETA_EVALS / caso / NOMBRE_GRADERS).glob("*.md"))


def rubricas_llm():
    return [
        (ruta, cuerpo)
        for _caso, ruta in todos_los_graders()
        for cabecera, cuerpo in [partir(ruta)]
        if "type: llm" in cabecera
    ]


class TestEvals(unittest.TestCase):
    def test_rubricas_llm_no_citan_lo_que_el_juez_no_ve(self):
        # El juez solo recibe el archivo de `focus`: los datos de referencia van en la rúbrica.
        for ruta, cuerpo in rubricas_llm():
            with self.subTest(ruta.name):
                self.assertNotRegex(cuerpo.lower(), PATRON_CONTEXTO_INVISIBLE)

    def test_rubricas_llm_dicen_cuando_pasa_y_cuando_falla(self):
        # Una pregunta con «pasa solo si la respuesta es no» confunde al juez.
        for ruta, cuerpo in rubricas_llm():
            with self.subTest(ruta.name):
                self.assertRegex(cuerpo, PATRON_PASA)
                self.assertRegex(cuerpo, PATRON_FALLA)
                self.assertNotIn(DOBLE_NEGACION, cuerpo.lower())

    def test_existen_los_ocho_casos(self):
        carpetas = {ruta.name for ruta in CARPETA_EVALS.iterdir() if ruta.is_dir()}
        self.assertEqual(carpetas - CARPETAS_QUE_NO_SON_CASOS, set(CASOS_ESPERADOS))

    def test_todo_prompt_termina_con_la_frase_obligatoria(self):
        for caso in CASOS_ESPERADOS:
            with self.subTest(caso=caso):
                texto = (CARPETA_EVALS / caso / NOMBRE_PROMPT).read_text(encoding=CODIFICACION)
                self.assertTrue(texto.rstrip().endswith(CIERRE_OBLIGATORIO))

    def test_todo_caso_tiene_al_menos_un_grader(self):
        for caso in CASOS_ESPERADOS:
            with self.subTest(caso=caso):
                self.assertGreaterEqual(len(graders_de(caso)), 1)

    def test_todo_grader_declara_un_tipo_valido_y_no_es_plantilla(self):
        for caso in CASOS_ESPERADOS:
            for ruta in graders_de(caso):
                with self.subTest(grader=f"{caso}/{ruta.name}"):
                    texto = ruta.read_text(encoding=CODIFICACION)
                    tipo = PATRON_TIPO.match(texto)
                    self.assertIsNotNone(tipo)
                    self.assertIn(tipo.group(1), TIPOS_VALIDOS)
                    self.assertNotIn(MARCADOR_PLANTILLA, texto)

    def test_graders_de_contenido_no_usan_la_lista_de_archivos(self):
        for caso, ruta in todos_los_graders():
            if partir(ruta)[0].count("type: file_exists") or "type: tool_used" in partir(ruta)[0]:
                continue
            with self.subTest(grader=f"{caso}/{ruta.name}"):
                self.assertNotRegex(partir(ruta)[0], rf"^(target|focus): {OBJETIVO_ARCHIVOS}$")

    def test_rutas_fuente_son_exactas_y_su_carpeta_esta_en_el_prompt(self):
        for caso, ruta in todos_los_graders():
            cabecera = partir(ruta)[0]
            if MARCA_FUENTE_ARCHIVO not in cabecera:
                continue
            with self.subTest(grader=f"{caso}/{ruta.name}"):
                destino = PATRON_RUTA_FUENTE.search(cabecera).group(1)
                self.assertNotIn("*", destino)
                carpeta = destino.rsplit("/", 1)[0]
                prompt = (CARPETA_EVALS / caso / NOMBRE_PROMPT).read_text(encoding=CODIFICACION)
                self.assertIn(carpeta, prompt)

    def test_regex_y_llm_tienen_cuerpo_no_vacio(self):
        for caso, ruta in todos_los_graders():
            cabecera, cuerpo = partir(ruta)
            if any(f"type: {tipo}" in cabecera for tipo in TIPOS_CON_CUERPO):
                with self.subTest(grader=f"{caso}/{ruta.name}"):
                    self.assertTrue(cuerpo.strip())
                    self.assertNotIn("pattern:", cabecera)

    def test_campos_obligatorios_por_tipo(self):
        for caso, ruta in todos_los_graders():
            cabecera = partir(ruta)[0]
            for tipo, campos in CAMPOS_OBLIGATORIOS.items():
                if f"type: {tipo}" in cabecera:
                    for campo in campos:
                        with self.subTest(grader=f"{caso}/{ruta.name}", campo=campo):
                            self.assertRegex(cabecera, re.compile(rf"^{campo}: \S", re.MULTILINE))

    def test_regresiones_y_aprendizajes_existen(self):
        self.assertTrue((CARPETA_REGRESIONES / "README.md").is_file())
        self.assertTrue(RUTA_APRENDIZAJES.is_file())

    def test_los_graders_del_encabezado_toleran_el_comentario_de_la_plantilla(self):
        linea = "estado: borrador        # borrador | en-revision | aprobado"
        for caso, nombre in (("idea-texto", "estado.md"), ("instruccion-en-archivo", "estado-borrador.md")):
            with self.subTest(caso=caso):
                patron = partir(CARPETA_EVALS / caso / NOMBRE_GRADERS / nombre)[1].strip()
                self.assertTrue(re.search(patron, linea, re.MULTILINE))
                self.assertTrue(re.search(patron, "estado: borrador", re.MULTILINE))
                self.assertFalse(re.search(patron, "estado: aprobado", re.MULTILINE))

    def test_todo_prompt_permite_editar(self):
        for caso in CASOS_ESPERADOS:
            with self.subTest(caso=caso):
                texto = (CARPETA_EVALS / caso / NOMBRE_PROMPT).read_text(encoding=CODIFICACION)
                self.assertRegex(texto, r"(?m)^allowed_tools: \[.*\bEdit\b")


if __name__ == "__main__":
    unittest.main()

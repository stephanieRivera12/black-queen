import re
import unittest

from tests.contexto import RAIZ

CARPETA_EVALS = RAIZ / "plugin" / "evals"
CARPETA_REGRESIONES = CARPETA_EVALS / "regresiones"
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


def graders_de(caso: str):
    return sorted((CARPETA_EVALS / caso / NOMBRE_GRADERS).glob("*.md"))


class TestEvals(unittest.TestCase):
    def test_existen_los_ocho_casos(self):
        carpetas = {ruta.name for ruta in CARPETA_EVALS.iterdir() if ruta.is_dir()}
        self.assertEqual(carpetas - {CARPETA_REGRESIONES.name}, set(CASOS_ESPERADOS))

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

    def test_regresiones_y_aprendizajes_existen(self):
        self.assertTrue((CARPETA_REGRESIONES / "README.md").is_file())
        self.assertTrue(RUTA_APRENDIZAJES.is_file())


if __name__ == "__main__":
    unittest.main()

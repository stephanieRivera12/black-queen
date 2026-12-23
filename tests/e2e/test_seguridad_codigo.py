import ast
import re
import sys
import unittest
from pathlib import Path
from typing import FrozenSet, Iterator, List, Set, Tuple

from tests.contexto import SCRIPTS

PAQUETE_PROPIO = "prd_validador"
PAQUETES_PROPIOS = frozenset({PAQUETE_PROPIO, "discovery_validador", "ux_validador", "arquitectura_validador"})
LLAMADAS_PROHIBIDAS = {"eval", "exec", "system", "popen"}
MODULO_DE_PROCESOS = "subprocess"
MODULO_DE_IMPORT = "importlib"
LLAMADAS_DE_IMPORT_DINAMICO = frozenset({"__import__", "import_module"})
PAQUETE_DISCOVERY = "discovery_validador"
PAQUETE_UX = "ux_validador"
SCRIPTS_DE_ENTRADA_UX = ("validar_ux.py", "puerta_disenador.py")
PAQUETE_ARQUITECTURA = "arquitectura_validador"
SCRIPTS_DE_ENTRADA_ARQUITECTURA = ("validar_arquitectura.py", "impacto_arquitectura.py", "puerta_arquitecto.py")
SCRIPTS_DE_ENTRADA = ("validar_discovery.py", "puerta_investigador.py", "bloqueo_busqueda.py")
MODULOS_RESTRINGIDOS = frozenset({"urllib"})
SUBMODULOS_PERMITIDOS = frozenset({"urllib.parse"})
IMPORTS_ESPERADOS = {"os", "sys", PAQUETE_PROPIO}
LANZADOR = SCRIPTS / "lanzador"
PATRON_EVAL_SHELL = re.compile(r"\beval\b")
PATRON_ARROBA_SIN_COMILLAS = re.compile(r'(?<!")\$@|\$@(?!")')
PATRON_EXEC = re.compile(r"^\s*exec\b.*$", re.M)
# El contrato: solo estos modulos. Se valida contra sys.stdlib_module_names (Python 3.10+).
STDLIB_PERMITIDA = frozenset({
    "__future__", "argparse", "dataclasses", "enum", "functools", "itertools", "json",
    "os", "pathlib", "re", "sys", "typing", "unicodedata", "collections", "abc", "datetime", "urllib", "html",
})


def arboles() -> Iterator[Tuple[Path, ast.AST]]:
    for ruta in sorted(SCRIPTS.rglob("*.py")):
        yield ruta, ast.parse(ruta.read_text(encoding="utf-8"))


def modulos_importados(arbol: ast.AST) -> Set[str]:
    modulos = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            modulos.update(alias.name.split(".")[0] for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
            modulos.add(nodo.module.split(".")[0])
    return modulos


def submodulos_no_permitidos(arbol: ast.AST) -> Set[str]:
    """Nombres completos de los módulos restringidos (p. ej. urllib) fuera de la lista permitida."""
    return {
        nombre for nombre in _nombres_completos(arbol)
        if nombre.split(".")[0] in MODULOS_RESTRINGIDOS and nombre not in SUBMODULOS_PERMITIDOS
    }


def _nombres_completos(arbol: ast.AST) -> Iterator[str]:
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            yield from (alias.name for alias in nodo.names)
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0:
            yield from (f"{nodo.module}.{alias.name}" if nodo.module in MODULOS_RESTRINGIDOS else nodo.module
                        for alias in nodo.names)


def modulos_ajenos(modulos: Set[str], permitidos: FrozenSet[str]) -> Set[str]:
    return modulos - permitidos - PAQUETES_PROPIOS


def nombre_llamado(nodo: ast.Call) -> str:
    funcion = nodo.func
    return funcion.id if isinstance(funcion, ast.Name) else getattr(funcion, "attr", "")


def importaciones_dinamicas(arbol: ast.AST) -> List[str]:
    """Imports que esquivan la revisión estática: `__import__`, `import_module` e `importlib`."""
    encontradas = [
        f"{nodo.lineno} {nombre_llamado(nodo)}" for nodo in ast.walk(arbol)
        if isinstance(nodo, ast.Call) and nombre_llamado(nodo) in LLAMADAS_DE_IMPORT_DINAMICO
    ]
    importados = _nombres_completos(arbol)
    encontradas.extend(f"importa {nombre}" for nombre in importados if nombre.split(".")[0] == MODULO_DE_IMPORT)
    return encontradas


def hallazgos(arbol: ast.AST) -> List[str]:
    encontrados = []
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Call) and nombre_llamado(nodo) in LLAMADAS_PROHIBIDAS:
            encontrados.append(f"{nodo.lineno} {nombre_llamado(nodo)}")
        if isinstance(nodo, ast.Call):
            encontrados.extend(f"{nodo.lineno} shell" for palabra in nodo.keywords if palabra.arg == "shell")
        if isinstance(nodo, ast.Call) and nombre_llamado(nodo) in {"run", "Popen", "call", "check_output", "check_call"}:
            primero = nodo.args[0] if nodo.args else None
            if not isinstance(primero, (ast.List, ast.Tuple)):
                encontrados.append(f"{nodo.lineno} comando sin lista")
    return encontrados


class TestDetectorDeImportsDinamicos(unittest.TestCase):
    def dinamicos_de(self, codigo: str) -> List[str]:
        return importaciones_dinamicas(ast.parse(codigo))

    def test_marca_cada_forma_de_import_dinamico(self):
        for codigo in (
            '__import__("urllib.request")', 'import importlib\nimportlib.import_module("urllib.request")',
            "from importlib import import_module\nimport_module(nombre)", "import importlib.util",
            "from importlib.util import find_spec", "import importlib as il",
        ):
            with self.subTest(codigo=codigo):
                self.assertTrue(self.dinamicos_de(codigo))

    def test_acepta_codigo_sin_imports_dinamicos(self):
        self.assertEqual(self.dinamicos_de("import json\nprint(json.dumps({}))\nimportar = 1"), [])


class TestDetectorDeHallazgos(unittest.TestCase):
    def hallazgos_de(self, codigo: str) -> List[str]:
        return hallazgos(ast.parse(codigo))

    def test_marca_cada_patron_peligroso(self):
        for codigo in (
            "eval('1')", "exec('x')", "import os\nos.system('ls')", "import os\nos.popen('ls')",
            "import subprocess\nsubprocess.run('ls', shell=True)",
            "import subprocess\nsubprocess.run(comando)",
            "import subprocess\nsubprocess.Popen('ls -l')",
        ):
            with self.subTest(codigo=codigo):
                self.assertTrue(self.hallazgos_de(codigo))

    def test_acepta_codigo_limpio(self):
        limpio = "import subprocess\nsubprocess.run(['ls', '-l'], capture_output=True)\nprint(len('x'))"
        self.assertEqual(self.hallazgos_de(limpio), [])

    def test_marca_urllib_distinto_de_parse(self):
        for codigo in ("import urllib.request", "from urllib import request", "import urllib.error",
                       "from urllib.request import urlopen", "import urllib"):
            with self.subTest(codigo=codigo):
                self.assertNotEqual(submodulos_no_permitidos(ast.parse(codigo)), set())

    def test_acepta_urllib_parse(self):
        for codigo in ("from urllib.parse import unquote_plus", "import urllib.parse", "from urllib import parse"):
            with self.subTest(codigo=codigo):
                self.assertEqual(submodulos_no_permitidos(ast.parse(codigo)), set())

    def test_marca_import_ajeno_y_acepta_estandar(self):
        importados = modulos_importados(ast.parse("import requests\nimport os\nfrom prd_validador.x import y"))
        self.assertEqual(modulos_ajenos(importados, STDLIB_PERMITIDA), {"requests"})


class TestSeguridadDelCodigo(unittest.TestCase):
    def test_sin_shell_true_eval_exec_ni_system(self):
        self.assertTrue(list(arboles()))
        encontrados = [f"{ruta}:{item}" for ruta, arbol in arboles() for item in hallazgos(arbol)]
        self.assertEqual(encontrados, [])

    def test_sin_imports_dinamicos(self):
        encontrados = [f"{ruta}:{item}" for ruta, arbol in arboles() for item in importaciones_dinamicas(arbol)]
        self.assertEqual(encontrados, [])

    def test_el_barrido_cubre_discovery_y_sus_tres_scripts_de_entrada(self):
        barridos = {ruta for ruta, _ in arboles()}
        self.assertTrue(any(PAQUETE_DISCOVERY in ruta.parts for ruta in barridos))
        for nombre in SCRIPTS_DE_ENTRADA:
            with self.subTest(script=nombre):
                self.assertIn(SCRIPTS / nombre, barridos)

    def test_el_barrido_cubre_ux_y_sus_dos_scripts_de_entrada(self):
        barridos = {ruta for ruta, _ in arboles()}
        self.assertTrue(any(PAQUETE_UX in ruta.parts for ruta in barridos))
        for nombre in SCRIPTS_DE_ENTRADA_UX:
            with self.subTest(script=nombre):
                self.assertIn(SCRIPTS / nombre, barridos)

    def assert_sin_procesos_red_ni_evaluacion(self, paquete, scripts_de_entrada):
        propios = [(r, a) for r, a in arboles() if paquete in r.parts or r.name in scripts_de_entrada]
        self.assertGreater(len(propios), len(scripts_de_entrada))
        for ruta, arbol in propios:
            with self.subTest(archivo=ruta.name):
                self.assertEqual(hallazgos(arbol), [])
                self.assertEqual(importaciones_dinamicas(arbol), [])
                self.assertEqual(submodulos_no_permitidos(arbol), set())
                self.assertEqual(modulos_ajenos(modulos_importados(arbol), STDLIB_PERMITIDA), set())
                self.assertNotIn(MODULO_DE_PROCESOS, modulos_importados(arbol))

    def test_ux_no_usa_procesos_ni_red_ni_evaluacion(self):
        self.assert_sin_procesos_red_ni_evaluacion(PAQUETE_UX, SCRIPTS_DE_ENTRADA_UX)

    def test_arquitectura_no_usa_procesos_ni_red_ni_evaluacion(self):
        self.assert_sin_procesos_red_ni_evaluacion(PAQUETE_ARQUITECTURA, SCRIPTS_DE_ENTRADA_ARQUITECTURA)

    def test_el_barrido_cubre_arquitectura_y_sus_scripts_de_entrada(self):
        barridos = {ruta for ruta, _ in arboles()}
        self.assertTrue(any(PAQUETE_ARQUITECTURA in ruta.parts for ruta in barridos))
        for nombre in SCRIPTS_DE_ENTRADA_ARQUITECTURA:
            with self.subTest(script=nombre):
                self.assertIn(SCRIPTS / nombre, barridos)

    def test_no_se_importa_subprocess(self):
        usan = [ruta.name for ruta, arbol in arboles() if MODULO_DE_PROCESOS in modulos_importados(arbol)]
        self.assertEqual(usan, [])

    def test_solo_libreria_estandar_y_el_propio_paquete(self):
        todos = set().union(*(modulos_importados(arbol) for _, arbol in arboles()))
        self.assertTrue(IMPORTS_ESPERADOS <= todos, todos)
        self.assertEqual(modulos_ajenos(todos, STDLIB_PERMITIDA), set())

    def test_urllib_solo_parse(self):
        indebidos = {n for _, arbol in arboles() for n in submodulos_no_permitidos(arbol)}
        self.assertEqual(indebidos, set())

    def test_la_lista_permitida_es_toda_libreria_estandar(self):
        self.assertEqual(STDLIB_PERMITIDA - sys.stdlib_module_names, set())


class TestLanzadorSeguro(unittest.TestCase):
    def setUp(self):
        self.texto = LANZADOR.read_text(encoding="utf-8")

    def test_sin_eval(self):
        self.assertIsNone(PATRON_EVAL_SHELL.search(self.texto))

    def test_sin_arroba_sin_comillas(self):
        self.assertIsNone(PATRON_ARROBA_SIN_COMILLAS.search(self.texto))

    def test_exec_solo_con_interprete_y_argumentos_entre_comillas(self):
        ejecuciones = PATRON_EXEC.findall(self.texto)
        self.assertTrue(ejecuciones)
        for linea in ejecuciones:
            self.assertRegex(linea.strip(), r'^exec (python3|python|py -3|"python3\.\$version") "\$@"$')

    def test_detectores_del_lanzador_pueden_fallar(self):
        self.assertTrue(PATRON_EVAL_SHELL.search("eval $x"))
        self.assertTrue(PATRON_ARROBA_SIN_COMILLAS.search("exec python3 $@"))
        self.assertIsNone(PATRON_ARROBA_SIN_COMILLAS.search('exec python3 "$@"'))


if __name__ == "__main__":
    unittest.main()

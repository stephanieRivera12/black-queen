import ast
import sys
import unittest
from pathlib import Path
from typing import Iterator, Set, Tuple

from tests.contexto import SCRIPTS

PAQUETE_PROPIO = "prd_validador"
LLAMADAS_PROHIBIDAS = {"eval", "exec", "system", "popen"}
# Respaldo para Python 3.9, que no tiene sys.stdlib_module_names.
STDLIB_RESPALDO = frozenset({
    "__future__", "argparse", "dataclasses", "enum", "functools", "itertools", "json",
    "os", "pathlib", "re", "sys", "typing", "unicodedata", "collections", "abc", "datetime",
})
STDLIB = frozenset(getattr(sys, "stdlib_module_names", STDLIB_RESPALDO))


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


def nombre_llamado(nodo: ast.Call) -> str:
    funcion = nodo.func
    return funcion.id if isinstance(funcion, ast.Name) else getattr(funcion, "attr", "")


class TestSeguridadDelCodigo(unittest.TestCase):
    def test_hay_codigo_que_revisar(self):
        self.assertTrue(list(arboles()))

    def test_sin_shell_true_eval_exec_ni_system(self):
        hallazgos = []
        for ruta, arbol in arboles():
            for nodo in ast.walk(arbol):
                if not isinstance(nodo, ast.Call):
                    continue
                if nombre_llamado(nodo) in LLAMADAS_PROHIBIDAS:
                    hallazgos.append(f"{ruta}:{nodo.lineno} {nombre_llamado(nodo)}")
                for palabra in nodo.keywords:
                    if palabra.arg == "shell":
                        hallazgos.append(f"{ruta}:{nodo.lineno} shell=")
        self.assertEqual(hallazgos, [])

    def test_solo_libreria_estandar_y_el_propio_paquete(self):
        permitidos = STDLIB | {PAQUETE_PROPIO}
        ajenos = {
            f"{ruta.name}: {modulo}"
            for ruta, arbol in arboles()
            for modulo in modulos_importados(arbol) - permitidos
        }
        self.assertEqual(ajenos, set())


if __name__ == "__main__":
    unittest.main()

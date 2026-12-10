import unittest

from tests.contexto import leer_ejemplo  # noqa: F401  (configura sys.path)
from prd_validador.adaptadores.campos_json import es_lista_de_textos, son_fallos_validos


class CamposJsonTest(unittest.TestCase):
    def test_lista_de_textos(self):
        self.assertTrue(es_lista_de_textos([]))
        self.assertTrue(es_lista_de_textos(["a", "b"]))
        for invalido in ("a", None, [1], ["a", 2], {"a": "b"}):
            with self.subTest(valor=invalido):
                self.assertFalse(es_lista_de_textos(invalido))

    def test_fallos_validos(self):
        self.assertTrue(son_fallos_validos(0))
        self.assertTrue(son_fallos_validos(2))
        for invalido in (-1, True, 1.0, "1", None):
            with self.subTest(valor=invalido):
                self.assertFalse(son_fallos_validos(invalido))


if __name__ == "__main__":
    unittest.main()

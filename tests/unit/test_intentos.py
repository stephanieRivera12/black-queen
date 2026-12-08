import unittest

from tests.contexto import leer_ejemplo  # noqa: F401  (configura sys.path)
from prd_validador.aplicacion.intentos import Intento, contar_intento
from prd_validador.constantes import MAX_INTENTOS_PUERTA


class TestContarIntento(unittest.TestCase):
    def test_valido_reinicia(self):
        self.assertEqual(contar_intento(2, ()), Intento(False, "", 0, ()))

    def test_primer_fallo_bloquea(self):
        self.assertEqual(contar_intento(0, ("A", "B")), Intento(True, "A\nB", 1, ()))

    def test_ultimo_fallo_deja_terminar_y_guarda(self):
        self.assertEqual(
            contar_intento(MAX_INTENTOS_PUERTA - 1, ("A",)),
            Intento(False, "", MAX_INTENTOS_PUERTA, ("A",)),
        )


if __name__ == "__main__":
    unittest.main()

"""Los campos que comparten los punteros de las puertas."""
import tempfile
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from ux_validador.adaptadores.puntero_comun import CamposPuntero, carpeta_del_puntero, leer_campos, leer_fase
from ux_validador.dominio.tipos import FaseUx

VALIDO = {"carpeta": "docs/ux/taller", "activo": True, "fallos": 1, "errores_restantes": ["x"]}


class CamposTest(unittest.TestCase):
    def test_lee_los_campos_comunes(self):
        self.assertEqual(leer_campos(VALIDO), CamposPuntero("docs/ux/taller", True, 1, ("x",)))

    def test_cualquier_campo_invalido_invalida_el_puntero(self):
        casos = (None, [], {}, *(
            {**VALIDO, campo: valor} for campo, valor in (
                ("carpeta", 1), ("activo", "si"), ("fallos", -1), ("fallos", True), ("errores_restantes", [1]),
            )
        ))
        for caso in casos:
            with self.subTest(caso=caso):
                self.assertIsNone(leer_campos(caso))

    def test_la_fase_es_una_de_las_del_tipo(self):
        self.assertIs(leer_fase(FaseUx, FaseUx.SISTEMA.value), FaseUx.SISTEMA)
        self.assertIsNone(leer_fase(FaseUx, "otra"))

    def test_la_carpeta_solo_dentro_de_su_raiz_y_sin_salir_del_proyecto(self):
        with tempfile.TemporaryDirectory() as temporal:
            proyecto = Path(temporal).resolve()
            (proyecto / "docs" / "ux" / "taller").mkdir(parents=True)
            raiz = Path("docs/ux")
            self.assertEqual(carpeta_del_puntero(proyecto, "docs/ux/taller", raiz), Path("docs/ux/taller"))
            for texto in ("docs/ux", "../fuera", str(proyecto / "docs" / "ux" / "taller")):
                with self.subTest(texto=texto):
                    self.assertIsNone(carpeta_del_puntero(proyecto, texto, raiz))


if __name__ == "__main__":
    unittest.main()

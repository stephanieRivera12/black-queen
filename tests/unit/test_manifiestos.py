import json
import unittest
from pathlib import Path

from tests.contexto import RAIZ

RUTA_MARKETPLACE = RAIZ / ".claude-plugin" / "marketplace.json"
RUTA_PLUGIN_JSON = RAIZ / "plugin" / ".claude-plugin" / "plugin.json"
CODIFICACION = "utf-8"
NOMBRE_PLUGIN = "black-queen"
CAMPO_DEPENDENCIAS = "dependencies"
CAMPO_PERMITIDOS = "allowCrossMarketplaceDependenciesOn"
CAMPO_VERSION = "version"
SEPARADOR_MARKETPLACE = "@"
DEPENDENCIAS_ESPERADAS = (
    "ui-ux-pro-max@ui-ux-pro-max-skill",
    "impeccable@impeccable",
    "taste-skill@taste-skill",
)


def leer_json(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding=CODIFICACION))


def entrada_del_plugin(marketplace: dict) -> dict:
    return next(p for p in marketplace["plugins"] if p["name"] == NOMBRE_PLUGIN)


def marketplace_de(dependencia) -> str:
    texto = dependencia if isinstance(dependencia, str) else dependencia["name"]
    return texto.rsplit(SEPARADOR_MARKETPLACE, 1)[1]


class PruebasManifiestos(unittest.TestCase):
    def setUp(self):
        self.marketplace = leer_json(RUTA_MARKETPLACE)
        self.plugin = leer_json(RUTA_PLUGIN_JSON)
        self.entrada = entrada_del_plugin(self.marketplace)

    def test_el_marketplace_se_llama_como_el_plugin(self):
        self.assertEqual(self.marketplace["name"], NOMBRE_PLUGIN)

    def test_el_dueno_es_el_autor_del_plugin(self):
        self.assertEqual(self.marketplace["owner"], self.plugin["author"])

    def test_declara_las_tres_dependencias(self):
        self.assertEqual(tuple(self.entrada[CAMPO_DEPENDENCIAS]), DEPENDENCIAS_ESPERADAS)

    def test_cada_dependencia_apunta_a_un_marketplace_permitido(self):
        permitidos = self.marketplace[CAMPO_PERMITIDOS]
        for dependencia in self.entrada[CAMPO_DEPENDENCIAS]:
            with self.subTest(dependencia=dependencia):
                self.assertIn(marketplace_de(dependencia), permitidos)

    def test_el_source_de_la_entrada_existe(self):
        self.assertTrue((RAIZ / self.entrada["source"]).is_dir())

    def test_ninguna_dependencia_lleva_version(self):
        for dependencia in self.entrada[CAMPO_DEPENDENCIAS]:
            with self.subTest(dependencia=dependencia):
                self.assertFalse(isinstance(dependencia, dict) and CAMPO_VERSION in dependencia)

    def test_plugin_json_no_declara_dependencias(self):
        self.assertNotIn(CAMPO_DEPENDENCIAS, self.plugin)


if __name__ == "__main__":
    unittest.main()

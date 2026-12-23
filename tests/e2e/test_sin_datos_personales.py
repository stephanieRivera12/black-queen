import re
import unittest
from pathlib import Path
from typing import Iterator, List

from tests.contexto import RAIZ

PLUGIN = RAIZ / "plugin"
CODIFICACION = "utf-8"
CARPETAS_AJENAS = frozenset({"__pycache__", "results", ".dependencias-eval"})  # salida y copias locales, ignoradas por git
CORREO_DOCUMENTADO = "161377081+stephanieRivera12@users.noreply.github.com"
PATRON_CORREO = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
PATRON_SECRETO = re.compile(
    r"sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|BEGIN [A-Z ]*PRIVATE KEY|/Users/[A-Za-z]|C:\\Users\\"
)


def textos_del_plugin() -> Iterator[Path]:
    for ruta in sorted(PLUGIN.rglob("*")):
        if ruta.is_file() and not CARPETAS_AJENAS & set(ruta.relative_to(PLUGIN).parts):
            yield ruta


def leer_si_es_texto(ruta: Path) -> str:
    try:
        return ruta.read_text(encoding=CODIFICACION)
    except UnicodeDecodeError:
        return ""  # binario (el icono): no tiene texto que revisar


def correos_ajenos(texto: str) -> List[str]:
    return [correo for correo in PATRON_CORREO.findall(texto) if correo != CORREO_DOCUMENTADO]


class TestDetectores(unittest.TestCase):
    def test_marca_un_correo_ajeno_y_acepta_el_documentado(self):
        self.assertEqual(correos_ajenos("escribe a ana@example.com"), ["ana@example.com"])
        self.assertEqual(correos_ajenos(f"autor {CORREO_DOCUMENTADO}"), [])

    def test_marca_secretos_y_rutas_personales(self):
        for muestra in ("sk-" + "a" * 24, "AKIA" + "A" * 16, "/Users/alguien/x", "-----BEGIN RSA PRIVATE KEY-----"):
            with self.subTest(muestra=muestra):
                self.assertTrue(PATRON_SECRETO.search(muestra))


class TestSinDatosPersonales(unittest.TestCase):
    def test_hay_archivos_que_revisar(self):
        self.assertGreater(len(list(textos_del_plugin())), 50)

    def test_el_barrido_incluye_la_skill_ux_y_su_validador(self):
        revisadas = {r.relative_to(PLUGIN).parts[:2] for r in textos_del_plugin()}
        self.assertIn(("skills", "ux"), revisadas)
        self.assertIn(("scripts", "ux_validador"), revisadas)

    def test_el_barrido_incluye_la_skill_arquitectura_y_su_validador(self):
        revisadas = {r.relative_to(PLUGIN).parts[:2] for r in textos_del_plugin()}
        self.assertIn(("skills", "arquitectura"), revisadas)
        self.assertIn(("scripts", "arquitectura_validador"), revisadas)

    def test_ningun_correo_salvo_el_del_autor_documentado(self):
        halladas = {f"{r.relative_to(RAIZ)}: {c}" for r in textos_del_plugin() for c in correos_ajenos(leer_si_es_texto(r))}
        self.assertEqual(halladas, set())

    def test_ningun_secreto_ni_ruta_personal(self):
        halladas = [str(r.relative_to(RAIZ)) for r in textos_del_plugin() if PATRON_SECRETO.search(leer_si_es_texto(r))]
        self.assertEqual(halladas, [])


if __name__ == "__main__":
    unittest.main()

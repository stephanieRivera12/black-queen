import re
import tempfile
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import RUTA_EJEMPLOS_UX, leer_ejemplo, leer_ejemplo_ux
from prd_validador.aplicacion.puertos import ArchivoIlegible
from ux_validador.adaptadores.carpeta_ux import (
    CarpetaUxEnDisco, LectorPrdDelProyecto, carpeta_del_proyecto,
)
from ux_validador.adaptadores.escritor_tokens import EscritorTokensEnCarpeta
from ux_validador.aplicacion.informe import formatear_ux
from ux_validador.aplicacion.puertos import LecturaUx
from ux_validador.aplicacion.validar import regenerar_y_validar, validar_carpeta
from ux_validador.dominio.design import leer_diseno
from ux_validador.dominio.tipos import CarpetaUx, FaseUx
from ux_validador.dominio.tokens_css import generar_tokens_css

CARPETA = CarpetaUx(Path("docs/ux/taller"))
FUENTE = "docs/prd/taller/prd.md"
PRD = leer_ejemplo()
ARCHIVOS_EJEMPLO = {
    ruta.relative_to(RUTA_EJEMPLOS_UX).as_posix(): ruta.read_text(encoding="utf-8")
    for ruta in RUTA_EJEMPLOS_UX.rglob("*") if ruta.is_file()
}


HTML_SIN_LISTAS = re.sub(
    r' data-(?:lista|estado|control)="[^"]*"', "", ARCHIVOS_EJEMPLO["prototipo/inicio.html"])


class LectorFalso:
    def __init__(self, archivos):
        self.archivos = {Path(nombre): texto for nombre, texto in archivos.items()}

    def texto(self, relativa):
        if relativa not in self.archivos:
            raise ArchivoIlegible("No such file or directory")
        return self.archivos[relativa]

    def existe(self, relativa):
        return relativa in self.archivos

    def paginas(self):
        return tuple(sorted((r for r in self.archivos if r.parts[0] == "prototipo" and r.suffix == ".html"), key=str))


class EscritorFalso:
    def __init__(self):
        self.escrito = []

    def escribir(self, texto):
        self.escrito.append(texto)


def leer_prd_del_ejemplo(fuente):
    return PRD if fuente == FUENTE else None


def validar(archivos=None, leer_prd=leer_prd_del_ejemplo):
    return validar_carpeta(CARPETA, LecturaUx(LectorFalso(archivos or ARCHIVOS_EJEMPLO), leer_prd))


def sin(*nombres):
    return {k: v for k, v in ARCHIVOS_EJEMPLO.items() if k not in nombres}


def codigos(resultado):
    return [e.codigo for e in resultado.errores]


class TestValidarCarpeta(unittest.TestCase):
    def test_el_ejemplo_es_valido_y_cuenta_pantallas_y_cobertura(self):
        resultado = validar()
        self.assertEqual(codigos(resultado), [])
        self.assertEqual((resultado.pantallas, resultado.cubiertos, resultado.obligatorios), (2, 5, 5))
        self.assertEqual(formatear_ux(resultado), ("OK: UX válida · 2 pantallas · 5/5 cubiertos",))

    def test_tokens_distintos_al_generado_es_uxd_07(self):
        resultado = validar({**ARCHIVOS_EJEMPLO, "tokens.css": ":root {\n}\n"})
        self.assertEqual(codigos(resultado), ["UXD-07"])

    def test_tokens_ausente_es_uxd_07(self):
        self.assertEqual(codigos(validar(sin("tokens.css"))), ["UXD-07"])

    def test_design_ausente_no_compara_tokens(self):
        resultado = validar(sin("DESIGN.md"))
        self.assertEqual(codigos(resultado), ["UXD-02"])
        self.assertIn("DESIGN.md", resultado.errores[0].mensaje)

    def test_design_con_seccion_menos_es_uxd_01(self):
        design = ARCHIVOS_EJEMPLO["DESIGN.md"].replace("## Do's and Don'ts", "## Dos and Donts")
        archivos = {**ARCHIVOS_EJEMPLO, "DESIGN.md": design}
        self.assertIn("UXD-01", codigos(validar(archivos)))

    def test_entrada_ausente_es_uxe_01_y_no_hay_cobertura(self):
        resultado = validar(sin("entrada.md"))
        self.assertEqual(codigos(resultado), ["UXE-01"])
        self.assertEqual((resultado.cubiertos, resultado.obligatorios), (0, 0))

    def test_fuente_fuera_del_proyecto_no_se_lee(self):
        pedidas = []
        entrada = ARCHIVOS_EJEMPLO["entrada.md"].replace(FUENTE, "../../fuera/prd.md")
        resultado = validar({**ARCHIVOS_EJEMPLO, "entrada.md": entrada}, lambda f: pedidas.append(f))
        self.assertEqual(codigos(resultado), ["UXE-02"])
        self.assertEqual(pedidas, [])

    def test_fuente_inexistente_es_uxe_02(self):
        resultado = validar(leer_prd=lambda fuente: None)
        self.assertEqual(codigos(resultado), ["UXE-02"])

    def test_un_campo_malo_de_entrada_no_oculta_la_cobertura(self):
        entrada = ARCHIVOS_EJEMPLO["entrada.md"].replace("fecha: 2026-12-09", "fecha: 2026-02-30")
        resultado = validar({**sin("prototipo/aviso.html"), "entrada.md": entrada})
        self.assertIn("UXE-01", codigos(resultado))
        self.assertEqual(codigos(resultado).count("UXP-07"), 2)

    def test_sin_prd_no_hay_cobertura(self):
        resultado = validar(leer_prd=lambda fuente: None)
        self.assertEqual((codigos(resultado), resultado.obligatorios), (["UXE-02"], 0))

    def test_pantalla_sin_viewport_es_uxp_01(self):
        html = ARCHIVOS_EJEMPLO["prototipo/inicio.html"].replace('<meta name="viewport" content="width=device-width, initial-scale=1">', "")
        resultado = validar({**ARCHIVOS_EJEMPLO, "prototipo/inicio.html": html})
        self.assertEqual(codigos(resultado), ["UXP-01"])

    def test_pagina_con_color_suelto_en_el_catalogo_es_uxp_03(self):
        html = ARCHIVOS_EJEMPLO["sistema-de-diseno.html"].replace("<body>", '<body style="color:#fff">')
        resultado = validar({**ARCHIVOS_EJEMPLO, "sistema-de-diseno.html": html})
        self.assertIn("UXP-03", codigos(resultado))

    def test_quitar_una_pantalla_deja_sus_historias_sin_cubrir(self):
        resultado = validar(sin("prototipo/aviso.html"))
        self.assertEqual(codigos(resultado).count("UXP-07"), 2)
        self.assertEqual((resultado.pantallas, resultado.cubiertos, resultado.obligatorios), (1, 3, 5))

    def test_catalogo_o_indice_ausente_es_un_error_por_archivo(self):
        for nombre in ("sistema-de-diseno.html", "prototipo/index.html"):
            with self.subTest(nombre=nombre):
                resultado = validar(sin(nombre))
                self.assertIn("UXP-08", codigos(resultado))
                self.assertTrue(any(nombre in e.mensaje for e in resultado.errores if e.codigo == "UXP-08"))

    def test_el_indice_no_cuenta_como_pantalla(self):
        self.assertEqual(validar().pantallas, 2)

    def test_pantalla_sin_data_cubre_es_uxp_08(self):
        html = ARCHIVOS_EJEMPLO["prototipo/aviso.html"].replace(' data-cubre="US-002 US-003"', "")
        resultado = validar({**ARCHIVOS_EJEMPLO, "prototipo/aviso.html": html})
        self.assertIn("UXP-08", codigos(resultado))

    def test_los_mensajes_no_traen_rutas_absolutas(self):
        html = ARCHIVOS_EJEMPLO["prototipo/inicio.html"].replace("</body>", '<a href="no-existe.html">x</a></body>')
        resultado = validar({**ARCHIVOS_EJEMPLO, "prototipo/inicio.html": html})
        lineas = "\n".join(formatear_ux(resultado))
        self.assertIn("UXP-06", lineas)
        self.assertNotIn("/Users", lineas)
        self.assertIn("docs/ux/taller", lineas)


SIN_PROTOTIPO = {k: v for k, v in ARCHIVOS_EJEMPLO.items() if not k.startswith("prototipo/")}


def validar_en(fase, archivos):
    return validar_carpeta(CARPETA, LecturaUx(LectorFalso(archivos), leer_prd_del_ejemplo, fase))


class TestFaseSistema(unittest.TestCase):
    def test_sin_prototipo_no_pide_indice_ni_cobertura(self):
        resultado = validar_en(FaseUx.SISTEMA, SIN_PROTOTIPO)
        self.assertEqual(codigos(resultado), [])

    def test_sin_prototipo_en_fase_prototipo_sigue_fallando(self):
        resultado = validar_en(FaseUx.PROTOTIPO, SIN_PROTOTIPO)
        self.assertTrue({"UXP-07", "UXP-08"} <= set(codigos(resultado)))

    def test_no_lee_las_paginas_del_prototipo(self):
        rota = {**ARCHIVOS_EJEMPLO, "prototipo/rota.html": "<html>"}
        self.assertEqual(codigos(validar_en(FaseUx.SISTEMA, rota)), [])
        self.assertNotEqual(codigos(validar_en(FaseUx.PROTOTIPO, rota)), [])

    def test_sigue_validando_entrada_diseno_y_catalogo(self):
        sin_design = {k: v for k, v in SIN_PROTOTIPO.items() if k != "DESIGN.md"}
        self.assertIn("UXD-02", codigos(validar_en(FaseUx.SISTEMA, sin_design)))
        sin_entrada = {k: v for k, v in SIN_PROTOTIPO.items() if k != "entrada.md"}
        self.assertIn("UXE-01", codigos(validar_en(FaseUx.SISTEMA, sin_entrada)))
        sin_catalogo = {k: v for k, v in SIN_PROTOTIPO.items() if k != "sistema-de-diseno.html"}
        self.assertIn("UXP-08", codigos(validar_en(FaseUx.SISTEMA, sin_catalogo)))

    def test_el_catalogo_puede_enlazar_el_prototipo_aun_inexistente(self):
        catalogo = SIN_PROTOTIPO["sistema-de-diseno.html"]
        self.assertIn('href="prototipo/index.html"', catalogo)
        self.assertNotIn("UXP-06", codigos(validar_en(FaseUx.SISTEMA, SIN_PROTOTIPO)))
        self.assertIn("UXP-06", codigos(validar_en(FaseUx.PROTOTIPO, SIN_PROTOTIPO)))

    def test_un_enlace_roto_fuera_del_prototipo_sigue_fallando(self):
        catalogo = SIN_PROTOTIPO["sistema-de-diseno.html"].replace(
            '<nav>', '<nav><a href="img/x.png">roto</a>', 1)
        self.assertIn("UXP-06", codigos(validar_en(FaseUx.SISTEMA, {**SIN_PROTOTIPO, "sistema-de-diseno.html": catalogo})))

    def test_regenerar_en_fase_sistema_escribe_tokens(self):
        escritor = EscritorFalso()
        regenerar_y_validar(CARPETA, LecturaUx(LectorFalso(SIN_PROTOTIPO), leer_prd_del_ejemplo, FaseUx.SISTEMA), escritor)
        self.assertEqual(len(escritor.escrito), 1)


SECCION_LISTAS = "\n## Listas que crecen\n\n"


def con_listas(seccion):
    """El ejemplo con otra sección de listas (o sin ella, con None)."""
    antes = ARCHIVOS_EJEMPLO["entrada.md"].split("## Listas que crecen")[0].rstrip()
    return {**ARCHIVOS_EJEMPLO, "entrada.md": antes + "\n" + ("" if seccion is None else SECCION_LISTAS + seccion)}


def con_estado(estado, archivos):
    diseno = re.sub(r"(?m)^estado: .*$", f"estado: {estado}", archivos["DESIGN.md"], count=1)
    return {**archivos, "DESIGN.md": diseno}


class TestListasQueCrecen(unittest.TestCase):
    def test_el_ejemplo_declara_su_lista_y_no_avisa(self):
        self.assertIn("| L-001 |", ARCHIVOS_EJEMPLO["entrada.md"])
        self.assertEqual(validar().avisos, ())

    def test_una_ux_sin_aprobar_que_no_declara_sus_listas_no_pasa(self):
        for estado in ("borrador", "", "Aprobada", "aprobado?"):
            for html in (HTML_SIN_LISTAS, ARCHIVOS_EJEMPLO["prototipo/inicio.html"]):
                with self.subTest(estado, marcas=html != HTML_SIN_LISTAS):
                    resultado = validar({**con_estado(estado, con_listas(None)), "prototipo/inicio.html": html})
                    self.assertEqual((codigos(resultado), resultado.avisos), (["UXE-05"], ()))

    def test_sin_aprobar_pero_con_sus_listas_decididas_pasa(self):
        self.assertEqual(codigos(validar(con_estado("borrador", ARCHIVOS_EJEMPLO))), [])

    def test_una_ux_sin_aprobar_no_pide_las_listas_en_la_fase_sistema(self):
        viejo = con_estado("borrador", con_listas(None))
        self.assertEqual(codigos(validar_en(FaseUx.SISTEMA, viejo)), [])

    def test_quitar_la_decision_de_una_ux_aprobada_con_marcas_no_pasa(self):
        self.assertEqual(set(codigos(validar(con_listas(None)))), {"UXP-09"})

    def test_una_ux_aprobada_que_no_declara_sus_listas_es_valida_y_avisa_en_otra_linea(self):
        viejo = {**con_estado("aprobado", con_listas(None)), "prototipo/inicio.html": HTML_SIN_LISTAS}
        resultado = validar(viejo)
        self.assertEqual(codigos(resultado), [])
        exito, aviso = formatear_ux(resultado)
        self.assertEqual(exito, "OK: UX válida · 2 pantallas · 5/5 cubiertos")
        self.assertTrue(aviso.startswith("AVISO: "))

    def test_un_producto_sin_listas_que_crecen_no_lleva_nada_mas(self):
        resultado = validar({**con_listas("Ninguna: solo hay siete días.\n"), "prototipo/inicio.html": HTML_SIN_LISTAS})
        self.assertEqual((codigos(resultado), resultado.avisos), ([], ()))

    def test_una_seccion_mal_escrita_es_uxe_05(self):
        self.assertEqual(codigos(validar(con_listas("Por ver.\n"))), ["UXE-05"])

    def test_quitar_un_estado_del_prototipo_es_uxp_09(self):
        html = ARCHIVOS_EJEMPLO["prototipo/inicio.html"].replace('data-estado="fin"', "")
        self.assertEqual(codigos(validar({**ARCHIVOS_EJEMPLO, "prototipo/inicio.html": html})), ["UXP-09"])

    def test_el_indice_no_sirve_de_pantalla_de_una_lista(self):
        entrada = ARCHIVOS_EJEMPLO["entrada.md"].replace("inicio.html", "index.html")
        self.assertEqual(codigos(validar({**ARCHIVOS_EJEMPLO, "entrada.md": entrada})), ["UXP-09"])

    def test_en_la_fase_sistema_se_revisa_la_tabla_pero_no_el_prototipo_ni_se_avisa(self):
        for seccion, esperados in (("Por ver.\n", ["UXE-05"]), (None, [])):
            with self.subTest(seccion):
                entrada = con_listas(seccion)["entrada.md"]
                resultado = validar_en(FaseUx.SISTEMA, {**SIN_PROTOTIPO, "entrada.md": entrada})
                self.assertEqual((codigos(resultado), resultado.avisos), (esperados, ()))
        self.assertEqual(codigos(validar_en(FaseUx.SISTEMA, SIN_PROTOTIPO)), [])

    def test_con_errores_no_se_mezcla_el_aviso(self):
        lineas = formatear_ux(validar({k: v for k, v in con_listas(None).items() if k != "tokens.css"}))
        self.assertFalse([linea for linea in lineas if linea.startswith("AVISO")])


class TestFormatear(unittest.TestCase):
    def test_con_errores_da_una_linea_por_error_con_el_formato_de_h0(self):
        resultado = validar(sin("tokens.css"))
        (linea,) = formatear_ux(resultado)
        self.assertRegex(linea, r"^UXD-07 línea \d+: .+\. Arreglo: .+$")


class TestRegenerarYValidar(unittest.TestCase):
    def test_con_design_legible_regenera_tokens_y_valida(self):
        escritor = EscritorFalso()
        archivos = {**ARCHIVOS_EJEMPLO, "tokens.css": "obsoleto"}
        resultado = regenerar_y_validar(CARPETA, LecturaUx(LectorFalso(archivos), leer_prd_del_ejemplo), escritor)
        self.assertEqual(escritor.escrito, [generar_tokens_css(leer_diseno(ARCHIVOS_EJEMPLO["DESIGN.md"]))])
        # El escritor falso no toca el lector: el resultado sigue viendo el tokens.css viejo.
        self.assertEqual(codigos(resultado), ["UXD-07"])

    def test_sin_design_no_escribe_nada(self):
        escritor = EscritorFalso()
        regenerar_y_validar(CARPETA, LecturaUx(LectorFalso(sin("DESIGN.md")), leer_prd_del_ejemplo), escritor)
        self.assertEqual(escritor.escrito, [])


class TestAdaptadoresEnDisco(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve()
        self.carpeta = self.proyecto / "docs" / "ux" / "taller"
        (self.carpeta / "prototipo").mkdir(parents=True)
        self.relativa = CarpetaUx(Path("docs/ux/taller"))
        (self.proyecto / "docs" / "otra").mkdir()

    def disco(self):
        return CarpetaUxEnDisco(self.proyecto, self.relativa)

    def test_lee_utf8_y_normaliza_crlf(self):
        (self.carpeta / "DESIGN.md").write_bytes("á\r\nb".encode("utf-8"))
        self.assertEqual(self.disco().texto(Path("DESIGN.md")), "á\nb")

    def test_archivo_inexistente_o_no_utf8_es_archivo_ilegible(self):
        (self.carpeta / "malo.md").write_bytes(b"\xff\xfe\x00")
        for nombre in ("falta.md", "malo.md"):
            with self.subTest(nombre=nombre), self.assertRaises(ArchivoIlegible):
                self.disco().texto(Path(nombre))

    def test_enlace_simbolico_hacia_fuera_no_existe_ni_se_lee(self):
        fuera = self.proyecto.parent / "fuera-ux.txt"
        fuera.write_text("secreto", encoding="utf-8")
        self.addCleanup(fuera.unlink)
        try:
            (self.carpeta / "enlace.md").symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        self.assertFalse(self.disco().existe(Path("enlace.md")))
        with self.assertRaises(ArchivoIlegible):
            self.disco().texto(Path("enlace.md"))

    def test_paginas_lista_los_html_del_prototipo_ordenados_y_relativos(self):
        for nombre in ("b.html", "a.html", "nota.txt"):
            (self.carpeta / "prototipo" / nombre).write_text("x", encoding="utf-8")
        (self.carpeta / "fuera.html").write_text("x", encoding="utf-8")
        self.assertEqual(self.disco().paginas(), (Path("prototipo/a.html"), Path("prototipo/b.html")))

    def test_sin_prototipo_no_hay_paginas(self):
        (self.carpeta / "prototipo").rmdir()
        self.assertEqual(self.disco().paginas(), ())

    def test_archivo_ausente_da_un_motivo_en_espanol(self):
        with self.assertRaises(ArchivoIlegible) as contexto:
            self.disco().texto(Path("falta.md"))
        self.assertEqual(contexto.exception.motivo, "no existe o no es un archivo")

    def test_lector_prd_lee_dentro_del_proyecto_y_niega_fuera(self):
        (self.proyecto / "docs" / "prd").mkdir(parents=True)
        (self.proyecto / "docs" / "prd" / "prd.md").write_text("hola", encoding="utf-8")
        lector = LectorPrdDelProyecto(self.proyecto)
        self.assertEqual(lector("docs/prd/prd.md"), "hola")
        self.assertIsNone(lector("docs/prd/no.md"))
        self.assertIsNone(lector("../fuera.md"))

    def test_lector_prd_distingue_el_que_falta_del_que_no_se_puede_leer(self):
        lector = LectorPrdDelProyecto(self.proyecto)
        (self.proyecto / "roto.md").write_bytes(b"\xff\xfe\x00")
        with self.assertRaises(ArchivoIlegible):
            lector("roto.md")
        for ausente in ("falta.md", "docs", "x" * 5000 + ".md", "nulo\0.md"):
            with self.subTest(ausente=ausente[:10]):
                self.assertIsNone(lector(ausente))

    def test_carpeta_del_proyecto(self):
        self.assertEqual(carpeta_del_proyecto(self.proyecto, "docs/ux/taller"), self.relativa)
        self.assertEqual(carpeta_del_proyecto(self.proyecto, str(self.carpeta)), self.relativa)
        for texto in ("../fuera", "docs/ux/no-existe", ".", "", "docs/ux/taller/DESIGN.md", "docs/ux", "docs/ux/taller/prototipo", "docs/otra"):
            with self.subTest(texto=texto):
                self.assertIsNone(carpeta_del_proyecto(self.proyecto, texto))

    def test_escritor_escribe_utf8_con_lf_y_respeta_el_enlace_hacia_fuera(self):
        EscritorTokensEnCarpeta(self.proyecto, self.relativa).escribir(":root {\n  --a: á;\n}\n")
        self.assertEqual((self.carpeta / "tokens.css").read_bytes(), ":root {\n  --a: á;\n}\n".encode("utf-8"))
        fuera = self.proyecto.parent / "fuera-tokens.css"
        fuera.write_text("original", encoding="utf-8")
        self.addCleanup(fuera.unlink)
        (self.carpeta / "tokens.css").unlink()
        try:
            (self.carpeta / "tokens.css").symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        EscritorTokensEnCarpeta(self.proyecto, self.relativa).escribir("nuevo")
        self.assertEqual(fuera.read_text(encoding="utf-8"), "original")


if __name__ == "__main__":
    unittest.main()

import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import RUTA_EJEMPLOS_UX, leer_ejemplo, leer_ejemplo_ux
from prd_validador.dominio.markdown import parsear
from ux_validador.dominio.cobertura import Entrada, ids_disponibles, leer_entrada
from ux_validador.dominio.html import leer_pagina
from ux_validador.dominio.reglas.cobertura import ids_cubiertos, reglas_cobertura
from ux_validador.dominio.reglas.entrada import sale_del_proyecto, reglas_entrada
from ux_validador.dominio.tipos import TipoEntrada, TipoProyecto

CABECERA = "---\ntipo: {tipo}\n{fuente}proyecto: nuevo\nfecha: 2026-12-09\n---\n"
PEDIDO_DOS = "\n## Pedido\n- T-001 — Pantalla de login\n- T-002 — Pantalla de ajustes\n"


def entrada_texto(tipo="tarea", fuente="", cuerpo=PEDIDO_DOS):
    return CABECERA.format(tipo=tipo, fuente=fuente) + cuerpo


def pagina(nombre, cubre):
    atributo = "" if cubre is None else f' data-cubre="{cubre}"'
    return leer_pagina(Path(nombre), f"<html><body{atributo}></body></html>")


def codigos(errores):
    return [error.codigo for error in errores]


def siempre(_):
    return True


class LeerEntradaTest(unittest.TestCase):
    def test_ejemplo_se_lee_sin_errores(self):
        entrada, errores = leer_entrada(leer_ejemplo_ux("entrada.md"))
        self.assertEqual((), errores)
        self.assertEqual(TipoEntrada.PRD, entrada.tipo)
        self.assertEqual(TipoProyecto.NUEVO, entrada.proyecto)
        self.assertEqual("docs/prd/taller/prd.md", entrada.fuente)

    def test_tarea_lee_el_pedido_con_su_linea(self):
        entrada, errores = leer_entrada(entrada_texto())
        self.assertEqual((), errores)
        self.assertEqual(("T-001", "T-002"), entrada.pedido)
        self.assertEqual({"T-001": 8, "T-002": 9}, dict(entrada.linea_por_id))

    def test_crlf_se_lee_igual(self):
        entrada, errores = leer_entrada(entrada_texto().replace("\n", "\r\n"))
        self.assertEqual((), errores)
        self.assertEqual(("T-001", "T-002"), entrada.pedido)

    def test_sin_frontmatter_es_uxe_01(self):
        entrada, errores = leer_entrada("## Pedido\n- T-001 — algo\n")
        self.assertIsNone(entrada)
        self.assertEqual(["UXE-01"], codigos(errores))

    def test_tipo_desconocido_es_uxe_01_con_linea(self):
        entrada, errores = leer_entrada(entrada_texto(tipo="otro"))
        self.assertIsNone(entrada)
        self.assertEqual([("UXE-01", 2)], [(e.codigo, e.linea) for e in errores])

    def test_proyecto_desconocido_es_uxe_01(self):
        texto = entrada_texto().replace("proyecto: nuevo", "proyecto: viejo")
        _, errores = leer_entrada(texto)
        self.assertEqual([("UXE-01", 3)], [(e.codigo, e.linea) for e in errores])

    def test_fecha_imposible_es_uxe_01(self):
        texto = entrada_texto().replace("2026-12-09", "2026-02-30")
        _, errores = leer_entrada(texto)
        self.assertEqual([("UXE-01", 4)], [(e.codigo, e.linea) for e in errores])

    def test_tipo_prd_sin_fuente_es_uxe_02(self):
        _, errores = leer_entrada(entrada_texto(tipo="prd", cuerpo=""))
        self.assertEqual(["UXE-02"], codigos(errores))

    def test_spec_sin_ningun_id_es_uxe_03(self):
        _, errores = leer_entrada(entrada_texto(tipo="spec", cuerpo="\n## Pedido\nnada\n"))
        self.assertEqual(["UXE-03"], codigos(errores))

    def test_ids_no_correlativos_son_uxe_03_en_la_linea_del_salto(self):
        cuerpo = "\n## Pedido\n- T-001 — a\n- T-003 — b\n"
        entrada, errores = leer_entrada(entrada_texto(cuerpo=cuerpo))
        self.assertEqual([("UXE-03", 9)], [(e.codigo, e.linea) for e in errores])
        self.assertIn("T-002", errores[0].mensaje)
        self.assertIsNotNone(entrada)

    def test_pedido_que_no_empieza_en_001_es_uxe_03(self):
        _, errores = leer_entrada(entrada_texto(cuerpo="\n## Pedido\n- T-002 — a\n"))
        self.assertEqual(["UXE-03"], codigos(errores))

    def test_id_repetido_es_uxe_03(self):
        cuerpo = "\n## Pedido\n- T-001 — a\n- T-001 — b\n"
        _, errores = leer_entrada(entrada_texto(cuerpo=cuerpo))
        self.assertEqual(["UXE-03"], codigos(errores))

    def test_items_fuera_de_la_seccion_pedido_no_cuentan(self):
        cuerpo = "\n## Dirección de diseño\n- T-001 — no es del pedido\n"
        _, errores = leer_entrada(entrada_texto(cuerpo=cuerpo))
        self.assertEqual(["UXE-03"], codigos(errores))


class SaleDelProyectoTest(unittest.TestCase):
    def test_rutas_que_escapan(self):
        for ruta in ("../x", "/etc/x", "docs/../../x", "\\\\s\\x", "C:\\x", "..\\x", "", "."):
            with self.subTest(ruta=ruta):
                self.assertTrue(sale_del_proyecto(ruta))

    def test_rutas_que_se_quedan(self):
        for ruta in ("docs/prd/prd.md", "./docs/a.md", "docs/../a.md"):
            with self.subTest(ruta=ruta):
                self.assertFalse(sale_del_proyecto(ruta))


class PedidoMalFormadoTest(unittest.TestCase):
    def test_item_con_id_mal_formado_es_uxe_03_en_su_linea_con_el_id(self):
        for malo in ("T-0002", "T-1"):
            with self.subTest(malo=malo):
                cuerpo = f"\n## Pedido\n- T-001 — a\n- {malo} — b\n"
                _, errores = leer_entrada(entrada_texto(cuerpo=cuerpo))
                self.assertEqual([("UXE-03", 9)], [(e.codigo, e.linea) for e in errores])
                self.assertIn(malo, errores[0].mensaje)


class LineaDeFuenteTest(unittest.TestCase):
    def test_uxe_02_usa_la_linea_de_fuente(self):
        texto = entrada_texto(tipo="prd", fuente="fuente: ../x.md\n", cuerpo="")
        entrada, _ = leer_entrada(texto)
        errores = reglas_entrada(entrada, None, siempre)
        self.assertEqual([("UXE-02", 3)], [(e.codigo, e.linea) for e in errores])


class ReglasEntradaTest(unittest.TestCase):
    def entrada_prd(self, fuente):
        texto = entrada_texto(tipo="prd", fuente=f"fuente: {fuente}\n", cuerpo="")
        return leer_entrada(texto)[0]

    def prd(self):
        return parsear(leer_ejemplo())

    def test_fuente_que_existe_dentro_del_proyecto_pasa(self):
        entrada = self.entrada_prd("docs/prd/taller/prd.md")
        self.assertEqual((), reglas_entrada(entrada, self.prd(), siempre))

    def test_fuente_que_escapa_con_puntos_es_uxe_02_sin_consultar_disco(self):
        consultas = []
        entrada = self.entrada_prd("../../fuera.md")
        errores = reglas_entrada(entrada, self.prd(), lambda f: consultas.append(f) or True)
        self.assertEqual(["UXE-02"], codigos(errores))
        self.assertEqual([], consultas)

    def test_fuente_que_escapa_tras_normalizar_es_uxe_02(self):
        entrada = self.entrada_prd("docs/../../fuera.md")
        self.assertEqual(["UXE-02"], codigos(reglas_entrada(entrada, self.prd(), siempre)))

    def test_fuente_con_barra_invertida_que_escapa_es_uxe_02(self):
        entrada = self.entrada_prd("..\\fuera.md")
        self.assertEqual(["UXE-02"], codigos(reglas_entrada(entrada, self.prd(), siempre)))

    def test_fuente_absoluta_es_uxe_02(self):
        for ruta in ("/etc/passwd", "C:\\datos\\prd.md", "\\\\servidor\\prd.md"):
            with self.subTest(ruta=ruta):
                entrada = self.entrada_prd(ruta)
                self.assertEqual(["UXE-02"], codigos(reglas_entrada(entrada, self.prd(), siempre)))

    def test_fuente_que_no_existe_es_uxe_02(self):
        entrada = self.entrada_prd("docs/prd/taller/prd.md")
        errores = reglas_entrada(entrada, None, lambda f: False)
        self.assertEqual(["UXE-02"], codigos(errores))

    def test_prd_sin_historias_es_uxe_04_y_no_cobertura_completa(self):
        entrada = self.entrada_prd("docs/prd/taller/prd.md")
        sin_historias = parsear("---\ntitulo: x\n---\n\n## 6. Historias de usuario\n\nnada\n")
        self.assertEqual(["UXE-04"], codigos(reglas_entrada(entrada, sin_historias, siempre)))

    def test_entrada_de_tarea_no_revisa_fuente_ni_prd(self):
        entrada, _ = leer_entrada(entrada_texto())
        self.assertEqual((), reglas_entrada(entrada, None, lambda f: False))


class IdsDisponiblesTest(unittest.TestCase):
    def test_prd_acepta_us_y_fr_pero_solo_exige_us(self):
        entrada, _ = leer_entrada(leer_ejemplo_ux("entrada.md"))
        aceptados, obligatorios = ids_disponibles(entrada, parsear(leer_ejemplo()))
        self.assertEqual({f"US-00{n}" for n in range(1, 6)}, set(obligatorios))
        self.assertIn("FR-004", aceptados)
        self.assertNotIn("NFR-001", aceptados)
        self.assertLessEqual(set(obligatorios), set(aceptados))

    def test_tarea_acepta_y_exige_los_t(self):
        entrada, _ = leer_entrada(entrada_texto())
        aceptados, obligatorios = ids_disponibles(entrada, None)
        self.assertEqual(frozenset({"T-001", "T-002"}), aceptados)
        self.assertEqual(aceptados, obligatorios)

    def test_prd_ausente_no_acepta_nada(self):
        entrada, _ = leer_entrada(leer_ejemplo_ux("entrada.md"))
        self.assertEqual((frozenset(), frozenset()), ids_disponibles(entrada, None))

    def test_entrada_es_inmutable(self):
        entrada, _ = leer_entrada(entrada_texto())
        with self.assertRaises(Exception):
            entrada.fuente = "x"


class ReglasCoberturaTest(unittest.TestCase):
    def prototipo_ejemplo(self):
        carpeta = RUTA_EJEMPLOS_UX / "prototipo"
        return [leer_pagina(Path(r.name), r.read_text(encoding="utf-8"))
                for r in sorted(carpeta.glob("*.html")) if r.name != "index.html"]

    def test_prototipo_de_ejemplo_con_su_prd_da_cero_errores(self):
        entrada, _ = leer_entrada(leer_ejemplo_ux("entrada.md"))
        aceptados, obligatorios = ids_disponibles(entrada, parsear(leer_ejemplo()))
        self.assertEqual((), reglas_cobertura(self.prototipo_ejemplo(), aceptados, obligatorios))

    def test_tarea_con_t002_sin_pantalla_es_uxp_07_con_el_id(self):
        entrada, _ = leer_entrada(entrada_texto())
        aceptados, obligatorios = ids_disponibles(entrada, None)
        errores = reglas_cobertura([pagina("a.html", "T-001")], aceptados, obligatorios)
        self.assertEqual(["UXP-07"], codigos(errores))
        self.assertIn("T-002", errores[0].mensaje)

    def test_comas_y_espacios_repetidos_se_aceptan(self):
        ids = frozenset({"US-001", "US-002"})
        errores = reglas_cobertura([pagina("a.html", "US-001,US-002 US-001")], ids, ids)
        self.assertEqual((), errores)

    def test_minuscula_es_uxp_08_con_el_id(self):
        ids = frozenset({"US-001"})
        errores = reglas_cobertura([pagina("a.html", "us-001 US-001")], ids, ids)
        self.assertEqual(["UXP-08"], codigos(errores))
        self.assertIn("us-001", errores[0].mensaje)

    def test_minuscula_sola_no_cubre_la_historia(self):
        ids = frozenset({"US-001"})
        errores = reglas_cobertura([pagina("a.html", "us-001")], ids, ids)
        self.assertEqual(["UXP-07", "UXP-08"], sorted(codigos(errores)))

    def test_id_desconocido_es_uxp_08_con_el_id(self):
        ids = frozenset({"US-001"})
        errores = reglas_cobertura([pagina("a.html", "US-001 US-099")], ids, ids)
        self.assertEqual(["UXP-08"], codigos(errores))
        self.assertIn("US-099", errores[0].mensaje)

    def test_pantalla_sin_data_cubre_es_uxp_08_con_su_nombre(self):
        ids = frozenset({"US-001"})
        errores = reglas_cobertura(
            [pagina("a.html", "US-001"), pagina("b.html", None)], ids, ids)
        self.assertEqual(["UXP-08"], codigos(errores))
        self.assertIn("b.html", errores[0].mensaje)

    def test_data_cubre_vacio_es_pantalla_sin_data_cubre(self):
        ids = frozenset({"US-001"})
        errores = reglas_cobertura([pagina("a.html", "US-001"), pagina("b.html", "")], ids, ids)
        self.assertEqual(["UXP-08"], codigos(errores))

    def test_fr_se_acepta_aunque_no_sea_obligatorio(self):
        errores = reglas_cobertura([pagina("a.html", "US-001 FR-004")],
                                   frozenset({"US-001", "FR-004"}), frozenset({"US-001"}))
        self.assertEqual((), errores)

    def test_historia_cubierta_por_dos_pantallas_no_da_error(self):
        ids = frozenset({"US-001"})
        pantallas = [pagina("a.html", "US-001"), pagina("b.html", "US-001")]
        self.assertEqual((), reglas_cobertura(pantallas, ids, ids))

    def test_sin_pantallas_cada_obligatorio_es_uxp_07_en_orden(self):
        ids = frozenset({"US-002", "US-001"})
        errores = reglas_cobertura([], ids, ids)
        self.assertEqual(["UXP-07", "UXP-07"], codigos(errores))
        self.assertIn("US-001", errores[0].mensaje)


class IdsCubiertosTest(unittest.TestCase):
    def test_excluye_minusculas_y_desconocidos(self):
        pantallas = [pagina("a.html", "US-001 us-002 US-099")]
        self.assertEqual(ids_cubiertos(pantallas, frozenset({"US-001", "US-002"})), frozenset({"US-001"}))


if __name__ == "__main__":
    unittest.main()

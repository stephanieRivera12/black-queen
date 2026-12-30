"""Fichas de funcionalidad, cobertura de los requisitos y citas entre documentos."""
import re
import unicodedata
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import (
    RUTA_EJEMPLO_ARQUITECTURA, RUTA_EJEMPLOS_UX, leer_ejemplo, leer_ejemplo_arquitectura,
)
from tests.mutaciones import Mutacion, aplicar
from tests.mutaciones_arquitectura import ADRS, CASOS_FICHAS, FICHA_ENVIO, FICHA_PROGRAMAR, FICHAS, MODELO, README, RFC
from arquitectura_validador.dominio.citas import citas, reglas_citas
from arquitectura_validador.dominio.lectura import leer_documento
from arquitectura_validador.dominio.reglas.diagramas import reglas_mermaid
from arquitectura_validador.dominio.reglas.fichas import Contexto, reglas_cobertura_arq, reglas_fichas
from arquitectura_validador.dominio.reglas.general import entidades_del_modelo
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.ids import ids_definidos
from ux_validador.dominio.cobertura import ids_disponibles, leer_entrada

RUTA = Path("rfc.md")
PANTALLAS = frozenset(ruta.name for ruta in (RUTA_EJEMPLOS_UX / "prototipo").glob("*.html"))
DOCUMENTOS = tuple(
    sorted(ruta.relative_to(RUTA_EJEMPLO_ARQUITECTURA).as_posix() for ruta in RUTA_EJEMPLO_ARQUITECTURA.rglob("*.md"))
)


def documento(ruta, texto=None):
    return leer_documento(Path(ruta), leer_ejemplo_arquitectura(ruta) if texto is None else texto)


class Ejemplo:
    """La carpeta de ejemplo, con los textos que se pasen en lugar de los suyos."""

    def __init__(self, textos=None, prd=None):
        textos = textos or {}
        prd = parsear(prd or leer_ejemplo())
        entrada, _ = leer_entrada(leer_ejemplo_arquitectura("entrada.md"))
        self.documentos = tuple(documento(ruta, textos.get(ruta)) for ruta in DOCUMENTOS)
        self.fichas = tuple(documento(ruta, textos.get(ruta)) for ruta in FICHAS)
        self.adrs = tuple(documento(ruta, textos.get(ruta)) for ruta in ADRS)
        self.obligatorios, _ = ids_disponibles(entrada, prd)
        piezas = (pieza.campos["id"] for pieza in (*self.adrs, *self.fichas) if "id" in pieza.campos)
        self.ids = frozenset((*ids_definidos(prd), *piezas))
        entidades = entidades_del_modelo(documento(MODELO, textos.get(MODELO)))
        self.contexto = Contexto(entidades, PANTALLAS.__contains__)

    def errores(self):
        return (
            *reglas_fichas(self.fichas, self.contexto),
            *reglas_cobertura_arq(self.fichas, self.obligatorios),
            *reglas_citas(self.documentos, self.ids, self.adrs),
        )


def mutado(ruta, buscar, reemplazar):
    texto = aplicar(leer_ejemplo_arquitectura(ruta), Mutacion(buscar, reemplazar))
    return texto, Ejemplo({ruta: texto})


def linea_de(texto, marca):
    if marca is None:
        return 1
    return next(numero for numero, linea in enumerate(texto.split("\n"), start=1) if marca in linea)


def hallados_en(errores):
    return [(e.error.codigo, e.ruta, e.error.linea) for e in errores]


def reemplazado(numero, sucesor=None, previo=None):
    """Un ADR del ejemplo con otro id y sus enlaces de reemplazo."""
    estado = "reemplazado" if sucesor else "aceptado"
    enlaces = "".join(
        f"{campo}: {valor}\n" for campo, valor in (("reemplazado_por", sucesor), ("reemplaza", previo)) if valor
    )
    texto = f"---\nid: ADR-00{numero}\nestado: {estado}\n{enlaces}---\n"
    return documento(f"adr/ADR-00{numero}-x.md", texto)


class CitasTest(unittest.TestCase):
    def test_un_id_mas_largo_no_es_una_cita(self):
        documento = leer_documento(RUTA, "ADR-0011 y XADR-001\n```\nADR-001\n```\nver ADR-002.")
        self.assertEqual(citas(documento), (("ADR-002", 5),))

    def test_cuentan_el_encabezado_y_el_enfasis_y_no_los_comentarios(self):
        texto = "---\ncubre: US-001, FR-002\n---\n_NFR-001_ y **RES-001**, T-001, F-001\n<!-- ADR-009 -->"
        self.assertEqual(
            (("US-001", 2), ("FR-002", 2), ("NFR-001", 4), ("RES-001", 4), ("T-001", 4), ("F-001", 4)),
            citas(leer_documento(RUTA, texto)),
        )

    def test_en_un_enlace_relativo_el_id_cuenta_salvo_que_sea_parte_de_un_nombre_con_guion(self):
        texto = "[a](x/F-001/ficha.md)\n[b](adr/ADR-001.md)\n[c](funcionalidades/F-002-alta/ficha.md)"
        self.assertEqual((("F-001", 1), ("ADR-001", 2)), citas(leer_documento(RUTA, texto)))

    def test_lo_que_sigue_al_cierre_de_la_url_si_se_lee(self):
        for texto in ("[a](https://a.com/p),FR-001", "<https://a.com/p>,FR-001", '"https://a.com/p",FR-001'):
            with self.subTest(texto):
                self.assertEqual((("FR-001", 1),), citas(leer_documento(RUTA, texto)))

    def test_un_id_dentro_de_una_url_no_es_una_cita(self):
        texto = "[FR-001](https://x.com/issues/F-001), <HTTP://x.com/ADR-009> y http://x.com/T-800\nUS-001"
        self.assertEqual((("FR-001", 1), ("US-001", 2)), citas(leer_documento(RUTA, texto)))


class FichasTest(unittest.TestCase):
    def test_el_ejemplo_no_tiene_errores(self):
        ejemplo = Ejemplo()
        self.assertEqual((), ejemplo.errores())
        for doc in ejemplo.fichas:
            self.assertEqual((), reglas_mermaid(doc))
        self.assertTrue(any("sequenceDiagram" in leer_ejemplo_arquitectura(ruta) for ruta in FICHAS))

    def test_estan_todas_las_fichas_y_los_enlaces_relativos_del_ejemplo_llegan(self):
        self.assertEqual(tuple(ruta for ruta in DOCUMENTOS if ruta.startswith("funcionalidades/")), FICHAS)
        for ruta in DOCUMENTOS:
            carpeta = (RUTA_EJEMPLO_ARQUITECTURA / ruta).parent
            for destino in re.findall(r"\]\((?!https:)([^)#:\s]+)", leer_ejemplo_arquitectura(ruta)):
                with self.subTest(ruta, destino=destino):
                    self.assertTrue((carpeta / destino).is_file())
        for indice in (README, RFC):
            for ficha in FICHAS:
                self.assertIn(f"]({ficha})", leer_ejemplo_arquitectura(indice))

    def test_una_mutacion_por_caso_con_su_linea(self):
        for nombre, caso in CASOS_FICHAS.items():
            with self.subTest(nombre):
                texto, ejemplo = mutado(caso.archivo, caso.mutacion.buscar, caso.mutacion.reemplazar)
                hallados = hallados_en(ejemplo.errores())
                self.assertEqual([(caso.codigo, Path(caso.archivo), linea_de(texto, caso.marca))], hallados)

    def test_un_id_distinto_del_de_su_carpeta_es_aqf_01(self):
        ejemplo = Ejemplo()
        for carpeta in ("F-009-otra", "programar"):
            with self.subTest(carpeta):
                movida = documento(f"funcionalidades/{carpeta}/ficha.md", leer_ejemplo_arquitectura(FICHA_PROGRAMAR))
                errores = reglas_fichas((movida,), ejemplo.contexto)
                self.assertEqual([("AQF-01", movida.ruta, 2)], hallados_en(errores))

    def test_un_id_repetido_es_aqf_01_en_la_segunda(self):
        ejemplo = Ejemplo()
        copia = documento(
            "funcionalidades/F-001-otra/ficha.md", leer_ejemplo_arquitectura(FICHA_PROGRAMAR)
        )
        errores = reglas_fichas((*ejemplo.fichas, copia), ejemplo.contexto)
        self.assertEqual([("AQF-01", copia.ruta, 2)], hallados_en(errores))

    def test_un_estado_de_ficha_fuera_de_lo_permitido_es_aqf_01(self):
        texto, ejemplo = mutado(FICHA_PROGRAMAR, "estado: aprobado", "estado: listo")
        self.assertEqual([("AQF-01", Path(FICHA_PROGRAMAR), 3)], hallados_en(ejemplo.errores()))

    def test_cubre_y_adr_solo_admiten_ids_de_su_tipo(self):
        casos = (
            ("cubre: US-001, FR-001", "cubre: US-001, FR-001, NFR-001", "cubre:"),
            ("cubre: US-001, FR-001", "cubre: US-001 y FR-001", "cubre:"),
            ("cubre: US-001, FR-001", "cubre: US-001, FR-001, US-1", "cubre:"),
            ("adr: ADR-001, ADR-002", "adr: ADR-001, ADR-9", "adr:"),
            ("adr: ADR-001, ADR-002", "adr: postgres", "adr:"),
            ("adr: ADR-001, ADR-002", "adr: ADR-001 y ADR-002", "adr:"),
        )
        for buscar, reemplazar, marca in casos:
            with self.subTest(reemplazar):
                texto = aplicar(leer_ejemplo_arquitectura(FICHA_PROGRAMAR), Mutacion(buscar, reemplazar))
                errores = reglas_fichas((documento(FICHA_PROGRAMAR, texto),), Ejemplo().contexto)
                self.assertEqual([("AQF-01", Path(FICHA_PROGRAMAR), linea_de(texto, marca))], hallados_en(errores))

    def test_cubre_admite_tareas(self):
        texto = aplicar(leer_ejemplo_arquitectura(FICHA_PROGRAMAR), Mutacion("cubre: US-001", "cubre: T-001, US-001"))
        self.assertEqual((), reglas_fichas((documento(FICHA_PROGRAMAR, texto),), Ejemplo().contexto))

    def test_pantallas_adr_y_entidades_pueden_quedar_vacios(self):
        for linea in ("pantallas: inicio.html", "adr: ADR-001, ADR-002", "entidades: Negocio, Cliente, Recordatorio"):
            with self.subTest(linea):
                _, ejemplo = mutado(FICHA_PROGRAMAR, linea, linea.split(":")[0] + ":")
                self.assertEqual((), ejemplo.errores())

    def test_el_flujo_vale_solo_dentro_de_diagramas(self):
        texto = leer_ejemplo_arquitectura(FICHA_PROGRAMAR)
        antes, diagramas = texto.split("## Diagramas\n")
        fuera = f"{antes}## Anexo\n{diagramas}\n## Diagramas\n\nNo hay.\n"
        errores = Ejemplo({FICHA_PROGRAMAR: fuera}).errores()
        self.assertEqual([("AQG-01", Path(FICHA_PROGRAMAR), 1)], hallados_en(errores))

    def test_tildes_en_la_carpeta_y_en_la_entidad_coinciden(self):
        compuesta, descompuesta = (unicodedata.normalize(forma, "Vehículo") for forma in ("NFC", "NFD"))
        ruta = unicodedata.normalize("NFD", "funcionalidades/F-001-atención rápida/ficha.md")
        for en_el_modelo, en_la_ficha in ((compuesta, descompuesta), (descompuesta, compuesta)):
            with self.subTest(modelo_compuesto=en_el_modelo == compuesta):
                texto = aplicar(
                    leer_ejemplo_arquitectura(FICHA_PROGRAMAR), Mutacion("Recordatorio\n---", en_la_ficha + "\n---")
                )
                modelo = documento(MODELO, f"## Entidades\n\n### {en_el_modelo}\n\n### Negocio\n\n### Cliente\n")
                contexto_ = Contexto(entidades_del_modelo(modelo), PANTALLAS.__contains__)
                self.assertEqual((), reglas_fichas((documento(ruta, texto),), contexto_))


class CoberturaTest(unittest.TestCase):
    def test_con_prd_se_exigen_las_historias_y_los_requisitos(self):
        obligatorios = Ejemplo().obligatorios
        errores = reglas_cobertura_arq((), obligatorios)
        self.assertEqual(13, len(errores))
        self.assertEqual({("AQF-02", Path("funcionalidades"), 1)}, set(hallados_en(errores)))
        self.assertIn("FR-001", errores[0].error.mensaje)

    def test_si_el_prd_cambia_salen_el_eliminado_y_el_nuevo(self):
        prd = leer_ejemplo().replace("| FR-004 |", "| FR-009 |")
        errores = Ejemplo(prd=prd).errores()
        nuevo, *eliminados = errores
        self.assertEqual("AQF-02", nuevo.error.codigo)
        self.assertIn("FR-009", nuevo.error.mensaje)
        self.assertEqual(
            [(Path("entrada.md"), "AQR-05"), (Path(FICHA_ENVIO), "AQR-05")],
            sorted((e.ruta, e.error.codigo) for e in eliminados),
        )
        self.assertTrue(all("FR-004" in e.error.mensaje for e in eliminados))


class AdrReemplazadoTest(unittest.TestCase):
    CADENA = (reemplazado(1, sucesor="ADR-002"), reemplazado(2, "ADR-003", "ADR-001"), reemplazado(3, previo="ADR-002"))
    IDS = frozenset({"ADR-001", "ADR-002", "ADR-003"})

    def test_citarlo_en_readme_rfc_o_ficha_es_aqr_05_con_el_vigente(self):
        for ruta in (README, RFC, FICHA_PROGRAMAR):
            with self.subTest(ruta):
                errores = reglas_citas((documento(ruta, "Ver ADR-001."),), self.IDS, self.CADENA)
                self.assertEqual([("AQR-05", Path(ruta), 1)], hallados_en(errores))
                self.assertIn("ADR-003", errores[0].error.arreglo)

    def test_en_los_demas_documentos_se_puede_citar(self):
        for ruta in ("adr/ADR-003-x.md", "decisiones.md", "revision.md"):
            with self.subTest(ruta):
                self.assertEqual((), reglas_citas((documento(ruta, "Ver ADR-001."),), self.IDS, self.CADENA))

    def test_con_la_cadena_en_ciclo_sigue_siendo_aqr_05(self):
        ciclo = (reemplazado(1, "ADR-002", "ADR-002"), reemplazado(2, "ADR-001", "ADR-001"))
        errores = reglas_citas((documento(RFC, "Ver ADR-001."),), self.IDS, ciclo)
        self.assertEqual(["AQR-05"], [e.error.codigo for e in errores])

    def test_dos_citas_iguales_en_una_linea_dan_un_error(self):
        errores = reglas_citas((documento(RFC, "[ADR-007](x.md) y ADR-007"),), self.IDS, ())
        self.assertEqual([("AQR-05", Path(RFC), 1)], hallados_en(errores))


if __name__ == "__main__":
    unittest.main()

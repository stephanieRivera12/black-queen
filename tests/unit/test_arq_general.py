"""RFC, página de entrada y modelo de datos de la fase de arquitectura."""
import unicodedata
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo, leer_ejemplo_arquitectura
from tests.mutaciones import Mutacion, aplicar
from tests.mutaciones_arquitectura import CASOS_GENERALES, CONTRATOS, MODELO, README, RFC, SEGURIDAD
from arquitectura_validador.dominio.lectura import leer_documento
from arquitectura_validador.dominio.reglas.diagramas import reglas_diagramas_generales, reglas_mermaid
from arquitectura_validador.dominio.reglas.general import Generales, entidades_del_modelo, reglas_generales
from prd_validador.dominio.markdown import parsear

ARCHIVOS = (README, RFC, MODELO, SEGURIDAD, CONTRATOS)
IDS_ADR = frozenset({"ADR-001", "ADR-002"})


def generales(**textos):
    """Los generales del ejemplo, con los textos que se pasen en lugar de los suyos."""
    return Generales(*(
        leer_documento(Path(archivo), textos.get(archivo, leer_ejemplo_arquitectura(archivo)))
        for archivo in ARCHIVOS
    ))


def mutado(archivo, *mutacion):
    texto = aplicar(leer_ejemplo_arquitectura(archivo), Mutacion(*mutacion))
    return texto, generales(**{archivo: texto})


def linea_de(texto, marca):
    if marca is None:
        return 1
    return next(numero for numero, linea in enumerate(texto.split("\n"), start=1) if marca in linea)


def validar(documentos, prd=None):
    return reglas_generales(documentos, prd or parsear(leer_ejemplo()), IDS_ADR)


def hallados_en(errores):
    return [(e.error.codigo, e.ruta, e.error.linea) for e in errores]


class GeneralesTest(unittest.TestCase):
    def test_el_ejemplo_no_tiene_errores(self):
        self.assertEqual((), validar(generales()))

    def test_una_mutacion_por_caso_con_su_linea(self):
        for nombre, caso in CASOS_GENERALES.items():
            with self.subTest(nombre):
                texto = aplicar(leer_ejemplo_arquitectura(caso.archivo), caso.mutacion)
                hallados = hallados_en(validar(generales(**{caso.archivo: texto})))
                self.assertEqual([(caso.codigo, Path(caso.archivo), linea_de(texto, caso.marca))], hallados)

    def test_seguridad_y_contratos_vacios_son_aqr_01(self):
        for archivo in (SEGURIDAD, CONTRATOS):
            with self.subTest(archivo):
                errores = validar(generales(**{archivo: " \n\n"}))
                self.assertEqual([("AQR-01", Path(archivo), 1)], hallados_en(errores))

    def test_un_titulo_dentro_de_codigo_no_es_la_seccion(self):
        _, documentos = mutado(RFC, "## Observabilidad", "```\n## Observabilidad\n```")
        self.assertEqual(["AQR-01"], [e.error.codigo for e in validar(documentos)])

    def test_un_nfr_o_res_que_el_rfc_no_nombra_es_aqr_02(self):
        texto = leer_ejemplo_arquitectura(RFC)
        for identificador in ("NFR-001", "RES-001"):
            with self.subTest(identificador):
                sin_el = texto.replace(identificador, f"{identificador}1")
                errores = validar(generales(**{RFC: sin_el}))
                self.assertEqual([("AQR-02", Path(RFC), 1)], hallados_en(errores))
                self.assertIn(identificador, errores[0].error.mensaje)

    def test_un_prd_sin_nfr_ni_res_no_exige_nada(self):
        prd = parsear("## 7. Requisitos\n")
        sin_ids = leer_ejemplo_arquitectura(RFC).replace("NFR-", "X-").replace("RES-", "Y-")
        for documento in (prd, None):
            with self.subTest(prd=documento is not None):
                self.assertEqual((), reglas_generales(generales(**{RFC: sin_ids}), documento, IDS_ADR))

    def test_un_cimiento_sin_respuesta_es_aqr_03_en_su_fila(self):
        fila = "Migraciones versionadas; copias que se prueban restaurándolas"
        for respuesta in ("", "—", "No aplica", "No aplica:"):
            with self.subTest(respuesta):
                texto, documentos = mutado(RFC, fila, respuesta)
                errores = validar(documentos)
                self.assertEqual([("AQR-03", Path(RFC), linea_de(texto, "| CIM-004 |"))], hallados_en(errores))
        _, documentos = mutado(RFC, fila, "No aplica: no guarda archivos")
        self.assertEqual((), validar(documentos))

    def test_un_cimiento_sin_fila_es_aqr_03_en_la_seccion(self):
        texto, documentos = mutado(RFC, "| CIM-006 |", "| CIM-007 |")
        errores = validar(documentos)
        self.assertEqual([("AQR-03", Path(RFC), linea_de(texto, "## Cimientos"))], hallados_en(errores))
        self.assertIn("CIM-006", errores[0].error.mensaje)

    def test_una_parte_sin_adr_existente_ni_enlace_al_rfc_es_aqr_04(self):
        for decision in ("", "rfc.md", "ADR-009", "ADR-0011", "[otro](otro-rfc.md)"):
            with self.subTest(decision):
                texto, documentos = mutado(README, "| ADR-001 |", f"| {decision} |")
                errores = validar(documentos)
                self.assertEqual([("AQR-04", Path(README), linea_de(texto, "| Organización |"))], hallados_en(errores))
                self.assertIn("Organización", errores[0].error.mensaje)

    def test_un_adr_enlazado_o_un_enlace_al_rfc_bastan(self):
        for decision in ("[ADR-001](adr/ADR-001-monolito-modular.md)", "[RFC](./rfc.md)"):
            with self.subTest(decision):
                _, documentos = mutado(README, "| ADR-001 |", f"| {decision} |")
                self.assertEqual((), validar(documentos))


SIN_DIBUJO = "```text"
NOMBRES = frozenset({"Negocio", "Cliente", "Recordatorio"})


def modelo_sin_datos(entidades="No aplica: no guarda datos"):
    texto = leer_ejemplo_arquitectura(MODELO)
    antes, resto = texto.split("## Entidades\n", 1)
    _, despues = resto.split("## Relaciones\n", 1)
    return f"{antes}## Entidades\n\n{entidades}\n\n## Relaciones\n\nNo aplica: no guarda datos\n\n## Datos" + despues.split("## Datos", 1)[1]


class DiagramasGeneralesTest(unittest.TestCase):
    def test_el_ejemplo_tiene_sus_diagramas_y_sus_entidades(self):
        documentos = generales()
        self.assertEqual((), reglas_diagramas_generales(documentos))
        self.assertEqual(NOMBRES, entidades_del_modelo(documentos.modelo))
        for documento in (documentos.readme, documentos.rfc, documentos.modelo, documentos.seguridad, documentos.contratos):
            self.assertEqual((), reglas_mermaid(documento))

    def test_sin_el_diagrama_obligatorio_es_aqg_01(self):
        for archivo, apertura in ((README, "```mermaid\nflowchart"), (MODELO, "```mermaid\nerDiagram")):
            with self.subTest(archivo):
                _, documentos = mutado(archivo, apertura, apertura.replace("```mermaid", SIN_DIBUJO))
                errores = reglas_diagramas_generales(documentos)
                self.assertEqual([("AQG-01", Path(archivo), 1)], hallados_en(errores))

    def test_entidades_distintas_en_el_erd_son_aqg_03_en_el_erd(self):
        for buscar, reemplazar, nombre in (
            ("### Cliente", "### Deudor", "Deudor"),
            ("  Cliente ||--o{ Recordatorio : recibe", "  Cliente ||--o{ Recordatorio : recibe\n  Pago", "Pago"),
        ):
            with self.subTest(nombre):
                texto, documentos = mutado(MODELO, buscar, reemplazar)
                errores = reglas_diagramas_generales(documentos)
                self.assertEqual([("AQG-03", Path(MODELO), linea_de(texto, "```mermaid"))], hallados_en(errores))
                self.assertIn(nombre, errores[0].error.mensaje)

    def test_un_modelo_sin_datos_no_pide_erd(self):
        documentos = generales(**{MODELO: modelo_sin_datos()})
        self.assertEqual(frozenset(), entidades_del_modelo(documentos.modelo))
        self.assertEqual((), reglas_diagramas_generales(documentos))
        self.assertEqual((), validar(documentos))

    def test_no_aplica_sin_razon_sigue_pidiendo_erd(self):
        documentos = generales(**{MODELO: modelo_sin_datos("No aplica:")})
        self.assertEqual(["AQG-01"], [e.error.codigo for e in reglas_diagramas_generales(documentos)])

    def test_una_tilde_compuesta_y_descompuesta_es_la_misma_entidad(self):
        compuesta, descompuesta = (unicodedata.normalize(forma, "Vehículo") for forma in ("NFC", "NFD"))
        self.assertNotEqual(compuesta, descompuesta)
        for titulo, en_el_erd in ((compuesta, descompuesta), (descompuesta, compuesta)):
            with self.subTest(titulo_compuesto=titulo == compuesta):
                texto = f'## Entidades\n\n### {titulo}\n\n```mermaid\nerDiagram\n  "{en_el_erd}"\n```\n'
                documentos = generales(**{MODELO: texto})
                self.assertEqual({compuesta}, entidades_del_modelo(documentos.modelo))
                self.assertEqual((), reglas_diagramas_generales(documentos))


if __name__ == "__main__":
    unittest.main()

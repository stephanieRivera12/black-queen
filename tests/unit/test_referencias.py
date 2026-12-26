import re
import unittest
from pathlib import Path
from typing import Tuple

from tests.contexto import RAIZ, leer_ejemplo
from prd_validador.constantes import DATOS_DE_USO, DELIMITADOR_ENCABEZADO, SUFIJO_OPCIONAL, TITULOS_SECCION
from prd_validador.dominio.markdown import filas_de_ids, parsear
from prd_validador.dominio.reglas.supuestos import afectados
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CARPETA_REFERENCIAS = RAIZ / "plugin" / "skills" / "prd" / "referencias"
RUTA_PLANTILLA = CARPETA_REFERENCIAS / "plantilla.md"
RUTA_GUIA = CARPETA_REFERENCIAS / "guia-de-preguntas.md"
RUTA_REGLAS = CARPETA_REFERENCIAS / "reglas-de-redaccion.md"
RUTA_CALIBRACION = CARPETA_REFERENCIAS / "calibracion-revisor.md"
RUTA_EJEMPLO = CARPETA_REFERENCIAS / "ejemplo-prd.md"
CODIFICACION = "utf-8"
PATRON_TITULO_NUMERADO = re.compile(r"^## (\d+)\. (.+)$", re.MULTILINE)
PATRON_PRD_MALO = re.compile(r"<!-- prd-malo -->\n(.*?)<!-- /prd-malo -->", re.DOTALL)
NOMBRE_EJEMPLO = "ejemplo-prd.md"
FIN_INFORME = "\n## "
PATRON_ID_CITADO = re.compile(r"\b(?:SUP|KPI|OBJ|SEG|US|FR|NFR|RES|GUA|NG|COMP)-\d{3}\b")
PATRON_FILA_BLOQUEANTE = re.compile(r"^\| H-\d+ \| bloqueante \|.*$", re.MULTILINE)
PATRON_CITA = re.compile(r'"([^"]+)"')
VEREDICTO_BUENO = "Veredicto: LISTO PARA APROBAR"
VEREDICTO_MALO = "Veredicto: NECESITA AJUSTES"
BLOQUEANTES_ESPERADOS = 3
REGLA_DE_USO = "7 (uso, equipos, velocidad y accesibilidad)"
SECCIONES_CON_REVISOR = (
    "1", "2", "3", "4", "5", "6", "7", "8", "5 (apetito y recorte)", "7 (restricciones)", REGLA_DE_USO, "10", "11",
)
SEPARADOR_TITULO = " — "
ENCABEZADO_REGLA = re.compile(r"^### (.+)$", re.MULTILINE)
FRASES_ORDEN = ("### Problema", "### Segmento", "### Objetivo y KPI", "### No-objetivos", "### Historias")
FRASES_OBLIGADAS_GUIA = (
    "No lo sé todavía", "(recomendada)", "escríbelo ya", "5 preguntas en modo ligero, 12 en completo",
)
PREGUNTA_DOLOR_ABIERTA = "¿Qué es lo que más te molesta hoy"
DIMENSIONES_DEL_DOLOR = "tiempo, riesgo, carga mental, calidad del resultado o dinero"
DOLORES = ("tiempo", "riesgo", "carga mental", "calidad", "dinero")
TITULO_PREGUNTAS_DE_USO = "### Uso, equipos, velocidad y accesibilidad"
PATRON_PREGUNTA_DE_USO = re.compile(r"^- \*\*(.+?):\*\* \"(.+?)\"\n  (A\).+)$", re.MULTILINE)
PREGUNTAS_DE_USO = ("Uso esperado", "Compatibilidad", "Rendimiento", "Accesibilidad", "Las tres juntas")
# https://web.dev/articles/vitals
VALORES_DE_GOOGLE = ("2,5 s o menos", "0,1 o menos", "200 ms o menos")
TECNICISMOS = ("LCP", "CLS", "INP", "WCAG", "RNF", "NFR", "registros")
FRASES_DE_USO_EN_LA_GUIA = (
    "Modo ligero: dos preguntas como máximo", "Sin pantallas", "nunca una cifra que ella no dio ni confirmó",
)
MARCA_BUENO = "**Bueno:**"
MARCA_MALO = "**Malo:**"
COLUMNA_PROBLEMA = 4
SEPARADOR_CELDAS = "|"


MAXIMO_LINEAS_POR_REFERENCIA = {
    RUTA_PLANTILLA: 190,
    RUTA_GUIA: 80,
    RUTA_REGLAS: 80,
    RUTA_CALIBRACION: 200,
    RUTA_EJEMPLO: 260,
}


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding=CODIFICACION)


def errores(texto: str, modo: Modo):
    return list(validar_documento(parsear(texto), modo).errores)


def prd_de(patron: re.Pattern) -> str:
    coincidencia = patron.search(leer(RUTA_CALIBRACION))
    assert coincidencia is not None, patron.pattern
    return coincidencia.group(1)


VALORES_DE_PLANTILLA: Tuple[Tuple[str, str], ...] = (
    ("AAAA-MM-DD", "2026-12-04"),
    ("<fecha de creación>", "2026-12-04"),
    ("- <Una línea por capacidad.>", "- Capacidad uno"),
    ("<capacidades de \"Dentro\", textuales>", "Capacidad uno"),
    ("<capacidades de \"Dentro\", en orden>", "Capacidad uno"),
    ("<capacidad> → <cómo sería la versión reducida>", "Capacidad uno → versión reducida"),
    ("<rendimiento, seguridad, privacidad, accesibilidad o disponibilidad>", "seguridad"),
    ("<cuántas personas y cuántos datos>", "40 personas y 200 pedidos al mes"),
    ("<cuántas y cuántos>", "400 personas y 2.000 pedidos al mes"),
    ("<valor, usabilidad, factibilidad o viabilidad>", "valor"),
)


def plantilla_llena() -> str:
    texto = leer(RUTA_PLANTILLA)
    for marcador, valor in VALORES_DE_PLANTILLA:
        assert texto.count(marcador) == 1, marcador
        texto = texto.replace(marcador, valor)
    return texto


class TestPlantilla(unittest.TestCase):
    def test_plantilla_se_copia_completa_y_empieza_con_el_encabezado(self):
        self.assertTrue(leer(RUTA_PLANTILLA).startswith(DELIMITADOR_ENCABEZADO))

    def test_plantilla_llena_con_valores_validos_pasa_el_script(self):
        self.assertEqual(errores(plantilla_llena(), Modo.ESTRICTO), [])

    def test_plantilla_tiene_los_titulos_exactos(self):
        titulos = {int(numero): titulo for numero, titulo in PATRON_TITULO_NUMERADO.findall(leer(RUTA_PLANTILLA))}
        self.assertEqual(titulos, dict(TITULOS_SECCION))

    def test_plantilla_marca_lo_opcional(self):
        self.assertIn(SUFIJO_OPCIONAL, leer(RUTA_PLANTILLA))


class TestEjemplo(unittest.TestCase):
    def test_ejemplo_valida_en_modo_estricto(self):
        self.assertEqual(errores(leer_ejemplo(), Modo.ESTRICTO), [])


class TestGuiaDePreguntas(unittest.TestCase):
    def test_guia_fija_el_orden_y_las_opciones(self):
        texto = leer(RUTA_GUIA)
        posiciones = [texto.index(frase) for frase in FRASES_ORDEN]
        self.assertEqual(posiciones, sorted(posiciones))
        for obligado in FRASES_OBLIGADAS_GUIA:
            self.assertIn(obligado, texto)

    def test_guia_pregunta_el_dolor_abierto_antes_de_profundizar(self):
        texto = leer(RUTA_GUIA)
        self.assertLess(texto.index(PREGUNTA_DOLOR_ABIERTA), texto.index(DIMENSIONES_DEL_DOLOR))
        for dolor in DOLORES:
            self.assertIn(dolor, DIMENSIONES_DEL_DOLOR)


def seccion_de_uso() -> str:
    return leer(RUTA_GUIA).split(TITULO_PREGUNTAS_DE_USO)[1].split("\n### ")[0]


def no_funcionales(texto: str) -> dict:
    """Categoría -> requisito de cada NFR."""
    filas = filas_de_ids(parsear(texto).secciones[7].cuerpo)
    return {fila.celdas["Categoría"].casefold(): fila.celdas["Requisito"] for fila in filas if "Categoría" in fila.celdas}


class TestDatosDeUso(unittest.TestCase):
    def test_la_guia_pregunta_cada_dato_con_recomendada_y_no_lo_se(self):
        preguntas = {nombre: opciones for nombre, _, opciones in PATRON_PREGUNTA_DE_USO.findall(seccion_de_uso())}
        self.assertEqual(tuple(preguntas), PREGUNTAS_DE_USO)
        for nombre, opciones in preguntas.items():
            with self.subTest(nombre):
                self.assertEqual(opciones.count("(recomendada"), 1)
                self.assertTrue(opciones.endswith("No lo sé todavía"))

    def test_las_preguntas_van_en_lenguaje_llano(self):
        for nombre, pregunta, opciones in PATRON_PREGUNTA_DE_USO.findall(seccion_de_uso()):
            for tecnicismo in TECNICISMOS:
                with self.subTest(pregunta=nombre, tecnicismo=tecnicismo):
                    self.assertNotIn(tecnicismo, pregunta + opciones)

    def test_el_uso_se_pregunta_al_inicio_y_al_crecer(self):
        _, pregunta, _ = PATRON_PREGUNTA_DE_USO.findall(seccion_de_uso())[0]
        for parte in ("personas", "guardar", "al empezar", "cuando crezca"):
            self.assertIn(parte, pregunta)

    def test_la_guia_recomienda_los_valores_de_google_y_cuida_el_peso(self):
        for frase in VALORES_DE_GOOGLE + FRASES_DE_USO_EN_LA_GUIA:
            with self.subTest(frase):
                self.assertIn(frase, seccion_de_uso())

    def test_estas_preguntas_van_despues_de_las_historias(self):
        texto = leer(RUTA_GUIA)
        self.assertLess(texto.index("### Historias"), texto.index(TITULO_PREGUNTAS_DE_USO))
        self.assertLess(texto.index(TITULO_PREGUNTAS_DE_USO), texto.index("### Lo demás"))

    def test_la_plantilla_tiene_una_fila_por_dato(self):
        self.assertLessEqual(set(DATOS_DE_USO), set(no_funcionales(plantilla_llena())))

    def test_el_ejemplo_responde_cada_dato_con_un_requisito_o_un_supuesto(self):
        ejemplo = leer_ejemplo()
        supuestos = {dato.casefold() for datos in afectados(parsear(ejemplo)).values() for dato in datos}
        requisitos = no_funcionales(ejemplo)
        for dato in DATOS_DE_USO:
            with self.subTest(dato):
                self.assertNotEqual(dato in requisitos, dato in supuestos)
        for valor in VALORES_DE_GOOGLE:
            self.assertIn(valor, requisitos["rendimiento"])

    def test_la_calibracion_senala_que_faltan_en_el_prd_malo(self):
        informe = leer(RUTA_CALIBRACION).split(VEREDICTO_MALO)[1]
        self.assertRegex(informe, r"(?m)^\| H-\d+ \| importante \| Sección 7 \|.*uso esperado.*$")


class TestReglasDeRedaccion(unittest.TestCase):
    def test_cada_regla_tiene_un_ejemplo_bueno_y_uno_malo(self):
        texto = leer(RUTA_REGLAS)
        bloques = ENCABEZADO_REGLA.split(texto)[1:]
        reglas = bloques[1::2]
        self.assertGreaterEqual(len(reglas), len(SECCIONES_CON_REVISOR))
        for regla in reglas:
            self.assertEqual(regla.count(MARCA_BUENO), 1, regla)
            self.assertEqual(regla.count(MARCA_MALO), 1, regla)

    def test_hay_una_regla_por_fila_del_revisor(self):
        titulos = ENCABEZADO_REGLA.findall(leer(RUTA_REGLAS))
        nombres = [titulo.split(SEPARADOR_TITULO)[0] for titulo in titulos]
        esperados = [f"Sección {seccion}" for seccion in SECCIONES_CON_REVISOR]
        self.assertEqual(nombres, esperados)


class TestCalibracionDelRevisor(unittest.TestCase):
    def test_prd_malo_de_calibracion_pasa_el_script(self):
        prd_malo = prd_de(PATRON_PRD_MALO)
        self.assertEqual(errores(prd_malo, Modo.ESTRICTO), [])

    def test_prd_bueno_de_calibracion_es_el_ejemplo(self):
        texto = leer(RUTA_CALIBRACION)
        self.assertIn(NOMBRE_EJEMPLO, texto)
        informe_bueno = texto.split(VEREDICTO_BUENO)[1].split(FIN_INFORME)[0]
        ids_citados = set(PATRON_ID_CITADO.findall(informe_bueno))
        self.assertTrue(ids_citados)
        ejemplo = leer_ejemplo()
        for identificador in ids_citados:
            self.assertIn(identificador, ejemplo)

    def test_cada_bloqueante_cita_texto_exacto_del_prd_malo(self):
        texto = leer(RUTA_CALIBRACION)
        prd_malo = prd_de(PATRON_PRD_MALO)
        filas = PATRON_FILA_BLOQUEANTE.findall(texto)
        self.assertEqual(len(filas), BLOQUEANTES_ESPERADOS)
        for fila in filas:
            citas = PATRON_CITA.findall(fila.split(SEPARADOR_CELDAS)[COLUMNA_PROBLEMA])
            self.assertTrue(citas, fila)
            for cita in citas:
                self.assertIn(cita, prd_malo)

    def test_los_informes_de_ejemplo_no_van_en_bloque_de_codigo(self):
        self.assertNotIn("```", leer(RUTA_CALIBRACION))

    def test_veredictos_de_los_dos_informes(self):
        texto = leer(RUTA_CALIBRACION)
        self.assertEqual(texto.count(VEREDICTO_BUENO), 1)
        self.assertEqual(texto.count(VEREDICTO_MALO), 1)

    def test_referencias_se_mantienen_concisas(self):
        for ruta, maximo in MAXIMO_LINEAS_POR_REFERENCIA.items():
            self.assertLessEqual(len(leer(ruta).splitlines()), maximo, ruta.name)


if __name__ == "__main__":
    unittest.main()

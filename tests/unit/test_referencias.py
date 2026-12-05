import re
import unittest
from pathlib import Path

from tests.contexto import RAIZ, leer_ejemplo
from prd_validador.constantes import SUFIJO_OPCIONAL, TITULOS_SECCION
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CARPETA_REFERENCIAS = RAIZ / "plugin" / "skills" / "prd" / "referencias"
RUTA_PLANTILLA = CARPETA_REFERENCIAS / "plantilla.md"
RUTA_GUIA = CARPETA_REFERENCIAS / "guia-de-preguntas.md"
RUTA_REGLAS = CARPETA_REFERENCIAS / "reglas-de-redaccion.md"
RUTA_CALIBRACION = CARPETA_REFERENCIAS / "calibracion-revisor.md"
CODIFICACION = "utf-8"
PATRON_TITULO_NUMERADO = re.compile(r"^## (\d+)\. (.+)$", re.MULTILINE)
PATRON_PRD_MALO = re.compile(r"<!-- prd-malo -->\n(.*?)<!-- /prd-malo -->", re.DOTALL)
NOMBRE_EJEMPLO = "ejemplo-prd.md"
PATRON_FILA_BLOQUEANTE = re.compile(r"^\| H-\d+ \| bloqueante \|.*$", re.MULTILINE)
PATRON_CITA = re.compile(r'"([^"]+)"')
VEREDICTO_BUENO = "Veredicto: LISTO PARA APROBAR"
VEREDICTO_MALO = "Veredicto: NECESITA AJUSTES"
BLOQUEANTES_ESPERADOS = 3
SECCIONES_CON_REVISOR = ("1", "2", "3", "4", "5", "6", "7", "8", "5 (apetito", "7 (restricciones", "10", "11")
ENCABEZADO_REGLA = re.compile(r"^### (.+)$", re.MULTILINE)
PASOS_ORDEN = ("problema", "segmento", "objetivo", "no-objetivos", "historias")
DOLORES = ("tiempo", "riesgo", "carga mental", "calidad", "dinero")
MARCA_BUENO = "**Bueno:**"
MARCA_MALO = "**Malo:**"
MAXIMO_LINEAS_REFERENCIA = 180
COLUMNA_PROBLEMA = 4
SEPARADOR_CELDAS = "|"


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding=CODIFICACION)


def errores(texto: str, modo: Modo):
    return list(validar_documento(parsear(texto), modo).errores)


def prd_de(patron: re.Pattern) -> str:
    return patron.search(leer(RUTA_CALIBRACION)).group(1)


class TestPlantilla(unittest.TestCase):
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
        texto = leer(RUTA_GUIA).lower()
        posiciones = [texto.index(paso) for paso in PASOS_ORDEN]
        self.assertEqual(posiciones, sorted(posiciones))
        for obligado in ("no lo sé todavía", "recomendada", "escríbelo ya", "5", "12"):
            self.assertIn(obligado, texto)

    def test_guia_pregunta_el_dolor_abierto_antes_de_profundizar(self):
        texto = leer(RUTA_GUIA).lower()
        self.assertIn("abierta", texto)
        for dolor in DOLORES:
            self.assertIn(dolor, texto)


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
        for seccion in SECCIONES_CON_REVISOR:
            self.assertTrue(any(titulo.startswith(f"Sección {seccion}") for titulo in titulos), seccion)


class TestCalibracionDelRevisor(unittest.TestCase):
    def test_prd_malo_de_calibracion_pasa_el_script(self):
        prd_malo = prd_de(PATRON_PRD_MALO)
        self.assertEqual(errores(prd_malo, Modo.ESTRICTO), [])

    def test_prd_bueno_de_calibracion_es_el_ejemplo(self):
        self.assertIn(NOMBRE_EJEMPLO, leer(RUTA_CALIBRACION))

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

    def test_veredictos_de_los_dos_informes(self):
        texto = leer(RUTA_CALIBRACION)
        self.assertEqual(texto.count(VEREDICTO_BUENO), 1)
        self.assertEqual(texto.count(VEREDICTO_MALO), 1)

    def test_referencias_se_mantienen_concisas(self):
        for ruta in (RUTA_PLANTILLA, RUTA_GUIA, RUTA_REGLAS):
            self.assertLessEqual(len(leer(ruta).splitlines()), MAXIMO_LINEAS_REFERENCIA, ruta.name)


if __name__ == "__main__":
    unittest.main()

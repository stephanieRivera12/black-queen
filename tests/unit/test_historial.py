import unittest

from tests.ayudas import codigos
from tests.contexto import leer_ejemplo
from tests.mutaciones import MUTACIONES, aplicar
from prd_validador.constantes import (
    COLUMNAS_HISTORIAL, ENCABEZADO_HISTORIAL, HST_01, HST_02, HST_03, HST_04, HST_05,
    NUMERO_SECCION_MERCADO, SEPARADOR_LINEAS, BARRA_TABLA,
)
from prd_validador.dominio.markdown import parsear
from prd_validador.dominio.reglas.historial import filas_del_historial
from prd_validador.dominio.tipos import Modo
from prd_validador.dominio.validador import validar_documento

CODIGOS_HISTORIAL = (HST_01, HST_02, HST_03, HST_04, HST_05)
FILA_1 = "| 1 | 2026-11-16 | Ana Torres | Creación del PRD | — | prd | 2026-11-16 |"
FILA_1_PENDIENTE = "| 1 | 2026-11-16 | Ana Torres | Creación del PRD | — | prd | |"
FILA_2 = "| 2 | 2026-12-12 | Ana Torres | Login: de usuario a Google | FR-004 → FR-009 | ux | |"
FILA_3 = "| 3 | 2026-12-20 | Ana Torres | Plazo: de 6 a 8 semanas | — | prd | |"
FILA_2_REAPROBADA = FILA_2.replace("| ux | |", "| ux | 2026-12-13 |")
ENCABEZADO_TABLA = (
    BARRA_TABLA + BARRA_TABLA.join(f" {columna} " for columna in COLUMNAS_HISTORIAL) + BARRA_TABLA
)
SEPARADOR_TABLA = BARRA_TABLA + BARRA_TABLA.join("---" for _ in COLUMNAS_HISTORIAL) + BARRA_TABLA


def prd_con_historial(filas, version="1", estado="borrador"):
    base = leer_ejemplo().split(ENCABEZADO_HISTORIAL)[0].rstrip() + "\n"
    base = base.replace("version: 1", f"version: {version}", 1).replace("estado: borrador", f"estado: {estado}", 1)
    tabla = SEPARADOR_LINEAS.join((ENCABEZADO_TABLA, SEPARADOR_TABLA) + tuple(filas))
    return f"{base}\n{ENCABEZADO_HISTORIAL}\n\n{tabla}\n"


def linea_de(texto, fragmento):
    return next(
        numero for numero, linea in enumerate(texto.split(SEPARADOR_LINEAS), start=1) if fragmento in linea
    )


def errores(texto):
    return validar_documento(parsear(texto), Modo.NORMAL).errores


class TestHistorial(unittest.TestCase):
    def test_ejemplo_con_historial_es_valido(self):
        self.assertIn(ENCABEZADO_HISTORIAL, leer_ejemplo())
        self.assertEqual(codigos(leer_ejemplo(), Modo.ESTRICTO), [])

    def test_cada_mutacion_da_solo_su_codigo(self):
        for codigo in CODIGOS_HISTORIAL:
            with self.subTest(codigo):
                self.assertEqual(codigos(aplicar(leer_ejemplo(), MUTACIONES[codigo])), [codigo])

    def test_v1_sin_historial_es_valido(self):
        texto = leer_ejemplo().split(ENCABEZADO_HISTORIAL)[0]
        self.assertEqual(codigos(texto), [])

    def test_v2_sin_historial_da_HST_01(self):
        texto = leer_ejemplo().split(ENCABEZADO_HISTORIAL)[0].replace("version: 1", "version: 2", 1)
        self.assertEqual(codigos(texto), [HST_01])

    def test_v2_aprobada_con_dos_filas_es_valida(self):
        texto = prd_con_historial((FILA_1, FILA_2_REAPROBADA), "2", "aprobado")
        self.assertEqual(codigos(texto), [])

    def test_v2_en_revision_con_ultima_vacia_es_valida(self):
        self.assertEqual(codigos(prd_con_historial((FILA_1, FILA_2), "2", "en-revision")), [])

    def test_version_3_con_filas_1_y_3_da_HST_03_en_la_fila_3(self):
        texto = prd_con_historial((FILA_1, FILA_3), "3", "en-revision")
        self.assertEqual(
            [(e.codigo, e.linea) for e in errores(texto)], [(HST_03, linea_de(texto, FILA_3))]
        )

    def test_ultima_fila_2_con_version_3_da_HST_03(self):
        texto = prd_con_historial((FILA_1, FILA_2), "3", "en-revision")
        self.assertEqual(
            [(e.codigo, e.linea) for e in errores(texto)], [(HST_03, linea_de(texto, FILA_2))]
        )

    def test_aprobado_con_ultima_fila_sin_reaprobar_da_HST_05(self):
        texto = prd_con_historial((FILA_1, FILA_2), "2", "aprobado")
        self.assertEqual(
            [(e.codigo, e.linea) for e in errores(texto)], [(HST_05, linea_de(texto, FILA_2))]
        )

    def test_en_revision_con_ultima_fila_reaprobada_da_HST_05(self):
        texto = prd_con_historial((FILA_1, FILA_2_REAPROBADA), "2", "en-revision")
        self.assertEqual(
            [(e.codigo, e.linea) for e in errores(texto)], [(HST_05, linea_de(texto, FILA_2_REAPROBADA))]
        )

    def test_fila_anterior_sin_reaprobar_da_HST_05(self):
        texto = prd_con_historial((FILA_1_PENDIENTE, FILA_2), "2", "en-revision")
        self.assertEqual(codigos(texto), [HST_05])

    def test_fecha_inexistente_da_HST_04_en_su_fila(self):
        texto = prd_con_historial((FILA_1.replace("| 2026-11-16 | Ana", "| 2026-02-30 | Ana"),), "1", "aprobado")
        self.assertEqual(
            [(e.codigo, e.linea) for e in errores(texto)], [(HST_04, linea_de(texto, "2026-02-30"))]
        )

    def test_origen_arquitectura_no_da_errores(self):
        fila = FILA_1.replace("| prd |", "| arquitectura |")
        self.assertEqual(codigos(prd_con_historial((fila,), "1", "aprobado")), [])
        otra = FILA_1.replace("| prd |", "| otro |")
        self.assertEqual(codigos(prd_con_historial((otra,), "1", "aprobado")), [HST_04])

    def test_origen_desconocido_da_HST_04(self):
        self.assertEqual(codigos(prd_con_historial((FILA_1.replace("| prd |", "| chat |"),), "1", "aprobado")), [HST_04])

    def test_quien_vacio_da_HST_04(self):
        self.assertEqual(codigos(prd_con_historial((FILA_1.replace("Ana Torres", " "),), "1", "aprobado")), [HST_04])

    def test_que_cambio_vacio_da_HST_04(self):
        self.assertEqual(codigos(prd_con_historial((FILA_1.replace("Creación del PRD", " "),), "1", "aprobado")), [HST_04])

    def test_reaprobado_con_fecha_invalida_da_HST_04(self):
        texto = prd_con_historial((FILA_1.replace("| prd | 2026-11-16 |", "| prd | ayer |"),), "1", "aprobado")
        self.assertEqual(codigos(texto), [HST_04])

    def test_columnas_en_otro_orden_dan_HST_02(self):
        texto = prd_con_historial((FILA_1,)).replace("Fecha | Quién", "Quién | Fecha")
        self.assertEqual(codigos(texto), [HST_02])

    def test_historial_sin_tabla_da_HST_02(self):
        texto = leer_ejemplo().split(ENCABEZADO_HISTORIAL)[0] + f"{ENCABEZADO_HISTORIAL}\n\nSin cambios.\n"
        self.assertEqual(codigos(texto), [HST_02])

    def test_historial_no_cae_en_la_seccion_11(self):
        texto = prd_con_historial((FILA_1,))
        self.assertEqual(codigos(texto), [])
        self.assertEqual(len(filas_del_historial(parsear(texto))), 1)

    def test_historial_antes_de_la_ultima_seccion_no_la_vacia(self):
        base = leer_ejemplo()
        cuerpo, _, mercado = base.partition("## 11. ")
        historial = base[base.index(ENCABEZADO_HISTORIAL):]
        texto = cuerpo + historial.rstrip() + "\n\n## 11. " + mercado.split(ENCABEZADO_HISTORIAL)[0]
        seccion = parsear(texto).secciones[NUMERO_SECCION_MERCADO]
        self.assertTrue(any("COMP-001" in linea.texto for linea in seccion.cuerpo))

    def test_filas_del_historial_sin_historial_es_vacio(self):
        texto = leer_ejemplo().split(ENCABEZADO_HISTORIAL)[0]
        self.assertEqual(filas_del_historial(parsear(texto)), ())


if __name__ == "__main__":
    unittest.main()

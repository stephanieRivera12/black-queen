import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.contexto import SCRIPTS, leer_ejemplo
from prd_validador.constantes import TAMANO_MAXIMO_BYTES
from tests.mutaciones import MUTACIONES, aplicar

CLI = SCRIPTS / "validar_prd.py"
RUTA_CON_ESPACIOS_Y_TILDES = Path("docs") / "prd" / "año nuevo" / "prd.md"
ENCABEZADO_SECCION_OBJETIVOS = "## 4. Objetivos y KPI esperados"
ENCABEZADO_SOLO = "---\ntitulo: Solo encabezado\n---\n"
PALABRAS_RESUMEN_EXCEDIDO = 61
RESUMEN_DEL_EJEMPLO = re.compile(r"(## 1\. Resumen\n\n)[^\n]+")
FILAS_KPI_NUEVAS = "".join(
    f"| KPI-{numero:03d} | Pagos en fecha | 55% | 75% | 90 días | Pagos / total |\n" for numero in (4, 5)
)
FILA_KPI_ULTIMA = "| KPI-002 | Días promedio de atraso"
SEGMENTO_ADICIONAL = (
    "### {identificador} — Segmento adicional\n\n"
    "- **Quién:** Personas que llevan las cuentas.\n"
    "- **Para qué:** Ver cobros.\n"
    "- **Cómo lo hace hoy:** Pide datos por mensaje.\n"
    "- **Cómo lo resolvemos:** Consulta un resumen.\n"
    "- **Qué cambia:** Deja de pedir datos.\n"
    "- **Alternativas:** Hojas de cálculo.\n\n"
    "**Propuesta de valor:** Ve todos tus cobros en un lugar.\n\n"
)
LINEA_DE_ERROR = re.compile(r"^[A-Z]{3}-\d{2} línea \d+: .+\. Arreglo: .+$")


def ejecutar(ruta, *extra):
    return subprocess.run(
        [sys.executable, str(CLI), str(ruta), *extra],
        capture_output=True, encoding="utf-8",
    )


class TestCli(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.dir = Path(self._dir.name)

    def escribir(self, contenido: bytes) -> Path:
        ruta = self.dir / "prd.md"
        ruta.write_bytes(contenido)
        return ruta

    def test_valido_sale_0_con_una_linea(self):
        r = ejecutar(self.escribir(leer_ejemplo().encode("utf-8")))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(r.stdout.strip().splitlines()), 1)
        self.assertTrue(r.stdout.startswith("OK: PRD válido"))

    def test_invalido_sale_2_con_formato(self):
        texto = aplicar(leer_ejemplo(), MUTACIONES["ENC-03"])
        r = ejecutar(self.escribir(texto.encode("utf-8")))
        self.assertEqual(r.returncode, 2)
        lineas = r.stdout.strip().splitlines()
        self.assertTrue(lineas)
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)

    def test_archivo_inexistente_da_ARC_01(self):
        r = ejecutar(self.dir / "no-existe.md")
        self.assertEqual(r.returncode, 2)
        self.assertIn("ARC-01", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_archivo_no_utf8_da_ARC_01(self):
        r = ejecutar(self.escribir(b"\xff\xfe\x00"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("ARC-01", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_archivo_vacio_da_ENC_01(self):
        r = ejecutar(self.escribir(b""))
        self.assertEqual(r.returncode, 2)
        self.assertIn("ENC-01", r.stdout)
        self.assertNotIn("Traceback", r.stderr)

    def test_archivo_demasiado_grande_da_ARC_02(self):
        r = ejecutar(self.escribir(b"a" * (TAMANO_MAXIMO_BYTES + 1)))
        self.assertEqual(r.returncode, 2)
        self.assertIn("ARC-02", r.stdout)

    def codigos(self, texto: str):
        resultado = ejecutar(self.escribir(texto.encode("utf-8")))
        self.assertNotIn("Traceback", resultado.stderr)
        return resultado, set(re.findall(r"^([A-Z]{3}-\d{2}) ", resultado.stdout, re.M))

    def con_segmentos_extra(self, cantidad: int) -> str:
        bloques = "".join(
            SEGMENTO_ADICIONAL.format(identificador=f"SEG-{numero:03d}") for numero in range(3, 3 + cantidad)
        )
        return leer_ejemplo().replace(ENCABEZADO_SECCION_OBJETIVOS, bloques + ENCABEZADO_SECCION_OBJETIVOS)

    def test_solo_encabezado_da_error_sin_traza(self):
        resultado, codigos = self.codigos(ENCABEZADO_SOLO)
        self.assertEqual(resultado.returncode, 2)
        self.assertTrue(codigos)

    def test_resumen_de_61_palabras_es_rechazado_y_de_60_no(self):
        def con_resumen(palabras: int) -> str:
            resumen = " ".join(["palabra"] * palabras)
            return RESUMEN_DEL_EJEMPLO.sub(lambda coincidencia: coincidencia.group(1) + resumen, leer_ejemplo())
        _, codigos_61 = self.codigos(con_resumen(PALABRAS_RESUMEN_EXCEDIDO))
        _, codigos_60 = self.codigos(con_resumen(PALABRAS_RESUMEN_EXCEDIDO - 1))
        self.assertIn("RSM-02", codigos_61)
        self.assertNotIn("RSM-02", codigos_60)

    def test_tres_segmentos_validan_y_cuatro_dan_SEG_01(self):
        resultado, codigos = self.codigos(self.con_segmentos_extra(1))
        self.assertNotIn("SEG-01", codigos, resultado.stdout)
        _, codigos = self.codigos(self.con_segmentos_extra(2))
        self.assertIn("SEG-01", codigos)

    def test_cero_y_cuatro_kpi_dan_KPI_01_y_tres_no(self):
        sin_kpi = leer_ejemplo().replace(
            "| KPI-003 | Horas semanales dedicadas a cobrar | 5 horas | 2 horas | 60 días tras el lanzamiento | Encuesta breve a los negocios activos |\n", "")
        cuatro_kpi = leer_ejemplo().replace(FILA_KPI_ULTIMA, FILAS_KPI_NUEVAS + FILA_KPI_ULTIMA)
        self.assertIn("KPI-01", self.codigos(sin_kpi)[1])
        self.assertIn("KPI-01", self.codigos(cuatro_kpi)[1])
        self.assertNotIn("KPI-01", self.codigos(leer_ejemplo())[1])

    def test_archivo_de_exactamente_el_maximo_no_da_ARC_02(self):
        _, codigos = self.codigos("a" * TAMANO_MAXIMO_BYTES)
        self.assertNotIn("ARC-02", codigos)

    def test_ruta_con_espacios_y_tildes(self):
        ruta = self.dir / RUTA_CON_ESPACIOS_Y_TILDES
        ruta.parent.mkdir(parents=True)
        ruta.write_text(leer_ejemplo(), encoding="utf-8")
        resultado = ejecutar(ruta)
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)

    def test_fin_de_linea_crlf_valida_igual(self):
        resultado = ejecutar(self.escribir(leer_ejemplo().replace("\n", "\r\n").encode("utf-8")))
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)

    def test_estricto_rechaza_marcas(self):
        texto = aplicar(leer_ejemplo(), MUTACIONES["ACL-01"])
        ruta = self.escribir(texto.encode("utf-8"))
        self.assertEqual(ejecutar(ruta).returncode, 0)
        estricto = ejecutar(ruta, "--estricto")
        self.assertEqual(estricto.returncode, 2)
        self.assertIn("ACL-01", estricto.stdout)


class TestSeguridadCli(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.dir = Path(self._dir.name)

    def test_cli_no_ejecuta_contenido(self):
        centinela_dolar = self.dir / "centinela-dolar"
        centinela_comilla = self.dir / "centinela-comilla"
        carga = f"$(touch {centinela_dolar}) `touch {centinela_comilla}`"
        texto = leer_ejemplo().replace("| 55% |", f"| {carga} |", 1)
        self.assertNotEqual(texto, leer_ejemplo())
        ruta = self.dir / "prd.md"
        ruta.write_text(texto, encoding="utf-8")
        resultado = ejecutar(ruta)
        self.assertIn(resultado.returncode, (0, 2))
        self.assertTrue(
            resultado.stdout.startswith("OK: PRD válido")
            or LINEA_DE_ERROR.match(resultado.stdout.splitlines()[0]),
            resultado.stdout,
        )
        self.assertNotIn("Traceback", resultado.stderr)
        self.assertFalse(centinela_dolar.exists())
        self.assertFalse(centinela_comilla.exists())

    def test_errores_no_vuelcan_el_documento(self):
        texto = aplicar(leer_ejemplo(), MUTACIONES["ENC-03"])
        ruta = self.dir / "prd.md"
        ruta.write_text(texto, encoding="utf-8")
        resultado = ejecutar(ruta)
        lineas = resultado.stdout.strip().splitlines()
        self.assertTrue(lineas)
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)
        self.assertLess(len(resultado.stdout), len(texto) // 2)
        self.assertNotIn("Recordatorios de pago por WhatsApp", resultado.stdout + resultado.stderr)


if __name__ == "__main__":
    unittest.main()

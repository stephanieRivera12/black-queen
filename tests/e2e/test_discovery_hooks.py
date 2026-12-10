import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.contexto import SCRIPTS, leer_ejemplo_discovery

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
BLOQUEO = SCRIPTS / "bloqueo_busqueda.py"
PUERTA_INVESTIGADOR = SCRIPTS / "puerta_investigador.py"
RUTA_PUNTERO = Path("docs/prd/.discovery-activo.json")
CARPETA = "docs/prd/taller/discovery"
TERMINOS = {"categoria": ["taller mecánico"], "prohibidos": ["Los Olivos"]}
NOMBRE_ACTIVO = {"carpeta": CARPETA, "activo": True}
AVISO_TRAZA = "Traceback"
AVISO_RUTA_ABSOLUTA = "{} no debe aparecer en los mensajes de los hooks"


def evento(herramienta, **entrada):
    return json.dumps({"tool_name": herramienta, "tool_input": entrada})


def busqueda(consulta):
    return evento("WebSearch", query=consulta)


def lectura(url):
    return evento("WebFetch", url=url, prompt="resume")


class TestBloqueo(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name)
        (self.proyecto / CARPETA).mkdir(parents=True)

    def puntero(self, datos):
        (self.proyecto / RUTA_PUNTERO).write_text(json.dumps(datos), encoding="utf-8")

    def terminos(self):
        (self.proyecto / CARPETA / "terminos.json").write_text(json.dumps(TERMINOS), encoding="utf-8")

    def ejecutar(self, entrada):
        entorno = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.proyecto))
        return subprocess.run(
            [SH, str(LANZADOR), str(BLOQUEO)],
            input=entrada, capture_output=True, encoding="utf-8", env=entorno,
        )

    def activo_con_terminos(self):
        self.puntero(NOMBRE_ACTIVO)
        self.terminos()

    def test_websearch_prohibido_sale_2(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(busqueda("app Los Olivos taller"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("«Los Olivos»", resultado.stderr)
        self.assertEqual(resultado.stdout, "")

    def test_webfetch_url_codificada_sale_2(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(lectura("https://ejemplo.com/buscar?q=Los%20Olivos"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)

    def test_consulta_generica_sale_0(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(busqueda("software para taller mecánico"))
        self.assertEqual((resultado.returncode, resultado.stdout, resultado.stderr), (0, "", ""))

    def test_sin_puntero_sale_0(self):
        resultado = self.ejecutar(busqueda("Los Olivos"))
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_puntero_inactivo_sale_0(self):
        self.puntero({"carpeta": CARPETA, "activo": False})
        self.terminos()
        resultado = self.ejecutar(lectura("https://ejemplo.com/Los-Olivos"))
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_terminos_ausentes_con_activo_sale_2(self):
        self.puntero(NOMBRE_ACTIVO)
        resultado = self.ejecutar(busqueda("cualquier cosa"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("terminos.json", resultado.stderr)

    def test_terminos_corruptos_con_activo_sale_2(self):
        self.puntero(NOMBRE_ACTIVO)
        (self.proyecto / CARPETA / "terminos.json").write_text("{no es json", encoding="utf-8")
        self.assertEqual(self.ejecutar(busqueda("x")).returncode, 2)

    def test_evento_basura_sale_0_sin_traza(self):
        self.activo_con_terminos()
        for entrada in ("", "no es json", "[1]", '{"tool_name": "WebSearch"}'):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar(entrada)
                self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_herramienta_no_web_sale_0(self):
        self.activo_con_terminos()
        resultado = self.ejecutar(evento("Bash", command="curl los-olivos.com"))
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))

    def test_puntero_inutilizable_sale_2_con_el_mensaje_del_puntero(self):
        for datos in (
            {"carpeta": "../../fuera", "activo": True}, {"carpeta": 3, "activo": True},
            {"activo": True}, {"carpeta": CARPETA, "activo": "true"},
        ):
            with self.subTest(datos=datos):
                self.puntero(datos)
                resultado = self.ejecutar(busqueda("software para taller"))
                self.assertEqual(resultado.returncode, 2, resultado.stderr)
                self.assertIn(".discovery-activo.json", resultado.stderr)

    def test_puntero_corrupto_sale_2(self):
        (self.proyecto / RUTA_PUNTERO).write_text("{no es json", encoding="utf-8")
        resultado = self.ejecutar(busqueda("software para taller"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertNotIn(AVISO_TRAZA, resultado.stderr)

    def test_terminos_enlace_simbolico_hacia_fuera_sale_2(self):
        self.puntero(NOMBRE_ACTIVO)
        fuera = self.proyecto.parent / "terminos-fuera.json"
        fuera.write_text(json.dumps({"categoria": [], "prohibidos": ["zzz"]}), encoding="utf-8")
        try:
            (self.proyecto / CARPETA / "terminos.json").symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        resultado = self.ejecutar(busqueda("software para taller"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("terminos.json", resultado.stderr)

    def test_url_con_doble_codificacion_sale_2(self):
        self.activo_con_terminos()
        self.assertEqual(self.ejecutar(lectura("https://e.com/?q=Los%2520Olivos")).returncode, 2)

    def test_terminos_ilegibles_como_directorio_bloquea_sin_traza(self):
        self.puntero(NOMBRE_ACTIVO)
        (self.proyecto / CARPETA / "terminos.json").mkdir()
        resultado = self.ejecutar(busqueda("x"))
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertNotIn(AVISO_TRAZA, resultado.stderr)

    def test_los_mensajes_no_traen_rutas_internas(self):
        self.puntero(NOMBRE_ACTIVO)
        (self.proyecto / CARPETA / "terminos.json").mkdir()
        casos = (busqueda("x"), evento("Bash", command="ls"))
        for entrada in casos:
            with self.subTest(entrada=entrada):
                mensaje = self.ejecutar(entrada).stderr
                for ruta in (self.proyecto, SCRIPTS):
                    self.assertNotIn(str(ruta), mensaje, AVISO_RUTA_ABSOLUTA.format(ruta))


INVESTIGADORES = ("mercado", "quejas", "competencia")
EVENTO_MERCADO = '{"agent_type":"black-queen:investigador-mercado"}'
EVENTO_REDACTOR = '{"agent_type":"black-queen:redactor-prd"}'
SECCION_BUSQUEDAS = "## Búsquedas\n"
LINEA_DE_ERROR = r"^DSC-\d{2} línea \d+: .+\. Arreglo: .+$"


def ruta_contador(nombre):
    return Path("docs/prd") / f".discovery-activo-investigador-{nombre}.json"


def evento_de(nombre):
    return json.dumps({"agent_type": f"black-queen:investigador-{nombre}"})


class TestPuertaInvestigador(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name)
        (self.proyecto / CARPETA).mkdir(parents=True)
        (self.proyecto / CARPETA / "terminos.json").write_text(json.dumps(TERMINOS), encoding="utf-8")
        (self.proyecto / RUTA_PUNTERO).write_text(json.dumps(NOMBRE_ACTIVO), encoding="utf-8")

    def archivo(self, nombre, texto=None):
        texto = leer_ejemplo_discovery(nombre) if texto is None else texto
        (self.proyecto / CARPETA / f"{nombre}.md").write_text(texto, encoding="utf-8")

    def contador(self, nombre, fallos=0):
        datos = {"fallos": fallos, "errores_restantes": []}
        (self.proyecto / ruta_contador(nombre)).write_text(json.dumps(datos), encoding="utf-8")

    def leer_contador(self, nombre):
        return json.loads((self.proyecto / ruta_contador(nombre)).read_text(encoding="utf-8"))

    def preparar_todos(self):
        for nombre in INVESTIGADORES:
            self.archivo(nombre)
            self.contador(nombre)

    def archivo_mercado_invalido(self):
        self.archivo("mercado", leer_ejemplo_discovery("mercado").replace(SECCION_BUSQUEDAS, ""))

    def ejecutar(self, entrada):
        entorno = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.proyecto))
        return subprocess.run(
            [SH, str(LANZADOR), str(PUERTA_INVESTIGADOR)],
            input=entrada, capture_output=True, encoding="utf-8", env=entorno,
        )

    def test_mercado_invalido_bloquea_con_DSC(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        for linea in resultado.stderr.strip().splitlines():
            self.assertRegex(linea, LINEA_DE_ERROR)
        self.assertEqual(self.leer_contador("mercado")["fallos"], 1)

    def test_tercer_intento_deja_terminar(self):
        self.archivo_mercado_invalido()
        self.contador("mercado", fallos=2)
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(self.leer_contador("mercado")["fallos"], 3)
        self.assertTrue(self.leer_contador("mercado")["errores_restantes"])

    def test_mercado_valido_sale_0(self):
        self.archivo("mercado")
        self.contador("mercado", fallos=1)
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))
        self.assertEqual(self.leer_contador("mercado")["fallos"], 0)

    def test_los_mensajes_de_la_puerta_no_traen_rutas_internas(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        mensaje = self.ejecutar(EVENTO_MERCADO).stderr
        self.assertTrue(mensaje)
        for ruta in (self.proyecto, SCRIPTS):
            self.assertNotIn(str(ruta), mensaje, AVISO_RUTA_ABSOLUTA.format(ruta))
        self.assertNotIn(AVISO_TRAZA, mensaje)

    def test_archivo_no_escrito_bloquea_DSC_11(self):
        self.contador("mercado")
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertIn("DSC-11", resultado.stderr)

    def test_tres_investigadores_no_se_pisan(self):
        self.preparar_todos()
        self.archivo_mercado_invalido()
        resultados = [self.ejecutar(evento_de(nombre)) for nombre in INVESTIGADORES]
        self.assertEqual([r.returncode for r in resultados], [2, 0, 0])
        self.assertEqual([self.leer_contador(n)["fallos"] for n in INVESTIGADORES], [1, 0, 0])

    def test_redactor_no_lo_toca(self):
        self.preparar_todos()
        resultado = self.ejecutar(EVENTO_REDACTOR)
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))
        self.assertEqual(sorted(p.name for p in (self.proyecto / "docs" / "prd").glob(".discovery-activo-*")),
                         sorted(ruta_contador(n).name for n in INVESTIGADORES))

    def test_puntero_inactivo_sale_0(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        (self.proyecto / RUTA_PUNTERO).write_text(json.dumps({"carpeta": CARPETA, "activo": False}), encoding="utf-8")
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))
        self.assertEqual(self.leer_contador("mercado")["fallos"], 0)

    def test_sin_puntero_o_puntero_invalido_sale_0(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        (self.proyecto / RUTA_PUNTERO).write_text("{no es json", encoding="utf-8")
        self.assertEqual(self.ejecutar(EVENTO_MERCADO).returncode, 0)
        (self.proyecto / RUTA_PUNTERO).unlink()
        self.assertEqual(self.ejecutar(EVENTO_MERCADO).returncode, 0)

    def test_sin_contador_sale_0_y_no_lo_crea(self):
        self.archivo_mercado_invalido()
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))
        self.assertFalse((self.proyecto / ruta_contador("mercado")).exists())

    def test_contador_enlace_fuera_del_proyecto_sale_0(self):
        self.archivo_mercado_invalido()
        fuera = self.proyecto.parent / "contador-fuera.json"
        fuera.write_text('{"fallos": 0, "errores_restantes": []}', encoding="utf-8")
        self.addCleanup(fuera.unlink)
        try:
            (self.proyecto / ruta_contador("mercado")).symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(fuera.read_text(encoding="utf-8"))["fallos"], 0)

    def test_terminos_corruptos_sale_0_sin_bucle(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        (self.proyecto / CARPETA / "terminos.json").write_text("{no es json", encoding="utf-8")
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual((resultado.returncode, resultado.stderr), (0, ""))
        self.assertEqual(self.leer_contador("mercado")["fallos"], 0)

    def test_eventos_basura_salen_0_sin_traza(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        for entrada in ("", "no es json", "[1]", "{}"):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar(entrada)
                self.assertEqual(resultado.returncode, 0)
                self.assertNotIn(AVISO_TRAZA, resultado.stderr)

    def test_archivo_ilegible_como_directorio_bloquea_sin_traza(self):
        self.archivo_mercado_invalido()
        self.contador("mercado")
        (self.proyecto / CARPETA / "mercado.md").unlink()
        (self.proyecto / CARPETA / "mercado.md").mkdir()
        resultado = self.ejecutar(EVENTO_MERCADO)
        self.assertEqual(resultado.returncode, 2, resultado.stderr)
        self.assertNotIn(AVISO_TRAZA, resultado.stderr)


if __name__ == "__main__":
    unittest.main()

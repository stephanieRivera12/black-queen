import re
import shutil
import subprocess
import tempfile
import unicodedata
import unittest
from pathlib import Path

from tests.contexto import RUTA_EJEMPLO, RUTA_EJEMPLO_ARQUITECTURA, RUTA_EJEMPLOS_UX, SCRIPTS
from prd_validador.constantes import TAMANO_MAXIMO_BYTES

SH = shutil.which("sh")
LANZADOR = SCRIPTS / "lanzador"
CLI = SCRIPTS / "validar_arquitectura.py"
IMPACTO = SCRIPTS / "impacto_arquitectura.py"
CARPETA = "docs/arquitectura/taller"
EXITO = "OK: arquitectura válida · 2 ADR · 5 funcionalidades · 13/13 cubiertos"
LINEA_DE_ERROR = re.compile(r"^\S+: (AQ[EDRFGX]|UXE)-\d{2} línea \d+: .+\. Arreglo: .+$")
ADR_1 = "adr/ADR-001-monolito-modular.md"
F_001 = "funcionalidades/F-001-programar-recordatorio/ficha.md"
F_002 = "funcionalidades/F-002-enviar-recordatorio/ficha.md"
AVISO_TRAZA = "Traceback"
# La puerta dispone de 30 s: con este margen queda holgura en una máquina lenta.
SEGUNDOS_DE_SOBRA = 10
CIEN_FICHAS = 100
HISTORIAS_DEL_EJEMPLO = 5
PEDIDO = "## Pedido\n" + "".join(f"- T-{numero:03} — Algo que se pide\n" for numero in range(1, 14))
AVISO_TAMANO = "pesa {} bytes y el máximo es 1000000. Arreglo: Reduce su contenido"
TABLA_DE_PANTALLAS = r"(### Desde las pantallas\n\n)(?:\|.*\n)+"
# (patrón, reemplazo): cada cita de un ADR pasa a ser una decisión de una línea del RFC.
SIN_CITAS_DE_ADR = (
    (r"\[ADR-\d{3}\]\([^)]*\)", "Decisión"),
    (r"(?m)^adr: .*$", "adr:"),
    (r"\| ADR-\d{3} \|", "| [RFC](rfc.md#decisiones) |"),
    (r" ?\(ADR-\d{3}\)", ""),
)


class ProyectoArq(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.proyecto = Path(self._dir.name).resolve() / "proyecto"
        self.carpeta = self.proyecto / CARPETA
        shutil.copytree(RUTA_EJEMPLO_ARQUITECTURA, self.carpeta)
        shutil.copytree(RUTA_EJEMPLOS_UX, self.proyecto / "docs" / "ux" / "taller")
        self.prd = self.proyecto / "docs" / "prd" / "taller" / "prd.md"
        self.prd.parent.mkdir(parents=True)
        shutil.copy(RUTA_EJEMPLO, self.prd)

    def ejecutar(self, script, *argumentos, limite=None):
        return subprocess.run(
            [SH, str(LANZADOR), str(script), *map(str, argumentos)],
            capture_output=True, encoding="utf-8", cwd=self.proyecto, timeout=limite,
        )

    def editar(self, ruta, buscar, reemplazar):
        ruta = self.carpeta / ruta
        texto = ruta.read_text(encoding="utf-8")
        self.assertIn(buscar, texto)
        ruta.write_text(texto.replace(buscar, reemplazar, 1), encoding="utf-8")

    def aprobar_prd(self):
        self.editar(self.prd, "estado: borrador", "estado: aprobado")


class TestCliArquitectura(ProyectoArq):
    def validar(self, *argumentos):
        return self.ejecutar(CLI, *(argumentos or (CARPETA,)))

    def test_el_ejemplo_es_valido(self):
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, EXITO, ""))

    def test_mutacion_sale_2_con_el_archivo_y_la_linea(self):
        self.editar(ADR_1, "estado: aceptado", "estado: firme")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        lineas = r.stdout.strip().splitlines()
        for linea in lineas:
            self.assertRegex(linea, LINEA_DE_ERROR)
        self.assertTrue(lineas[0].startswith(f"{ADR_1}: AQD-01 línea 3: "), lineas)

    def test_carpeta_inexistente_o_fuera_sale_2_sin_traza(self):
        shutil.copytree(self.carpeta, self.proyecto / "docs" / "otra")
        for carpeta in ("docs/arquitectura/no", "../fuera", ".", "docs/arquitectura", "docs/otra", "docs/ux/taller"):
            with self.subTest(carpeta=carpeta):
                r = self.validar(carpeta)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(f'La carpeta "{carpeta}" no existe o está fuera del proyecto', r.stdout)
                self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_estricto_con_un_adr_en_prueba_es_aqx_01(self):
        self.aprobar_prd()
        self.assertEqual(self.validar(CARPETA, "--estricto").returncode, 0)
        self.editar(ADR_1, "estado: aceptado", "estado: en-prueba")
        r = self.validar(CARPETA, "--estricto")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith(f"{ADR_1}: AQX-01 "), r.stdout)

    def test_un_documento_que_es_enlace_hacia_fuera_no_se_lee(self):
        fuera = self.proyecto.parent / "secreto.md"
        fuera.write_text("```mermaid\nflowchart TD\n  click secreto\n```\n", encoding="utf-8")
        ruta = self.carpeta / "seguridad.md"
        ruta.unlink()
        try:
            ruta.symlink_to(fuera)
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("seguridad.md: AQR-01", r.stdout)
        self.assertNotIn("AQG-02", r.stdout)

    def test_documento_no_utf8_o_con_bom(self):
        ruta = self.carpeta / "rfc.md"
        ruta.write_bytes(b"\xef\xbb\xbf" + ruta.read_bytes())
        self.assertEqual(self.validar().returncode, 0)
        ruta.write_bytes(b"\xff\xfe\x00")
        r = self.validar()
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("rfc.md: AQR-01", r.stdout)
        self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_una_pantalla_con_tilde_descompuesta_en_disco_existe(self):
        prototipo = self.proyecto / "docs" / "ux" / "taller" / "prototipo"
        shutil.copy(prototipo / "inicio.html", prototipo / unicodedata.normalize("NFD", "atención.html"))
        ficha = self.carpeta / F_001
        ficha.write_text(ficha.read_text(encoding="utf-8").replace("inicio.html", "atención.html"), encoding="utf-8")
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))

    def test_enlaces_hostiles_y_carpeta_vacia_no_dejan_traza(self):
        hostiles = f"\n[a]({'x' * 5000}.md) [b](%00.md) [c](%2e%2e/%2e%2e/%2e%2e/%2e%2e/etc/passwd)\n"
        with (self.carpeta / "rfc.md").open("a", encoding="utf-8") as rfc:
            rfc.write(hostiles)
        vacia = self.proyecto / "docs" / "arquitectura" / "vacia"
        vacia.mkdir()
        for carpeta, esperado in ((CARPETA, "rfc.md: AQR-05"), (vacia, "entrada.md: AQE-01")):
            with self.subTest(carpeta=carpeta):
                r = self.validar(carpeta)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(esperado, r.stdout)
                self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)

    def test_las_bitacoras_de_historia_pueden_contar_lo_que_ya_no_existe(self):
        self.editar(self.prd, "| FR-004 |", "| FR-009 |")
        for ficha in self.carpeta.rglob("*.md"):
            ficha.write_text(re.sub(r"\bFR-004\b", "FR-009", ficha.read_text(encoding="utf-8")), encoding="utf-8")
        (self.carpeta / "cambios.md").write_text("Se eliminó FR-004. [ficha](borrada.md)\n", encoding="utf-8")
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))

    def test_una_marca_en_revision_no_impide_aprobar(self):
        self.aprobar_prd()
        for bitacora in ("revision.md", "cambios.md"):
            (self.carpeta / bitacora).write_text("Había una marca [POR ACLARAR: x].\n", encoding="utf-8")
        r = self.validar(CARPETA, "--estricto")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))

    def test_mermaid_en_las_bitacoras_y_citas_en_decisiones_se_siguen_revisando(self):
        (self.carpeta / "cambios.md").write_text("```mermaid\nflowchart TD\n  click a\n```\n", encoding="utf-8")
        self.editar("decisiones.md", "(FR-003)", "(FR-099)")
        r = self.validar()
        self.assertIn("cambios.md: AQG-02", r.stdout)
        self.assertIn("decisiones.md: AQR-05", r.stdout)


class TestCasosFrontera(ProyectoArq):
    def validar(self, *argumentos):
        return self.ejecutar(CLI, *(argumentos or (CARPETA,)), limite=SEGUNDOS_DE_SOBRA)

    def assert_rechaza(self, resultado, *esperados):
        self.assertEqual((resultado.returncode, resultado.stderr), (2, ""), resultado.stdout)
        for linea in resultado.stdout.splitlines():
            self.assertRegex(linea, LINEA_DE_ERROR)
        for esperado in esperados:
            self.assertIn(esperado, resultado.stdout)

    def test_cada_archivo_vacio_se_nombra_con_su_codigo(self):
        casos = {
            "entrada.md": "UXE-01", "decisiones.md": "AQD-04", "README.md": "AQR-01", "rfc.md": "AQR-01",
            "modelo-de-datos.md": "AQR-01", "seguridad.md": "AQR-01", "contratos.md": "AQR-01",
            ADR_1: "AQD-01", F_001: "AQF-01",
        }
        for archivo, codigo in casos.items():
            with self.subTest(archivo=archivo):
                ruta = self.carpeta / archivo
                original = ruta.read_bytes()
                ruta.write_bytes(b"")
                self.assert_rechaza(self.validar(), f"{archivo}: {codigo} ")
                ruta.write_bytes(original)

    def test_todos_los_archivos_vacios_a_la_vez(self):
        for ruta in self.carpeta.rglob("*.md"):
            ruta.write_bytes(b"")
        self.assert_rechaza(self.validar(), "entrada.md: UXE-01 ", f"{ADR_1}: AQD-01 ", f"{F_001}: AQF-01 ")

    def test_sin_la_carpeta_de_adr_se_senala_a_quien_los_cita(self):
        shutil.rmtree(self.carpeta / "adr")
        self.assert_rechaza(self.validar(), "README.md: AQR-04 ", "rfc.md: AQR-05 ", f"{F_001}: AQR-05 ")

    def test_una_arquitectura_sin_ningun_adr_es_valida(self):
        shutil.rmtree(self.carpeta / "adr")
        for ruta in self.carpeta.rglob("*.md"):
            texto = ruta.read_text(encoding="utf-8")
            for patron, reemplazo in SIN_CITAS_DE_ADR:
                texto = re.sub(patron, reemplazo, texto)
            ruta.write_text(texto, encoding="utf-8")
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO.replace("2 ADR", "0 ADR")))

    def test_con_el_prd_borrado_solo_se_informa_la_fuente(self):
        self.prd.unlink()
        for argumentos in ((CARPETA,), (CARPETA, "--estricto")):
            with self.subTest(argumentos=argumentos):
                r = self.validar(*argumentos)
                self.assert_rechaza(r, 'entrada.md: UXE-02 línea 3: La fuente "docs/prd/taller/prd.md" no existe')
                self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)

    def test_un_prd_que_no_se_puede_leer_dice_por_que(self):
        casos = {
            "demasiado grande": (
                b"a" * (TAMANO_MAXIMO_BYTES + 1), AVISO_TAMANO.format(TAMANO_MAXIMO_BYTES + 1)
            ),
            "no es texto": (b"\xff\xfe\x00", "el archivo no está en UTF-8. Arreglo: "),
        }
        for nombre, (contenido, motivo) in casos.items():
            with self.subTest(caso=nombre):
                self.prd.write_bytes(contenido)
                r = self.validar()
                self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
                self.assert_rechaza(
                    r, f'entrada.md: UXE-02 línea 3: La fuente "docs/prd/taller/prd.md" no se pudo leer: {motivo}'
                )

    def test_una_ficha_sin_encabezado_dice_que_campos_faltan(self):
        ruta = self.carpeta / F_001
        _, _, cuerpo = ruta.read_text(encoding="utf-8").split("---\n", 2)
        ruta.write_text(cuerpo, encoding="utf-8")
        campos = ("id", "estado", "cubre", "pantallas", "adr", "entidades")
        self.assert_rechaza(
            self.validar(), *(f"{F_001}: AQF-01 línea 1: A la ficha le falta el campo {campo}." for campo in campos)
        )

    def test_un_documento_de_mas_de_1_mb_no_se_lee_y_se_nombra(self):
        relleno = b"a" * TAMANO_MAXIMO_BYTES
        for archivo, codigo in (("rfc.md", "AQR-01"), (F_001, "AQF-01"), ("notas.md", "AQR-01")):
            with self.subTest(archivo=archivo):
                ruta = self.carpeta / archivo
                original = ruta.read_bytes() if ruta.exists() else b"Notas.\n"
                ruta.write_bytes(original + relleno)
                peso = ruta.stat().st_size
                self.assert_rechaza(
                    self.validar(), f"{archivo}: {codigo} línea 1: No se pudo leer {archivo}: {AVISO_TAMANO.format(peso)}"
                )
                ruta.write_bytes(original)

    def test_carpetas_con_espacios_y_tildes(self):
        self.proyecto = self.proyecto.rename(self.proyecto.with_name("Mi proyecto ñandú"))
        for raiz in ("arquitectura", "prd", "ux"):
            (self.proyecto / "docs" / raiz / "taller").rename(self.proyecto / "docs" / raiz / "Taller de José")
        self.carpeta = self.proyecto / "docs" / "arquitectura" / "Taller de José"
        fichas = self.carpeta / "funcionalidades"
        (fichas / "F-001-programar-recordatorio").rename(fichas / "F-001-atención rápida")
        for ruta in self.carpeta.rglob("*.md"):
            texto = ruta.read_text(encoding="utf-8").replace("/taller", "/Taller de José")
            texto = texto.replace("F-001-programar-recordatorio", "F-001-atenci%C3%B3n%20r%C3%A1pida")
            ruta.write_text(texto, encoding="utf-8")
        carpeta = "docs/arquitectura/Taller de José"
        r = self.validar(carpeta)
        self.assertEqual((r.returncode, r.stdout.strip(), r.stderr), (0, EXITO, ""))
        r = self.ejecutar(IMPACTO, carpeta, "Negocio")
        self.assertEqual(r.stdout.splitlines(), ["funcionalidades/F-001-atención rápida/ficha.md", F_002])

    def test_con_fin_de_linea_de_windows_da_lo_mismo(self):
        for ruta in (*self.carpeta.rglob("*.md"), self.prd):
            unix = ruta.read_bytes().replace(b"\r\n", b"\n")
            ruta.write_bytes(unix.replace(b"\n", b"\r\n"))
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))
        ruta = self.carpeta / ADR_1
        ruta.write_bytes(ruta.read_bytes().replace(b"estado: aceptado", b"estado: firme"))
        self.assert_rechaza(self.validar(), f"{ADR_1}: AQD-01 línea 3: ")

    def test_cien_fichas_se_validan_a_tiempo(self):
        modelo = (self.carpeta / F_001).read_text(encoding="utf-8")
        existentes = len(list((self.carpeta / "funcionalidades").iterdir()))
        for numero in range(existentes + 1, CIEN_FICHAS + 1):
            ruta = self.carpeta / "funcionalidades" / f"F-{numero:03}-copia" / "ficha.md"
            ruta.parent.mkdir()
            ruta.write_text(modelo.replace("F-001", f"F-{numero:03}"), encoding="utf-8")
        r = self.validar()
        esperado = EXITO.replace("5 funcionalidades", f"{CIEN_FICHAS} funcionalidades")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, esperado))


class TestSinPrdNiInterfaz(ProyectoArq):
    def test_un_spec_o_una_tarea_sin_pantallas_se_valida_sin_prd_ni_ux(self):
        shutil.rmtree(self.proyecto / "docs" / "prd")
        shutil.rmtree(self.proyecto / "docs" / "ux")
        for ruta in self.carpeta.rglob("*.md"):
            texto = self.con_ids_del_pedido(ruta.read_text(encoding="utf-8"))
            ruta.write_text(re.sub(TABLA_DE_PANTALLAS, r"\1No aplica: nadie lo ve.\n", texto), encoding="utf-8")
        entrada = self.carpeta / "entrada.md"
        _, _, cuerpo = entrada.read_text(encoding="utf-8").split("---\n", 2)
        for tipo in ("spec", "tarea"):
            with self.subTest(tipo=tipo):
                cabecera = f"---\ntipo: {tipo}\nux: sin-interfaz\nproyecto: nuevo\nfecha: 2026-12-22\n---\n"
                entrada.write_text(f"{cabecera}\n{PEDIDO}{cuerpo}", encoding="utf-8")
                r = self.ejecutar(CLI, CARPETA)
                self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))

    def con_ids_del_pedido(self, texto):
        """Las 5 US y las 8 FR del ejemplo pasan a ser T-001 a T-013; un pedido no tiene NFR ni RES."""
        texto = re.sub(r"\b(?:NFR|RES)-\d{3}", "T-001", texto)
        texto = re.sub(r"\bUS-(\d{3})", r"T-\1", texto)
        texto = re.sub(r"\bFR-(\d{3})", lambda id_fr: f"T-{int(id_fr[1]) + HISTORIAS_DEL_EJEMPLO:03}", texto)
        return re.sub(r"(?m)^pantallas: .*$", "pantallas:", texto)


class TestCarpetaDeUx(ProyectoArq):
    def test_un_archivo_en_lugar_de_la_carpeta_de_ux_es_aqe_03(self):
        self.editar("entrada.md", "ux: docs/ux/taller", "ux: docs/prd/taller/prd.md")
        r = self.ejecutar(CLI, CARPETA)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("entrada.md: AQE-03 ", r.stdout)


class TestCosteDeLaLectura(ProyectoArq):
    def test_un_archivo_hostil_cercano_al_limite_valida_en_pocos_segundos(self):
        hostiles = {
            "comentarios sin cerrar": "<!-- x\n",
            "comentarios en una línea": "<!--",
            "codigo sin cerrar": "` `` ",
        }
        ruta = self.carpeta / "seguridad.md"
        for nombre, trozo in hostiles.items():
            with self.subTest(caso=nombre):
                texto = trozo * (TAMANO_MAXIMO_BYTES * 9 // 10 // len(trozo))
                ruta.write_text(f"Reglas.\n\n{texto}", encoding="utf-8")
                r = self.ejecutar(CLI, CARPETA, limite=SEGUNDOS_DE_SOBRA)
                self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)
                self.assertIn(r.returncode, (0, 2))


class TestCliImpacto(ProyectoArq):
    def impacto(self, *argumentos):
        r = self.ejecutar(IMPACTO, CARPETA, *argumentos)
        self.assertNotIn(AVISO_TRAZA, r.stdout + r.stderr)
        return r

    def test_una_ruta_por_linea(self):
        r = self.impacto("Negocio")
        self.assertEqual((r.returncode, r.stdout.splitlines()), (0, [F_001, F_002]), r.stderr)

    def test_lo_que_nadie_usa_lo_dice(self):
        self.editar("modelo-de-datos.md", "### Negocio", "### Sobra\n\n### Negocio")
        r = self.impacto("Sobra")
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "Nada más lo usa"))

    def test_objetivo_o_carpeta_inexistente_sale_2(self):
        r = self.impacto("ADR-999")
        self.assertEqual(r.returncode, 2)
        self.assertIn("ADR-999", r.stdout)
        self.assertEqual(self.ejecutar(IMPACTO, "../fuera", "ADR-001").returncode, 2)
        self.assertEqual(self.impacto().returncode, 2)
        self.assertEqual(self.impacto("ADR-001", "--desde-version", "1").returncode, 2)
        self.assertEqual(self.impacto("--desde-version", "uno").returncode, 2)

    def test_desde_version_lista_lo_afectado_por_el_cambio_del_prd(self):
        self.editar(self.prd, "version: 1", "version: 2")
        texto = self.prd.read_text(encoding="utf-8").rstrip("\n")
        fila = "| 2 | 2026-12-22 | Ana Torres | Cambia el aviso | FR-004 | prd | |"
        self.prd.write_text(f"{texto}\n{fila}\n", encoding="utf-8")
        r = self.impacto("--desde-version", "1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(F_002, r.stdout.splitlines())

    def test_un_documento_ilegible_se_nombra_y_sale_2(self):
        (self.carpeta / F_002).write_bytes(b"\xff\xfe\x00")
        r = self.impacto("Negocio")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        lineas = r.stdout.splitlines()
        self.assertEqual(lineas[0], F_001)
        self.assertTrue(lineas[1].startswith(f"No se pudo leer {F_002}: "), lineas)

    def test_sin_rutas_y_con_ilegibles_no_dice_que_nadie_lo_usa(self):
        self.editar("modelo-de-datos.md", "### Negocio", "### Sobra\n\n### Negocio")
        (self.carpeta / F_002).write_bytes(b"\xff\xfe\x00")
        r = self.impacto("Sobra")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Nada más lo usa", r.stdout)

    def test_desde_version_sin_prd_sale_2(self):
        self.prd.unlink()
        r = self.impacto("--desde-version", "1")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("PRD", r.stdout)


if __name__ == "__main__":
    unittest.main()

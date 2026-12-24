"""Entradas hostiles por las CLI de arquitectura: rutas, enlaces, metacaracteres y Mermaid."""
import os
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path

from tests.contexto import SCRIPTS
from tests.e2e.test_arquitectura_cli import (
    ADR_1, AVISO_TRAZA, CARPETA, CLI, EXITO, F_001, IMPACTO, ProyectoArq,
)

EN_WINDOWS = os.name == "nt"
UNIDAD_WINDOWS = "Z:"
# Cada ruta sale de la carpeta desde la que se lee.
RUTAS_QUE_SALEN = (
    "../fuera/{nombre}", "docs/../../fuera/{nombre}", "..\\fuera\\{nombre}",
    f"{UNIDAD_WINDOWS}/fuera/{{nombre}}", f"{UNIDAD_WINDOWS}\\fuera\\{{nombre}}",
)
ENTIDAD_CON_METACARACTERES = "Cobro (mora)+ [x]"

# (contenido del documento, línea del error)
MERMAID_PROHIBIDO = (
    ('```mermaid\nflowchart LR\n  A --> B\n  click A href "https://ejemplo.com"\n```', 4),
    ('```mermaid\n%%{init: {"securityLevel": "loose"}}%%\nflowchart LR\n  A --> B\n```', 2),
    ('```mermaid\nflowchart LR\n  A["<img src=x onerror=alert(1)>"]\n```', 3),
    ('```mermaid\nflowchart LR\n  A["javascript:alert(1)"]\n```', 3),
    ('```mermaid\nflowchart LR\n  A@{ img: "https://ejemplo.com/a.png" }\n```', 3),
    ("```mermaid\nsequenceDiagram\n  A->>B: x\n  link A: Panel @ https://ejemplo.com\n```", 4),
    ("```mermaid\ngitGraph\n  commit\n```", 1),
    ("```mermaid\n```", 1),
    ("```mermaid\nflowchart LR\n  A --> B\n\n## Lo que sigue", 1),
    ("- a\n\n    ```mermaid\n    flowchart LR\n      A --> B\n    ```", 3),
    ('<pre lang="mermaid">\nflowchart LR\n</pre>', 1),
    ('```mermaid\nflowchart LR\n  A --> B\r  click A href "https://ejemplo.com"\n```', 4),
    ('Antes\r```mermaid\rflowchart LR\r  A["<img src=x onerror=alert(1)>"]\r```', 4),
)
MERMAID_PERMITIDO = '```mermaid\nflowchart LR\n  A["Haz click<br/>en Guardar"] --> B["texto, click aquí"]\n```'


def copiar_en(destino, original):
    """Fuera de Windows, `Z:` y `\\` son nombres corrientes: también allí se puede dejar la copia."""
    if destino.exists() or (EN_WINDOWS and destino.drive == UNIDAD_WINDOWS):
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    (shutil.copytree if original.is_dir() else shutil.copy)(original, destino)


class ProyectoHostil(ProyectoArq):
    def validar(self):
        return self.ejecutar(CLI, CARPETA)

    def assert_rechaza(self, resultado, esperado):
        self.assertEqual((resultado.returncode, resultado.stderr), (2, ""), resultado.stdout)
        self.assertIn(esperado, resultado.stdout)
        self.assertNotIn(str(SCRIPTS), resultado.stdout)


@dataclass(frozen=True)
class CampoHostil:
    """Un campo que nombra una ruta: el archivo donde está, su valor bueno y el error si la ruta sale."""
    archivo: str
    nombre: str
    valor: str
    error: str


class TestRutasQueSalen(ProyectoHostil):
    """En cada ruta hay una copia válida: si se siguiera, la carpeta validaría."""

    def probar(self, campo, base, original):
        rutas = (plantilla.format(nombre=original.name) for plantilla in RUTAS_QUE_SALEN)
        for ruta in (*rutas, str(original)):
            with self.subTest(ruta=ruta):
                copiar_en(base / ruta, original)
                bueno = (self.carpeta / campo.archivo).read_bytes()
                self.editar(campo.archivo, f"{campo.nombre}: {campo.valor}\n", f"{campo.nombre}: {ruta}\n")
                self.assert_rechaza(self.validar(), campo.error)
                (self.carpeta / campo.archivo).write_bytes(bueno)

    def test_fuente(self):
        campo = CampoHostil("entrada.md", "fuente", "docs/prd/taller/prd.md", "sale de la carpeta del proyecto")
        self.probar(campo, self.proyecto, self.prd)

    def test_ux(self):
        campo = CampoHostil("entrada.md", "ux", "docs/ux/taller", "entrada.md: AQE-03 línea 5: ")
        self.probar(campo, self.proyecto, self.proyecto / campo.valor)

    def test_pantallas(self):
        campo = CampoHostil(F_001, "pantallas", "inicio.html", f"{F_001}: AQF-03 línea 5: ")
        prototipo = self.proyecto / "docs" / "ux" / "taller" / "prototipo"
        self.probar(campo, prototipo, prototipo / campo.valor)


class TestEnlacesSimbolicosQueSalen(ProyectoHostil):
    def test_no_se_sigue_ninguno(self):
        """Cada pieza se muda fuera del proyecto y se enlaza: seguirla daría una carpeta válida."""
        casos = {
            f"{CARPETA}/adr": "README.md: AQR-04 ",
            f"{CARPETA}/{ADR_1}": f"{ADR_1}: AQD-01 ",
            f"{CARPETA}/funcionalidades": "funcionalidades: AQF-02 ",
            f"{CARPETA}/{F_001}": f"{F_001}: AQF-01 ",
            Path(CARPETA, F_001).parent.as_posix(): f"{F_001}: AQF-01 ",
            f"{CARPETA}/entrada.md": "entrada.md: AQE-01 ",
            CARPETA: "no existe o está fuera del proyecto",
            "docs/prd/taller": "entrada.md: UXE-02 ",
            "docs/ux/taller": "entrada.md: AQE-03 ",
            "docs/ux/taller/prototipo/inicio.html": f"{F_001}: AQF-03 ",
        }
        for relativa, error in casos.items():
            with self.subTest(enlace=relativa):
                ruta, fuera = self.proyecto / relativa, self.proyecto.parent / "fuera"
                ruta.rename(fuera)
                try:
                    self.enlazar(ruta, fuera)
                    r = self.validar()
                    self.assert_rechaza(r, error)
                    self.assertNotIn(str(fuera), r.stdout)
                finally:
                    ruta.unlink(missing_ok=True)
                    fuera.rename(ruta)

    def test_un_enlace_a_si_mismo_no_cuelga_ni_deja_traza(self):
        self.enlazar(self.carpeta / "bucle.md", Path("bucle.md"))
        self.assert_rechaza(self.validar(), "bucle.md: AQR-01 ")

    def enlazar(self, ruta, destino):
        try:
            ruta.symlink_to(destino, target_is_directory=destino.is_dir())
        except (OSError, NotImplementedError):
            self.skipTest("no se pueden crear enlaces simbólicos")


class TestMetacaracteresEnImpacto(ProyectoHostil):
    def impacto(self, objetivo):
        return self.ejecutar(IMPACTO, CARPETA, objetivo)

    def test_una_entidad_con_metacaracteres_se_busca_tal_cual(self):
        self.editar("modelo-de-datos.md", "### Negocio", f"### {ENTIDAD_CON_METACARACTERES}\n\n### Negocio")
        self.editar(F_001, "entidades: Negocio", f"entidades: {ENTIDAD_CON_METACARACTERES}, Negocio")
        r = self.impacto(ENTIDAD_CON_METACARACTERES)
        self.assertEqual((r.returncode, r.stdout.splitlines(), r.stderr), (0, [F_001], ""))

    def test_un_patron_no_encuentra_lo_que_no_se_llama_asi(self):
        # Llevan un espacio para que la consola de Windows no los expanda como nombres de archivo.
        for objetivo in ("(Negocio| x)", "Negocio ?", "(ADR-001| x)", "US-00. ?", "[ (", "(a+ ?)+$"):
            with self.subTest(objetivo=objetivo):
                self.assert_rechaza(self.impacto(objetivo), f'"{objetivo}" no existe en esta arquitectura')


class TestMermaidPorLaCli(ProyectoHostil):
    def test_cada_contenido_prohibido_es_aqg_02_en_su_linea(self):
        for numero, (contenido, _) in enumerate(MERMAID_PROHIBIDO):
            (self.carpeta / f"dibujo-{numero}.md").write_bytes(f"{contenido}\n".encode("utf-8"))
        r = self.validar()
        self.assertEqual((r.returncode, r.stderr), (2, ""))
        for numero, (contenido, linea) in enumerate(MERMAID_PROHIBIDO):
            with self.subTest(contenido=contenido):
                self.assertIn(f"dibujo-{numero}.md: AQG-02 línea {linea}: ", r.stdout)

    def test_un_salto_y_la_palabra_click_en_una_etiqueta_pasan(self):
        (self.carpeta / "dibujo.md").write_text(f"{MERMAID_PERMITIDO}\n", encoding="utf-8")
        r = self.validar()
        self.assertEqual((r.returncode, r.stdout.strip()), (0, EXITO))


class TestMensajesSinDatosInternos(ProyectoHostil):
    def test_ni_trazas_ni_rutas_de_la_maquina(self):
        """Con cada archivo ilegible, los mensajes solo llevan rutas relativas a la carpeta."""
        for ruta in self.carpeta.rglob("*.md"):
            ruta.write_bytes(b"\xff\xfe\x00")
        for script, argumentos in ((CLI, ()), (IMPACTO, ("Negocio",)), (IMPACTO, ("--desde-version", "1"))):
            with self.subTest(script=script.name, argumentos=argumentos):
                r = self.ejecutar(script, CARPETA, *argumentos)
                self.assert_rechaza(r, f"No se pudo leer {F_001}: ")
                self.assertNotIn(self.proyecto.parent.name, r.stdout)
                self.assertNotIn(AVISO_TRAZA, r.stdout)


if __name__ == "__main__":
    unittest.main()

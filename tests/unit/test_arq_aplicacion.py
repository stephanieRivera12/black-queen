"""Caso de uso: la carpeta completa de arquitectura, leída a través de los puertos."""
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import RUTA_EJEMPLO_ARQUITECTURA, RUTA_EJEMPLOS_UX, leer_ejemplo, leer_ejemplo_ux
from arquitectura_validador.aplicacion.informe import formatear_arq
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.aplicacion.validar import validar_arquitectura
from arquitectura_validador.dominio.reglas.cierre import reglas_cierre
from arquitectura_validador.dominio.tipos import FaseArquitectura
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.dominio.tipos import Modo

PRD = "docs/prd/taller/prd.md"
EXITO = "OK: arquitectura válida · 2 ADR · 5 funcionalidades · 13/13 cubiertos"
F1 = "funcionalidades/F-001-programar-recordatorio/ficha.md"
ADR1 = "adr/ADR-001-monolito-modular.md"
GENERALES = ("README.md", "rfc.md", "modelo-de-datos.md", "seguridad.md", "contratos.md")


def archivos_del_ejemplo():
    return {
        ruta.relative_to(RUTA_EJEMPLO_ARQUITECTURA).as_posix(): ruta.read_text(encoding="utf-8")
        for ruta in RUTA_EJEMPLO_ARQUITECTURA.rglob("*.md")
    }


class LectorEnMemoria:
    def __init__(self, archivos):
        self.archivos = archivos

    def texto(self, relativa):
        try:
            return self.archivos[relativa.as_posix()]
        except KeyError:
            raise ArchivoIlegible("no existe")

    def existe(self, relativa):
        ruta = relativa.as_posix()
        return any(nombre == ruta or nombre.startswith(ruta + "/") for nombre in self.archivos)

    def _rutas(self, condicion):
        return tuple(Path(n) for n in sorted(self.archivos) if condicion(Path(n)))

    def adrs(self):
        return self._rutas(lambda r: r.parts[0] == "adr")

    def fichas(self):
        return self._rutas(lambda r: r.parts[0] == "funcionalidades" and r.name == "ficha.md")

    def documentos(self):
        return self._rutas(lambda r: True)


class ProyectoEnMemoria:
    def __init__(self, prd=None):
        self.texto_prd = leer_ejemplo() if prd is None else prd
        self.texto_ux = leer_ejemplo_ux("entrada.md")
        self.rutas = {"docs/ux/taller", PRD} | {
            f"docs/ux/taller/prototipo/{p.name}" for p in (RUTA_EJEMPLOS_UX / "prototipo").glob("*.html")
        }

    def prd(self, fuente):
        return self.texto_prd if fuente == PRD else None

    def entrada_ux(self, carpeta):
        return self.texto_ux if carpeta == "docs/ux/taller" else None

    def existe(self, relativa):
        return relativa in self.rutas

    def es_carpeta(self, relativa):
        return relativa == "docs/ux/taller"


def validar(archivos, fase=FaseArquitectura.COMPLETA, modo=Modo.NORMAL, prd=None):
    return validar_arquitectura(LecturaArq(LectorEnMemoria(archivos), ProyectoEnMemoria(prd)), fase, modo)


def lineas(*args, **kwargs):
    return formatear_arq(validar(*args, **kwargs))


def cambiado(archivo, buscar, reemplazar, archivos=None):
    archivos = dict(archivos or archivos_del_ejemplo())
    assert buscar in archivos[archivo], buscar
    archivos[archivo] = archivos[archivo].replace(buscar, reemplazar, 1)
    return archivos


def codigos(resultado):
    return sorted({(e.ruta.as_posix(), e.error.codigo) for e in resultado.errores})


def sin(prefijo, archivos=None):
    return {n: t for n, t in (archivos or archivos_del_ejemplo()).items() if not n.startswith(prefijo)}


class CarpetaCompletaTest(unittest.TestCase):
    def test_el_ejemplo_es_valido_y_cuenta_lo_que_tiene(self):
        self.assertEqual(lineas(archivos_del_ejemplo()), (EXITO,))

    def test_cada_error_lleva_su_archivo_y_su_linea(self):
        archivos = cambiado(ADR1, "estado: aceptado", "estado: firme")
        linea = archivos[ADR1].split("\n").index("estado: firme") + 1
        self.assertTrue(lineas(archivos)[0].startswith(f"{ADR1}: AQD-01 línea {linea}: "), lineas(archivos))

    def test_cada_archivo_general_ausente_es_un_aqr_01(self):
        for archivo in GENERALES:
            with self.subTest(archivo=archivo):
                errores = validar(sin(archivo)).errores
                propios = [e.error.codigo for e in errores if e.ruta.as_posix() == archivo]
                self.assertEqual(propios, ["AQR-01"])

    def test_con_un_general_ausente_las_demas_reglas_siguen(self):
        archivos = cambiado(ADR1, "estado: aceptado", "estado: firme", sin("seguridad.md"))
        self.assertIn((ADR1, "AQD-01"), codigos(validar(archivos)))

    def test_entrada_y_decisiones_ausentes_se_informan(self):
        self.assertIn(("entrada.md", "AQE-01"), codigos(validar(sin("entrada.md"))))
        self.assertIn(("decisiones.md", "AQD-04"), codigos(validar(sin("decisiones.md"))))

    def test_mermaid_se_revisa_en_cualquier_documento(self):
        for archivo in ("entrada.md", "decisiones.md", "cambios.md"):
            with self.subTest(archivo=archivo):
                archivos = archivos_del_ejemplo()
                archivos[archivo] = archivos.get(archivo, "") + "\n```mermaid\nflowchart TD\n  click a\n```\n"
                self.assertIn((archivo, "AQG-02"), codigos(validar(archivos)))


class FasesTest(unittest.TestCase):
    def test_general_pasa_sin_fichas(self):
        self.assertTrue(validar(sin("funcionalidades/"), FaseArquitectura.GENERAL).valido,
                        lineas(sin("funcionalidades/"), FaseArquitectura.GENERAL))

    def test_funcionalidad_pasa_con_una_sola_ficha_y_completa_no(self):
        archivos = {**sin("funcionalidades/"), F1: archivos_del_ejemplo()[F1]}
        self.assertEqual(lineas(archivos, FaseArquitectura.FUNCIONALIDAD)[0][:3], "OK:")
        self.assertIn(("funcionalidades", "AQF-02"), codigos(validar(archivos)))

    def test_funcionalidad_valida_las_fichas_que_hay(self):
        archivos = cambiado(F1, "estado: aprobado", "estado: listo")
        self.assertIn((F1, "AQF-01"), codigos(validar(archivos, FaseArquitectura.FUNCIONALIDAD)))

    def test_una_fr_sin_ficha_tambien_es_aqf_02(self):
        archivos = cambiado(F1, "FR-001, ", "")
        mensajes = [l for l in lineas(archivos) if "AQF-02" in l]
        self.assertEqual(len(mensajes), 1, lineas(archivos))
        self.assertIn("FR-001", mensajes[0])


class EntradaTest(unittest.TestCase):
    def test_la_fuente_inexistente_o_fuera_es_uxe_02(self):
        for fuente in ("docs/prd/otro/prd.md", "../prd.md"):
            with self.subTest(fuente=fuente):
                archivos = cambiado("entrada.md", PRD, fuente)
                self.assertIn(("entrada.md", "UXE-02"), codigos(validar(archivos)))

    def test_con_pedido_los_obligatorios_son_las_tareas(self):
        archivos = archivos_del_ejemplo()
        archivos["entrada.md"] = (
            "---\ntipo: spec\nux: sin-interfaz\nproyecto: nuevo\nfecha: 2026-12-22\n---\n\n"
            "## Pedido\n- T-001 — Programar\n"
        )
        mensajes = lineas(archivos)
        self.assertTrue(any("AQF-02" in l and "T-001" in l for l in mensajes), mensajes)
        self.assertFalse(any("AQF-02" in l and "US-" in l for l in mensajes), mensajes)
        self.assertTrue(any("AQF-03" in l and "inicio.html" in l for l in mensajes), mensajes)

    def test_un_retorno_de_carro_suelto_no_esconde_un_pedido(self):
        archivos = archivos_del_ejemplo()
        archivos["entrada.md"] = (
            "---\ntipo: spec\nux: sin-interfaz\nproyecto: nuevo\nfecha: 2026-12-22\n---\n\n"
            "## Pedido\n- T-001 — Programar\r- T-002 — Cancelar\n"
        )
        mensajes = lineas(archivos)
        self.assertTrue(any("AQF-02" in l and "T-002" in l for l in mensajes), mensajes)

    def test_una_pantalla_no_sale_de_prototipo(self):
        for nombre in ("../prototipo/inicio.html", "../../taller", "."):
            with self.subTest(nombre=nombre):
                archivos = cambiado(F1, "pantallas: inicio.html", f"pantallas: {nombre}")
                self.assertIn((F1, "AQF-03"), codigos(validar(archivos)))

    def test_el_prd_que_cambia_a_mitad_de_la_fase(self):
        prd = leer_ejemplo().replace("version: 1", "version: 2").replace("| FR-004 |", "| FR-009 |")
        mensajes = lineas(archivos_del_ejemplo(), prd=prd)
        for codigo, identificador in (("AQE-02", "2"), ("AQR-05", "FR-004"), ("AQF-02", "FR-009")):
            self.assertTrue(any(codigo in l and identificador in l for l in mensajes), (codigo, mensajes))


class EnlacesTest(unittest.TestCase):
    def con_enlace(self, texto, archivo=F1):
        archivos = archivos_del_ejemplo()
        archivos[archivo] += f"\n{texto}\n"
        linea = len(archivos[archivo].split("\n")) - 1
        hallados = [(e.ruta.as_posix(), e.error.codigo, e.error.linea) for e in validar(archivos).errores]
        return hallados, (archivo, "AQR-05", linea)

    def test_un_enlace_relativo_a_un_archivo_ausente_es_aqr_05(self):
        for texto in (
            "[a](no-existe.md)", "[a](../../adr/ADR-001-otro.md#x)", "![a](<no existe.png>)",
            "[ref]: ./no-existe.md", "[a](../../../../../../fuera.md)", "[a](/etc/passwd)",
        ):
            with self.subTest(texto=texto):
                hallados, esperado = self.con_enlace(texto)
                self.assertEqual(hallados, [esperado])

    def test_lo_que_no_es_un_archivo_de_la_carpeta_se_ignora(self):
        for texto in (
            "[a](https://a.com/x.md)", "[a](mailto:a@b.co)", "[a](#permisos)", "`[a](no-existe.md)`",
            "<!-- [a](no-existe.md) -->", "```\n[a](no-existe.md)\n```", "[a](../../../../prd/taller/prd.md)",
            "[a](../../rfc.md \"RFC\")", "[a](../../%72fc.md)", "[a](../../adr/)",
        ):
            with self.subTest(texto=texto):
                self.assertEqual(self.con_enlace(texto)[0], [])


class CierreTest(unittest.TestCase):
    def test_estricto_con_un_adr_en_prueba_es_aqx_01(self):
        archivos = cambiado(ADR1, "estado: aceptado", "estado: en-prueba")
        prd = leer_ejemplo().replace("estado: borrador", "estado: aprobado")
        self.assertEqual(codigos(validar(archivos, modo=Modo.ESTRICTO, prd=prd)), [(ADR1, "AQX-01")])
        self.assertTrue(validar(archivos, prd=prd).valido)

    def test_estricto_exige_todo_cerrado(self):
        prd = leer_ejemplo().replace("estado: borrador", "estado: aprobado")
        self.assertTrue(validar(archivos_del_ejemplo(), modo=Modo.ESTRICTO, prd=prd).valido)
        casos = (
            (ADR1, cambiado(ADR1, "estado: aceptado", "estado: propuesto"), prd),
            ("decisiones.md", cambiado("decisiones.md", "| descartada |", "| pendiente |"), prd),
            ("rfc.md", cambiado("rfc.md", "## Supuestos", "[POR ACLARAR: x]\n\n## Supuestos"), prd),
            ("entrada.md", archivos_del_ejemplo(), leer_ejemplo()),
        )
        for archivo, archivos, texto_prd in casos:
            with self.subTest(archivo=archivo):
                errores = validar(archivos, modo=Modo.ESTRICTO, prd=texto_prd).errores
                self.assertEqual([(e.ruta.as_posix(), e.error.codigo) for e in errores], [(archivo, "AQX-01")])

    def test_lo_que_confirma_la_usuaria_en_la_entrada_no_estorba_ni_en_estricto(self):
        archivos = archivos_del_ejemplo()
        archivos["entrada.md"] += (
            "\n## Restricciones\n\n| ID | Restricción | Origen | Tipo |\n|---|---|---|---|\n"
            "| RT-001 | Todo en un solo servidor | La usuaria | preferida |\n"
            "\n## Detectado\n\n- Usa PostgreSQL: `docker-compose.yml`.\n"
            "\n## Respuestas\n\n- ¿A qué hora salen los avisos? \"A las nueve\".\n"
        )
        prd = leer_ejemplo().replace("estado: borrador", "estado: aprobado")
        self.assertEqual(lineas(archivos, modo=Modo.ESTRICTO, prd=prd), (EXITO,))

    def test_sin_prd_no_hay_prd_que_aprobar(self):
        self.assertEqual(reglas_cierre((), None), ())


if __name__ == "__main__":
    unittest.main()

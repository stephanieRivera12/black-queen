"""Qué hay que repasar cuando cambia una pieza o el PRD."""
import unicodedata
import unittest

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo
from tests.unit.test_arq_aplicacion import (
    F1, LectorEnMemoria, ProyectoEnMemoria, archivos_del_ejemplo, cambiado,
)
from arquitectura_validador.aplicacion.impacto import impacto_de, impacto_desde_version
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.dominio.impacto import ids_cambiados
from prd_validador.aplicacion.puertos import ArchivoIlegible
from prd_validador.dominio.markdown import parsear

F = {n: f"funcionalidades/F-00{n}-{nombre}/ficha.md" for n, nombre in (
    (1, "programar-recordatorio"), (2, "enviar-recordatorio"), (3, "dejar-de-recibir"),
    (4, "ver-estado"), (5, "registrar-pago"),
)}
FILA_2 = "| 2 | 2026-12-22 | Ana Torres | Cambia el aviso | FR-004, FR-009 | prd | |"


def prd_cambiado():
    prd = leer_ejemplo().replace("version: 1", "version: 2").replace("| FR-004 |", "| FR-009 |")
    return prd.rstrip("\n") + f"\n{FILA_2}\n"


class LectorConIlegible(LectorEnMemoria):
    def __init__(self, archivos, ilegible):
        super().__init__(archivos)
        self.ilegible = ilegible

    def texto(self, relativa):
        if relativa.as_posix() == self.ilegible:
            raise ArchivoIlegible("no es UTF-8")
        return super().texto(relativa)


def lectura(archivos=None, prd=None):
    return LecturaArq(LectorEnMemoria(archivos or archivos_del_ejemplo()), ProyectoEnMemoria(prd))


def rutas(objetivo, archivos=None, prd=None):
    hallados = impacto_de(objetivo, lectura(archivos, prd)).rutas
    return None if hallados is None else [r.as_posix() for r in hallados]


class ImpactoTest(unittest.TestCase):
    def test_un_adr_lo_usan_readme_rfc_y_sus_fichas_no_las_bitacoras(self):
        esperado = ["README.md", *(F[n] for n in (1, 2, 3, 4, 5)), "rfc.md"]
        self.assertEqual(rutas("ADR-002"), esperado)

    def test_una_entidad_lista_las_fichas_que_la_nombran(self):
        self.assertEqual(rutas("Negocio"), [F[1], F[2]])

    def test_una_funcionalidad_la_usan_quienes_la_enlazan_o_citan(self):
        self.assertEqual(rutas("F-005"), ["README.md", "entrada.md", F[2], "rfc.md"])

    def test_una_entidad_con_tilde_descompuesta_coincide(self):
        archivos = cambiado("modelo-de-datos.md", "### Negocio", "### Vehículo")
        archivos = cambiado(F1, "entidades: Negocio", "entidades: Vehículo", archivos)
        self.assertEqual(rutas(unicodedata.normalize("NFD", "Vehículo"), archivos), [F[1]])

    def test_lo_definido_que_nadie_usa_da_vacio_y_lo_inexistente_none(self):
        self.assertEqual(rutas("Sobra", cambiado("modelo-de-datos.md", "### Negocio", "### Sobra\n\n### Negocio")), [])
        for objetivo in ("ADR-999", "Fantasma", "FR-099"):
            with self.subTest(objetivo=objetivo):
                self.assertIsNone(rutas(objetivo))

    def test_una_lista_que_solo_declara_la_ux_existe_aunque_nadie_la_use(self):
        archivos = cambiado(F[4], "| L-001 |", "| otra |")
        self.assertEqual(rutas("L-001", archivos), [])
        self.assertIsNone(rutas("L-009", archivos))

    def test_un_enlace_a_la_carpeta_de_la_ficha_cuenta_como_enlace_a_la_ficha(self):
        for destino in ("funcionalidades/F-005-registrar-pago/", "funcionalidades/F-005-registrar-pago"):
            with self.subTest(destino=destino):
                archivos = archivos_del_ejemplo()
                archivos["seguridad.md"] += f"\n[pago]({destino})\n"
                self.assertIn("seguridad.md", rutas("F-005", archivos))

    def test_un_enlace_a_la_carpeta_de_los_adr_no_cuenta_para_cada_adr(self):
        archivos = archivos_del_ejemplo()
        archivos["seguridad.md"] += "\n[decisiones](adr/)\n"
        self.assertNotIn("seguridad.md", rutas("ADR-001", archivos))

    def test_una_carpeta_descompuesta_en_disco_coincide_con_el_enlace_compuesto(self):
        for forma_en_disco, forma_en_el_enlace in (("NFD", "NFC"), ("NFC", "NFD")):
            with self.subTest(disco=forma_en_disco):
                carpeta = "funcionalidades/F-006-atención"
                archivos = archivos_del_ejemplo()
                ficha = f"{unicodedata.normalize(forma_en_disco, carpeta)}/ficha.md"
                archivos[ficha] = "---\nid: F-006\n---\n"
                enlace = unicodedata.normalize(forma_en_el_enlace, carpeta)
                archivos["seguridad.md"] += f"\n[a](<{enlace}/ficha.md>)\n"
                self.assertEqual(rutas("F-006", archivos), ["seguridad.md"])


class IlegiblesTest(unittest.TestCase):
    def test_nombra_lo_que_no_pudo_leer_y_da_lo_que_si(self):
        lector = LectorConIlegible(archivos_del_ejemplo(), F[2])
        impacto = impacto_de("Negocio", LecturaArq(lector, ProyectoEnMemoria()))
        self.assertEqual([r.as_posix() for r in impacto.rutas], [F[1]])
        self.assertEqual(impacto.ilegibles, (f"No se pudo leer {F[2]}: no es UTF-8",))

    def test_un_general_que_no_existe_no_es_un_documento_ilegible(self):
        archivos = archivos_del_ejemplo()
        del archivos["seguridad.md"]
        self.assertEqual(impacto_de("Negocio", lectura(archivos)).ilegibles, ())


class CambiosDelPrdTest(unittest.TestCase):
    def test_los_ids_de_las_versiones_posteriores(self):
        prd = parsear(prd_cambiado())
        self.assertEqual(ids_cambiados(prd, 1), {"FR-004", "FR-009"})
        self.assertEqual(ids_cambiados(prd, 2), frozenset())

    def test_desde_la_version_1_salen_las_fichas_afectadas_por_lo_eliminado(self):
        hallados = [r.as_posix() for r in impacto_desde_version(1, lectura(prd=prd_cambiado())).rutas]
        self.assertIn(F[2], hallados)
        self.assertNotIn("decisiones.md", hallados)

    def test_sin_prd_no_hay_versiones_que_comparar(self):
        archivos = archivos_del_ejemplo()
        archivos["entrada.md"] = (
            "---\ntipo: spec\nux: sin-interfaz\nproyecto: nuevo\nfecha: 2026-12-22\n---\n## Pedido\n- T-001 — x\n"
        )
        self.assertIsNone(impacto_desde_version(1, lectura(archivos)).rutas)


if __name__ == "__main__":
    unittest.main()

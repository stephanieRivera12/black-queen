"""Entrada, ADR y mapa de decisiones de la fase de arquitectura."""
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo, leer_ejemplo_arquitectura
from tests.mutaciones import Mutacion, aplicar
from tests.mutaciones_arquitectura import (
    ADR_001, ADRS, CASOS_ADR, CASOS_DECISIONES, CASOS_ENTRADA, DECISIONES, ENTRADA,
)
from arquitectura_validador.dominio.lectura import leer_documento
from arquitectura_validador.dominio.reglas.adr import reglas_adr, vigente
from arquitectura_validador.dominio.reglas.decisiones import reglas_decisiones
from arquitectura_validador.dominio.reglas.entrada import leer_entrada_arq, reglas_entrada_arq
from prd_validador.dominio.markdown import parsear

CARPETAS = frozenset({"docs/ux/taller"})


def codigos_de(errores):
    return [error.error.codigo for error in errores]


def linea_de(texto, marca):
    if marca is None:
        return 1
    return next(numero for numero, linea in enumerate(texto.split("\n"), start=1) if marca in linea)


def validar_entrada(texto, prd=None):
    entrada, errores = leer_entrada_arq(leer_documento(Path(ENTRADA), texto), texto)
    if entrada is None:
        return errores
    prd = prd or parsear(leer_ejemplo())
    return (*errores, *reglas_entrada_arq(entrada, prd, CARPETAS.__contains__))


class EntradaTest(unittest.TestCase):
    def test_el_ejemplo_no_tiene_errores(self):
        self.assertEqual((), validar_entrada(leer_ejemplo_arquitectura(ENTRADA)))

    def test_el_ejemplo_se_lee_con_ux_y_version(self):
        texto = leer_ejemplo_arquitectura(ENTRADA)
        entrada, _ = leer_entrada_arq(leer_documento(Path(ENTRADA), texto), texto)
        self.assertEqual(("docs/ux/taller", 1), (entrada.ux, entrada.version_prd))
        self.assertEqual("docs/prd/taller/prd.md", entrada.base.fuente)

    def test_una_mutacion_por_codigo_con_su_linea(self):
        for nombre, caso in CASOS_ENTRADA.items():
            with self.subTest(nombre):
                texto = aplicar(leer_ejemplo_arquitectura(caso.archivo), caso.mutacion)
                hallados = [(e.error.codigo, e.ruta, e.error.linea) for e in validar_entrada(texto)]
                self.assertEqual([(caso.codigo, Path(ENTRADA), linea_de(texto, caso.marca))], hallados)

    def test_sin_interfaz_no_pide_carpeta_de_ux(self):
        texto = aplicar(leer_ejemplo_arquitectura(ENTRADA), Mutacion("docs/ux/taller", "sin-interfaz"))
        entrada, errores = leer_entrada_arq(leer_documento(Path(ENTRADA), texto), texto)
        self.assertEqual((None, ()), (entrada.ux, errores))
        self.assertEqual((), reglas_entrada_arq(entrada, None, lambda _: False))

    def test_el_prd_sube_de_version_a_mitad_de_la_fase(self):
        prd = parsear(aplicar(leer_ejemplo(), Mutacion("\nversion: 1\n", "\nversion: 2\n")))
        errores = validar_entrada(leer_ejemplo_arquitectura(ENTRADA), prd)
        self.assertEqual(["AQE-02"], codigos_de(errores))
        self.assertIn("versión 2", errores[0].error.mensaje)

    def test_una_tarea_no_pide_version_del_prd(self):
        texto = "---\ntipo: tarea\nux: sin-interfaz\nproyecto: nuevo\nfecha: 2026-12-22\n---\n## Pedido\n- T-001 — Algo\n"
        entrada, errores = leer_entrada_arq(leer_documento(Path(ENTRADA), texto), texto)
        self.assertEqual(((), None), (errores, entrada.version_prd))

    def test_una_version_enorme_es_aqe_01_y_no_una_excepcion(self):
        for version in ("1234567", "9" * 5000):
            with self.subTest(len(version)):
                texto = aplicar(leer_ejemplo_arquitectura(ENTRADA), Mutacion("version_prd: 1", f"version_prd: {version}"))
                self.assertEqual(["AQE-01"], codigos_de(validar_entrada(texto)))

    def test_los_errores_de_ux_conservan_su_codigo(self):
        texto = aplicar(leer_ejemplo_arquitectura(ENTRADA), Mutacion("proyecto: nuevo", "proyecto: viejo"))
        self.assertEqual(["UXE-01"], codigos_de(validar_entrada(texto)))


def documento_de(relativa, mutacion=None):
    texto = leer_ejemplo_arquitectura(relativa)
    texto = aplicar(texto, mutacion) if mutacion else texto
    return leer_documento(Path(relativa), texto), texto


def adr(identificador, reemplaza=None, reemplazado_por=None):
    """Un ADR completo del ejemplo, con otro id y sus enlaces."""
    enlaces = "".join(
        f"{campo}: {valor}\n"
        for campo, valor in (("reemplaza", reemplaza), ("reemplazado_por", reemplazado_por))
        if valor
    )
    estado = "reemplazado" if reemplazado_por else "aceptado"
    texto = aplicar(
        leer_ejemplo_arquitectura(ADR_001),
        Mutacion("id: ADR-001", f"id: {identificador}", (Mutacion("estado: aceptado\n", f"estado: {estado}\n{enlaces}"),)),
    )
    return leer_documento(Path(f"adr/{identificador}-prueba.md"), texto)


def cadena(*ids):
    return tuple(
        adr(actual, previo, siguiente) for previo, actual, siguiente in zip((None, *ids), ids, (*ids[1:], None))
    )


def ciclo(*ids):
    return tuple(
        adr(actual, previo, siguiente)
        for previo, actual, siguiente in zip((ids[-1], *ids), ids, (*ids[1:], ids[0]))
    )


class AdrTest(unittest.TestCase):
    def test_los_adr_del_ejemplo_no_tienen_errores(self):
        self.assertEqual((), reglas_adr(tuple(documento_de(ruta)[0] for ruta in ADRS)))

    def test_una_mutacion_por_codigo_con_su_linea(self):
        for nombre, caso in CASOS_ADR.items():
            with self.subTest(nombre):
                mutado, texto = documento_de(caso.archivo, caso.mutacion)
                adrs = (mutado, documento_de(ADRS[1])[0])
                hallados = [(e.error.codigo, e.ruta, e.error.linea) for e in reglas_adr(adrs)]
                self.assertEqual([(caso.codigo, Path(caso.archivo), linea_de(texto, caso.marca))], hallados)

    def test_una_seccion_vacia_o_escondida_en_codigo_es_aqd_01(self):
        for reemplazo in (
            "## Consecuencias\n\n<!-- pendiente -->\n\n## Anexo",
            "## Consecuencias\n\n### A favor\n\n## Anexo",
            "```\n## Consecuencias\n```",
        ):
            with self.subTest(reemplazo):
                mutado, _ = documento_de(ADR_001, Mutacion("## Consecuencias", reemplazo))
                errores = reglas_adr((mutado, documento_de(ADRS[1])[0]))
                self.assertEqual(["AQD-01"], codigos_de(errores))

    def test_una_seccion_vacia_se_informa_como_vacia_y_no_como_ausente(self):
        for reemplazo, esperado, otro in (
            ("## Consecuencias\n\n## Anexo", "está vacía", "falta"),
            ("## Efectos", "falta", "vacía"),
        ):
            with self.subTest(esperado):
                mutado, _ = documento_de(ADR_001, Mutacion("## Consecuencias", reemplazo))
                (error,) = reglas_adr((mutado, documento_de(ADRS[1])[0]))
                self.assertIn(esperado, error.error.mensaje)
                self.assertNotIn(otro, error.error.mensaje)

    def test_un_id_repetido_es_aqd_02_en_el_segundo(self):
        errores = reglas_adr((adr("ADR-001"), adr("ADR-001")))
        self.assertEqual([("AQD-02", 2)], [(e.error.codigo, e.error.linea) for e in errores])

    def test_la_cadena_de_reemplazos_es_valida(self):
        self.assertEqual((), reglas_adr(cadena("ADR-001", "ADR-002", "ADR-003")))

    def test_reemplazado_por_sin_estado_reemplazado_es_aqd_03_en_ese_campo(self):
        anterior, nuevo = cadena("ADR-001", "ADR-002")
        for estado in ("aceptado", "propuesto", "en-prueba"):
            with self.subTest(estado):
                texto = "\n".join(linea.texto for linea in anterior.lineas)
                texto = aplicar(texto, Mutacion("estado: reemplazado", f"estado: {estado}"))
                adrs = (leer_documento(anterior.ruta, texto), nuevo)
                hallados = [(e.error.codigo, e.ruta, e.error.linea) for e in reglas_adr(adrs)]
                self.assertEqual([("AQD-03", anterior.ruta, linea_de(texto, "reemplazado_por:"))], hallados)

    def test_un_adr_sin_id_no_da_por_devuelto_un_reemplaza(self):
        sin_id, _ = documento_de(ADR_001, Mutacion("id: ADR-001\n", "reemplaza: ADR-002\n"))
        errores = reglas_adr((sin_id, documento_de(ADRS[1])[0]))
        self.assertEqual(["AQD-01", "AQD-03"], codigos_de(errores))

    def test_un_adr_puede_reemplazar_a_varios(self):
        adrs = (
            adr("ADR-001", reemplazado_por="ADR-003"), adr("ADR-002", reemplazado_por="ADR-003"),
            adr("ADR-003", reemplaza="ADR-001, ADR-002"),
        )
        self.assertEqual((), reglas_adr(adrs))

    def test_vigente_sigue_la_cadena(self):
        adrs = cadena("ADR-001", "ADR-002", "ADR-003")
        self.assertEqual("ADR-003", vigente("ADR-001", adrs))
        self.assertEqual("ADR-003", vigente("ADR-003", adrs))

    def test_vigente_de_un_adr_o_destino_inexistente_es_none(self):
        self.assertIsNone(vigente("ADR-009", cadena("ADR-001")))
        self.assertIsNone(vigente("ADR-001", (adr("ADR-001", reemplazado_por="ADR-009"),)))

    def test_un_ciclo_de_reemplazos_es_error_y_no_cuelga(self):
        for ids in (("ADR-001", "ADR-002"), ("ADR-001",)):
            with self.subTest(ids):
                adrs = ciclo(*ids)
                self.assertIsNone(vigente("ADR-001", adrs))
                self.assertEqual(["AQD-03"] * len(ids), codigos_de(reglas_adr(adrs)))


    def test_un_espacio_antes_de_los_dos_puntos_no_rompe_la_linea_del_error(self):
        mutado, _ = documento_de(ADR_001, Mutacion("id: ADR-001", "id : ADR-007"))
        self.assertEqual([("AQD-02", 2)], [(e.error.codigo, e.error.linea) for e in reglas_adr((mutado,))])


class DecisionesTest(unittest.TestCase):
    def test_el_ejemplo_no_tiene_errores(self):
        self.assertEqual((), reglas_decisiones(documento_de(DECISIONES)[0]))

    def test_una_mutacion_por_codigo_con_su_linea(self):
        for nombre, caso in CASOS_DECISIONES.items():
            with self.subTest(nombre):
                mutado, texto = documento_de(caso.archivo, caso.mutacion)
                hallados = [(e.error.codigo, e.ruta, e.error.linea) for e in reglas_decisiones(mutado)]
                self.assertEqual([(caso.codigo, Path(DECISIONES), linea_de(texto, caso.marca))], hallados)

    def test_una_pendiente_sin_resultado_es_valida(self):
        mutado, _ = documento_de(DECISIONES, Mutacion("| decidida | Ana Torres | ADR-001 |", "| pendiente | | |"))
        self.assertEqual((), reglas_decisiones(mutado))

    def test_una_tabla_dentro_de_codigo_no_es_la_tabla_de_decisiones(self):
        texto = leer_ejemplo_arquitectura(DECISIONES)
        for cerca in ("```", "~~~"):
            with self.subTest(cerca):
                encerrado = f"# Mapa\n\n{cerca}\n{texto}\n{cerca}\n"
                errores = reglas_decisiones(leer_documento(Path(DECISIONES), encerrado))
                self.assertEqual([("AQD-04", 1)], [(e.error.codigo, e.error.linea) for e in errores])

    def test_un_ejemplo_de_fila_dentro_de_codigo_no_se_revisa(self):
        ejemplo = "\n```\n| ID | Tema | Por qué hace falta | Estado | Decidió | Resultado |\n|---|---|---|---|---|---|\n| D-001 | x | y | anulada | z | |\n```\n"
        texto = leer_ejemplo_arquitectura(DECISIONES) + ejemplo
        self.assertEqual((), reglas_decisiones(leer_documento(Path(DECISIONES), texto)))


if __name__ == "__main__":
    unittest.main()

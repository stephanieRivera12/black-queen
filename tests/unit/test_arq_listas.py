"""Listas que crecen: lo que cada ficha y contratos.md deciden, y que cuadre con la UX (AQF-05 y AQR-06)."""
import os
import tempfile
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo_ux
from tests.unit.test_arq_aplicacion import (
    LectorEnMemoria, ProyectoEnMemoria, archivos_del_ejemplo, cambiado,
)
from tests.unit.test_arq_llamadas import CONTRATOS, ENTRADA, F1, F2, F4, F5, ORDEN, RFC, en_borrador
from arquitectura_validador.adaptadores.carpeta_arquitectura import ProyectoEnDisco
from arquitectura_validador.aplicacion.informe import formatear_arq
from arquitectura_validador.aplicacion.puertos import LecturaArq
from arquitectura_validador.aplicacion.validar import validar_arquitectura
from arquitectura_validador.dominio.tipos import FaseArquitectura
from prd_validador.dominio.tipos import Modo

FILA = "| L-001 | `enviar_el`, lo más reciente primero | `id` | Ninguno | cargar-mas | último visto |"
FILA_UX = next(linea for linea in leer_ejemplo_ux("entrada.md").split("\n") if linea.startswith("| L-001 |"))
CABECERA = "| Lista | Orden | Desempate | Filtros | Forma | Continúa |\n|---|---|---|---|---|---|"
FUNCIONALIDADES = "funcionalidades"
NO_APLICA_F5 = "No aplica: solo cambia filas de la lista, que es de la ficha de ver el estado."


def seccion(titulo, texto):
    """La sección entera, sin la siguiente."""
    inicio = texto.index(f"## {titulo}\n")
    fin = texto.find("\n## ", inicio)
    return texto[inicio:] if fin < 0 else texto[inicio:fin + 1]


def sin_seccion(titulo, archivo, archivos=None):
    archivos = archivos or archivos_del_ejemplo()
    return cambiado(archivo, seccion(titulo, archivos[archivo]), "", archivos)


def con_seccion(titulo, archivo, cuerpo, archivos=None):
    archivos = archivos or archivos_del_ejemplo()
    return cambiado(archivo, seccion(titulo, archivos[archivo]), f"## {titulo}\n\n{cuerpo}\n\n", archivos)


def fila_de(tema, archivo):
    return next(f for f in archivos_del_ejemplo()[archivo].split("\n") if f.startswith(f"| {tema} |"))


class ConUx(ProyectoEnMemoria):
    def __init__(self, entrada_ux, prd=None):
        super().__init__(prd)
        self.texto_ux = entrada_ux


def lineas(archivos, ux=None, fase=FaseArquitectura.COMPLETA, modo=Modo.NORMAL):
    proyecto = ProyectoEnMemoria() if ux is None else ConUx(ux)
    return formatear_arq(validar_arquitectura(LecturaArq(LectorEnMemoria(archivos), proyecto), fase, modo))


def ux(*filas):
    return leer_ejemplo_ux("entrada.md").replace(FILA_UX, "\n".join(filas))


class ConErrores(unittest.TestCase):
    codigo = "AQF-05"

    def assert_error(self, archivos, archivo, fragmento, codigo=None, **opciones):
        """Solo hay errores de esta regla en ese archivo, y alguno dice lo esperado."""
        salida = lineas(archivos, **opciones)
        propio = f"{archivo}: {codigo or self.codigo} "
        self.assertEqual([linea for linea in salida if not linea.startswith(propio)], [])
        self.assertTrue(any(fragmento in linea for linea in salida), salida)
        return salida

    def assert_valido(self, archivos, **opciones):
        salida = lineas(archivos, **opciones)
        self.assertEqual((salida[0][:3], len(salida)), ("OK:", 1), salida)


class ListasDeLaFichaTest(ConErrores):
    def cambia(self, buscar, reemplazar, fragmento, **opciones):
        self.assertIn(buscar, FILA)
        self.assert_error(cambiado(F4, FILA, FILA.replace(buscar, reemplazar)), F4, fragmento, **opciones)

    def test_una_lista_de_la_ux_que_ninguna_ficha_dice_se_rechaza(self):
        self.assert_error(con_seccion("Listas", F4, "No aplica: es sencilla."), FUNCIONALIDADES, "L-001")
        dos = ux(FILA_UX, FILA_UX.replace("L-001 | Recordatorios", "L-002 | Clientes"))
        self.assert_error(archivos_del_ejemplo(), FUNCIONALIDADES, "L-002", ux=dos)

    def test_una_lista_ausente_puede_ser_de_la_ficha_que_tiene_una_duda_marcada(self):
        archivos = con_seccion("Listas", F4, "No aplica: es sencilla.")
        self.assert_valido(cambiado(F5, NO_APLICA_F5, "[POR ACLARAR: ¿la lista va aquí?]", archivos))

    def test_una_duda_en_otra_pantalla_no_oculta_una_lista_ausente(self):
        archivos = cambiado(F5, NO_APLICA_F5, "[POR ACLARAR: ¿la lista va aquí?]")
        ajena = FILA_UX.replace("L-001", "L-002").replace("inicio.html", "aviso.html")
        self.assert_error(archivos, FUNCIONALIDADES, "L-002", ux=ux(FILA_UX, ajena))

    def test_antes_de_la_ultima_ficha_no_se_exigen_todas(self):
        archivos = con_seccion("Listas", F4, "No aplica: es sencilla.")
        self.assert_valido(archivos, fase=FaseArquitectura.FUNCIONALIDAD)

    def test_la_forma_es_la_que_decidio_la_ux(self):
        self.cambia("cargar-mas | último visto", "paginas | hasta la página 20", "cargar-mas")
        self.cambia("cargar-mas", "scroll infinito", "cargar-mas")
        self.assert_error(archivos_del_ejemplo(), F4, "automatico", ux=ux(FILA_UX.replace("cargar-mas", "automatico")))

    def test_no_se_inventan_listas_ni_se_cambian_de_pantalla(self):
        otra = FILA.replace("L-001", "L-009")
        self.assert_error(cambiado(F4, FILA, f"{FILA}\n{otra}"), F4, "L-009")
        self.assert_error(archivos_del_ejemplo(), F4, "aviso.html", ux=ux(FILA_UX.replace("inicio.html", "aviso.html")))

    def test_la_misma_lista_no_se_describe_dos_veces(self):
        self.assert_error(cambiado(F5, NO_APLICA_F5, f"{CABECERA}\n{FILA}"), F5, "repetida")
        self.assert_error(cambiado(F4, FILA, f"{FILA}\n{FILA}"), F4, "repetida")

    def test_el_orden_y_el_desempate_nombran_un_campo(self):
        for orden in ("", "lo más reciente primero", "por definir", "<campo>", "—"):
            with self.subTest(orden=orden):
                self.cambia("`enviar_el`, lo más reciente primero", orden, "Orden")
        for desempate in ("", "Ninguno", "No hace falta", "por definir", "—", "`<campo>`"):
            with self.subTest(desempate=desempate):
                self.cambia("`id`", desempate, "Desempate")

    def test_los_filtros_se_deciden(self):
        for filtros in ("", "por definir", "—", "<filtros>"):
            with self.subTest(filtros=filtros):
                self.cambia("Ninguno", filtros, "Filtros")
        self.assert_valido(cambiado(F4, FILA, FILA.replace("Ninguno", "Por cliente y por estado")))

    def test_cargar_mas_continua_desde_el_ultimo_visto(self):
        for continua in ("", "número de página", "hasta la página 100", "pagina=2"):
            with self.subTest(continua=continua):
                self.cambia("último visto", continua, "último visto")
        self.assert_valido(cambiado(F4, FILA, FILA.replace("último visto", "**Último visto**")))

    def test_las_paginas_numeradas_llevan_un_tope(self):
        paginada = ux(FILA_UX.replace("cargar-mas", "paginas"))
        for continua in ("último visto", "sin tope", "hasta la página 0", "hasta la página N", ""):
            with self.subTest(continua=continua):
                archivos = cambiado(F4, FILA, FILA.replace("cargar-mas | último visto", f"paginas | {continua}"))
                self.assert_error(archivos, F4, "hasta la página", ux=paginada)
        self.assert_valido(
            cambiado(F4, FILA, FILA.replace("cargar-mas | último visto", "paginas | hasta la página 100")), ux=paginada)

    def test_una_lista_sin_pantalla_tambien_se_describe(self):
        tarea = "| `GET /api/exportar` | `creado_el` | `id` | Por fecha | sin-pantalla | último visto |"
        self.assert_error(cambiado(F4, FILA, f"{FILA}\n{tarea.replace('`GET /api/exportar`', '—')}"), F4, "Lista")
        for continua in ("último visto", "hasta la página 20"):
            with self.subTest(continua=continua):
                self.assert_valido(cambiado(F4, FILA, f"{FILA}\n{tarea.replace('último visto', continua)}"))
        self.assert_error(cambiado(F4, FILA, FILA.replace("cargar-mas", "sin-pantalla")), F4, "cargar-mas")

    def test_con_una_ux_que_no_declara_listas_se_revisa_lo_demas(self):
        """Una UX anterior a esa regla no permite cruzar; tampoco una mal escrita."""
        anterior = leer_ejemplo_ux("entrada.md").split("## Listas que crecen")[0]
        for texto in (anterior, ux(FILA_UX.replace("cargar-mas", "otra")), ""):
            with self.subTest(texto=texto[-40:]):
                self.assert_valido(archivos_del_ejemplo(), ux=texto)
                self.cambia("cargar-mas", "de alguna forma", "pregúntale a la usuaria", ux=texto)

    def test_una_ux_sin_listas_no_exige_nada(self):
        texto = leer_ejemplo_ux("entrada.md").split("## Listas que crecen")[0] + "## Listas que crecen\n\nNinguna: son siete días.\n"
        self.assert_valido(con_seccion("Listas", F4, "No aplica: son siete días."), ux=texto)
        self.assert_error(archivos_del_ejemplo(), F4, "L-001", ux=texto)

    def test_no_aplica_pide_su_razon_y_las_columnas_son_las_de_la_guia(self):
        self.assertIn("no trae su tabla", self.assert_error(
            cambiado(F5, NO_APLICA_F5, "No aplica"), F5, "Listas")[0])
        self.assert_error(cambiado(F4, "| Lista | Orden |", "| Nombre | Orden |"), F4, "columnas")

    def test_lo_que_no_cuenta_como_decision(self):
        for cuerpo in (f"<!--\n{CABECERA}\n{FILA}\n-->", f"```\n{CABECERA}\n{FILA}\n```", "Se decidirá al construir."):
            with self.subTest(cuerpo=cuerpo[:10]):
                self.assertIn(F4, " ".join(lineas(con_seccion("Listas", F4, cuerpo))))

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        self.assert_valido(con_seccion("Listas", F4, "[POR ACLARAR: ¿cuál es el orden?]"))
        fila = FILA.replace("Ninguno", "[POR ACLARAR: ¿se busca por cliente?]")
        self.assert_valido(cambiado(F4, FILA, fila))
        estrictas = lineas(cambiado(F4, FILA, fila), modo=Modo.ESTRICTO)
        self.assertTrue(any(l.startswith(f"{F4}: AQX-01") for l in estrictas), estrictas)

    def test_una_orden_escondida_se_cita_en_una_linea_y_recortada(self):
        for buscar in ("L-001", "cargar-mas", "último visto"):
            with self.subTest(buscar=buscar):
                salida = [l for l in lineas(cambiado(F4, FILA, FILA.replace(buscar, ORDEN))) if "Asistente" in l]
                self.assertTrue(salida)
                self.assertTrue(all("…" in l and "sin preguntar" not in l and l.isprintable() for l in salida), salida)


class ListasDeContratosTest(ConErrores):
    codigo = "AQR-06"

    def test_responde_los_seis_temas(self):
        for tema in ("Tamaño normal", "Tamaño máximo", "Continuar", "Buscar y ordenar", "Total", "Buscadores"):
            fila = fila_de(tema, CONTRATOS)
            for nueva in ("", f"| {tema} | por definir |\n", f"| {tema} | |\n", f"| {tema} | cuando convenga |\n"):
                with self.subTest(tema=tema, nueva=nueva):
                    self.assert_error(cambiado(CONTRATOS, f"{fila}\n", nueva), CONTRATOS, tema)

    def test_los_tamanos_son_numeros_que_cuadran(self):
        for tema, valores in (("Tamaño normal", ("0", "los que quepan", "20-50", "2.5", "51")), ("Tamaño máximo", ("0", "sin máximo", "10"))):
            for valor in valores:
                with self.subTest(tema=tema, valor=valor):
                    self.assert_error(cambiado(CONTRATOS, fila_de(tema, CONTRATOS), f"| {tema} | {valor} |"), CONTRATOS, "Tamaño")

    def test_el_normal_no_pasa_del_maximo_aunque_diga_su_motivo(self):
        fila = "| Tamaño normal | 80. Motivo: el cliente compara muchos a la vez |"
        self.assert_error(cambiado(CONTRATOS, fila_de("Tamaño normal", CONTRATOS), fila), CONTRATOS, "es mayor que")

    def test_otro_tamano_dice_su_motivo(self):
        fila = fila_de("Tamaño máximo", CONTRATOS)
        for valor in ("100", "100. Motivo:", "100. Motivo: por definir", "100, por si acaso"):
            with self.subTest(valor=valor):
                self.assert_error(cambiado(CONTRATOS, fila, f"| Tamaño máximo | {valor} |"), CONTRATOS, "Motivo:")
        for valor in ("100. Motivo: se exporta por partes", "**100** Motivo: se exporta por partes", "50 elementos", "[POR ACLARAR: ¿cuántos?]"):
            with self.subTest(valor=valor):
                self.assert_valido(cambiado(CONTRATOS, fila, f"| Tamaño máximo | {valor} |"))

    def test_un_tema_repetido_no_deja_dos_tamanos(self):
        fila = fila_de("Tamaño máximo", CONTRATOS)
        for otra in (fila, "| **tamaño máximo** | 500. Motivo: se exporta entera |"):
            with self.subTest(otra=otra):
                self.assert_error(
                    cambiado(CONTRATOS, fila, f"{fila}\n{otra}"), CONTRATOS, "Tamaño máximo\" está repetido")

    def test_con_listas_que_crecen_no_puede_decir_no_aplica(self):
        self.assert_error(con_seccion("Listas", CONTRATOS, "No aplica: son pocas."), CONTRATOS, "listas que crecen")

    def test_basta_la_ux_o_una_ficha_para_que_haya_listas(self):
        sin_tamanos = con_seccion("Listas", CONTRATOS, "No aplica: son pocas.")
        self.assert_error(sin_tamanos, CONTRATOS, "listas que crecen", codigo="AQR-06", ux=ux(FILA_UX), fase=FaseArquitectura.GENERAL)
        ux_anterior = leer_ejemplo_ux("entrada.md").split("## Listas que crecen")[0]
        self.assert_error(sin_tamanos, CONTRATOS, "listas que crecen", codigo="AQR-06", ux=ux_anterior)

    def test_un_contratos_que_no_aplica_no_calla_los_tamanos_de_una_lista_sin_pantalla(self):
        archivos = cambiado(ENTRADA, "ux: docs/ux/taller", "ux: sin-interfaz", en_borrador(RFC, archivos_del_ejemplo()))
        archivos[CONTRATOS] = "# Contratos\n\nNo aplica: es una tarea interna.\n"
        falta = f'{CONTRATOS}: AQR-06 línea 1: Falta la sección "Listas"'
        self.assertTrue(any(l.startswith(falta) for l in lineas(archivos)), lineas(archivos))
        archivos = con_seccion("Listas", F4, "No aplica: nada crece.", archivos)
        self.assertFalse(any("AQR-06" in l for l in lineas(archivos)), lineas(archivos))

    def test_sin_ninguna_lista_basta_una_linea(self):
        texto = leer_ejemplo_ux("entrada.md").split("## Listas que crecen")[0] + "## Listas que crecen\n\nNinguna: son siete días.\n"
        archivos = con_seccion("Listas", F4, "No aplica: son siete días.")
        self.assert_valido(con_seccion("Listas", CONTRATOS, "No aplica: nada crece.", archivos), ux=texto)


class CompatibilidadTest(ConErrores):
    def anterior(self):
        archivos = archivos_del_ejemplo()
        for archivo in (CONTRATOS, F1, F2, F4, F5):
            archivos = sin_seccion("Listas", archivo, archivos)
        return archivos

    def test_lo_ya_aprobado_sigue_valido_con_un_solo_aviso(self):
        _, aviso = lineas(sin_seccion("Llamadas", F2, self.anterior()))
        for parte in (f"{CONTRATOS} (Listas)", "F-002 (Llamadas, Listas)", "F-004 (Listas)", "sigue siendo válida"):
            self.assertIn(parte, aviso)

    def test_lo_reabierto_o_nuevo_lo_decide_y_el_mensaje_dice_que_la_regla_es_nueva(self):
        self.assertIn("La regla es nueva", self.assert_error(en_borrador(F4, self.anterior()), F4, '"Listas"')[0])
        self.assert_error(en_borrador(RFC, sin_seccion("Listas", CONTRATOS)), CONTRATOS, '"Listas"', codigo="AQR-06")

    def test_sin_el_si_a_todo_no_se_tolera(self):
        archivos = cambiado(ENTRADA, "¿Apruebas la arquitectura completa?", "¿Otra cosa?", sin_seccion("Listas", F4))
        self.assert_error(archivos, F4, "pregúntaselo a ella")

    def test_los_saltos_de_windows_dan_lo_mismo(self):
        windows = lambda texto: texto.replace("\n", "\r\n")
        self.assert_valido({n: windows(t) for n, t in archivos_del_ejemplo().items()}, ux=windows(leer_ejemplo_ux("entrada.md")))


class EntradaDeLaUxEnDiscoTest(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name).resolve() / "proyecto"
        self.ux = self.raiz / "docs/ux/tienda"
        self.ux.mkdir(parents=True)

    def leida(self, carpeta="docs/ux/tienda"):
        return ProyectoEnDisco(self.raiz).entrada_ux(carpeta)

    def test_lee_la_entrada_y_no_la_exige(self):
        self.assertIsNone(self.leida())
        (self.ux / "entrada.md").write_bytes("## Listas que crecen\r\n".encode("utf-8"))
        self.assertIn("## Listas que crecen", self.leida())
        self.assertIsNone(self.leida("docs/ux/otra"))

    def test_una_entrada_ilegible_no_rompe_la_validacion(self):
        (self.ux / "entrada.md").write_bytes(b"\xff\xfe\x00")
        self.assertIsNone(self.leida())

    def test_nunca_sale_del_proyecto(self):
        fuera = self.raiz.parent / "fuera"
        fuera.mkdir()
        (fuera / "entrada.md").write_text("ajeno", encoding="utf-8")
        for carpeta in ("../fuera", str(fuera), "docs/../../fuera"):
            with self.subTest(carpeta=carpeta):
                self.assertIsNone(self.leida(carpeta))

    @unittest.skipIf(os.name == "nt", "los enlaces simbólicos piden permisos en Windows")
    def test_un_enlace_que_sale_no_se_sigue(self):
        fuera = self.raiz.parent / "fuera"
        fuera.mkdir()
        (fuera / "entrada.md").write_text("ajeno", encoding="utf-8")
        os.symlink(fuera / "entrada.md", self.ux / "entrada.md")
        os.symlink(fuera, self.raiz / "docs/ux/enlazada", target_is_directory=True)
        self.assertIsNone(self.leida())
        self.assertIsNone(self.leida("docs/ux/enlazada"))


if __name__ == "__main__":
    unittest.main()

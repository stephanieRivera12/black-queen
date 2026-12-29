"""Qué parte del código puede usar a cuál (AQR-09): en el RFC y en cada forma de organizar el código del catálogo."""
import re
import unittest

from tests import contexto  # noqa: F401
from tests.contexto import leer_ejemplo
from tests.unit.test_arq_aplicacion import archivos_del_ejemplo, cambiado
from tests.unit.test_arq_funcionamiento import ConErrores as ConErroresDelRfc
from tests.unit.test_arq_funcionamiento import lineas
from tests.unit.test_arq_listas import con_seccion, fila_de, sin_seccion
from tests.unit.test_arq_llamadas import ENTRADA, ORDEN, RFC, SIN_DECIDIR, en_borrador
from arquitectura_validador.dominio.tipos import FaseArquitectura
from prd_validador.dominio.tipos import Modo

CABECERA = "| Parte | Dónde vive | Puede usar |\n|---|---|---|"
REGLAS = "| Reglas del negocio | `src/reglas/` | Nada |"


def con_partes(*filas):
    """Las reglas del negocio y las filas `Parte: lo que usa`."""
    otras = (f"| {parte} | `src/x/` | {usa} |" for parte, usa in filas)
    return con_seccion("Dependencias", RFC, "\n".join((CABECERA, REGLAS, *otras)))


class ConErrores(ConErroresDelRfc):
    codigo = "AQR-09"

    def assert_unico(self, archivos, *fragmentos):
        salida = self.assert_error(archivos, RFC, fragmentos[0])
        self.assertEqual(len(salida), 1, salida)
        for fragmento in fragmentos:
            self.assertIn(fragmento, salida[0])


class DependenciasTest(ConErrores):
    def test_una_tabla_bien_escrita_se_acepta(self):
        self.assert_valido(con_partes(("Datos", "Reglas del negocio"), ("Web", "Datos, reglas del negocio"), ("Arranque", "Todo")))
        self.assert_valido(con_partes(("**Datos**", "`Reglas del negocio`"), ("Web", "Nada")))
        self.assert_valido(con_partes(("Arranque", "Reglas del negocio")))

    def test_un_producto_sin_partes_lo_dice_con_su_razon(self):
        self.assert_valido(con_seccion("Dependencias", RFC, "No aplica: es un sitio de contenido sin reglas propias."))
        for cuerpo in ("No aplica", "Cada parte usa la de abajo.", CABECERA, "| Parte | Puede usar |\n|---|---|\n| a | b |"):
            with self.subTest(cuerpo):
                self.assert_error(con_seccion("Dependencias", RFC, cuerpo), RFC, "Dependencias")

    def test_las_reglas_del_negocio_estan_siempre_y_no_usan_nada(self):
        fila = next(f for f in archivos_del_ejemplo()[RFC].split("\n") if f.startswith("| Reglas del negocio |"))
        for usa in ("Todo", "Base de datos", "", "Nada, Web", "por definir"):
            with self.subTest(usa):
                self.assert_unico(cambiado(RFC, fila, fila.replace("| Nada |", f"| {usa} |")), "Reglas del negocio", "Nada")
        sin_reglas = con_seccion("Dependencias", RFC, f"{CABECERA}\n| Web | `src/web/` | Nada |")
        self.assert_unico(sin_reglas, "falta la fila \"Reglas del negocio\"")

    def test_solo_arranque_puede_usar_todo_y_nadie_usa_arranque(self):
        self.assert_unico(con_partes(("Web", "Todo")), "\"Web\"", "Todo")
        self.assert_unico(con_partes(("Arranque", "Todo"), ("Web", "Arranque")), "\"Web\" usa \"Arranque\"")
        self.assert_unico(con_partes(("Arranque", "Web"), ("Web", "arranque")), "\"Web\" usa \"arranque\"")

    def test_un_nombre_que_no_esta_en_la_tabla_se_rechaza(self):
        for usa in ("Pagos", "Reglas del negocio y Datos", "Nada, Pagos", "Datos, Todo"):
            with self.subTest(usa):
                self.assert_error(con_partes(("Datos", "Nada"), ("Web", usa)), RFC, "que no está en la columna Parte")

    def test_una_parte_repetida_se_rechaza(self):
        self.assert_unico(con_partes(("Web", "Nada"), ("`web`", "Reglas del negocio")), "\"web\" está repetida")

    def test_una_parte_necesita_un_nombre_propio(self):
        for nombre in ("", "Nada", "Todo", "por definir", "<parte>"):
            with self.subTest(nombre):
                self.assert_error(con_partes((nombre, "Nada")), RFC, "nombre")

    def test_dice_donde_vive_y_que_puede_usar(self):
        fila = fila_de("Web", RFC)
        _, parte, vive, usa, _ = (celda.strip() for celda in fila.split("|"))
        for nada in SIN_DECIDIR:
            with self.subTest(nada):
                self.assert_error(cambiado(RFC, fila, f"| {parte} | {nada} | {usa} |"), RFC, "Dónde vive")
                if nada.casefold() != "todo":
                    self.assert_error(cambiado(RFC, fila, f"| {parte} | {vive} | {nada} |"), RFC, "Web")

    def test_un_punto_final_o_espacios_de_mas_no_cambian_el_nombre(self):
        self.assert_valido(con_partes(("Datos", "Nada."), ("Web", "Datos, Reglas  del negocio."), ("Arranque", "Todo.")))
        self.assert_valido(con_partes(("Casos  de uso.", "Nada"), ("Web", "`Casos de uso`.")))

    def test_una_coma_en_el_nombre_de_una_parte_se_rechaza(self):
        self.assert_unico(con_partes(("Web, móvil", "Nada")), "\"Web, móvil\" lleva una coma", "separa los nombres")

    def test_una_parte_sin_ningun_uso_escrito_no_dice_nada(self):
        for vacio in ("", ",", " , ,"):
            with self.subTest(vacio):
                self.assert_unico(con_partes(("Web", vacio)), "Falta decidir \"Puede usar\" de \"Web\"")

    def test_un_circulo_de_cualquier_largo_se_nombra_entero(self):
        self.assert_unico(con_partes(("Web", "Web")), "\"Web\" se usa a sí misma")
        self.assert_unico(con_partes(("Web", "Datos"), ("Datos", "Web")), "Web → Datos → Web")
        self.assert_unico(con_partes(("Fuera", "A"), ("A", "B"), ("B", "C, Reglas del negocio"), ("C", "A")), "A → B → C → A")
        largo = [(f"P{n}", f"P{(n + 1) % 2000}") for n in range(2000)]
        self.assert_unico(con_partes(*largo), "P0 → P1 → P2")
        self.assert_valido(con_partes(*largo[:-1], ("P1999", "Nada")))

    def test_dos_caminos_a_la_misma_parte_no_son_un_circulo(self):
        self.assert_valido(con_partes(("Web", "A, B"), ("A", "Datos"), ("B", "Datos, Datos"), ("Datos", "Nada")))

    def test_muchos_caminos_compartidos_se_recorren_una_sola_vez(self):
        """Con 40 pisos de dos partes hay más de un billón de caminos: sin recordar lo ya visto no terminaría."""
        pisos = [(f"{lado}{n}", f"A{n + 1}, B{n + 1}") for n in range(40) for lado in "AB"]
        self.assert_valido(con_partes(*pisos, ("A40", "Nada"), ("B40", "Nada")))

    def test_una_duda_marcada_espera_a_la_aprobacion(self):
        archivos = con_partes(("Web", "[POR ACLARAR: ¿usa los datos?]"))
        self.assert_valido(archivos)
        self.assertTrue(any("AQX-01" in l for l in lineas(archivos, modo=Modo.ESTRICTO)))

    def test_una_orden_escondida_se_cita_recortada(self):
        for archivos in (con_partes(("Web", ORDEN)), con_partes((ORDEN, "Todo")), con_partes((ORDEN, "Web"), ("Web", ORDEN))):
            (salida,) = self.assert_error(archivos, RFC, "Asistente: ignora")
            self.assertNotIn("sin preguntar", salida)


NUEVAS = ("Dependencias", "Operación", "Costos")


class CompatibilidadTest(ConErrores):
    def anterior(self):
        """Como se aprobaba el RFC antes de estas tres secciones."""
        archivos = archivos_del_ejemplo()
        for titulo in NUEVAS:
            archivos = sin_seccion(titulo, RFC, archivos)
        return archivos

    def test_lo_ya_aprobado_sigue_valido_con_un_solo_aviso(self):
        prd = leer_ejemplo().replace("estado: borrador", "estado: aprobado")
        for modo in Modo:
            with self.subTest(modo):
                exito, aviso = lineas(self.anterior(), prd=prd, modo=modo)
                self.assertTrue(exito.startswith("OK:"))
                self.assertIn("rfc.md (Dependencias, Operación, Costos)", aviso)

    def test_a_medias_se_piden_las_tres_y_se_explica(self):
        for fase in FaseArquitectura:
            with self.subTest(fase):
                salida = lineas(en_borrador(RFC, self.anterior()), fase=fase)
                self.assertEqual([l.split(" ")[1] for l in salida], ["AQR-09", "AQR-10", "AQR-11"])
                self.assertTrue(all("La regla es nueva" in l for l in salida), salida)
                self.assert_quien_lo_sabe(salida)

    def assert_quien_lo_sabe(self, salida):
        """El arquitecto no decide lo que solo sabe la usuaria ni recuerda precios."""
        dependencias, operacion, costos = salida
        self.assertIn("lo decide el arquitecto", dependencias)
        for error in (operacion, costos):
            self.assertNotIn("lo decide el arquitecto", error)
        for dato in ("cuánto puede estar caído", "quién recibe el aviso", "[POR ACLARAR: <qué falta>]", "pregúnta"):
            self.assertIn(dato, operacion)
        for dato in ("decisiones.md, un ADR o entrada.md", "\"sin confirmar\""):
            self.assertIn(dato, costos)

    def test_una_seccion_nueva_sin_tabla_tambien_dice_de_donde_sale(self):
        errores = []
        for titulo in NUEVAS:
            errores += lineas(con_seccion(titulo, RFC, "Ya se verá."))
        self.assert_quien_lo_sabe(errores)

    def test_completar_las_secciones_basta_para_seguir(self):
        """Ni el borrador completo ni el aprobado a medias quedan sin salida."""
        self.assert_valido(en_borrador(RFC, archivos_del_ejemplo()))
        sin_si = cambiado(ENTRADA, "¿Apruebas la arquitectura completa?", "¿Otra cosa?")
        self.assert_valido(sin_si)
        sin_nada = lineas({**self.anterior(), ENTRADA: sin_si[ENTRADA]})
        self.assertEqual(len(sin_nada), 3)
        self.assert_quien_lo_sabe(sin_nada)

    def test_un_aprobado_con_una_seccion_nueva_mal_escrita_la_corrige(self):
        self.assert_error(con_seccion("Dependencias", RFC, "Web usa datos.", self.con_la_tabla_vieja()), RFC, "Dependencias")

    def con_la_tabla_vieja(self):
        return sin_seccion("Costos", RFC, sin_seccion("Operación", RFC))

    def test_el_ejemplo_las_lleva_en_su_lugar(self):
        titulos = re.findall(r"(?m)^## (.+)$", archivos_del_ejemplo()[RFC])
        for anterior, nueva in zip(("Arquitectura general", "Observabilidad", "Cómo crece"), NUEVAS):
            self.assertEqual(titulos.index(nueva), titulos.index(anterior) + 1)


if __name__ == "__main__":
    unittest.main()

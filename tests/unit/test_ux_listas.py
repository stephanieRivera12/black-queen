"""Listas que crecen: cómo se declaran en entrada.md y cómo se ven en el prototipo."""
import unittest
from pathlib import Path

from tests import contexto  # noqa: F401
from ux_validador.dominio.html import leer_pagina
from ux_validador.dominio.listas import leer_listas
from ux_validador.dominio.reglas.listas import avisos_de_listas, reglas_listas

CABECERA = "---\ntipo: tarea\nproyecto: nuevo\nfecha: 2026-12-28\n---\n\n## Pedido\n- T-001 — Ver los pedidos\n"
COLUMNAS = "| ID | Lista | Pantalla | Crece con | Forma | Por qué |\n|---|---|---|---|---|---|\n"
FILA = "| L-001 | Pedidos | pedidos.html | cada pedido | cargar-mas | se mira lo reciente |\n"
LINEA_PRIMERA_FILA = 14
ESTADOS = ("cargando", "cargando-mas", "vacio", "fallo", "fin")


def entrada(seccion):
    return f"{CABECERA}\n## Listas que crecen\n\n{seccion}"


def motivos(texto):
    return [error.mensaje for error in leer_listas(texto)[1]]


class TestDeclaracion(unittest.TestCase):
    def test_lee_cada_lista_con_su_pantalla_y_su_forma(self):
        for forma in ("paginas", "cargar-mas", "automatico"):
            with self.subTest(forma):
                declaracion, errores = leer_listas(entrada(COLUMNAS + FILA.replace("cargar-mas", forma)))
                self.assertEqual(errores, ())
                (lista,) = declaracion.listas
                self.assertEqual(
                    (lista.id, lista.pantalla, lista.forma, lista.linea),
                    ("L-001", "pedidos.html", forma, LINEA_PRIMERA_FILA),
                )

    def test_acepta_celdas_entre_comillas_de_codigo_y_saltos_de_windows(self):
        fila = FILA.replace("cargar-mas", "`cargar-mas`").replace("pedidos.html", "`pedidos.html`")
        declaracion, errores = leer_listas(entrada(COLUMNAS + fila).replace("\n", "\r\n"))
        self.assertEqual(errores, ())
        self.assertEqual((declaracion.listas[0].pantalla, declaracion.listas[0].forma), ("pedidos.html", "cargar-mas"))

    def test_ninguna_con_su_motivo_es_una_declaracion_completa(self):
        declaracion, errores = leer_listas(entrada("Ninguna: solo se ven los siete días de la semana.\n"))
        self.assertEqual((declaracion.listas, errores), ((), ()))
        self.assertTrue(declaracion.declarada)

    def test_sin_la_seccion_no_hay_error_y_queda_sin_declarar(self):
        declaracion, errores = leer_listas(CABECERA)
        self.assertEqual((declaracion.declarada, declaracion.listas, errores), (False, (), ()))

    def test_una_seccion_que_no_decide_nada_es_un_error(self):
        for seccion in ("", "Por ver.\n", "Ninguna\n", "Ninguna:  \n", COLUMNAS):
            with self.subTest(seccion):
                (error,) = leer_listas(entrada(seccion))[1]
                self.assertEqual(error.codigo, "UXE-05")
                self.assertIn("no dice qué listas crecen", error.mensaje)

    def test_ninguna_y_una_tabla_se_contradicen(self):
        (motivo,) = motivos(entrada("Ninguna: no hay.\n\n" + COLUMNAS + FILA))
        self.assertIn("a la vez", motivo)

    def test_columnas_distintas_son_un_error(self):
        (motivo,) = motivos(entrada((COLUMNAS + FILA).replace("| Forma |", "| Modo |")))
        self.assertIn("columnas", motivo)

    def test_cada_celda_mala_se_dice_con_su_valor(self):
        casos = {
            "L-001": ("L-1", "L-1"),
            "cargar-mas": ("scroll infinito", "scroll infinito"),
            "| Pedidos |": ("|  |", "Lista"),
            "pedidos.html": ("", "Pantalla"),
            "cada pedido": ("", "Crece con"),
            "se mira lo reciente": ("", "Por qué"),
        }
        for bueno, (malo, nombrado) in casos.items():
            with self.subTest(bueno):
                (error,) = leer_listas(entrada(COLUMNAS + FILA.replace(bueno, malo)))[1]
                self.assertEqual((error.codigo, error.linea), ("UXE-05", LINEA_PRIMERA_FILA))
                self.assertIn(nombrado, error.mensaje)

    def test_un_id_repetido_es_un_error(self):
        (motivo,) = motivos(entrada(COLUMNAS + FILA + FILA.replace("Pedidos", "Clientes")))
        self.assertIn("L-001", motivo)

    def test_un_id_que_falta_en_medio_vale_porque_una_lista_se_puede_quitar(self):
        self.assertEqual(motivos(entrada(COLUMNAS + FILA + FILA.replace("L-001", "L-003"))), [])


def bloque(estado, lista="L-001"):
    return f'<section data-lista="{lista}" data-estado="{estado}">x</section>'


def control(nombre, etiqueta='a href="#x"', lista="L-001"):
    return f'<{etiqueta} data-lista="{lista}" data-control="{nombre}">x</{etiqueta.split()[0]}>'


COMPLETA = "".join(map(bloque, ESTADOS)) + control("cargar-mas") + control("reintentar")


def pantalla(cuerpo, nombre="pedidos.html"):
    return leer_pagina(Path("docs/ux/tienda/prototipo") / nombre, f"<body>{cuerpo}</body>")


def errores_de(*pantallas, seccion=COLUMNAS + FILA):
    declaracion, _ = leer_listas(entrada(seccion))
    return [error.mensaje for error in reglas_listas(declaracion, pantallas)]


class TestPrototipo(unittest.TestCase):
    def test_una_lista_con_sus_estados_y_controles_esta_completa(self):
        self.assertEqual(errores_de(pantalla(COMPLETA)), [])

    def test_los_estados_pueden_estar_en_otra_pantalla(self):
        principal = pantalla(control("cargar-mas"))
        estados = pantalla("".join(map(bloque, ESTADOS)) + control("reintentar", "button"), "pedidos-estados.html")
        self.assertEqual(errores_de(principal, estados), [])

    def test_falta_cualquiera_de_los_cinco_estados(self):
        for estado in ESTADOS:
            with self.subTest(estado):
                (mensaje,) = errores_de(pantalla(COMPLETA.replace(bloque(estado), "")))
                self.assertRegex(mensaje, rf"L-001 .*: {estado}$")

    def test_los_estados_que_faltan_se_dicen_juntos(self):
        (mensaje,) = errores_de(pantalla(control("cargar-mas") + control("reintentar")))
        self.assertTrue(mensaje.endswith(", ".join(ESTADOS)))

    def test_el_estado_de_otra_lista_no_cuenta(self):
        dos = COLUMNAS + FILA + FILA.replace("L-001", "L-002")
        cuerpo = COMPLETA + COMPLETA.replace("L-001", "L-002").replace(bloque("fin", "L-002"), "")
        (mensaje,) = errores_de(pantalla(cuerpo), seccion=dos)
        self.assertRegex(mensaje, r"L-002 .*: fin$")

    def test_un_estado_dentro_de_un_comentario_no_cuenta(self):
        (mensaje,) = errores_de(pantalla(COMPLETA.replace(bloque("vacio"), f"<!-- {bloque('vacio')} -->")))
        self.assertIn("vacio", mensaje)

    def test_reintentar_tiene_que_poder_pulsarse(self):
        for malo in ("", control("reintentar", "span"), control("reintentar", "a"), control("reintentar", "button disabled")):
            with self.subTest(malo):
                (mensaje,) = errores_de(pantalla(COMPLETA.replace(control("reintentar"), malo)))
                self.assertIn("reintentar", mensaje)

    def test_el_prototipo_muestra_la_forma_de_la_tabla(self):
        for mostrada in ("", control("automatico"), control("cargar-mas") + control("automatico")):
            with self.subTest(mostrada):
                (mensaje,) = errores_de(pantalla(COMPLETA.replace(control("cargar-mas"), mostrada)))
                self.assertIn("cargar-mas", mensaje)

    def test_el_control_va_en_la_pantalla_que_dice_la_tabla(self):
        (mensaje,) = errores_de(pantalla("x"), pantalla(COMPLETA, "otra.html"))
        self.assertIn("pedidos.html", mensaje)

    def test_automatico_tambien_necesita_un_control_que_se_pulse(self):
        seccion = COLUMNAS + FILA.replace("cargar-mas", "automatico")
        self.assertEqual(errores_de(pantalla(COMPLETA.replace("cargar-mas", "automatico")), seccion=seccion), [])
        sin_boton = COMPLETA.replace(control("cargar-mas"), control("automatico", "div"))
        (mensaje,) = errores_de(pantalla(sin_boton), seccion=seccion)
        self.assertIn("automatico", mensaje)

    def test_las_paginas_con_numero_van_en_una_navegacion(self):
        seccion = COLUMNAS + FILA.replace("cargar-mas", "paginas")
        cuerpo = COMPLETA.replace(control("cargar-mas"), control("paginas", 'nav aria-label="Páginas"'))
        self.assertEqual(errores_de(pantalla(cuerpo), seccion=seccion), [])

    def test_una_pantalla_que_no_existe(self):
        for inexistente in ("otra.html", "prototipo/pedidos.html", "../pedidos.html"):
            with self.subTest(inexistente):
                mensajes = errores_de(pantalla(COMPLETA), seccion=COLUMNAS + FILA.replace("pedidos.html", inexistente))
                self.assertEqual(len(mensajes), 1)
                self.assertIn(f'"{inexistente}"', mensajes[0])

    def test_una_lista_del_prototipo_que_nadie_declaro(self):
        for seccion in ("Ninguna: no hay.\n", COLUMNAS + FILA.replace("L-001", "L-002")):
            with self.subTest(seccion):
                propias = [m for m in errores_de(pantalla(COMPLETA), seccion=seccion) if "L-001" in m]
                self.assertEqual(len(propias), 1)
                self.assertIn("pedidos.html", propias[0])


class TestAvisos(unittest.TestCase):
    def test_solo_avisa_si_nadie_declaro_las_listas(self):
        (aviso,) = avisos_de_listas(leer_listas(CABECERA)[0])
        self.assertIn("## Listas que crecen", aviso)
        self.assertIn("No invalida una UX ya aprobada", aviso)
        for seccion in ("Ninguna: no hay.\n", COLUMNAS + FILA, ""):
            with self.subTest(seccion):
                self.assertEqual(avisos_de_listas(leer_listas(entrada(seccion))[0]), ())


if __name__ == "__main__":
    unittest.main()

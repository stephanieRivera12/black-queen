"""El catálogo de estilos: cada ficha está completa, fechada y alcanzable desde el índice."""
import re
import unittest

import tests.contexto
from arquitectura_validador.dominio.lectura import leer_documento, seccion_de, tabla_de, tiene_contenido
from arquitectura_validador.constantes import COLUMNAS_DEPENDENCIAS
from arquitectura_validador.dominio.reglas.dependencias import defectos_de_dependencias
from prd_validador.dominio.markdown import es_fecha_valida, vinetas

CARPETA_CATALOGO = tests.contexto.RAIZ / "plugin" / "skills" / "arquitectura" / "referencias" / "catalogo"
RUTA_INDICE = CARPETA_CATALOGO / "indice.md"

# Grupo (carpeta) -> título de su tabla en el índice y fichas iniciales (spec §5.4.1).
GRUPOS = {
    "codigo": ("Organización del código", ("capas", "hexagonal", "slices-verticales", "mvc")),
    "despliegue": ("Forma de desplegar", ("monolito-modular", "microservicios", "serverless")),
    "comunicacion": ("Comunicación", ("directa", "eventos-y-colas", "cqrs")),
    "lenguaje": ("Lenguaje y framework", (
        "nextjs", "node-api", "astro", "django", "fastapi", "spring", "dotnet", "go", "react-native", "flutter",
        "react-vite", "vue", "svelte", "angular",
    )),
    "persistencia": ("Persistencia", (
        "postgresql", "mysql", "sqlite", "mongodb", "dynamodb", "redis", "busqueda-y-vectores",
    )),
    "alojamiento": ("Alojamiento", (
        "vercel", "cloudflare", "aws", "google-cloud", "contenedores", "servidor-propio",
    )),
}
APARTADOS = (
    "En una frase", "Conviene cuando", "No conviene cuando", "Qué cuesta",
    "Hasta dónde escala y qué se cambia después", "Combina con", "Errores comunes", "Fuentes",
)
APARTADO_CARPETAS = "Carpetas"
APARTADO_DEPENDENCIAS = "Dependencias"
APARTADOS_PROPIOS = {"codigo": (APARTADO_CARPETAS, APARTADO_DEPENDENCIAS)}
APARTADO_FUENTES = "Fuentes"
# Lo que cada grupo de tecnología debe decir además (plan, Tarea 9).
MARCAS_PROPIAS = {
    "persistencia": ("Forma de datos:", "Consistencia:"),
    "alojamiento": ("Te ata:", "Cómo se sale:"),
}
CAMPO_NOMBRE, CAMPO_GRUPO, CAMPO_REVISADO = "nombre", "grupo", "revisado"

SECCION_SENALES = "Señales y qué preguntar"
COLUMNAS_SENALES = ("Señal", "Qué preguntar si el PRD no lo dice")
COLUMNAS_GRUPO = ("Señal", "Candidatas", "Descarta")
COLUMNA_SENAL, COLUMNA_CANDIDATAS, COLUMNA_DESCARTA = COLUMNAS_GRUPO
SECCION_COMBINAR = "Cómo se combinan"
PREFIJO_BASE = "Base"
MIN_ELECCIONES_DISTINTAS = 2

MAX_LINEAS_FICHA = 60
PATRON_PRECIO = r"(?:US\$|\$|€)\s?\d"
PATRON_FUENTE = r"^- .*https://\S+.*consultado el (?P<fecha>\d{4}-\d{2}-\d{2})"
PATRON_RUTA_FICHA = r"`([\w-]+/[\w-]+\.md)`"


def rutas_de_fichas():
    return sorted(CARPETA_CATALOGO.glob("*/*.md"))


def nombre_relativo(ruta):
    return ruta.relative_to(CARPETA_CATALOGO).as_posix()


def leer(ruta):
    return leer_documento(ruta, ruta.read_text(encoding="utf-8"))


def candidatas_de(tabla, columna):
    return {ruta for fila in tabla.filas for ruta in re.findall(PATRON_RUTA_FICHA, fila.celdas[columna])}


class FichasTest(unittest.TestCase):
    def por_ficha(self, comprobar):
        for ruta in rutas_de_fichas():
            with self.subTest(ficha=nombre_relativo(ruta)):
                comprobar(ruta, leer(ruta))

    def test_estan_las_fichas_iniciales(self):
        esperadas = {f"{grupo}/{ficha}.md" for grupo, (_, fichas) in GRUPOS.items() for ficha in fichas}
        self.assertLessEqual(esperadas, set(map(nombre_relativo, rutas_de_fichas())))

    def test_el_encabezado_tiene_nombre_grupo_y_fecha_valida(self):
        def comprobar(ruta, ficha):
            self.assertTrue(ficha.campos.get(CAMPO_NOMBRE))
            self.assertEqual(ficha.campos.get(CAMPO_GRUPO), ruta.parent.name)
            self.assertTrue(es_fecha_valida(ficha.campos.get(CAMPO_REVISADO, "")))

        self.por_ficha(comprobar)

    def test_cada_apartado_tiene_contenido(self):
        def comprobar(ruta, ficha):
            for titulo in APARTADOS + APARTADOS_PROPIOS.get(ruta.parent.name, ()):
                seccion = seccion_de(ficha, titulo)
                self.assertTrue(seccion and tiene_contenido(ficha, seccion), titulo)

        self.por_ficha(comprobar)

    def test_datos_y_alojamiento_dicen_lo_propio_de_su_grupo(self):
        def comprobar(ruta, _):
            texto = ruta.read_text(encoding="utf-8")
            for marca in MARCAS_PROPIAS.get(ruta.parent.name, ()):
                self.assertIn(marca, texto)

        self.por_ficha(comprobar)

    def test_solo_el_grupo_de_codigo_propone_carpetas(self):
        def comprobar(ruta, ficha):
            propios = APARTADOS_PROPIOS.get(ruta.parent.name, ())
            self.assertEqual(seccion_de(ficha, APARTADO_CARPETAS) is not None, APARTADO_CARPETAS in propios)

        self.por_ficha(comprobar)

    def test_cada_forma_de_organizar_el_codigo_dice_que_puede_usar_cada_parte(self):
        """La tabla cumple la regla del RFC y vive en las carpetas que propone la misma ficha, sin olvidar ninguna."""
        for nombre in GRUPOS["codigo"][1]:
            with self.subTest(ficha=nombre):
                ficha = leer(CARPETA_CATALOGO / "codigo" / f"{nombre}.md")
                self.assertEqual(tuple(defectos_de_dependencias(ficha)), ())
                filas = tabla_de(ficha, APARTADO_DEPENDENCIAS, COLUMNAS_DEPENDENCIAS).filas
                viven = {re.search(r"`(?:\w+/)*?([\w-]+)/?`", fila.celdas["Dónde vive"])[1] for fila in filas}
                texto = "\n".join(linea.texto for linea in ficha.lineas)
                arbol = re.search(r"## Carpetas\n```\n\w+/[^\n]*\n(.*?)```", texto, re.DOTALL)[1]
                self.assertEqual(viven, set(re.findall(r"(?m)^  ([\w-]+)", arbol)))

    def test_mvc_advierte_que_no_toda_separacion_es_mvc(self):
        self.assertIn("- Llamar MVC a cualquier separación", (CARPETA_CATALOGO / "codigo" / "mvc.md").read_text(encoding="utf-8"))

    def test_cada_fuente_tiene_url_y_fecha_de_consulta(self):
        def comprobar(_, ficha):
            fuentes = vinetas(seccion_de(ficha, APARTADO_FUENTES).cuerpo)
            self.assertTrue(fuentes)
            for linea in fuentes:
                fuente = re.match(PATRON_FUENTE, linea.texto)
                self.assertTrue(fuente and es_fecha_valida(fuente.group("fecha")), linea.texto)

        self.por_ficha(comprobar)

    def test_cabe_en_una_pagina(self):
        def comprobar(ruta, _):
            self.assertLessEqual(len(ruta.read_text(encoding="utf-8").splitlines()), MAX_LINEAS_FICHA)

        self.por_ficha(comprobar)

    def test_no_guarda_precios(self):
        def comprobar(ruta, _):
            self.assertNotRegex(ruta.read_text(encoding="utf-8"), PATRON_PRECIO)

        self.por_ficha(comprobar)


class IndiceTest(unittest.TestCase):
    def setUp(self):
        self.indice = leer(RUTA_INDICE)

    def tabla(self, titulo, columnas):
        tabla = tabla_de(self.indice, titulo, columnas)
        self.assertTrue(tabla and tabla.filas, titulo)
        return tabla

    def test_dice_que_preguntar_por_cada_senal(self):
        for fila in self.tabla(SECCION_SENALES, COLUMNAS_SENALES).filas:
            self.assertTrue(all(fila.celdas.values()), fila.linea)

    def test_cada_grupo_tiene_su_tabla_con_todas_sus_fichas(self):
        for grupo, (titulo, fichas) in GRUPOS.items():
            with self.subTest(grupo=grupo):
                candidatas = candidatas_de(self.tabla(titulo, COLUMNAS_GRUPO), COLUMNA_CANDIDATAS)
                self.assertEqual(candidatas, {f"{grupo}/{ficha}.md" for ficha in fichas})

    def test_cada_grupo_parte_de_una_base(self):
        for titulo, _ in GRUPOS.values():
            with self.subTest(grupo=titulo):
                filas = self.tabla(titulo, COLUMNAS_GRUPO).filas
                self.assertTrue(filas[0].celdas[COLUMNA_SENAL].startswith(PREFIJO_BASE))

    def test_la_recomendacion_cambia_segun_la_senal(self):
        for titulo, _ in GRUPOS.values():
            with self.subTest(grupo=titulo):
                elecciones = {
                    frozenset(re.findall(PATRON_RUTA_FICHA, fila.celdas[COLUMNA_CANDIDATAS]))
                    for fila in self.tabla(titulo, COLUMNAS_GRUPO).filas
                }
                # Una fila sin ficha no es una elección del catálogo.
                self.assertGreaterEqual(len(elecciones - {frozenset()}), MIN_ELECCIONES_DISTINTAS)

    def test_toda_ficha_nombrada_existe(self):
        for titulo, _ in GRUPOS.values():
            tabla = self.tabla(titulo, COLUMNAS_GRUPO)
            nombradas = candidatas_de(tabla, COLUMNA_CANDIDATAS) | candidatas_de(tabla, COLUMNA_DESCARTA)
            self.assertLessEqual(nombradas, set(map(nombre_relativo, rutas_de_fichas())))

    def test_ninguna_fila_propone_y_descarta_la_misma_ficha(self):
        for titulo, _ in GRUPOS.values():
            for fila in self.tabla(titulo, COLUMNAS_GRUPO).filas:
                propuestas, descartadas = (
                    set(re.findall(PATRON_RUTA_FICHA, fila.celdas[columna]))
                    for columna in (COLUMNA_CANDIDATAS, COLUMNA_DESCARTA)
                )
                self.assertFalse(propuestas & descartadas, fila.linea)

    def test_toda_ficha_esta_en_el_indice(self):
        texto = RUTA_INDICE.read_text(encoding="utf-8")
        self.assertLessEqual(set(map(nombre_relativo, rutas_de_fichas())), set(re.findall(PATRON_RUTA_FICHA, texto)))

    def test_explica_como_se_combinan(self):
        seccion = seccion_de(self.indice, SECCION_COMBINAR)
        self.assertTrue(seccion and tiene_contenido(self.indice, seccion))


if __name__ == "__main__":
    unittest.main()

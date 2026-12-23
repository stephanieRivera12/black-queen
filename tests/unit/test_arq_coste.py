"""El coste de validar crece en proporción al documento: una puerta que agota su tiempo no bloquea."""
import time
import unittest

from tests import contexto  # noqa: F401
from tests.unit.test_arq_aplicacion import F1, archivos_del_ejemplo, validar

# Cerca del límite de lectura. En una línea larga el coste lineal es de décimas.
UNA_LINEA = 900_000
# Muchas líneas cuestan más por carácter: el crecimiento se mide con documentos menores.
MUCHAS_LINEAS = 60_000
# Entre un paso y el siguiente el tamaño se multiplica por cuatro: lineal ronda 4, cuadrático 16.
PASOS = (16, 4, 1)
RAZON_MAXIMA = 8
SEGUNDOS_POR_CASO = 5.0
# Holgura de los pasos pequeños; por debajo de SEGUNDOS_MEDIBLES la razón es ruido.
SEGUNDOS_MINIMOS = 0.5
SEGUNDOS_MEDIBLES = 0.2

SECUENCIAS = ("*", "_", "`", "[", "(", "<", "<!--", "{", '"', "-")
CELDA_DE_DECISION = "| SQLite o MongoDB | ADR-002 |"


def en_una_linea(secuencia):
    return lambda tamano: "a" + secuencia * (tamano // len(secuencia)) + "a"


def en_muchas_lineas(secuencia):
    linea = f"a{secuencia}a"
    return lambda tamano: "\n".join([linea] * (tamano // (len(linea) + 1)))


def al_final_de(archivo, texto):
    archivos = archivos_del_ejemplo()
    archivos[archivo] += f"\n{texto}\n"
    return archivos


def en_la_tabla_del_readme(texto):
    archivos = archivos_del_ejemplo()
    archivos["README.md"] = archivos["README.md"].replace(CELDA_DE_DECISION, f"| SQLite o MongoDB | {texto} |")
    return archivos


def en_mermaid(tipo, texto):
    return al_final_de(F1, f"```mermaid\n{tipo}\n{texto}\n```")


def casos():
    """(nombre, cómo se arma la carpeta, el texto hostil según su tamaño, el tamaño mayor)."""
    en_rfc = lambda texto: al_final_de("rfc.md", texto)
    en_flujo = lambda texto: en_mermaid("flowchart TD", texto)
    for secuencia in SECUENCIAS:
        yield f"{secuencia} en una línea", en_rfc, en_una_linea(secuencia), UNA_LINEA
        yield f"{secuencia} en muchas líneas", en_rfc, en_muchas_lineas(secuencia), MUCHAS_LINEAS
    yield "énfasis alterno", en_rfc, en_una_linea("*_"), UNA_LINEA
    yield "código sin pareja", en_rfc, en_una_linea("` `` "), UNA_LINEA
    yield "enlace al RFC sin cerrar", en_la_tabla_del_readme, en_una_linea("](rfc.md#"), UNA_LINEA
    yield "enlace a un ADR sin cerrar", en_la_tabla_del_readme, en_una_linea("](adr/ADR-001-"), UNA_LINEA
    yield "destino entre ángulos sin cerrar", en_rfc, en_una_linea("](< "), UNA_LINEA
    yield "destino de muchos segmentos", en_rfc, lambda n: f"[x]({'a/' * (n // 2)})", UNA_LINEA
    yield "delimitadores sin pareja", en_flujo, en_una_linea("("), UNA_LINEA
    yield "formas asimétricas sin cerrar", en_flujo, lambda n: "[" + "a>" * (n // 2), UNA_LINEA
    yield "comilla sin cerrar", en_flujo, lambda n: 'a["\n' + "b\n" * (n // 2), UNA_LINEA // 6
    yield "claves img sin cerrar", en_flujo, lambda n: "a@{ x }\n" + "{!" * (n // 2), UNA_LINEA
    yield "claves img tras interrogación", en_flujo, lambda n: "a@{ x }\n" + "?!" * (n // 2), UNA_LINEA
    yield "flecha y espacios", en_flujo, lambda n: "a-->" + " " * n + "a", UNA_LINEA
    yield "nombre de entidad largo", lambda t: en_mermaid("erDiagram", t), en_una_linea("-"), UNA_LINEA


class CosteTest(unittest.TestCase):
    def test_validar_un_documento_hostil_cuesta_tiempo_lineal(self):
        for nombre, armar, texto, mayor in casos():
            with self.subTest(caso=nombre):
                self.assert_lineal(armar, texto, mayor)

    def assert_lineal(self, armar, texto, mayor):
        anterior = None
        for paso in PASOS:
            archivos = armar(texto(mayor // paso))
            inicio = time.perf_counter()
            validar(archivos)
            segundos = time.perf_counter() - inicio
            # Se corta en el primer paso lento para no esperar al siguiente, mucho peor.
            self.assertLess(segundos, max(SEGUNDOS_MINIMOS, SEGUNDOS_POR_CASO / paso))
            if anterior is not None and segundos > SEGUNDOS_MEDIBLES:
                self.assertLess(segundos / anterior, RAZON_MAXIMA)
            anterior = segundos


if __name__ == "__main__":
    unittest.main()

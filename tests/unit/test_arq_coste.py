"""El coste de validar crece en proporción al documento: una puerta que agota su tiempo no bloquea."""
import time
import unittest

from tests import contexto  # noqa: F401
from tests.unit.test_arq_llamadas import F2, F4
from tests.unit.test_arq_listas import FILA as FILA_DE_LISTA
from tests.unit.test_arq_aplicacion import F1, archivos_del_ejemplo, validar

# Tamaño mayor de cada caso, en caracteres; el menor es la cuarta parte. Lineal, el tiempo ronda 4 veces;
# cuadrático, 16. Los tamaños bastan para que un patrón cuadrático se note sin alargar la prueba.
UNA_LINEA = 40_000
MUCHAS_LINEAS = 16_000
# Copiar textos o tuplas en cada paso es cuadrático con una constante pequeña: se ve con más tamaño.
ACUMULACION = 200_000
# Con comillas, líneas largas: hay menos trabajo lineal por línea que tape lo que cuesta copiar el texto.
TEXTO_EN_LINEAS = 2_000_000
LINEA_SIN_COMILLAS = "b" * 49 + "\n"
# Cuadrático desde poco tamaño pero con poco peso: con el doble, la razón se aleja del límite.
ENLACE_A_ADR = 80_000
FACTOR_DE_TAMANO = 4
RAZON_MAXIMA = 9
# Por debajo de esto la razón entre dos tiempos es ruido.
SEGUNDOS_MEDIBLES = 0.2
# Decide la razón, no el reloj: una máquina lenta o cargada no falla. Con la razón mal y tanto tiempo, repetir
# solo alargaría el fallo. El tope absoluto es el de la puerta.
SEGUNDOS_SIN_REPETIR = 5.0
SEGUNDOS_DE_LA_PUERTA = 30.0
# Antes de fallar se repite y se toma el mejor tiempo: una pausa de la máquina no es coste.
INTENTOS = 3

FILA_DE_SERVICIO = (
    "| WhatsApp | En cada revisión, por lo que ya toca enviar | No agrupa: su API recibe un mensaje por petición. "
    "Sale en segundo plano, en el proceso de envío | 5 | 1 | 10 segundos |"
)
FILA_DE_KPI = "| KPI-002 | producto | Los mismos dos campos: el promedio de días entre `vence_el` y `pagado_el` |"
FILA_DE_PARTE = "| Web | `src/web/` | Reglas del negocio |"
FILA_DE_COSTO = "| Proceso web | 7 USD | 25 USD | [Render](https://render.com/pricing), 2026-12-29 |"
FILA_DE_RIESGO = (
    "| A03: piezas de terceros con fallos | Sí | Usa paquetes de otros | Versiones fijas y revisión automática en cada cambio |"
)
SECUENCIAS = ("*", "_", "`", "[", "(", "<", "<!--", "{", '"', "-")
DETALLE_DE_LLAMADA = "La pantalla no se actualiza sola"
CELDA_DE_DECISION = "| SQLite o MongoDB | ADR-002 |"
SI_FINAL = '"Sí, la apruebo"'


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


def en_una_llamada(texto):
    archivos = archivos_del_ejemplo()
    archivos[F4] = archivos[F4].replace(DETALLE_DE_LLAMADA, texto)
    return archivos


def en_la_tabla_de(archivo, fila, columna):
    """Lleva el texto a una celda de esa fila, que es donde lo leen las reglas."""
    def armar(texto):
        archivos = archivos_del_ejemplo()
        celdas = fila.strip("| ").split(" | ")
        nueva = " | ".join((*celdas[:columna], texto, *celdas[columna + 1:]))
        assert fila in archivos[archivo], fila
        archivos[archivo] = archivos[archivo].replace(fila, f"| {nueva} |")
        return archivos

    return armar


def en_un_supuesto(texto):
    archivos = archivos_del_ejemplo()
    archivos["rfc.md"] = archivos["rfc.md"].replace("- SUP-005:", texto)
    return archivos


def en_la_recuperacion(texto):
    archivos = archivos_del_ejemplo()
    archivos["rfc.md"] = archivos["rfc.md"].replace("| Recuperación | ", f"| Recuperación | {texto}")
    return archivos


def en_el_aviso_de_gasto(texto):
    archivos = archivos_del_ejemplo()
    archivos["rfc.md"] = archivos["rfc.md"].replace("Aviso de gasto: ", f"Aviso de gasto: {texto}")
    return archivos


def cadena_de_partes(tamano):
    """Cada parte usa la siguiente y la última no usa ninguna: hay que recorrerla entera."""
    fila = "x | P{} |\n| P{} | "
    return "".join(fila.format(n, n) for n in range(tamano // len(fila))) + "x"


def muchas_listas(tamano):
    fila = FILA_DE_LISTA.replace("L-001", "L-{n}")
    return "x | `id` | Ninguno | cargar-mas | último visto |\n" + "\n".join(
        fila.format(n=n) for n in range(tamano // len(fila)))


def muchas_pantallas(tamano):
    fila = "| p{n}.html | al abrir | 1 | `GET /{n}` | x"
    return "x |\n" + " |\n".join(fila.format(n=n) for n in range(tamano // len(fila)))


def en_las_respuestas(texto):
    archivos = archivos_del_ejemplo()
    archivos["entrada.md"] = archivos["entrada.md"].replace("## Respuestas\n", f"## Respuestas\n\n{texto}\n")
    return archivos


def en_el_si_final(texto):
    archivos = archivos_del_ejemplo()
    archivos["entrada.md"] = archivos["entrada.md"].replace(SI_FINAL, texto)
    return archivos


def repetido_y_otra_cosa(secuencia):
    """Lo repetido encaja desde el principio y solo falla al final, que es cuando un patrón vuelve atrás."""
    return lambda tamano: secuencia * (tamano // len(secuencia)) + "otra cosa"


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
    yield "enlace a un ADR sin cerrar", en_la_tabla_del_readme, en_una_linea("](adr/ADR-001-"), ENLACE_A_ADR
    yield "destino entre ángulos sin cerrar", en_rfc, en_una_linea("](< "), UNA_LINEA
    yield "destino de muchos segmentos", en_rfc, lambda n: f"[x]({'a/' * (n // 2)})", ACUMULACION
    yield "delimitadores sin pareja", en_flujo, en_una_linea("("), ACUMULACION
    yield "formas asimétricas sin cerrar", en_flujo, lambda n: "[" + "a>" * (n // 2), UNA_LINEA
    for hostil in ("Cada:  ", "Para: ", "Motivo : ", "`GET /a", "`A", "<", "..", "<!--", "No aplica:", "por ", "pendiente de ", "0", "Cada: 0"):
        yield f"{hostil} en el detalle de una llamada", en_una_llamada, en_una_linea(hostil), UNA_LINEA
    yield "muchas pantallas distintas", en_una_llamada, muchas_pantallas, ACUMULACION
    for hostil in ("si ", "- ¿Apruebas la arquitectura completa? sí\n", "aprueba  ", "no tengo ", "falta", "\n"):
        yield f"{hostil} en las respuestas", en_las_respuestas, en_una_linea(hostil), UNA_LINEA
    for hostil in ("si ", "no tengo cambios ", "apruebo todo bien ", "apruebo todo está bien "):
        yield f"{hostil} en el sí final", en_el_si_final, repetido_y_otra_cosa(hostil), UNA_LINEA
    yield "respuestas sin cerrar", en_las_respuestas, en_una_linea("Apruebas la arquitectura completa ? "), UNA_LINEA
    for columna, hostil in ((1, "`"), (1, "`a"), (2, "`a "), (3, "por definir "), (4, "cargar-mas "), (5, "hasta la página 0")):
        yield f"{hostil} en una lista", en_la_tabla_de(F4, FILA_DE_LISTA, columna), repetido_y_otra_cosa(hostil), UNA_LINEA
    for hostil in ("5", "50. Motivo: ", "0"):
        yield f"{hostil} en un tamaño", en_la_tabla_de("contratos.md", "| Tamaño máximo | 50 |", 1), en_una_linea(hostil), UNA_LINEA
    for columna, hostil in ((0, "A01 "), (0, "API"), (1, "sí"), (3, "ninguno "), (3, "no aplica")):
        yield f"{hostil} en un riesgo", en_la_tabla_de("seguridad.md", FILA_DE_RIESGO, columna), repetido_y_otra_cosa(hostil), UNA_LINEA
    for hostil in ("0", "9", "1,", "10 s ", "0,0 "):
        yield f"{hostil} en un tiempo límite", en_la_tabla_de(F2, FILA_DE_SERVICIO, 5), repetido_y_otra_cosa(hostil), UNA_LINEA
    for columna, hostil in ((0, "KPI-"), (0, "KPI-001 "), (1, "producto "), (2, "por definir ")):
        yield f"{hostil} en un KPI", en_la_tabla_de("rfc.md", FILA_DE_KPI, columna), repetido_y_otra_cosa(hostil), UNA_LINEA
    for hostil in (" ", "- ", "SUP-005 ", "SUP-005: por definir "):
        yield f"{hostil} en un supuesto", en_un_supuesto, repetido_y_otra_cosa(hostil), UNA_LINEA
    for columna, hostil in ((0, "a"), (1, ","), (2, "Datos,"), (2, "Web, "), (2, "."), (2, "Datos . "), (0, "Web .")):
        yield f"{hostil} en una dependencia", en_la_tabla_de("rfc.md", FILA_DE_PARTE, columna), en_una_linea(hostil), UNA_LINEA
    yield "cadena de partes", en_la_tabla_de("rfc.md", FILA_DE_PARTE, 1), cadena_de_partes, ACUMULACION
    for hostil in ("Caído:", "Caído ", "Copias: cada 1", "hasta ", "0", "Pérdida: 0 ", "Caído: como máximo de ",
                   "Copias: cada ", "Copias: continua ", "Copias: continua, cada ", "Copias: continua, cada 1"):
        yield f"{hostil} en la recuperación", en_la_recuperacion, repetido_y_otra_cosa(hostil), UNA_LINEA
    for columna, hostil in ((1, "1"), (1, "1,1"), (3, "https://"), (3, "2026-12-29 "), (3, "2026-12-")):
        yield f"{hostil} en un costo", en_la_tabla_de("rfc.md", FILA_DE_COSTO, columna), repetido_y_otra_cosa(hostil), UNA_LINEA
    for hostil in (" ", "- ", "desde ", "1", "1,1", "5 USD al mes, a ", ": ", ": 5 USD al mes, para "):
        yield f"{hostil} en el aviso de gasto", en_el_aviso_de_gasto, repetido_y_otra_cosa(hostil), UNA_LINEA
    yield "muchas listas", en_la_tabla_de(F4, FILA_DE_LISTA, 1), muchas_listas, ACUMULACION
    comillas = lambda n: 'a[\n' + LINEA_SIN_COMILLAS * (n // len(LINEA_SIN_COMILLAS))
    yield "comilla sin cerrar", en_flujo, comillas, TEXTO_EN_LINEAS
    yield "flecha y espacios", en_flujo, lambda n: "a-->" + " " * n + "a", UNA_LINEA
    yield "nombre de entidad largo", lambda t: en_mermaid("erDiagram", t), en_una_linea("-"), UNA_LINEA


class CosteTest(unittest.TestCase):
    def test_validar_un_documento_hostil_cuesta_tiempo_lineal(self):
        for nombre, armar, texto, mayor in casos():
            with self.subTest(caso=nombre):
                self.assert_lineal(armar(texto(mayor // FACTOR_DE_TAMANO)), armar(texto(mayor)))

    def assert_lineal(self, menor, mayor):
        antes, despues = segundos_de(menor), segundos_de(mayor)
        for _ in range(INTENTOS - 1):
            if es_lineal(antes, despues) or despues >= SEGUNDOS_SIN_REPETIR:
                break
            antes, despues = min(antes, segundos_de(menor)), min(despues, segundos_de(mayor))
        self.assertTrue(es_lineal(antes, despues), f"{antes:.3f} s y con {FACTOR_DE_TAMANO}n {despues:.3f} s")


def segundos_de(archivos):
    inicio = time.perf_counter()
    validar(archivos)
    return time.perf_counter() - inicio


def es_lineal(antes, despues):
    crece_de_mas = despues > SEGUNDOS_MEDIBLES and despues > antes * RAZON_MAXIMA
    return despues < SEGUNDOS_DE_LA_PUERTA and not crece_de_mas


if __name__ == "__main__":
    unittest.main()

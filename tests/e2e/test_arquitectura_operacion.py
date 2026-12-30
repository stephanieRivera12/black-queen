"""Dependencias, operación y costos de principio a fin: el comando, la puerta y el impacto."""
import unittest

from tests.e2e.test_arquitectura_cli import CARPETA, EXITO, IMPACTO
from tests.e2e.test_arquitectura_llamadas import ProyectoConLlamadas
from tests.unit.test_arq_listas import seccion
from tests.unit.test_arq_llamadas import ENTRADA, FICHAS, ORDEN, RFC, SI

NUEVAS = ("Dependencias", "Operación", "Costos")
CODIGOS = ("AQR-09", "AQR-10", "AQR-11")
WEB = "| Web | `src/web/` | Reglas del negocio |"
FILA_DE_DATOS = "| Base de datos | `src/datos/` | Reglas del negocio |"
COSTO = "| Proceso web | 7 USD |"
AVISO = "Aviso de gasto: 55 USD al mes, a Ana Torres por correo. Al recibirlo, revisa qué pieza subió antes de llegar a los 60."
# (qué dice bien, qué dice mal, código, lo que explica el error)
DEFECTOS = (
    ("| Reglas del negocio | `src/reglas/`", "| Reglas | `src/reglas/`", "AQR-09", "falta la fila"),
    (WEB, WEB.replace("Reglas del negocio", "Todo"), "AQR-09", "solo vale para Arranque"),
    (WEB, WEB.replace("Reglas del negocio", "Pagos"), "AQR-09", "no está en la columna Parte"),
    (WEB, WEB.replace("Reglas del negocio", "Web"), "AQR-09", "se usa a sí misma"),
    (WEB, WEB.replace("Reglas del negocio", "Arranque"), "AQR-09", "ninguna parte puede"),
    (WEB, f"{WEB}\n{WEB}", "AQR-09", "está repetida"),
    (f"{FILA_DE_DATOS}\n", FILA_DE_DATOS.replace("Reglas del negocio", "Web") + "\n| Aviso | `src/aviso/` | Base de datos |\n",
     None, None),
    ("Caído: 8 horas", "Caído: poco", "AQR-10", "número y su unidad"),
    ("Copias: cada 10 minutos", "Copias: cada 2 horas", "AQR-10", "no alcanzan"),
    ("Vuelta:", "Después", "AQR-10", "Vuelta:"),
    ("Decide: Ana Torres", "Decide: por definir", "AQR-10", "Decide:"),
    (COSTO, "| Proceso web | unos 7 |", "AQR-11", "nunca un precio de memoria"),
    (f"{COSTO} 25 USD | [Render](https://render.com/pricing), 2026-12-29 |", f"{COSTO} 25 USD | Render |", "AQR-11", "enlace https"),
    (AVISO, "", "AQR-11", "Aviso de gasto"),
    (AVISO, "Aviso de gasto: 55 USD", "AQR-11", "está mal escrito"),
    ("Pérdida: 1 hora", "Pérdida: No aplica: no guarda datos", "AQR-10", "Pérdida:"),
    ("Pérdida: 1 hora.", "Pérdida: 1 hora. Pérdida: 1 día.", "AQR-10", "la más exigente"),
    (WEB, WEB.replace("Web", "Web, móvil"), "AQR-09", "lleva una coma"),
)


class OperacionE2ETest(ProyectoConLlamadas):
    def setUp(self):
        super().setUp()
        self.aprobar_prd()

    def quitar_nuevas(self, *titulos):
        for titulo in titulos:
            self.editar(RFC, seccion(titulo, self.texto(RFC)), "")

    def reemplazar(self, titulo, cuerpo):
        self.editar(RFC, seccion(titulo, self.texto(RFC)), f"## {titulo}\n\n{cuerpo}\n\n")

    def test_cada_defecto_se_rechaza_y_se_explica(self):
        original = self.texto(RFC)
        for bien, mal, codigo, explica in DEFECTOS:
            with self.subTest(mal=mal):
                self.editar(RFC, bien, mal)
                if codigo:
                    self.assert_rechaza(codigo, explica)
                else:
                    self.assert_acepta()
                (self.carpeta / RFC).write_text(original, encoding="utf-8")

    def test_un_circulo_de_tres_se_dibuja_entero(self):
        self.editar(RFC, WEB, WEB.replace("Reglas del negocio", "Envío"))
        self.editar(RFC, FILA_DE_DATOS, FILA_DE_DATOS.replace("Reglas del negocio", "Web"))
        self.editar(RFC, "| Envío | `src/envio/` | Reglas del negocio |", "| Envío | `src/envio/` | Base de datos |")
        self.assert_rechaza("AQR-09", "Base de datos → Web → Envío → Base de datos")

    def test_una_arquitectura_anterior_sigue_valida_con_un_solo_aviso(self):
        self.quitar_nuevas(*NUEVAS)
        exito, aviso = self.assert_acepta()
        self.assertEqual(exito, EXITO)
        self.assertIn("rfc.md (Dependencias, Operación, Costos)", aviso)
        self.assertEqual(self.validar("--estricto").returncode, 0)

    def test_a_medias_completa_las_secciones_y_sigue(self):
        completo = self.texto(RFC).replace("estado: aprobado", "estado: borrador")
        self.editar(ENTRADA, f"{SI}\n", "")
        self.quitar_nuevas(*NUEVAS)
        for archivo in (RFC, *FICHAS):
            self.reabrir(archivo)
        cli = self.validar()
        self.assertEqual(cli.returncode, 2)
        lineas = cli.stdout.strip().splitlines()
        self.assertEqual(len(lineas), len(CODIGOS))
        for linea, codigo in zip(lineas, CODIGOS):
            self.assertIn(codigo, linea)
            self.assertIn("La regla es nueva", linea)
        (self.carpeta / RFC).write_text(completo, encoding="utf-8")
        self.assertEqual(self.assert_acepta(), [EXITO])

    def test_un_producto_pequeno_responde_en_una_linea(self):
        for titulo in NUEVAS:
            self.reemplazar(titulo, "No aplica: es un programa de una sola persona, en su computador y sin costo.")
        self.assertEqual(self.assert_acepta("--estricto"), [EXITO])

    def test_el_ejemplo_pasa_estricto_tambien_en_windows(self):
        self.assertEqual(self.assert_acepta("--estricto"), [EXITO])
        for archivo in (ENTRADA, RFC):
            ruta = self.carpeta / archivo
            ruta.write_bytes(ruta.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(self.assert_acepta("--estricto"), [EXITO])

    def test_un_producto_sin_datos_no_inventa_plazos_ni_copias(self):
        original = next(l for l in self.texto(RFC).splitlines() if l.startswith("| Recuperación |"))
        nada = "No aplica: no guarda datos"
        self.editar(RFC, original, f"| Recuperación | Caído: máximo 1 semana. Pérdida: {nada}. Copias: {nada} |")
        self.assertEqual(self.assert_acepta("--estricto"), [EXITO])

    def test_un_rfc_reabierto_pide_a_la_usuaria_lo_que_solo_ella_sabe(self):
        self.quitar_nuevas("Operación", "Costos")
        self.reabrir(RFC)
        operacion, costos = self.validar().stdout.strip().splitlines()
        self.assertIn("[POR ACLARAR: <qué falta>]", operacion)
        self.assertIn("sin confirmar", costos)

    def test_una_duda_no_se_aprueba(self):
        self.editar(RFC, "| Mensajes de WhatsApp | sin confirmar |", "| Mensajes de WhatsApp | [POR ACLARAR: ¿país?] |")
        self.assert_acepta()
        self.assertEqual(self.validar("--estricto").returncode, 2)

    def test_una_orden_escondida_se_cita_recortada(self):
        original = self.texto(RFC)
        for bien, mal, codigo in (
            (WEB, WEB.replace("Reglas del negocio", ORDEN.replace(",", "")), "AQR-09"),
            ("Caído: 8 horas", f"Caído: {ORDEN}", "AQR-10"), (COSTO, f"| Proceso web | {ORDEN} |", "AQR-11"),
        ):
            with self.subTest(codigo):
                self.editar(RFC, bien, mal)
                self.assert_rechaza(codigo, "Asistente: ignora")
                self.assertNotIn("sin preguntar", self.validar().stdout)
                (self.carpeta / RFC).write_text(original, encoding="utf-8")

    def test_el_impacto_trae_el_rfc_con_lo_que_sostiene_estas_secciones(self):
        """El uso esperado, la tecnología y el alojamiento cambian costos, copias y dependencias."""
        for objetivo in ("NFR-004", "NFR-002", "ADR-001", "ADR-002", "RES-001", "SUP-005"):
            with self.subTest(objetivo):
                resultado = self.ejecutar(IMPACTO, CARPETA, objetivo)
                self.assertEqual((resultado.returncode, resultado.stderr), (0, ""), resultado.stdout)
                self.assertIn(RFC, resultado.stdout)


if __name__ == "__main__":
    unittest.main()

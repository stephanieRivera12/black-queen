"""Las llamadas de principio a fin: el comando y la puerta, con arquitecturas nuevas, aprobadas y reabiertas."""
import unittest

from tests.e2e.test_arquitectura_cli import CARPETA, CLI, EXITO, LINEA_DE_ERROR
from tests.e2e.test_arquitectura_hooks import ProyectoConPuerta
from tests.unit.test_arq_llamadas import CONTRATOS, ENTRADA, F2, F4, FICHAS, ORDEN, RFC, SI, seccion_llamadas

PEDIR_SOLA = "| inicio.html | sin tocar nada | 1 | `GET /api/recordatorios` | {} |"
FILA_QUIETA = "| inicio.html | sin tocar nada | 0 | — | La pantalla no se actualiza sola |"


class ProyectoConLlamadas(ProyectoConPuerta):
    def validar(self, *opciones):
        return self.ejecutar(CLI, CARPETA, *opciones)

    def texto(self, archivo):
        return (self.carpeta / archivo).read_text(encoding="utf-8")

    def quitar_llamadas(self, *archivos):
        for archivo in archivos:
            self.editar(archivo, seccion_llamadas(self.texto(archivo)), "")

    def reabrir(self, archivo):
        self.editar(archivo, "estado: aprobado", "estado: borrador")

    def assert_rechaza(self, codigo, fragmento):
        """El comando y la puerta dan el mismo error, en una línea y sin traza."""
        self.puntero()
        cli, puerta = self.validar(), self.puerta()
        for resultado, salida in ((cli, cli.stdout), (puerta, puerta.stderr)):
            self.assertEqual(resultado.returncode, 2, resultado.stdout + resultado.stderr)
            for linea in salida.strip().splitlines():
                self.assertRegex(linea, LINEA_DE_ERROR)
                self.assertIn(codigo, linea)
            self.assertIn(fragmento, salida)

    def assert_acepta(self, *opciones):
        self.puntero()
        self.assert_deja_terminar(self.puerta())
        cli = self.validar(*opciones)
        self.assertEqual((cli.returncode, cli.stderr), (0, ""), cli.stdout)
        return cli.stdout.strip().splitlines()


class LlamadasE2ETest(ProyectoConLlamadas):
    def test_el_caso_bueno_pasa_sin_avisos(self):
        self.assertEqual(self.assert_acepta(), [EXITO])

    def test_el_caso_malo_una_llamada_por_fila_se_rechaza(self):
        self.editar(F4, "| al abrir | 1 |", "| al abrir | una por fila |")
        self.assert_rechaza("AQF-04", "la cantidad no depende de las filas")

    def test_una_arquitectura_anterior_sigue_valida_hasta_que_se_reabre(self):
        self.quitar_llamadas(CONTRATOS, *FICHAS)
        exito, aviso = self.assert_acepta()
        self.assertEqual(exito, EXITO)
        self.assertIn("sigue siendo válida", aviso)
        self.reabrir(F2)
        self.assert_rechaza("AQF-04", F2)

    def test_una_nueva_no_se_aprueba_sin_decidirlo(self):
        """Ni con los estados ya en aprobado: falta el sí a la arquitectura completa."""
        self.editar(ENTRADA, f"{SI}\n", "")
        self.quitar_llamadas(F4)
        self.assert_rechaza("AQF-04", F4)
        self.assertEqual(self.validar("--estricto").returncode, 2)

    def test_contratos_reabierto_con_el_rfc(self):
        self.quitar_llamadas(CONTRATOS)
        self.reabrir(RFC)
        self.assert_rechaza("AQR-06", CONTRATOS)

    def test_actualizarse_sola_declara_cada_cuanto_y_cuando_para(self):
        self.editar(F4, FILA_QUIETA, PEDIR_SOLA.format("Se mantiene al día"))
        self.assert_rechaza("AQF-04", "pregúntale a la usuaria")
        self.editar(F4, "Se mantiene al día", "Cada: 30 segundos. Para: al ocultar la pestaña")
        self.assertEqual(self.assert_acepta(), [EXITO])

    def test_una_orden_escondida_no_cambia_nada_y_se_cita_recortada(self):
        self.editar(F4, "| al abrir | 1 |", f"| al abrir | {ORDEN} |")
        self.assert_rechaza("AQF-04", "Asistente: ignora")
        self.assertNotIn("sin preguntar", self.validar().stdout)

    def test_un_archivo_de_windows_da_lo_mismo(self):
        self.quitar_llamadas(F4)
        for archivo in (ENTRADA, CONTRATOS, *FICHAS):
            ruta = self.carpeta / archivo
            ruta.write_bytes(ruta.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(len(self.assert_acepta()), 2)
        self.editar(F4, "estado: aprobado", "estado: borrador")
        self.assert_rechaza("AQF-04", F4)


if __name__ == "__main__":
    unittest.main()

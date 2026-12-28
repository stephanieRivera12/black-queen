import json
import os
import shutil
import subprocess
import unittest

from tests.contexto import SCRIPTS
from tests.e2e.test_arquitectura_cli import ADR_1, AVISO_TRAZA, CARPETA, F_001, LANZADOR, SH, ProyectoArq

PUERTA = SCRIPTS / "puerta_arquitecto.py"
RUTA_PUNTERO = "docs/arquitectura/.arquitectura-activo.json"
ARQUITECTO = '{"agent_type":"black-queen:arquitecto"}'


class ProyectoConPuerta(ProyectoArq):
    def setUp(self):
        super().setUp()
        self.puntero()

    def puntero(self, **cambios):
        datos = {
            "carpeta": CARPETA, "activo": True, "fase": "funcionalidad", "fallos": 0, "errores_restantes": [],
            **cambios,
        }
        (self.proyecto / RUTA_PUNTERO).write_text(json.dumps(datos), encoding="utf-8")

    def leer_puntero(self):
        return json.loads((self.proyecto / RUTA_PUNTERO).read_text(encoding="utf-8"))

    def puerta(self, evento=ARQUITECTO):
        entorno = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.proyecto))
        return subprocess.run(
            [SH, str(LANZADOR), str(PUERTA)], input=evento, capture_output=True, encoding="utf-8", env=entorno,
        )

    def assert_deja_terminar(self, resultado):
        self.assertEqual((resultado.returncode, resultado.stdout, resultado.stderr), (0, "", ""))


class TestPuertaArquitecto(ProyectoConPuerta):
    def romper(self):
        self.editar(ADR_1, "estado: aceptado", "estado: firme")

    def test_bloquea_al_arquitecto_y_cuenta_el_fallo(self):
        self.romper()
        r = self.puerta()
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(r.stderr.startswith(f"{ADR_1}: AQD-01 línea 3: "), r.stderr)
        self.assertEqual(self.leer_puntero()["fallos"], 1)
        self.assertEqual(self.leer_puntero()["fase"], "funcionalidad")

    def test_fase_general_no_exige_fichas(self):
        shutil.rmtree(self.carpeta / "funcionalidades")
        self.puntero(fase="general")
        self.assert_deja_terminar(self.puerta())
        self.puntero(fase="general", fallos=2)
        self.assert_deja_terminar(self.puerta())
        self.assertEqual(self.leer_puntero()["fallos"], 0)

    def test_fase_funcionalidad_valida_la_ficha_que_hay(self):
        for carpeta in (self.carpeta / "funcionalidades").iterdir():
            if carpeta.name != F_001.split("/")[1]:
                shutil.rmtree(carpeta)
        self.assert_deja_terminar(self.puerta())

    def test_otros_agentes_y_puntero_inactivo_no_hacen_nada(self):
        self.romper()
        for agente in ("black-queen:revisor-arquitectura", "black-queen:disenador-ux"):
            with self.subTest(agente=agente):
                self.assert_deja_terminar(self.puerta(json.dumps({"agent_type": agente})))
        self.puntero(activo=False)
        self.assert_deja_terminar(self.puerta())
        (self.proyecto / RUTA_PUNTERO).unlink()
        self.assert_deja_terminar(self.puerta())

    def test_un_agente_ajeno_de_nombre_parecido_no_gasta_intentos(self):
        self.romper()
        for agente in ("software-arquitecto", "mi-arquitecto", "otro-plugin:arquitecto"):
            with self.subTest(agente=agente):
                self.assert_deja_terminar(self.puerta(json.dumps({"agent_type": agente})))
                self.assertEqual(self.leer_puntero()["fallos"], 0)

    def test_tercer_intento_deja_terminar_y_guarda_lo_que_falta(self):
        self.romper()
        self.puntero(fallos=2)
        self.assert_deja_terminar(self.puerta())
        puntero = self.leer_puntero()
        self.assertEqual(puntero["fallos"], 3)
        self.assertTrue(puntero["errores_restantes"][0].startswith(f"{ADR_1}: AQD-01"))

    def test_puntero_corrupto_o_carpeta_fuera_del_proyecto_deja_terminar(self):
        self.romper()
        casos = ["{no es json", json.dumps({"carpeta": CARPETA, "activo": True})]
        casos += [
            json.dumps({"carpeta": carpeta, "activo": True, "fase": fase, "fallos": 0, "errores_restantes": []})
            for carpeta, fase in (
                ("../fuera", "general"), (str(self.proyecto.parent), "general"), ("docs/ux/taller", "general"),
                (CARPETA, "otra"),
            )
        ]
        for caso in casos:
            with self.subTest(caso=caso):
                (self.proyecto / RUTA_PUNTERO).write_text(caso, encoding="utf-8")
                self.assert_deja_terminar(self.puerta())

    def test_evento_basura_deja_terminar(self):
        self.romper()
        for evento in ("", "no es json", "[1]"):
            with self.subTest(evento=evento):
                self.assert_deja_terminar(self.puerta(evento))

    def test_los_mensajes_no_traen_rutas_internas_ni_trazas(self):
        self.editar(F_001, "cubre: US-001", "cubre: US-099")
        mensaje = self.puerta().stderr
        self.assertTrue(mensaje)
        for ruta in (self.proyecto, SCRIPTS):
            self.assertNotIn(str(ruta), mensaje)
        self.assertNotIn(AVISO_TRAZA, mensaje)

    def test_la_puerta_solo_escribe_su_puntero(self):
        self.romper()

        def foto():
            return {
                p.relative_to(self.proyecto).as_posix(): p.read_bytes()
                for p in self.proyecto.rglob("*") if p.is_file() and p.name != ".arquitectura-activo.json"
            }
        antes = foto()
        self.puerta()
        self.assertEqual(foto(), antes)

    def test_el_hook_esta_registrado_como_cuarto_de_subagent_stop(self):
        hooks = json.loads((SCRIPTS.parent / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        propios = hooks["hooks"]["SubagentStop"][0]["hooks"]
        self.assertEqual(len(propios), 4)
        self.assertTrue(propios[3]["command"].endswith('scripts/puerta_arquitecto.py"'))
        self.assertEqual(propios[3]["timeout"], 30)


if __name__ == "__main__":
    unittest.main()

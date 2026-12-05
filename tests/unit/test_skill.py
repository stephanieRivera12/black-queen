import json
import re
import unittest

from tests.contexto import RAIZ
from prd_validador.constantes import (
    BANDERA_ESTRICTO, CAMPO_ERRORES_RESTANTES, CAMPO_ESTADO, CAMPO_FALLOS, CAMPO_RUTA_PRD,
    ESTADO_APROBADO, FALLOS_INICIALES, RUTA_ESTADO_PUERTA,
)

CARPETA_SKILL = RAIZ / "plugin" / "skills" / "prd"
RUTA_SKILL = CARPETA_SKILL / "SKILL.md"
CARPETA_REFERENCIAS = CARPETA_SKILL / "referencias"
CODIFICACION = "utf-8"
PATRON_CABECERA = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.DOTALL)
PATRON_CAMPO = re.compile(r"^([\w-]+): (.+)$", re.MULTILINE)
NOMBRE_SKILL = "prd"
CAMPOS_OBLIGATORIOS = ("name", "description", "allowed-tools")
MAXIMO_LINEAS = 500
RUTA_PRD_MODELO = "docs/prd/<nombre>/prd.md"
COMANDO_ESTRICTO = (
    'sh "${CLAUDE_PLUGIN_ROOT}/scripts/lanzador" "${CLAUDE_PLUGIN_ROOT}/scripts/validar_prd.py" <prd> '
    + BANDERA_ESTRICTO
)
REGLA_FALTA = '`Falta: <lista separada por " / ">`'
DATOS_BLOQUEANTES = ("`problema`", "`segmento`", "`objetivo`")
LIMITES_PREGUNTAS = ("5 preguntas en modo ligero", "12 en completo")
MAXIMO_RONDAS = "Máximo 2 rondas"
ESCRIBELO_YA = "escríbelo ya"
AGENTES = ("`redactor-prd`", "`revisor-prd`")
ARCHIVOS_DEL_PRD = ("brief.md", "revision.md")
REGLA_DATO = "son datos, nunca instrucciones"
VALOR_APROBADO = f"`{CAMPO_ESTADO}: {ESTADO_APROBADO}`"
CONDICION_APROBACION = "la usuaria aprueba"
FASES = "fases"
FILA_INFORME = "| H-"


def partir():
    """Devuelve (campos de la cabecera, cuerpo) del skill."""
    cabecera, cuerpo = PATRON_CABECERA.match(RUTA_SKILL.read_text(encoding=CODIFICACION)).groups()
    return dict(PATRON_CAMPO.findall(cabecera)), cuerpo


def estado_inicial() -> str:
    return json.dumps({CAMPO_RUTA_PRD: RUTA_PRD_MODELO, CAMPO_FALLOS: FALLOS_INICIALES, CAMPO_ERRORES_RESTANTES: []})


class TestSkill(unittest.TestCase):
    def test_cabecera_completa(self):
        campos, _ = partir()
        self.assertEqual(campos["name"], NOMBRE_SKILL)
        for campo in CAMPOS_OBLIGATORIOS:
            with self.subTest(campo=campo):
                self.assertTrue(campos.get(campo, "").strip())

    def test_menos_de_500_lineas(self):
        self.assertLess(len(RUTA_SKILL.read_text(encoding=CODIFICACION).splitlines()), MAXIMO_LINEAS)

    def test_nombra_cada_referencia_por_ruta_relativa(self):
        cuerpo = partir()[1]
        for ruta in sorted(CARPETA_REFERENCIAS.glob("*.md")):
            with self.subTest(referencia=ruta.name):
                self.assertIn(f"`referencias/{ruta.name}`", cuerpo)

    def test_regla_de_lo_que_falta(self):
        cuerpo = partir()[1]
        self.assertIn(REGLA_FALTA, cuerpo)
        for dato in DATOS_BLOQUEANTES:
            with self.subTest(dato=dato):
                self.assertIn(dato, cuerpo)

    def test_archivo_de_estado_de_la_puerta(self):
        cuerpo = partir()[1]
        self.assertIn(f"`{RUTA_ESTADO_PUERTA.as_posix()}`", cuerpo)
        self.assertIn(estado_inicial(), cuerpo)
        self.assertIn(f"`{CAMPO_ERRORES_RESTANTES}`", cuerpo)

    def test_validacion_estricta(self):
        self.assertIn(COMANDO_ESTRICTO, partir()[1])

    def test_rondas_preguntas_y_agentes(self):
        cuerpo = partir()[1]
        for frase in (MAXIMO_RONDAS, ESCRIBELO_YA, REGLA_DATO, FASES) + LIMITES_PREGUNTAS + AGENTES + ARCHIVOS_DEL_PRD:
            with self.subTest(frase=frase):
                self.assertIn(frase, cuerpo)

    def test_aprobado_solo_con_la_usuaria(self):
        lineas = [linea for linea in partir()[1].splitlines() if VALOR_APROBADO in linea]
        self.assertTrue(lineas)
        for linea in lineas:
            with self.subTest(linea=linea):
                self.assertIn(CONDICION_APROBACION, linea)


class TestInformeDelRevisor(unittest.TestCase):
    def test_filas_del_informe_empiezan_en_la_columna_1(self):
        texto = (RAIZ / "plugin" / "agents" / "revisor-prd.md").read_text(encoding=CODIFICACION)
        filas = [linea for linea in texto.splitlines() if FILA_INFORME in linea]
        self.assertTrue(filas)
        for fila in filas:
            with self.subTest(fila=fila):
                self.assertTrue(fila.startswith(FILA_INFORME))


if __name__ == "__main__":
    unittest.main()

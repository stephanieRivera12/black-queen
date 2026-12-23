import unittest
from pathlib import Path

import tests.contexto  # noqa: F401
from arquitectura_validador.dominio.lectura import leer_documento
from arquitectura_validador.dominio.mermaid import bloques_mermaid, entidades_del_erd
from arquitectura_validador.dominio.reglas.diagramas import reglas_mermaid

RUTA = Path("docs/arquitectura/taller/rfc.md")


def documento_con(contenido):
    return leer_documento(RUTA, f"```mermaid\n{contenido}\n```")


def bloque_de(contenido):
    return bloques_mermaid(documento_con(contenido).lineas)[0]


class BloquesMermaidTest(unittest.TestCase):
    def test_lee_tipo_lineas_y_posicion(self):
        bloques = bloques_mermaid(leer_documento(RUTA, "a\n```mermaid\n%% nota\n\nflowchart LR\n  A\n```").lineas)
        self.assertEqual([(b.tipo, b.linea, b.cerrado, len(b.lineas)) for b in bloques], [("flowchart", 2, True, 4)])

    def test_solo_los_bloques_mermaid(self):
        self.assertEqual(bloques_mermaid(leer_documento(RUTA, "```python\nx\n```").lineas), ())

    def test_un_bloque_vacio_no_tiene_tipo(self):
        self.assertEqual(bloque_de("").tipo, "")

    def test_entidades_del_erd_sin_comillas_y_de_ambos_lados(self):
        bloque = bloque_de('erDiagram\n  Cliente ||--o{ "Veh\u00edculo" : tiene\n  Cita {\n    string id PK\n  }')
        self.assertEqual(entidades_del_erd(bloque), {"Cliente", "Veh\u00edculo", "Cita"})

    def test_entidades_con_alias_relacion_punteada_y_bloque_en_una_linea(self):
        bloque = bloque_de('erDiagram\n  p[Persona] }o..|| Cita : x\n  "Orden de trabajo" {\n  }\n  Pago { int id }')
        self.assertEqual(entidades_del_erd(bloque), {"p", "Cita", "Orden de trabajo", "Pago"})

    def test_una_entidad_sola_en_su_linea_cuenta_con_o_sin_comillas(self):
        bloque = bloque_de('erDiagram\n  Cliente\n  "Orden de trabajo"\n  p[Persona]')
        self.assertEqual(entidades_del_erd(bloque), {"Cliente", "Orden de trabajo", "p"})

    def test_ni_el_tipo_ni_los_atributos_ni_direction_ni_comentarios_son_entidades(self):
        bloque = bloque_de("erDiagram\n  direction LR\n  %%nota\n  Cita {\n    id\n    string fecha\n  }\n  Pago")
        self.assertEqual(entidades_del_erd(bloque), {"Cita", "Pago"})

    def test_las_tildes_descompuestas_coinciden(self):
        bloque = bloque_de('erDiagram\n  "Vehi\u0301culo" {\n  }')
        self.assertEqual(entidades_del_erd(bloque), {"Veh\u00edculo"})


def hallazgos(contenido):
    """(código, línea, mensaje) de un bloque; la cerca ocupa la línea 1."""
    return [(e.error.codigo, e.error.linea, e.error.mensaje) for e in reglas_mermaid(documento_con(contenido))]


def lineas_con_error(contenido):
    return [(codigo, linea) for codigo, linea, _ in hallazgos(contenido)]


# Los diagramas de la sonda (secciones 1 y 2), copiados.
VALIDOS = {
    "general": """flowchart LR
  Due\u00f1o([Due\u00f1o del taller]) --> Web[Aplicaci\u00f3n web]
  subgraph Servidor
    Web --> API[M\u00f3dulo de citas]
    API --> Avisos[M\u00f3dulo de avisos]
  end
  API --> BD[(Base de datos)]
  Avisos -->|mensaje| Canal[Canal de mensajes]""",
    "datos": """erDiagram
  Cliente ||--o{ "Veh\u00edculo" : tiene
  "Veh\u00edculo" ||--o{ Cita : recibe
  Cliente {
    string id PK
    string nombre
  }
  Cita {
    string id PK
    date fecha
    string estado
  }""",
    "errores": """flowchart TD
  A[Elige fecha] --> B{\u00bfLa fecha es futura?}
  B -->|No| C[Muestra el motivo<br/>y conserva lo escrito]
  C --> A
  B -->|S\u00ed| D{\u00bfHay espacio?}
  D -->|No| E[Ofrece la siguiente hora libre]
  D -->|S\u00ed| F([Cita guardada])""",
    "secuencia": """sequenceDiagram
  actor D as Due\u00f1o
  participant W as Aplicaci\u00f3n
  participant C as Canal de mensajes
  D->>W: Programa el aviso
  W->>C: Env\u00eda el aviso
  alt Se entrega
    C-->>W: Entregado
  else Falla
    C-->>W: Error
    W-->>D: Avisa que no sali\u00f3
  end""",
    "estados": """stateDiagram-v2
  [*] --> Programada
  Programada --> Enviada: llega la fecha
  Programada --> Cancelada: el cliente paga
  Enviada --> [*]
  Cancelada --> [*]""",
}

ROTOS = {
    "flecha incompleta": ("flowchart LR\n  A[Inicio] -->", 3),
    "subgraph sin end": ("flowchart LR\n  subgraph Servidor\n    A --> B", 1),
    "corchete sin cerrar": ("flowchart LR\n  A[Inicio --> B[Fin]", 3),
    "llave sin cerrar en datos": ("erDiagram\n  Cita {\n    string id PK", 1),
    "alt sin end": ("sequenceDiagram\n  A->>B: Hola\n  alt Responde\n    B-->>A: S\u00ed", 1),
    "llave sin cerrar en estados": ("stateDiagram-v2\n  state Activa {\n    [*] --> Uno", 1),
}


class ContenidoProhibidoTest(unittest.TestCase):
    def test_lo_que_no_es_dibujo_es_error_en_su_linea(self):
        casos = (
            'click A href "https://x.com"',
            '  A --> B; click A callback',
            '%%{init: {"securityLevel": "loose"}}%%',
            '  A["<img src=x onerror=alert(1)>"]',
            '  A["<img/src=x onerror=alert(1)>"]',
            '  A[<b>negrita</b>]',
            '  A["<!-- x -->"]',
            '  A --> B["JavaScript:alert(1)"]',
            '  A["<br onload=x>"]',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(f"flowchart LR\n{caso}\n  Z --> Y"), [("AQG-02", 3)])

    def test_una_directiva_antes_del_tipo_tambien_es_error(self):
        errores = lineas_con_error('%%{init: {}}%%\nflowchart LR\n  A')
        self.assertEqual(errores, [("AQG-02", 2)])

    def test_el_texto_visible_inofensivo_pasa(self):
        casos = (
            '  A[Haz click aqu\u00ed] --> B["texto, click en Guardar"]',
            '  A[uno<br/>dos] --> B[x < y > z]',
            '  A[Escrito en JavaScript] <--> B',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(hallazgos(f"flowchart LR\n{caso}"), [])

    def test_los_estereotipos_de_estados_pasan(self):
        self.assertEqual(hallazgos("stateDiagram-v2\n  state c <<choice>>\n  [*] --> c"), [])

    def test_en_un_bloque_sin_cerrar_tambien_se_reportan(self):
        documento = leer_documento(RUTA, '```mermaid\nflowchart LR\n  click A href "x"\n## Sigue')
        errores = [(e.error.codigo, e.error.linea) for e in reglas_mermaid(documento)]
        self.assertEqual(errores, [("AQG-02", 1), ("AQG-02", 3)])


class EnlacesYRecursosTest(unittest.TestCase):
    def test_link_y_links_en_una_secuencia_son_error(self):
        casos = ('link A: Panel @ https://x.com', 'links A: {"Panel": "https://x.com"}',
                 'Link A: Panel @ https://x.com', 'A->>B: x; link A: P @ https://x.com')
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(f"sequenceDiagram\n  A->>B: x\n  {caso}"), [("AQG-02", 4)])

    def test_un_participante_llamado_link_pasa(self):
        for caso in ("Link->>B: x", "Link ->> B: x", "links-->>B: x", "A->>B: link al panel"):
            with self.subTest(caso):
                self.assertEqual(hallazgos(f"sequenceDiagram\n  {caso}"), [])

    def test_link_fuera_de_una_secuencia_pasa(self):
        self.assertEqual(hallazgos("flowchart LR\n  link --> B"), [])

    def test_img_en_un_nodo_de_flowchart_es_error_en_su_linea(self):
        casos = (
            '  A@{ img: "https://x.com/a.png" }',
            '  A@{ shape: rect, "img": "https://x.com/a.png" }',
            """  A@{ label: it's, img: 'https://x.com/a.png' }""",
            '  A@{ label: "}", img : "a.png" }',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(f"flowchart LR\n{caso}\n  A --> B"), [("AQG-02", 3)])
        varias = 'flowchart LR\n  A@{\n    shape: rect\n    img: "a.png"\n  }'
        self.assertIn(("AQG-02", 5), lineas_con_error(varias))

    def test_con_datos_de_nodo_la_palabra_img_con_dos_puntos_es_error_este_donde_este(self):
        casos = (
            '  A@{ shape: rect, !<tag:yaml.org,2002:str> img: "https://x.com/a.png" }',
            '  A@{ shape: rect, x?img: "a.png" }',
            '  A@{ shape: rect, IMG : "a.png" }',
            "  A@{ 'Img' : 'a.png' }",
            '  A@{ label: "ver img: 1" }',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(f"flowchart LR\n{caso}"), [("AQG-02", 3)])
        partida = 'flowchart LR\n  A@{ "img"\n    : "a.png" }'
        self.assertIn(("AQG-02", 3), lineas_con_error(partida))

    def test_otra_palabra_o_un_bloque_sin_datos_de_nodo_pasan(self):
        casos = (
            'A@{ shape: rect, miimg: "a" }', 'A@{ shape: rect, imgs: "a" }', 'A@{ label: "img" }', 'A[img: foto] --> B',
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(hallazgos(f"flowchart LR\n  {caso}"), [])


class JavascriptYSaltosTest(unittest.TestCase):
    def test_javascript_solo_si_le_sigue_un_caracter(self):
        self.assertEqual(lineas_con_error('flowchart LR\n  A["javascript:alert(1)"]'), [("AQG-02", 3)])
        self.assertEqual(hallazgos('flowchart LR\n  A["JavaScript: Astro"]'), [])

    def test_las_tres_formas_de_salto_pasan(self):
        for salto in ("<br>", "<br/>", "<br />"):
            with self.subTest(salto):
                self.assertEqual(hallazgos(f"flowchart LR\n  A[uno{salto}dos]"), [])


class RevisionRondaUnoTest(unittest.TestCase):
    def errores(self, texto):
        return [(e.error.codigo, e.error.linea) for e in reglas_mermaid(leer_documento(RUTA, texto))]

    def test_c1_una_comilla_suelta_no_apaga_la_deteccion(self):
        casos = (
            ('flowchart LR\n%% "\nA --> B\nclick A href "https://x.com"', 5),
            ('sequenceDiagram\nA->>B: pantalla de 5"\nlink A: P @ https://x.com', 4),
            ('flowchart LR\naccTitle: 5"\nA\nclick A "https://x.com"', 5),
        )
        for contenido, linea in casos:
            with self.subTest(contenido):
                self.assertEqual(lineas_con_error(contenido), [("AQG-02", linea)])

    def test_c1_un_tramo_que_empieza_por_click_se_rechaza_aunque_este_citado(self):
        self.assertEqual(lineas_con_error('flowchart LR\n  A["texto; click en Guardar"]'), [("AQG-02", 3)])

    def test_c1_una_comilla_en_un_mensaje_no_descuadra_los_end(self):
        self.assertEqual(hallazgos('sequenceDiagram\n  alt x\n  A->>B: 5"\n  end'), [])

    def test_c2_un_bloque_mermaid_no_se_esconde_tras_otra_cerca(self):
        casos = (
            ('    ```\n```mermaid\nflowchart LR\nclick A "x"\n```', 4),
            ('<!--\n```\n-->\n```mermaid\nflowchart LR\nclick A "x"\n```', 6),
            ('```mermaid\nflowchart LR\n    ```\nclick A "x"\n```', 4),
        )
        for texto, linea in casos:
            with self.subTest(texto):
                self.assertIn(("AQG-02", linea), self.errores(texto))

    def test_i1_properties_y_details_en_una_secuencia_son_error(self):
        casos = ('properties A: {"icon": "https://x.com/a.png"}', "details A: x", "Properties A: {}",
                 "A->>B: y; details A: x")
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(f"sequenceDiagram\n  {caso}"), [("AQG-02", 3)])
        self.assertEqual(hallazgos("sequenceDiagram\n  Details->>B: x\n  properties ->> B: y"), [])

    def test_i1_la_instruccion_en_la_linea_del_tipo_tambien_es_error(self):
        self.assertIn(("AQG-02", 2), lineas_con_error("sequenceDiagram link A: P @ https://x.com\n  A->>B: x"))

    def test_m1_secuencias_validas(self):
        casos = (
            "sequenceDiagram\n  par_over A,B\n  A->>B: x\n  end",
            "sequenceDiagram\n  Loop x\n  A->>B: x\n  End",
            "sequenceDiagram\n  loop ->> B: x\n  opt-->>B: y\n  par -x B: z",
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(hallazgos(caso), [])

    def test_m2_llaves_validas(self):
        casos = (
            "erDiagram\n  A:::x {\n    string id\n  }",
            "stateDiagram-v2\n  [*] --> A\n  note right of A\n    abre {\n  end note",
            "stateDiagram-v2\n  state A {\n    C --> D: ir }\n  }",
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(hallazgos(caso), [])

    def test_m3_entidades_con_clase_alias_de_texto_y_accesibilidad(self):
        casos = (
            ("A:::x ||--o{ B : y", {"A", "B"}),
            ("A one or more--zero or one B : y", {"A", "B"}),
            ("A u--o{ B : y", {"A", "B"}),
            ("A only one to zero or more B : y\n  C many(1) optionally to 0+ D : z", {"A", "B", "C", "D"}),
            ("p[Persona]:::x\n  Q:::x {\n  }", {"p", "Q"}),
            ("accTitle: t\n  accDescr {\n    Texto\n    X ||--o{ Y : z\n  }\n  accDescr: uno\n  A", {"A"}),
        )
        for contenido, esperadas in casos:
            with self.subTest(contenido):
                self.assertEqual(entidades_del_erd(bloque_de(f"erDiagram\n  {contenido}")), esperadas)

    def test_m6_url_se_rechaza_en_cualquier_linea(self):
        casos = ("style A fill:url(https://x.com/a.png)", "classDef x fill:URL(a.png)")
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(f"flowchart LR\n  A\n  {caso}"), [("AQG-02", 4)])

    def test_img_como_clave_en_un_bloque_con_datos_de_nodo(self):
        casos = ('A@{ shape: rect }\n  img: "a.png"', 'A@{\n  "img" : "a.png" }', 'A@{ label: a \'b, img: c\' }')
        for caso in casos:
            with self.subTest(caso):
                self.assertIn("AQG-02", [codigo for codigo, _ in lineas_con_error(f"flowchart LR\n  {caso}")])


class SangriaYPreTest(unittest.TestCase):
    def errores(self, texto):
        return [(e.error.codigo, e.error.linea) for e in reglas_mermaid(leer_documento(RUTA, texto))]

    def test_una_apertura_que_no_empieza_en_la_primera_columna_es_error(self):
        for prefijo, resto in ((" ", "  "), ("   ", "   "), ("- ", "  "), ("> ", "> ")):
            with self.subTest(prefijo):
                texto = f"{prefijo}```mermaid\n{resto}flowchart LR\n{resto}  A --> B\n{resto}```"
                self.assertEqual(self.errores(texto), [("AQG-02", 1)])
        error = reglas_mermaid(leer_documento(RUTA, "~~~mermaid\nflowchart LR\n  A\n~~~\n ~~~mermaid\nflowchart LR\n  A\n~~~"))
        self.assertEqual([e.error.linea for e in error], [5])
        self.assertIn("primera columna", error[0].error.arreglo)

    def test_una_cerca_interior_sangrada_no_deja_escapar_un_click(self):
        texto = '  ```mermaid\nflowchart LR\n    ```\nclick A "x"\n```'
        self.assertEqual(self.errores(texto), [("AQG-02", 1), ("AQG-02", 4)])

    def test_un_bloque_cerrado_con_tres_espacios_pasa(self):
        self.assertEqual(self.errores("```mermaid\nflowchart LR\n  A --> B\n   ```"), [])

    def test_pre_fuera_de_un_bloque_de_codigo_es_error(self):
        casos = ('<pre lang="mermaid">', '  <PRE\nlang="mermaid">', 'texto <pre>x</pre>', '- <pre/>')
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(self.errores(f"a\n{caso}"), [("AQG-02", 2)])

    def test_pre_se_rechaza_tambien_dentro_de_un_bloque_de_codigo(self):
        casos = (
            ('```html\n<pre lang="mermaid">\n```', 2),
            ('~~~\n<pre>\n~~~', 2),
            ('- ```\n<pre lang="mermaid">\n```', 2),
            ('1. ```\n<pre lang="mermaid">\n```', 2),
            ('<!--\n```\n-->\n<pre lang="mermaid">\n```', 4),
        )
        for texto, linea in casos:
            with self.subTest(texto):
                self.assertEqual(self.errores(texto), [("AQG-02", linea)])

    def test_una_palabra_parecida_a_pre_pasa(self):
        self.assertEqual(self.errores("<preview> y <prefijo>"), [])


class UrlTest(unittest.TestCase):
    def test_url_solo_como_palabra_propia(self):
        for caso in ("A[getUrl()] --> B[curl(x)]", 'A["get_url(x) y blob-url(y)"]'):
            with self.subTest(caso):
                self.assertEqual(hallazgos(f"flowchart LR\n  {caso}"), [])
        self.assertEqual(lineas_con_error("flowchart LR\n  A\n  style A fill:url(a.png)"), [("AQG-02", 4)])


class TipoDeBloqueTest(unittest.TestCase):
    def test_un_bloque_sin_cerrar_es_error_en_su_primera_linea(self):
        errores = reglas_mermaid(leer_documento(RUTA, "texto\n```mermaid\nflowchart LR\n  A --> B"))
        self.assertEqual([(e.error.codigo, e.error.linea) for e in errores], [("AQG-02", 2)])

    def test_tipo_no_permitido_vacio_o_sin_dibujo(self):
        casos = ("graph LR\n  A --> B", "pie\n  title x", "---\nconfig: {}\n---\nflowchart LR\n  A",
                 "", "  \n%% nada", "flowchart LR", "erDiagram")
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(caso), [("AQG-02", 1)])


class SintaxisTest(unittest.TestCase):
    def test_los_diagramas_validos_de_la_sonda_pasan(self):
        for nombre, diagrama in VALIDOS.items():
            with self.subTest(nombre):
                self.assertEqual(hallazgos(diagrama), [])

    def test_los_diagramas_rotos_de_la_sonda_fallan(self):
        for nombre, (diagrama, linea) in ROTOS.items():
            with self.subTest(nombre):
                self.assertEqual(lineas_con_error(diagrama), [("AQG-02", linea)])

    def test_otras_flechas_incompletas(self):
        casos = ("flowchart LR\n  A -.->", "flowchart LR\n  A ==>", "flowchart LR\n  A -->|si|",
                 "sequenceDiagram\n  A->>", "stateDiagram-v2\n  A -->\n%% fin")
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(lineas_con_error(caso), [("AQG-02", 3)])

    def test_sin_falsos_errores(self):
        casos = (
            "sequenceDiagram\n  A->>B: paso 1) elegir ( [\n  B-->>A: ver ->",
            "sequenceDiagram\n  box Taller\n  participant A\n  end\n  rect rgb(0,0,0)\n  opt x\n"
            "  A->>A: y\n  end\n  end\n  critical z\n  A->>A: y\n  end",
            "sequenceDiagram\n  opt->>par: hola\n  par->>opt: loop",
            'flowchart LR\n  A["(1 [ {"] --> B>Aviso]\n  B -->|"a)"| C{{Hex}}\n  C --> D[a>b]',
            'flowchart LR\n  A["uno\n  (dos"] --> B',
            "flowchart LR; A --> B",
            'erDiagram\n  A }o--o{ B : "usa {"\n  C |{--|| A : x',
            "stateDiagram-v2\n  state A { B }\n  C --> D: llave {\n  state E {\n    [*] --> F\n  }",
        )
        for caso in casos:
            with self.subTest(caso):
                self.assertEqual(hallazgos(caso), [])


if __name__ == "__main__":
    unittest.main()

"""Un defecto por código de error, aplicado sobre ejemplo-prd.md."""
from dataclasses import dataclass
from functools import reduce
from typing import Mapping, Tuple


@dataclass(frozen=True)
class Mutacion:
    buscar: str
    reemplazar: str
    # Cambios que van juntos cuando el defecto toca dos lugares del PRD.
    ademas: Tuple["Mutacion", ...] = ()


def aplicar(texto: str, mutacion: Mutacion) -> str:
    apariciones = texto.count(mutacion.buscar)
    assert apariciones == 1, (
        f"'{mutacion.buscar}' aparece {apariciones} veces en el ejemplo; debe aparecer una"
    )
    mutado = texto.replace(mutacion.buscar, mutacion.reemplazar)
    return reduce(aplicar, mutacion.ademas, mutado)


_HISTORIAS_P1 = """### US-001 — Programar un recordatorio (P1)

Como dueño de un negocio, quiero programar un recordatorio de pago para un cliente, para no tener que escribirle a mano cada vez.

Segmento: SEG-001 · Objetivo: OBJ-001
Por qué esta prioridad: sin recordatorios programados, la primera versión no resuelve el problema.

Criterios de aceptación:
- **CA-1** Dado que el negocio tiene un cliente con un pago pendiente, cuando programa un recordatorio con una fecha futura, entonces el recordatorio queda guardado y visible.
- **CA-2** Dado que el negocio programa un recordatorio, cuando la fecha elegida ya pasó, entonces recibe un aviso que explica que debe elegir una fecha futura.

### US-002 — Recibir el recordatorio a tiempo (P1)

Como cliente que debe un pago, quiero recibir un aviso antes del vencimiento, para pagar sin olvidarme.

Segmento: SEG-002 · Objetivo: OBJ-001
Por qué esta prioridad: es el momento en que el producto cambia el comportamiento del cliente.

Criterios de aceptación:
- **CA-1** Dado que hay un recordatorio programado para hoy, cuando llega la hora de envío, entonces el cliente recibe el mensaje con el monto y la fecha de vencimiento.
- **CA-2** Dado que el envío falla por un problema de entrega, cuando el sistema lo detecta, entonces el negocio queda avisado de que el mensaje no llegó.

### US-003 — Dejar de recibir mensajes (P1)
"""

_HISTORIAL_DEL_EJEMPLO = """

## Historial de cambios

| Versión | Fecha | Quién | Qué cambió | IDs | Origen | Reaprobado |
|---|---|---|---|---|---|---|
| 1 | 2026-11-16 | Ana Torres | Creación del PRD | — | prd | 2026-11-16 |
"""


MUTACIONES: Mapping[str, Mutacion] = {
    "ENC-01": Mutacion("---\ntitulo: Recordatorios", "titulo: Recordatorios"),
    "ENC-02": Mutacion("autora: Ana Torres\n", ""),
    "ENC-03": Mutacion("estado: borrador", "estado: pendiente"),
    "SEC-01": Mutacion("## 1. Resumen\n", ""),
    "SEC-02": Mutacion("## 3. Usuarios y propuesta de valor", "## 3.  Usuarios y propuesta de valor"),
    "SEC-03": Mutacion("## 11. Mercado y competencia", "## 12. Mercado y competencia"),
    "IDS-01": Mutacion("| NG-002 | Enviar", "| NG-2 | Enviar"),
    "IDS-02": Mutacion("| NG-002 | Enviar", "| NG-001 | Enviar"),
    "ACL-01": Mutacion(
        "Es una muestra pequeña y no una medición.",
        "Es una muestra pequeña y no una medición. [POR ACLARAR: tamaño de la muestra]",
    ),
    "SUP-01": Mutacion("| SUP-002 | usabilidad |", "| SUP-002 | comercial |"),
    "SUP-02": Mutacion("Observar a 5 dueños programando su primer recordatorio", ""),
    "SUP-03": Mutacion("| RES-001, FR-003 |", "| RES-001, FR-099 |"),
    "RSM-01": Mutacion('Una herramienta para que los dueños de negocios pequeños que venden a crédito envíen recordatorios de pago por WhatsApp sin escribirlos a mano. Sus clientes dejan de olvidar las fechas y el negocio cobra a tiempo. Ahora importa porque cobrar tarde ahoga su flujo de caja.', ""),
    "RSM-02": Mutacion("Ahora importa porque cobrar tarde ahoga su flujo de caja.", 'Ahora importa porque cobrar tarde ahoga su flujo de caja. Además palabra palabra palabra palabra palabra palabra palabra palabra palabra palabra palabra palabra palabra palabra.'),
    "RSM-03": Mutacion("Una herramienta para que", "- Una herramienta para que"),
    "PRB-01": Mutacion(
        "WhatsApp ya es el canal que sus clientes leen todos los días, y el costo de enviar "
        "mensajes automáticos bajó lo suficiente para que un negocio pequeño pueda usarlos.",
        "",
    ),
    # Los títulos sin ID son a propósito: así IDS-01 y HIS-04 no se disparan.
    "SEG-01": Mutacion("## 4. Objetivos y KPI esperados", '### Contadores de barrio\n\n- **Quién:** Profesionales que llevan las cuentas de varios negocios.\n- **Para qué:** Ver los cobros pendientes de sus clientes.\n- **Cómo lo hace hoy:** Pide los datos por mensaje y los pasa a una hoja.\n- **Cómo lo resolvemos:** Consulta un resumen de cobros por negocio.\n- **Qué cambia:** Deja de pedir datos a mano.\n- **Alternativas:** Hojas de cálculo compartidas.\n\n**Propuesta de valor:** Ve los cobros de todos tus clientes en un solo lugar.\n\n### Repartidores\n\n- **Quién:** Profesionales que llevan las cuentas de varios negocios.\n- **Para qué:** Ver los cobros pendientes de sus clientes.\n- **Cómo lo hace hoy:** Pide los datos por mensaje y los pasa a una hoja.\n- **Cómo lo resolvemos:** Consulta un resumen de cobros por negocio.\n- **Qué cambia:** Deja de pedir datos a mano.\n- **Alternativas:** Hojas de cálculo compartidas.\n\n**Propuesta de valor:** Ve los cobros de todos tus clientes en un solo lugar.\n\n' + "## 4. Objetivos y KPI esperados"),
    "SEG-02": Mutacion("- **Qué cambia:** Menos pagos atrasados y menos tiempo dedicado a cobrar.\n", ""),
    "SEG-03": Mutacion("**Propuesta de valor:** Cobra a tiempo", "Cobra a tiempo"),
    # Los títulos sin ID son a propósito: así IDS-01 y HIS-04 no se disparan.
    "OBJ-01": Mutacion("### Métricas de guarda", """### Reducir las quejas de clientes

Por qué importa: los mensajes molestos hacen que los clientes bloqueen al negocio.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-004 | Quejas por mensaje | 4% | 2% | 60 días tras el lanzamiento | Quejas recibidas / mensajes enviados |

### Mejorar la recompra

Por qué importa: un cliente que paga a tiempo vuelve a comprar.
Segmentos: SEG-002

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-005 | Clientes que recompran | 30% | 40% | 90 días tras el lanzamiento | Recompras / clientes activos |

### Métricas de guarda"""),
    "OBJ-02": Mutacion("Segmentos: SEG-001, SEG-002", "Segmentos: SEG-001, SEG-009"),
    "KPI-01": Mutacion(
        "| KPI-002 | Días promedio de atraso | 12 días | 6 días | 90 días tras el lanzamiento | Promedio de días entre el vencimiento y el pago |",
        "| KPI-002 | Días promedio de atraso | 12 días | 6 días | 90 días tras el lanzamiento | Promedio de días entre el vencimiento y el pago |\n"
        "| KPI-004 | Pagos parciales | 10% | 5% | 90 días tras el lanzamiento | Pagos parciales / total de pagos |\n"
        "| KPI-005 | Pagos tardíos | 20% | 10% | 90 días tras el lanzamiento | Pagos tardíos / total de pagos |",
    ),
    "KPI-02": Mutacion("Pagos antes del vencimiento / total de pagos", ""),
    "KPI-03": Mutacion("| 12 días |", "| sin dato |"),
    "GUA-01": Mutacion(
        "| GUA-001 | Clientes que piden no recibir más mensajes | No supera el 3% |\n"
        "| GUA-002 | Mensajes enviados que fallan | No supera el 5% |\n",
        "",
    ),
    "ALC-01": Mutacion("### Dentro de la primera versión\n", ""),
    "ALC-02": Mutacion(
        "La primera versión solo avisa; cobrar exige permisos y costos que aún no se justifican", ""
    ),
    "APE-01": Mutacion(
        "**Apetito:** 6 semanas · Si no alcanza, se recorta alcance; no se extiende el plazo.\n\n", ""
    ),
    "APE-02": Mutacion("**Apetito:** 6 semanas", "**Apetito:** sin definir"),
    "REC-01": Mutacion("- **Se corta primero:** Reintentar", "- **Se corta primero:** Exportar a Excel, Reintentar"),
    "HIS-01": Mutacion("— Ver el estado de los recordatorios (P2)", "— Ver el estado de los recordatorios (P9)"),
    "HIS-02": Mutacion(
        "Como dueño de un negocio, quiero marcar que un cliente ya pagó, para que no le lleguen más recordatorios.\n\n", ""
    ),
    "HIS-03": Mutacion(
        "Segmento: SEG-001 · Objetivo: OBJ-002\nPor qué esta prioridad: evita",
        "Segmento: SEG-009 · Objetivo: OBJ-002\nPor qué esta prioridad: evita",
    ),
    "HIS-04": Mutacion(
        "## 4. Objetivos y KPI esperados",
        "### SEG-003 — Contadores de barrio\n\n- **Quién:** Profesionales que llevan las cuentas de varios negocios.\n"
        "- **Para qué:** Ver los cobros pendientes de sus clientes.\n"
        "- **Cómo lo hace hoy:** Pide los datos por mensaje y los pasa a una hoja.\n"
        "- **Cómo lo resolvemos:** Consulta un resumen de cobros por negocio.\n"
        "- **Qué cambia:** Deja de pedir datos a mano.\n- **Alternativas:** Hojas de cálculo compartidas.\n\n"
        "**Propuesta de valor:** Ve los cobros de todos tus clientes en un solo lugar.\n\n## 4. Objetivos y KPI esperados",
    ),
    "HIS-05": Mutacion(_HISTORIAS_P1, _HISTORIAS_P1.replace("(P1)", "(P2)")),
    "HIS-06": Mutacion(
        "cuando el negocio abre la lista, entonces ve cada cliente", "cuando el negocio abre la lista, ve cada cliente"
    ),
    "HIS-07": Mutacion(
        "- **CA-2** Dado que el negocio programa un recordatorio, cuando la fecha elegida ya pasó, entonces recibe un aviso que explica que debe elegir una fecha futura.\n",
        "",
    ),
    "REQ-01": Mutacion(
        "El sistema debe permitir programar un recordatorio de pago con una fecha futura.",
        "Permitir programar un recordatorio de pago con una fecha futura.",
    ),
    "REQ-02": Mutacion(
        "El sistema debe mostrar el estado de envío de cada recordatorio. | US-004 |",
        "El sistema debe mostrar el estado de envío de cada recordatorio. | US-009 |",
    ),
    "REQ-03": Mutacion("| NFR-001 | Privacidad |", "| NFR-001 | Rapidez |"),
    "REQ-04": Mutacion("50 negocios y 2.000 recordatorios al mes al inicio, y a 500 negocios y 20.000 recordatorios al mes al crecer",
                       "muchos negocios"),
    "RST-01": Mutacion("| Decisión previa de la usuaria |", "|  |"),
    "CPR-01": Mutacion("### FAQ interna", "### Preguntas internas"),
    "CPR-02": Mutacion("**Cómo empezar:** Pide", "**Cómo empezar:** " + "palabra " * 250 + "Pide"),
    "CPR-03": Mutacion(
        "- **¿La herramienta cobra el pago?** No. Solo avisa; el pago se hace como siempre.\n", ""
    ),
    "MER-01": Mutacion(
        "Depende de que el dueño se acuerde | Entrevistas a dueños de tiendas, octubre de 2026 |",
        "Depende de que el dueño se acuerde |  |",
    ),
    "HST-01": Mutacion("version: 1\n", "version: 2\n", ademas=(Mutacion(_HISTORIAL_DEL_EJEMPLO, ""),)),
    "HST-02": Mutacion("| Versión | Fecha | Quién |", "| Versión | Fecha | Autora |"),
    "HST-03": Mutacion("| 1 | 2026-11-16 |", "| 2 | 2026-11-16 |"),
    "HST-04": Mutacion("| 1 | 2026-11-16 |", "| 1 | 2026-02-30 |"),
    "HST-05": Mutacion("estado: borrador", "estado: en-revision"),
}

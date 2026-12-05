"""Un defecto por código de error, aplicado sobre ejemplo-prd.md."""
from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class Mutacion:
    buscar: str
    reemplazar: str


def aplicar(texto: str, mutacion: Mutacion) -> str:
    apariciones = texto.count(mutacion.buscar)
    assert apariciones == 1, (
        f"'{mutacion.buscar}' aparece {apariciones} veces en el ejemplo; debe aparecer una"
    )
    return texto.replace(mutacion.buscar, mutacion.reemplazar)


MUTACIONES: Mapping[str, Mutacion] = {
    "ENC-01": Mutacion("---\ntitulo: Recordatorios", "titulo: Recordatorios"),
    "ENC-02": Mutacion("autora: Stephany Rivera\n", ""),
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
    "SEG-01": Mutacion("## 4. Objetivos y KPI esperados", '### SEG-003 — Contadores de barrio\n\n- **Quién:** Profesionales que llevan las cuentas de varios negocios.\n- **Para qué:** Ver los cobros pendientes de sus clientes.\n- **Cómo lo hace hoy:** Pide los datos por mensaje y los pasa a una hoja.\n- **Cómo lo resolvemos:** Consulta un resumen de cobros por negocio.\n- **Qué cambia:** Deja de pedir datos a mano.\n- **Alternativas:** Hojas de cálculo compartidas.\n\n**Propuesta de valor:** Ve los cobros de todos tus clientes en un solo lugar.\n\n### SEG-004 — Repartidores\n\n- **Quién:** Profesionales que llevan las cuentas de varios negocios.\n- **Para qué:** Ver los cobros pendientes de sus clientes.\n- **Cómo lo hace hoy:** Pide los datos por mensaje y los pasa a una hoja.\n- **Cómo lo resolvemos:** Consulta un resumen de cobros por negocio.\n- **Qué cambia:** Deja de pedir datos a mano.\n- **Alternativas:** Hojas de cálculo compartidas.\n\n**Propuesta de valor:** Ve los cobros de todos tus clientes en un solo lugar.\n\n' + "## 4. Objetivos y KPI esperados"),
    "SEG-02": Mutacion("- **Qué cambia:** Menos pagos atrasados y menos tiempo dedicado a cobrar.\n", ""),
    "SEG-03": Mutacion("**Propuesta de valor:** Cobra a tiempo", "Cobra a tiempo"),
    "OBJ-01": Mutacion("### Métricas de guarda", """### OBJ-003 — Reducir las quejas de clientes

Por qué importa: los mensajes molestos hacen que los clientes bloqueen al negocio.
Segmentos: SEG-001

| ID | KPI | Línea base | Objetivo | Plazo | Cómo se mide |
|---|---|---|---|---|---|
| KPI-004 | Quejas por mensaje | 4% | 2% | 60 días tras el lanzamiento | Quejas recibidas / mensajes enviados |

### OBJ-004 — Mejorar la recompra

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
}

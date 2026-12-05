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
}

"""Un defecto por código DSC, aplicado sobre los ejemplos de discovery."""
from dataclasses import dataclass
from typing import Tuple

from discovery_validador.dominio.tipos import Investigador
from tests.mutaciones import Mutacion

M, Q, C = Investigador.MERCADO, Investigador.QUEJAS, Investigador.COMPETENCIA

CITA_MERCADO = '"Siete de cada diez talleres pequeños avisan por llamada y pierden varios minutos en cada aviso."'
TERCERA_BUSQUEDA = "| crecimiento mensajería comercios pequeños | por qué ahora es más urgente |"
FECHA_SIEMPRE_FUTURA = "2999-01-01"
PREGUNTA = "cuántos talleres sufren llamadas repetidas"


FILAS_QUEJAS = Mutacion(
    "| QUE-001 | Los clientes se quejan de que el taller no avisa cuando el vehículo está listo. | "
    '"Dejé el coche el lunes y nadie me avisó que ya estaba; tuve que llamar yo tres veces." | '
    "https://example.com/foro-talleres/aviso-tardio | 2026-02 |\n"
    "| QUE-002 | Los clientes se quejan de que las notificaciones de las apps de taller son confusas. | "
    '"La aplicación me manda avisos que no entiendo y no sé si mi vehículo ya está listo." | '
    "https://example.com/resenas/app-taller | 2025-11-20 |\n",
    "",
)
SIN_DATOS_QUEJAS = Mutacion("- Quejas sobre el aviso por mensaje de texto: no hay reseñas públicas.\n", "")


@dataclass(frozen=True)
class MutacionDiscovery:
    investigador: Investigador
    mutaciones: Tuple[Mutacion, ...]
    codigo: str


def _m(investigador: Investigador, buscar: str, reemplazar: str, codigo: str) -> MutacionDiscovery:
    return MutacionDiscovery(investigador, (Mutacion(buscar, reemplazar),), codigo)


MUTACIONES_DISCOVERY: Tuple[MutacionDiscovery, ...] = (
    _m(M, "## Búsquedas\n", "", "DSC-01"),
    _m(Q, "## Sin datos públicos\n", "", "DSC-01"),
    _m(C, "| Fuente | Fecha de la fuente |\n|---", "| Fuente | Extra | Fecha de la fuente |\n|---", "DSC-02"),
    _m(M, "| Consulta | Pregunta que investigaba |", "| Consulta | Pregunta |", "DSC-02"),
    _m(M, "https://example.com/informe-talleres-2025", "javascript:alert(1)", "DSC-03"),
    _m(Q, "https://example.com/resenas/app-taller", "http://", "DSC-03"),
    _m(M, CITA_MERCADO, "a" * 301, "DSC-04"),
    _m(Q, '"La aplicación me manda avisos que no entiendo y no sé si mi vehículo ya está listo."', "", "DSC-04"),
    _m(M, "| 2026-01-15 |", f"| {FECHA_SIEMPRE_FUTURA} |", "DSC-05"),
    _m(M, "| 2025-03 |", "| 2025-13 |", "DSC-05"),
    _m(Q, "| 2026-02 |", "|  |", "DSC-05"),
    _m(M, "| magnitud |", "| tamaño |", "DSC-06"),
    _m(M, "MER-002", "MER-003", "DSC-07"),
    _m(Q, "QUE-002", "QUE-001", "DSC-07"),
    _m(C, "COMP-001", "MER-001", "DSC-07"),
    _m(M, "| aviso vehículo listo clientes taller costo |", "| aviso los-olivos clientes taller |", "DSC-08"),
    _m(M, TERCERA_BUSQUEDA, f"| a | {PREGUNTA} |\n| b | {PREGUNTA} |", "DSC-09"),
    MutacionDiscovery(Q, (FILAS_QUEJAS, SIN_DATOS_QUEJAS), "DSC-10"),
)

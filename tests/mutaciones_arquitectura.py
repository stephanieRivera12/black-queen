"""Un defecto por código de arquitectura, aplicado sobre el ejemplo de arquitectura."""
from dataclasses import dataclass
from typing import Mapping, Optional

from tests.mutaciones import Mutacion

ENTRADA = "entrada.md"


@dataclass(frozen=True)
class CasoArq:
    archivo: str
    mutacion: Mutacion
    codigo: str
    # Texto de la línea donde se espera el error; None es la primera línea.
    marca: Optional[str] = None


CASOS_ENTRADA: Mapping[str, CasoArq] = {
    "AQE-01:sin-ux": CasoArq(ENTRADA, Mutacion("ux: docs/ux/taller\n", ""), "AQE-01"),
    "AQE-01:ux-vacio": CasoArq(ENTRADA, Mutacion("ux: docs/ux/taller", "ux:"), "AQE-01", "ux:"),
    "AQE-01:sin-version": CasoArq(ENTRADA, Mutacion("version_prd: 1\n", ""), "AQE-01"),
    "AQE-01:version-texto": CasoArq(ENTRADA, Mutacion("version_prd: 1", "version_prd: uno"), "AQE-01", "uno"),
    "AQE-01:version-cero": CasoArq(ENTRADA, Mutacion("version_prd: 1", "version_prd: 0"), "AQE-01", "version_prd"),
    "AQE-02": CasoArq(ENTRADA, Mutacion("version_prd: 1", "version_prd: 2"), "AQE-02", "version_prd"),
    "AQE-03:fuera": CasoArq(ENTRADA, Mutacion("docs/ux/taller", "../otro/ux"), "AQE-03", "ux:"),
    "AQE-03:inexistente": CasoArq(ENTRADA, Mutacion("docs/ux/taller", "docs/ux/otro"), "AQE-03", "ux:"),
}

ADR_001 = "adr/ADR-001-monolito-modular.md"
ADR_002 = "adr/ADR-002-postgresql.md"
ADRS = (ADR_001, ADR_002)


def _adr(buscar: str, reemplazar: str, codigo: str, marca: Optional[str] = None) -> CasoArq:
    return CasoArq(ADR_001, Mutacion(buscar, reemplazar), codigo, marca)


CASOS_ADR: Mapping[str, CasoArq] = {
    "AQD-01:campo": _adr("decidio: Ana Torres\n", "", "AQD-01"),
    "AQD-01:campo-vacio": _adr("responde_a: FR-003, NFR-002, RES-001", "responde_a:", "AQD-01", "responde_a:"),
    "AQD-01:estado": _adr("estado: aceptado", "estado: firme", "AQD-01", "estado: firme"),
    "AQD-01:fecha": _adr("fecha: 2026-12-22", "fecha: 2026-02-30", "AQD-01", "fecha:"),
    "AQD-01:seccion": _adr("## Qué cambia para el producto", "## Impacto", "AQD-01"),
    "AQD-02:nombre": _adr("id: ADR-001", "id: ADR-007", "AQD-02", "id: ADR-007"),
    "AQD-03:inexistente": _adr(
        "estado: aceptado\n", "estado: aceptado\nreemplaza: ADR-009\n", "AQD-03", "reemplaza:"
    ),
    "AQD-03:un-sentido": _adr(
        "estado: aceptado\n", "estado: aceptado\nreemplaza: ADR-002\n", "AQD-03", "reemplaza:"
    ),
    "AQD-03:destino-inexistente": _adr(
        "estado: aceptado\n", "estado: reemplazado\nreemplazado_por: ADR-009\n", "AQD-03", "reemplazado_por:"
    ),
    "AQD-03:sin-vuelta": _adr(
        "estado: aceptado\n", "estado: reemplazado\nreemplazado_por: ADR-002\n", "AQD-03", "reemplazado_por:"
    ),
    "AQD-03:sin-destino": _adr("estado: aceptado", "estado: reemplazado", "AQD-03", "estado: reemplazado"),
}

DECISIONES = "decisiones.md"


def _decision(buscar: str, reemplazar: str, marca: Optional[str] = None) -> CasoArq:
    return CasoArq(DECISIONES, Mutacion(buscar, reemplazar), "AQD-04", marca)


CASOS_DECISIONES: Mapping[str, CasoArq] = {
    "AQD-04:sin-tabla": _decision("| Estado | Decidió |", "| Situación | Decidió |"),
    "AQD-04:estado": _decision("| descartada |", "| anulada |", "| anulada |"),
    "AQD-04:sin-resultado": _decision("| ADR-001 |", "| |", "| D-001 |"),
    "AQD-04:resultado-raya": _decision("| ADR-002 |", "| — |", "| D-002 |"),
}

README = "README.md"
RFC = "rfc.md"
MODELO = "modelo-de-datos.md"
SEGURIDAD = "seguridad.md"
CONTRATOS = "contratos.md"


def _general(archivo: str, codigo: str, buscar: str, reemplazar: str, marca: Optional[str] = None) -> CasoArq:
    return CasoArq(archivo, Mutacion(buscar, reemplazar), codigo, marca)


CASOS_GENERALES: Mapping[str, CasoArq] = {
    "AQR-01:sin-seccion-readme": _general(README, "AQR-01", "## Dónde seguir", "## Enlaces"),
    "AQR-01:sin-seccion-rfc": _general(RFC, "AQR-01", "## Observabilidad", "## Registros"),
    "AQR-01:sin-seccion-modelo": _general(MODELO, "AQR-01", "## Relaciones", "## Diagrama"),
    "AQR-01:seccion-vacia": _general(
        RFC, "AQR-01", "## Supuestos\n", "## Supuestos\n\n## Anexo\n", "## Supuestos"
    ),
    "AQR-01:tabla-readme": _general(
        README, "AQR-01", "| Qué descartamos |", "| Alternativas |", "## Cómo está construido"
    ),
    "AQR-01:tabla-restricciones": _general(RFC, "AQR-01", "| Origen | Tipo |", "| Origen |", "## Restricciones"),
    "AQR-01:tabla-cimientos": _general(RFC, "AQR-01", "| Cimiento |", "| Base |", "## Cimientos"),
    "AQR-01:tabla-crece": _general(RFC, "AQR-01", "| Siguiente paso |", "| Después |", "## Cómo crece"),
    "AQR-01:campo-rfc": _general(RFC, "AQR-01", "estado: aprobado\n", ""),
    "AQR-01:estado-rfc": _general(RFC, "AQR-01", "estado: aprobado", "estado: listo", "estado: listo"),
    "AQR-01:fecha-rfc": _general(RFC, "AQR-01", "fecha: 2026-12-22", "fecha: ayer", "fecha: ayer"),
}

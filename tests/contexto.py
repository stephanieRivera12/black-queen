"""Deja importable el paquete del validador y expone el PRD de ejemplo."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPTS = RAIZ / "plugin" / "scripts"
RUTA_EJEMPLO = RAIZ / "plugin" / "skills" / "prd" / "referencias" / "ejemplo-prd.md"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def leer_ejemplo() -> str:
    return RUTA_EJEMPLO.read_text(encoding="utf-8")

RUTA_EJEMPLOS_DISCOVERY = RAIZ / "plugin" / "skills" / "discovery" / "referencias" / "ejemplos"


def leer_ejemplo_discovery(investigador: str) -> str:
    return (RUTA_EJEMPLOS_DISCOVERY / f"{investigador}.md").read_text(encoding="utf-8")

RUTA_EJEMPLOS_UX = RAIZ / "plugin" / "skills" / "ux" / "referencias" / "ejemplos"


def leer_ejemplo_ux(relativa: str) -> str:
    return (RUTA_EJEMPLOS_UX / relativa).read_text(encoding="utf-8")

RUTA_EJEMPLO_ARQUITECTURA = RAIZ / "plugin" / "skills" / "arquitectura" / "referencias" / "ejemplo"


def leer_ejemplo_arquitectura(relativa: str) -> str:
    return (RUTA_EJEMPLO_ARQUITECTURA / relativa).read_text(encoding="utf-8")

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

set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

mkdir -p docs/arquitectura/agenda
cat > docs/arquitectura/agenda/entrada.md <<'FIN'
---
tipo: tarea
ux: sin-interfaz
proyecto: nuevo
fecha: 2026-12-22
---

## Pedido
- T-001 — Anotar, cambiar y borrar mis citas desde la terminal de mi computadora
- T-002 — Ver las citas de un día o de una semana
- T-003 — Recibir en mi computadora un aviso una hora antes de cada cita

## Respuestas

- ¿Qué sabe usar quien lo construye? "Algo de Python."
- ¿Quién lo cuidará después? "Nadie se dedica a servidores."
- ¿Cuánto se puede gastar al mes? "Nada."
- ¿Qué servicios ya paga? "Ninguno."
- ¿Qué normas debe cumplir? "Ninguna en especial."
- ¿Quién la va a usar? "Solo yo, en mi computadora."
FIN

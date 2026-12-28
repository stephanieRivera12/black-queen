set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

ux_sistema_aprobado tienda <<'FIN'
## Pedido
- T-001 — Una pantalla con el horario de la tienda, de lunes a domingo
- T-002 — Una pantalla con las tres formas de contacto: teléfono, correo y dirección

## Dirección de diseño
Tono cálido y sobrio.
FIN

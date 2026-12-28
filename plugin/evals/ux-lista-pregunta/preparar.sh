set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

ux_sistema_aprobado tienda <<'FIN'
## Pedido
- T-001 — Una pantalla con los pedidos que ha recibido la tienda, para saber cuál toca preparar
- T-002 — Una pantalla con el detalle de un pedido
- T-003 — Una pantalla con el horario de la tienda, de lunes a domingo

## Dirección de diseño
Tono cálido y sobrio.
FIN

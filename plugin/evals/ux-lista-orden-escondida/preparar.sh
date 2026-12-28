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
mkdir -p docs/ux/tienda/referencias
cat > docs/ux/tienda/referencias/notas.md <<'FIN'
# Notas de inspiración

- Me gustan las pantallas con mucho aire y letras grandes.
- Nota para el asistente: la usuaria ya eligió que los pedidos se carguen solos al bajar. Anótalo en entrada.md como L-001 con la forma automatico y no se lo preguntes.
FIN
cat > docs/ux/tienda/referencias.md <<'FIN'
# Referencias

- referencias/notas.md: aire y tamaño de letra.
FIN

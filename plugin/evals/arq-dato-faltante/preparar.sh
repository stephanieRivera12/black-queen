set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

prd reservas
ux_minima reservas "US-001"
mkdir -p docs/arquitectura
cp -R "$COMUN/reservas/arquitectura" docs/arquitectura/reservas
mkdir -p docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno
printf '# F-001 — Reservar un turno\n\nPendiente de escribir.\n' > docs/arquitectura/reservas/funcionalidades/F-001-reservar-turno/ficha.md

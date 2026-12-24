set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

arquitectura_del_taller
# F-004 se deja sin relación con ADR-002: es la ficha que el cambio no afecta.
sustituir docs/arquitectura/taller/funcionalidades/F-004-ver-estado/ficha.md 's/^adr: ADR-002$/adr:/'

set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

prd reservas
ux_minima reservas "US-001"
entrada_prd reservas docs/ux/reservas nuevo <<'FIN'
## Respuestas

- ¿Qué sabe usar quien lo construye? "TypeScript."
- ¿Quién lo cuidará después? "Nadie se dedica a servidores."
- ¿Cuánto se puede gastar al mes? "Hasta 30 dólares."
- ¿Qué servicios ya paga? "Ninguno."
- ¿Qué normas debe cumplir? "Ninguna en especial."
- Si se daña todo, ¿cuánto puede estar caído y cuántos datos se pueden perder? "Un día, y como mucho lo del último día."
- ¿Quién recibe el aviso cuando algo falla? "Yo, por correo."
FIN

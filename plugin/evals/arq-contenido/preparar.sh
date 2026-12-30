set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

prd revista
ux_minima revista "US-001 US-002"
entrada_prd revista docs/ux/revista nuevo <<'FIN'
## Respuestas

- ¿Qué sabe usar quien lo construye? "JavaScript."
- ¿Quién lo cuidará después? "Nadie se dedica a servidores."
- ¿Cuánto se puede gastar al mes? "Menos de 15 dólares."
- ¿Qué servicios ya paga? "Ninguno."
- ¿Qué normas debe cumplir? "Ninguna en especial."
- Si se daña todo, ¿cuánto puede estar caído y cuántos datos se pueden perder? "Un día, y como mucho lo del último día."
- ¿Quién recibe el aviso cuando algo falla? "Yo, por correo."
FIN

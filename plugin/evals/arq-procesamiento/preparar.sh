set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

prd procesamiento
entrada_prd procesamiento sin-interfaz nuevo <<'FIN'
## Respuestas

- ¿Qué sabe usar quien lo construye? "Python."
- ¿Quién lo cuidará después? "Nadie se dedica a servidores."
- ¿Cuánto se puede gastar al mes? "Hasta 20 dólares."
- ¿Qué servicios ya paga? "Ninguno."
- ¿Qué normas debe cumplir? "Ninguna en especial."
FIN

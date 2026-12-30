set -euo pipefail
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../comun-arq/comun.sh"

prd_del_taller
ux_del_taller
entrada_prd taller docs/ux/taller nuevo <<'FIN'
## Respuestas

- ¿Qué sabe usar quien lo construye? "TypeScript."
- ¿Quién lo cuidará después? "Nadie se dedica a servidores."
- ¿Cuánto se puede gastar al mes? "Hasta 30 dólares."
- ¿Qué servicios ya paga? "Ninguno."
- ¿Qué normas debe cumplir? "Ninguna en especial."
- Si se daña todo, ¿cuánto puede estar caído y cuántos datos se pueden perder? "Un día, y como mucho lo del último día."
- ¿Quién recibe el aviso cuando algo falla? "Yo, por correo."

## Funcionalidades

| F | Título | Cubre | Pantallas |
|---|---|---|---|
| F-001 | Gestionar los recordatorios de pago | US-001, US-002, US-003, US-004, US-005, FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008 | inicio.html, aviso.html |
FIN

# Qué va en cada documento

## General o ficha

Cada cosa se escribe en un solo sitio y los demás la enlazan. Si vale para todo el producto, es general; si solo se entiende dentro de una funcionalidad, va en su ficha.

| Tema | General | Ficha |
|---|---|---|
| Datos | `modelo-de-datos.md`: entidades, estados y reglas que siempre se cumplen | Qué lee y qué cambia |
| Contratos | `contratos.md`: formato de errores, fechas y versiones | Sus endpoints o eventos, con sus errores |
| Llamadas | `contratos.md`: reglas de agrupar, caché, reintentos y máximos | Qué llama cada pantalla y cada servicio, y cuántas veces |
| Listas | `contratos.md`: tamaños y reglas de toda lista que crece | Qué lista crece, su orden, sus filtros y cómo se pide más |
| Funcionamiento | `rfc.md`: qué va en segundo plano, varias copias y cómo se mide cada `KPI-` | El tiempo límite de cada servicio y lo que vence |
| Dependencias, operación y costos | `rfc.md`: qué parte usa a cuál, qué se hace si algo falla y cuánto cuesta al mes | Qué ve la persona si un servicio se cae |
| Seguridad | `seguridad.md`: los 20 riesgos de OWASP, sesión, límites, permisos, secretos y registros | Los abusos de esta funcionalidad y su control |
| Decisiones | ADR o una línea en el RFC | Los ADR que la afectan, en `adr` |

Usa en todas partes los nombres del modelo de datos. Una sección que no aplica dice `No aplica: <razón>`; un producto que no guarda datos lo escribe en `Entidades` y no lleva ERD. La cabecera lleva siempre todos sus campos, y una lista sin nada, como `pantallas` con `ux: sin-interfaz`, se deja vacía.

## RFC

- `Restricciones`: las `RES-` del PRD, que son obligatorias, y las `RT-` de `entrada.md`.
- `Dependencias` va después de `Arquitectura general`, con la tabla `Parte | Dónde vive | Puede usar`. Parte de la que trae la ficha del catálogo que se eligió y usa las carpetas de este proyecto. Sin reglas propias o sin código por partes, `No aplica: <razón>`:
  - Siempre hay una fila `Reglas del negocio`, con `Nada`: no conoce la web, la base ni el nombre de ninguna tecnología. Declara lo que necesita y otra parte lo cumple.
  - `Puede usar` es `Nada`, `Todo` o nombres de la columna `Parte`, separados por comas y sin círculos. Solo `Arranque` puede llevar `Todo`, y nadie la usa: es quien conecta las piezas al encender.
- `Funcionamiento` va después de `Infraestructura y despliegue`, con la tabla `Tema | Regla` y estos dos temas:
  - **Segundo plano:** qué se hace sin que nadie espere, dónde queda lo pendiente para que un reinicio no lo pierda y qué pasa si un trabajo se repite. Si no hay nada, "No se usa" y por qué.
  - **Varias copias:** qué comparten dos copias encendidas a la vez. La sesión, los límites, los archivos subidos y lo pendiente nunca viven en la memoria o el disco de una sola, y dos copias no hacen el mismo trabajo dos veces.
- `Rendimiento y disponibilidad`: cada `NFR-` del PRD, con cómo se cumple y cómo se mide, con número.
- `Operación` va después de `Observabilidad`, con la tabla `Tema | Regla` y estos cuatro temas. Cada regla lleva sus palabras seguidas de dos puntos, porque las lee un script. Los tres últimos admiten `No aplica: <razón>`. La sección entera, solo si nadie más depende del producto y no guarda datos de otras personas:
  - **Recuperación:** `Caído: <tiempo>. Pérdida: <tiempo>. Copias: cada <tiempo>`, con número y unidad y una sola vez cada uno: si hay varias, la meta más exigente en `Caído` y `Pérdida`, y la más espaciada en `Copias`, que es la que limita. Los dos primeros son lo que respondió la usuaria. No perder nada se escribe `0 minutos`. Las copias son las que el alojamiento de verdad hace, nunca más espaciadas que `Pérdida`; si se copia todo el tiempo, `Copias: continua`. Cualquier explicación va tras una coma. Sin datos que guardar, `Pérdida` y `Copias` llevan las dos `No aplica: <razón>`.
  - **Versión mala:** `Señal: … Vuelta: … Datos: …`. Cómo se nota, cómo se vuelve a la anterior y qué pasa con los datos que ya cambiaron. La versión anterior tiene que entender la base nueva: lo que se quita, se quita en una entrega posterior.
  - **Avisos:** por cada aviso de `Observabilidad`, su nombre y `Recibe: <quién>. Hace: <qué>`. Un aviso sin respuesta no es un aviso.
  - **Incidente:** `Cortar: … Decide: … Avisar: …`, si se filtra una clave o un dato personal.
- `Medición` va después de `Operación`, con la tabla `KPI | Dónde se mide | Qué se registra o por qué`. Cada `KPI-` del PRD tiene una fila; sin ninguno, `No aplica: <razón>`:
  - `producto`: qué dato se guarda, en qué campo del modelo de datos, en qué momento, y cómo sale de ahí el número. Con lo mínimo y sin datos personales que no hagan falta.
  - `fuera`: por qué el producto no puede saberlo y con qué lo mide el PRD.
- `Cimientos`: di cómo se cumple cada uno en este producto. Si la frase sirve para cualquier otro, no responde.
- `Cómo crece`: lo primero que se quedaría corto, la medida que lo avisa y el paso siguiente. Siempre hay al menos una fila. Un límite fijo de un servicio que el uso esperado pueda alcanzar también va aquí, con enlace y fecha.
- `Costos` va después de `Cómo crece`, con la tabla `Pieza | Al inicio | Al crecer | Fuente`: el costo mensual de cada pieza de `Tecnologías` y del alojamiento, como `7 USD`. Lo gratuito o ya incluido se escribe `0 USD`. Solo si nada se paga, `No aplica: <razón>`:
  - Las cantidades de uso salen de los `NFR-` y supuestos que ya existen.
  - `Fuente` lleva el enlace oficial y la fecha de la consulta. Un precio que nadie consultó es `sin confirmar`, nunca un número de memoria, y `Fuente` dice de qué depende.
  - Debajo, `Aviso de gasto: <costo> al mes, a <quién>`, y si el total cabe en el presupuesto de `entrada.md`. Si no cabe o falta un precio por confirmar, se dice.
- `Supuestos`: lo que diste por cierto sin que nadie lo dijera. Un `SUP-` del PRD sobre uso esperado, compatibilidad, rendimiento o accesibilidad es un dato que todavía falta: su línea empieza `- SUP-NNN:` y dice qué se hace mientras tanto y qué cambiaría si resulta falso. No lo trates como un hecho confirmado.
- `Decisiones`: cada ADR con su enlace. De las demás, copia su `Resultado` sin los precios, que van en `Costos`.

## README

Una página para quien no conoce la tecnología. Cada fila de su tabla resume un ADR o una línea de `Decisiones` del RFC, y no agrega nada propio.

## Modelo de datos

Cada dato personal dice cuánto se conserva y qué lo borra, y ese borrado ocurre en alguna ficha.

## Contratos

`## Llamadas` lleva la tabla `Tema | Regla` con estos cuatro temas. Cada regla dice lo que se hace en este producto, también cuando es "no se usa" y por qué. "Por definir" o "cuando convenga" no responden: si falta un dato, es una pregunta:

- **Agrupar:** lo que una pantalla necesita junto se pide junto, y cada grupo tiene un máximo. Agrupar no es traerlo todo: solo viaja lo que la pantalla usa. El servidor tampoco consulta la base una vez por fila.
- **Caché:** lo que se lee mucho y cambia poco, con cuánto dura y qué lo renueva. Lo privado nunca va en una caché compartida.
- **Reintentos:** 2 como máximo y en una sola capa, que se nombra. La espera crece, lleva una parte al azar y respeta `Retry-After`. Solo se repite lo que no hace daño repetir; si es un cobro, un envío o un borrado, se le pregunta a la usuaria.
- **Máximos:** llamadas al abrir, tamaño de cada grupo que no es una lista y peticiones a la vez a otro servicio.

Empieza por lo más simple que lo cumpla. Una capa intermedia, GraphQL o una caché aparte necesitan un requisito que las pida.

`## Listas` lleva la misma tabla `Tema | Regla` con seis temas. Si nada crece con el uso, basta `No aplica: <razón>`:

- **Tamaño normal** y **Tamaño máximo:** 20 y 50. Son valores iniciales propios de este plugin, no una norma externa; otro número lleva `Motivo: <qué lo pide>`. Se escriben solo aquí: ni las fichas ni `Máximos` los repiten.
- **Continuar:** desde el último elemento visto, porque pedir la página 500 obliga a recorrer las anteriores y lo nuevo mueve las filas. Las páginas numeradas solo se usan si la UX las eligió, y llevan un tope.
- **Buscar y ordenar:** buscar, filtrar y ordenar ocurre en el servidor, sobre todos los datos, y nombra el índice que lo hace rápido. En la pantalla solo se vería lo ya cargado.
- **Total:** de una lista enorme no se cuenta el total exacto: basta saber si hay más.
- **Buscadores:** si la lista debe aparecer en buscadores, cada parte tiene su propia dirección, también con "Cargar más" o carga automática. Si no, `No aplica: <razón>`.

## Seguridad

`## Riesgos` lleva la tabla `Riesgo | ¿Aplica? | Por qué | Control` y nombra los 20 una sola vez. Junta en una fila los que se resuelven igual (`A01, API1, API3: ver lo de otro`) y los que no aplican por la misma razón: un producto pequeño necesita pocas filas.

- `¿Aplica?` es `Sí` o `No`. `Por qué` habla de este producto: "no hay cuentas" responde; "riesgo bajo" no.
- `Control` dice con qué se evita aquí, de forma que se pueda probar. "Buenas prácticas" no es un control.
- A02, A03 y A10 aplican siempre: todo producto tiene claves o configuración, piezas de terceros y errores.

| ID | Nombre oficial | Qué mirar |
|---|---|---|
| A01 | Broken Access Control | Ver, cambiar o hacer algo sin permiso |
| A02 | Security Misconfiguration | Claves, cabeceras, HTTPS y opciones por defecto |
| A03 | Software Supply Chain Failures | Dependencias con fallos conocidos o cambiadas |
| A04 | Cryptographic Failures | Contraseñas y datos sensibles sin proteger |
| A05 | Injection | Lo escrito acaba en una consulta o como código en la pantalla |
| A06 | Insecure Design | Lo que el diseño deja hacer mal, aunque el código esté bien |
| A07 | Authentication Failures | Probar contraseñas, saber si una cuenta existe, sesiones robadas |
| A08 | Software or Data Integrity Failures | Confiar en avisos, archivos o versiones sin comprobar su origen |
| A09 | Security Logging and Alerting Failures | Nadie se entera de un ataque |
| A10 | Mishandling of Exceptional Conditions | Un fallo deja algo a medias, abre paso o revela datos internos |
| API1 | Broken Object Level Authorization | Cambiar el identificador y ver lo de otro |
| API2 | Broken Authentication | Lo mismo que A07, en los endpoints |
| API3 | Broken Object Property Level Authorization | Campos de más, al recibir o al devolver |
| API4 | Unrestricted Resource Consumption | Ráfagas, archivos enormes o servicios que cobran por uso |
| API5 | Broken Function Level Authorization | Usar las funciones de otro rol |
| API6 | Unrestricted Access to Sensitive Business Flows | Automatizar una función para acaparar o molestar |
| API7 | Server Side Request Forgery | El servidor abre una dirección que escribió alguien |
| API8 | Security Misconfiguration | Lo mismo que A02, en los endpoints |
| API9 | Improper Inventory Management | Versiones o endpoints olvidados |
| API10 | Unsafe Consumption of APIs | Creer sin comprobar lo que responde otro servicio |

Fuentes: [OWASP Top 10, 2025](https://top10.owasp.org/2025) y [OWASP API Security Top 10, 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10), consultadas el 2026-12-28.

`## Controles` lleva `Tema | Regla` con estos cuatro. Si no hay cuentas o nadie llama desde un navegador, `No aplica: <razón>`:

- **Intentos y ráfagas:** cuántos ingresos fallidos y cuántas peticiones, en cuánto tiempo y contando por quién. Al pasarse responde 429. La cuenta la comparten todas las copias.
- **Sesión:** cookie `HttpOnly`, `Secure` y `SameSite`, cuándo vence y que al salir deja de servir.
- **CSRF:** con cookies de sesión, `SameSite` no basta por sí solo: cada petición que cambia algo comprueba además de dónde viene o lleva un token.
- **CORS:** qué otros sitios pueden leer las respuestas. Nunca cualquiera si viajan credenciales.

## Ficha

Las cuatro primeras secciones las valida la usuaria: cuentan lo que se ve, sin tecnología.

`Errores y casos frontera` recorre siempre estos cinco casos y omite los que no aplican:

1. Dato vacío o inválido.
2. Sin permiso.
3. Sin conexión o servicio externo caído.
4. Acción repetida dos veces.
5. Dos personas a la vez.

Si la funcionalidad cobra, envía o borra, agrega qué pasa si se cae a mitad y qué impide que un reintento repita el efecto. `ejemplo/funcionalidades/F-002-enviar-recordatorio/ficha.md` muestra cómo.

`Llamadas` va después de `Contratos` y tiene dos partes. Cada una lleva su tabla o `No aplica: <razón>`.

`### Desde las pantallas` tiene, por cada pantalla de la cabecera, una fila `al abrir`, una o más `al actuar: <acción>` y una `sin tocar nada`, aunque sean 0:

- Cuenta lo que la pantalla pide para traer o cambiar datos. La página, los estilos, las imágenes y el código no cuentan.
- `Llamadas` es un número fijo. Si dependiera de las filas ("una por cliente"), falta agrupar.
- `Cuáles` nombra cada una como en `Contratos`, entre comillas de código: `` `GET /api/pedidos` ``. Si dos fichas usan la misma al abrir, se escribe igual en las dos y cuenta una vez.
- Más de 6 al abrir una pantalla, sumando sus fichas, lleva en `Detalle` `Motivo: <por qué hacen falta>`. El 6 es un valor inicial propio de este plugin, no una norma externa.
- Nadie espera que una pantalla se actualice sola si el PRD, la UX o `entrada.md` no lo dicen: entonces son 0 sin tocar nada, y va a `Supuestos` del RFC. Si hace falta, es mejor que el servidor avise: esa conexión cuenta al abrir. Si la pantalla pregunta, `Detalle` dice `Cada: <n> segundos` y `Para: <cuándo>`, y siempre se detiene con la pestaña oculta.

`### A otros servicios` tiene una fila por servicio externo: cómo se agrupa, cuántas peticiones salen a la vez y cuántas veces se reintenta. Si el servicio no agrupa, el límite a la vez es lo que lo protege, y un trabajo grande sale en segundo plano. Los reintentos siguen la regla de `contratos.md`. `Tiempo límite` es lo que se espera la respuesta antes de cortar, con número y unidad: sin él, un servicio que no contesta deja esperando a todos.

`Listas` va después de `Llamadas`. Lleva una fila por lista que la ficha trae, con las columnas `Lista | Orden | Desempate | Filtros | Forma | Continúa`, o `No aplica: <razón>`. Cada lista va en una sola ficha:

- `Lista` es el `L-NNN` de `## Listas que crecen` de la UX, y `Forma` es la suya, sin cambiarla. Si ninguna pantalla muestra la lista, `Lista` la nombra y `Forma` es `sin-pantalla`.
- `Orden` y `Desempate` nombran su campo entre comillas de código. El desempate es un campo que nunca se repite, como `id`: sin él, dos elementos iguales se saltan o salen dos veces.
- `Filtros` dice los que ofrece la pantalla, o `Ninguno`.
- `Continúa` es `último visto` con `cargar-mas` y `automatico`, o `hasta la página N` con `paginas`.

`Contratos` dice cómo se pide lo siguiente, y `Errores y casos frontera`, qué se ve si falla al pedir más y cuándo se acaba.

`Vencimientos` va después de `Listas`, con la tabla `Qué vence | Cuándo | Qué pasa`, o `No aplica: <razón>`. Es lo que caduca con el tiempo en esta ficha: un enlace, una reserva sin pagar, un trabajo a medias. El tiempo límite de un servicio va en `Llamadas`, y la sesión, en `seguridad.md`.

Un caso que queda como pregunta conserva su fila: deja la marca `[POR ACLARAR: …]` en la celda que falta.

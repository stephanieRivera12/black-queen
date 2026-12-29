---
estado: aprobado
fecha: 2026-12-22
---

# RFC — Recordatorios de pago por WhatsApp

## Resumen

Un negocio programa recordatorios de pago y sus clientes los reciben por WhatsApp. Es un monolito modular (ADR-001) sobre PostgreSQL (ADR-002), con un proceso web y otro de envío.

## Restricciones

| ID | Restricción | Origen | Tipo |
|---|---|---|---|
| RES-001 | Los mensajes van por el canal oficial de empresas de WhatsApp | PRD | obligatoria |

## Arquitectura general

El diagrama está en la [página de entrada](README.md#cómo-está-construido).

| Módulo | Qué hace |
|---|---|
| Cuentas | Registro e inicio de sesión de cada negocio |
| Clientes | Datos de cada cliente, si acepta mensajes y su borrado |
| Recordatorios | Programar, cancelar, marcar el pago y consultar el estado |
| WhatsApp | Único módulo que habla con el canal: envía y recibe |

Las reglas de Clientes y Recordatorios no dependen de la web, de la base ni de WhatsApp. Llegan a ellos por abstracciones.

## Dependencias

| Parte | Dónde vive | Puede usar |
|---|---|---|
| Reglas del negocio | `src/reglas/`, con una carpeta por módulo y las abstracciones que necesitan | Nada |
| Base de datos | `src/datos/` | Reglas del negocio |
| WhatsApp | `src/whatsapp/` | Reglas del negocio |
| Web | `src/web/` | Reglas del negocio |
| Envío | `src/envio/` | Reglas del negocio |
| Arranque | `src/arranque/`, uno por proceso: conecta cada abstracción con su pieza | Todo |

## Tecnologías

| Para qué | Qué usamos |
|---|---|
| Web y proceso de envío | TypeScript |
| Datos y cola de envíos | PostgreSQL |
| Mensajes | API oficial de WhatsApp para empresas |

## Infraestructura y despliegue

Render, una plataforma administrada, corre la web y el proceso de envío como dos procesos. La base es un PostgreSQL administrado.

Las migraciones se aplican antes de arrancar la versión nueva. Las copias de seguridad se guardan menos de 30 días y se prueban restaurándolas.

## Funcionamiento

| Tema | Regla |
|---|---|
| Segundo plano | El envío de recordatorios: ninguna pantalla espera a WhatsApp. Lo pendiente vive en la tabla de recordatorios, así que un reinicio no lo pierde, y repetir un trabajo no manda dos mensajes |
| Varias copias | La web y el envío pueden correr con más de una. La sesión, los límites y lo pendiente están en PostgreSQL, y nada importante en la memoria o el disco de una copia. Dos envíos nunca toman el mismo recordatorio |

## Rendimiento y disponibilidad

| Requisito | Cómo se cumple | Cómo se mide |
|---|---|---|
| NFR-001 | Al recibir la solicitud se borran el cliente y sus recordatorios. Las copias caducan antes de 30 días | Días entre la solicitud y la desaparición en la base y en las copias: máximo 30 |
| NFR-002 | El proceso de envío revisa cada pocos minutos lo pendiente y reintenta una vez lo que falla | Recordatorios enviados en su día entre los programados para ese día: 99 % o más |
| NFR-003 | Toda consulta se limita al negocio que inició sesión, en el servidor | Pruebas con dos negocios en cada cambio: cero datos cruzados |
| NFR-004 | Un proceso web, uno de envío y una base alcanzan para el uso inicial. Lo que sigue está en [Cómo crece](#cómo-crece) | Negocios activos y recordatorios al mes: 50 y 2.000 al inicio, 500 y 20.000 al crecer |
| NFR-005 | La web usa solo funciones que ya tienen esos navegadores | Pruebas en celular y computador con los cuatro navegadores: cero pasos que fallen |
| NFR-006 | La lista llega por partes, con los tamaños de [contratos](contratos.md#listas), y con su espacio reservado, para que nada salte | Contenido principal en 2,5 s o menos, saltos de 0,1 o menos y respuesta al tocar en 200 ms o menos, en un celular |

## Observabilidad

Cada envío queda registrado con su identificador, su resultado y su hora, sin nombre ni teléfono.

Se vigilan tres medidas al día: envíos hechos en su día (NFR-002), mensajes que fallan (máximo 5 %) y clientes que piden no recibir más (máximo 3 %). También se cuentan los ingresos fallidos y los límites superados.

Se avisa a quien mantiene el producto si el proceso de envío se detiene o si en una hora hay más de 100 ingresos fallidos o límites superados.

## Operación

| Tema | Regla |
|---|---|
| Recuperación | Caído: 8 horas. Pérdida: 1 hora. Copias: cada 10 minutos, porque Render deja volver a cualquier momento de los últimos 3 días, salvo los últimos 10 minutos. Al volver, lo que debía salir en el rato perdido pasa a fallido: el mensaje pudo salir |
| Versión mala | Señal: tras publicar, el envío se detiene o fallan más del 5 % de los mensajes. Vuelta: Render pone otra vez la versión anterior. Datos: se quedan como están, porque una migración nunca quita ni renombra algo que la versión anterior todavía usa |
| Avisos | Envío detenido. Recibe: Ana Torres, por correo. Hace: lo reinicia y, si sigue igual, vuelve a la versión anterior. Más de 100 ingresos fallidos o límites superados en una hora. Recibe: Ana Torres, por correo. Hace: revisa qué cuentas entraron en ese rato y les cierra la sesión |
| Incidente | Cortar: la clave filtrada, que se cambia enseguida; si se filtraron datos, también todas las sesiones. Decide: Ana Torres. Avisar: a los negocios afectados, para que avisen a sus clientes |

## Medición

| KPI | Dónde se mide | Qué se registra o por qué |
|---|---|---|
| KPI-001 | producto | Al marcar un pago se guarda el día en `pagado_el` del recordatorio. Está a tiempo si es antes de `vence_el`; se divide entre todos los marcados |
| KPI-002 | producto | Los mismos dos campos: el promedio de días entre `vence_el` y `pagado_el` |
| KPI-003 | fuera | El PRD lo mide con una encuesta: el producto no sabe cuánto tiempo dedica el negocio a cobrar |

## Cimientos

| ID | Cimiento | Cómo se cumple aquí |
|---|---|---|
| CIM-001 | Reglas de negocio independientes | Clientes y Recordatorios usan la base y WhatsApp por abstracciones |
| CIM-002 | Límites claros entre módulos | La web y el envío usan los módulos; los módulos no dependen de ellos |
| CIM-003 | Entradas, permisos y secretos | Se valida en el servidor y las claves van en variables de entorno. Ver [seguridad](seguridad.md) |
| CIM-004 | Migraciones y copias | Migraciones versionadas; copias que se prueban restaurándolas |
| CIM-005 | Errores y registros | Formato común de [contratos](contratos.md); registros sin datos personales |
| CIM-006 | Pruebas y entorno local | Pruebas y revisión automática en cada cambio; entorno local con PostgreSQL y un WhatsApp simulado |

## Cómo crece

| Qué se queda corto | Qué medida lo avisa | Siguiente paso |
|---|---|---|
| El proceso de envío | Los envíos en su día bajan del 99 % | Darle su propio despliegue y correr más de una copia |
| La tabla como cola | Lo pendiente se acumula y la base responde más lento | Añadir un sistema de colas aparte |
| Las consultas de estado | La lista de recordatorios tarda en abrir | Revisar índices antes de pensar en una caché |
| El [límite diario de WhatsApp](https://developers.facebook.com/docs/whatsapp/messaging-limits), consultado el 2026-12-29: 250 personas distintas en 24 horas para una cuenta nueva | Un día con más de 200 clientes por avisar | Verificar el negocio ante WhatsApp, que lo sube a 2.000 |

## Costos

Cuánto cuesta al mes con el uso de NFR-004: 50 negocios y 2.000 recordatorios al inicio, 500 y 20.000 al crecer.

| Pieza | Al inicio | Al crecer | Fuente |
|---|---|---|---|
| Proceso web | 7 USD | 25 USD | [Render](https://render.com/pricing), 2026-12-29 |
| Proceso de envío | 7 USD | 7 USD | [Render](https://render.com/pricing), 2026-12-29 |
| PostgreSQL, sin contar 0,30 USD por cada GB guardado | 6 USD | 19 USD | [Render](https://render.com/pricing), 2026-12-29 |
| Mensajes de WhatsApp | sin confirmar | sin confirmar | Cobra por mensaje entregado, según el país de cada cliente: [precios](https://developers.facebook.com/docs/whatsapp/pricing), 2026-12-29 |

Aviso de gasto: 50 USD al mes, a Ana Torres por correo.

Sin los mensajes son 20 USD al inicio y 51 USD al crecer, dentro de los 60 USD de presupuesto. Los mensajes van aparte y hay que confirmar su precio antes de publicar.

## Decisiones

- [ADR-001](adr/ADR-001-monolito-modular.md): monolito modular.
- [ADR-002](adr/ADR-002-postgresql.md): PostgreSQL.
- Lenguaje: TypeScript, porque la web y el envío comparten las reglas. Se descartó un lenguaje distinto para cada proceso: las reglas se escribirían dos veces.
- Inicio de sesión: correo y contraseña, una cuenta por negocio, para saber quién pide los datos. Se descartaron varias cuentas por negocio: ningún requisito pide repartir permisos.
- WhatsApp: API oficial para empresas, porque el producto exige ese canal. Cobra por mensaje entregado, según el país de cada cliente: falta confirmar cuánto ([precios](https://developers.facebook.com/docs/whatsapp/pricing), 2026-12-29). Una cuenta nueva escribe a 250 personas distintas en 24 horas, y a 2.000 con el negocio verificado ([límites](https://developers.facebook.com/docs/whatsapp/messaging-limits), 2026-12-29). Se descartó un intermediario: es otra pieza que pagar y otro que ve los teléfonos.
- Cola de envíos: la tabla de recordatorios, que no suma otra pieza. Se descartó un sistema de colas aparte: con pocos negocios no hace falta.
- Caché: no se usa, porque la base responde sola. Se descartó guardar el estado en caché: podría verse atrasado.
- Alojamiento: Render, una plataforma administrada, con dos procesos y PostgreSQL administrado, para que nadie cuide servidores. Al mes, la web cuesta 7 USD al inicio y 25 USD al crecer; el envío, 7 USD; la base, 6 USD y 19 USD, más 0,30 USD por cada GB guardado ([precios](https://render.com/pricing), 2026-12-29). La base puede volver a cualquier momento de los últimos 3 días, salvo los últimos 10 minutos ([copias](https://render.com/docs/postgresql-backups), 2026-12-29). Se descartó un servidor propio: alguien tendría que mantenerlo.

## Funcionalidades

- [Programar un recordatorio](funcionalidades/F-001-programar-recordatorio/ficha.md) (US-001).
- [Enviar el recordatorio y avisar si falla](funcionalidades/F-002-enviar-recordatorio/ficha.md) (US-002).
- [Dejar de recibir mensajes](funcionalidades/F-003-dejar-de-recibir/ficha.md) (US-003).
- [Ver el estado de los recordatorios](funcionalidades/F-004-ver-estado/ficha.md) (US-004).
- [Registrar que un cliente pagó](funcionalidades/F-005-registrar-pago/ficha.md) (US-005).

## Supuestos

- SUP-005: la web sigue WCAG 2.2 nivel AA, lo que recomienda el PRD, mientras se pregunta a dueños y clientes. Pedir más después cambia pantallas, no datos ni contratos.
- Si hay que volver a una copia, una baja o un borrado hechos en la última hora se pierden y hay que repetirlos.
- Si se filtran datos, se avisa a los negocios afectados. Falta confirmar qué más exige la ley de su país.
- Los recordatorios salen a una misma hora del día, con la zona horaria del negocio.
- El aviso de un envío fallido se ve en la lista de recordatorios de la web.
- El cliente pide no recibir más mensajes respondiendo BAJA, como le indica el mensaje. No importan las mayúsculas ni los espacios de alrededor, y recibe una confirmación. Cualquier otra respuesta se ignora y no se guarda.
- El cliente pide el borrado de sus datos al negocio, y el negocio lo borra desde la lista, con una confirmación previa.
- Sin esa solicitud, los datos se conservan mientras el negocio use el producto.
- Cada negocio cobra en una sola moneda.
- Al registrar un cliente, el negocio confirma que esa persona aceptó recibir mensajes.
- Solo la baja del cliente apaga esa aceptación y el negocio no puede volver a encenderla. Si se borra y se registra de nuevo, hay que confirmarla otra vez.
- Un teléfono no se repite entre los clientes de un mismo negocio. Si se escribe uno que ya está, se usa ese cliente.
- Las convenciones de [seguridad](seguridad.md) y [contratos](contratos.md) son una propuesta de diseño, con sus límites y plazos: el PRD no las pide una por una. Los que se notan:
  - La sesión se cierra a los 7 días sin uso y hay que volver a entrar.
  - Con 10 ingresos fallidos en 15 minutos, la cuenta espera antes de probar otra vez.
  - Un negocio que pasa de 120 peticiones por minuto también espera.
- El aviso por ingresos fallidos sale con más de 100 en una hora, contando los límites superados.
- Las copias de seguridad duran menos de 30 días y las migraciones se aplican antes de arrancar la versión nueva.
- "Fecha futura" es desde mañana, en la zona horaria del negocio.
- El monto es mayor que cero y el vencimiento no es anterior a la fecha del aviso.
- Al escribir el nombre de un cliente, la web ofrece hasta 10 de los que ese negocio ya tiene.
- El cliente nuevo se registra en el mismo formulario del recordatorio.
- Dos recordatorios programados iguales (cliente, monto y las dos fechas) son el mismo: no se guarda el segundo.
- El reintento sale en la siguiente revisión, unos minutos después del fallo, con hasta 30 segundos más al azar. Si WhatsApp pide esperar, se espera.
- Cada proceso pide a WhatsApp 5 mensajes a la vez como máximo y corta cada petición a los 10 segundos.
- Un envío sin resultado se da por perdido a los cinco minutos. Lo revisa cada vuelta del proceso de envío.
- El producto envía desde un solo número de WhatsApp. Por eso una baja vale para ese teléfono en todos los negocios que ya lo tienen. Un negocio que lo registre después debe confirmar la aceptación.
- El producto no conoce el día real del pago: para medir usa el día en que el negocio lo marca. Se guarda en el recordatorio y se borra con él: ese pago deja de contar.
- El pago se marca sobre un recordatorio y cancela todos los programados del cliente.
- La lista de recordatorios muestra primero la fecha de aviso más reciente y se actualiza al recargar. Sus tamaños son un punto de partida: se ajustan si tarda en abrir.
- Sin conexión, la web avisa, conserva lo escrito y deja reintentar.

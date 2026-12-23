# Índice del catálogo

Sirve para elegir candidatas sin leer todas las fichas. Toma las señales del PRD, pregunta solo las que falten y puedan cambiar la elección, y lee solo las fichas candidatas. El catálogo orienta, no limita: si conviene algo que no está, se investiga en fuentes oficiales y se propone agregarlo.

## Señales y qué preguntar

| Señal | Qué preguntar si el PRD no lo dice |
|---|---|
| Quién usa el producto y cómo entra (web, móvil, otro programa) | ¿Quién lo va a usar y desde dónde? ¿Otro sistema también le pedirá cosas? |
| Qué tan complejas son las reglas | ¿Hay cálculos, estados o excepciones, o sobre todo se registra y se consulta? |
| Forma de los datos | ¿Qué cosas se guardan y cómo se relacionan? |
| Consistencia | ¿Qué pasa si un dato se duplica o se ve desactualizado un momento? |
| Volumen y picos | ¿Cuántas personas a la vez? ¿Hay fechas u horas en que entran todas juntas? |
| Tiempo real | ¿Alguien debe ver un cambio al instante, sin recargar? |
| Trabajo lento o programado | ¿Hay envíos, reportes, importaciones o tareas a una hora fija? ¿Cuánto tardan? |
| Tamaño del equipo | ¿Cuántas personas lo construyen y en cuántos equipos? |
| Lo que sabe el equipo | ¿Qué lenguajes, frameworks y servicios ya manejan? |
| Quién opera | ¿Alguien puede cuidar servidores, publicaciones y alertas? |
| Aparecer en buscadores | ¿Debe encontrarse desde un buscador? |
| Normativa | ¿Se guardan datos de salud, pagos o menores? ¿Hay reglas sobre dónde guardarlos? |
| Presupuesto | ¿Cuánto se puede gastar al mes? |

Regla de partida: con un equipo pequeño gana la opción simple (`despliegue/monolito-modular.md`, `comunicacion/directa.md`). Otra solo entra si una señal concreta de estas tablas la pide, y la recomendación nombra esa señal.

## Organización del código

| Señal | Candidatas | Descarta |
|---|---|---|
| Sobre todo registrar y consultar, y el framework ya trae su forma | `codigo/mvc.md` | `codigo/hexagonal.md` |
| Reglas moderadas, una o varias entradas | `codigo/capas.md` | `codigo/slices-verticales.md` si el equipo no sabe refactorizar |
| Reglas complejas, o servicios externos que pueden cambiar o caerse | `codigo/hexagonal.md` | `codigo/mvc.md` |
| Muchas acciones distintas y un equipo que sabe refactorizar | `codigo/slices-verticales.md` | `codigo/capas.md` como división principal |

## Forma de desplegar

| Señal | Candidatas | Descarta |
|---|---|---|
| Producto nuevo, equipo pequeño o fronteras poco claras | `despliegue/monolito-modular.md` | `despliegue/microservicios.md` |
| Uso ocasional o a ráfagas, tareas cortas y nadie que cuide servidores | `despliegue/serverless.md` | `despliegue/microservicios.md` |
| Varios equipos, sistema grande con fronteras estables y operación automatizada | `despliegue/microservicios.md` | `despliegue/serverless.md` si hay procesos largos |

## Comunicación

| Señal | Candidatas | Descarta |
|---|---|---|
| La persona espera el resultado y las partes viven juntas | `comunicacion/directa.md` | `comunicacion/eventos-y-colas.md` |
| Trabajo lento, por lotes o programado que demora, picos, o varios que reaccionan a un suceso | `comunicacion/eventos-y-colas.md` | `comunicacion/directa.md` para esa tarea |
| Una parte con reglas complejas al escribir y lecturas muy distintas o masivas | `comunicacion/cqrs.md` | `comunicacion/cqrs.md` en el resto del sistema |

Una tarea corta a una hora fija no pide cola por sí sola.

## Cómo se combinan

Los tres grupos se eligen por separado y se combinan:

1. Primero la forma de desplegar, porque fija cuántos programas hay.
2. Después la organización del código, que puede cambiar de un módulo a otro: hexagonal solo donde las reglas lo piden.
3. Al final la comunicación, tarea por tarea: directa para lo que se espera, cola para lo que puede esperar, CQRS solo en la parte que lo justifica.

Punto de partida para un producto pequeño: monolito modular, la organización que traiga el framework o capas, y comunicación directa. Cada cambio sobre esa base nombra la señal que lo pide.

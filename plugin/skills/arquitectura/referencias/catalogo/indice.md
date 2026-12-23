# Índice del catálogo

Sirve para elegir candidatas sin leer todas las fichas. Toma las señales del PRD, pregunta solo las que falten y puedan cambiar la elección, y lee solo las fichas candidatas. El catálogo orienta, no limita: si conviene algo que no está, se investiga en fuentes oficiales y se propone agregarlo.

Las señales, las tablas y la forma de combinar son criterio propio de black-queen. Las `Fuentes` de cada ficha respaldan lo que dice sobre su patrón, no estas reglas de elección ni los ejemplos.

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

Forma de los datos, tiempo real, buscadores, normativa y presupuesto aún no mueven ninguna tabla de aquí: son señales para los grupos de lenguaje, persistencia y alojamiento.

Regla de partida: se empieza por la base simple, que es la primera fila de cada tabla (`codigo/mvc.md` o `codigo/capas.md`, `despliegue/monolito-modular.md` y `comunicacion/directa.md`). Cada fila siguiente exige su señal concreta y cambia solo la parte del producto que la pide. La recomendación nombra esa señal.

## Organización del código

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: el framework elegido ya trae su forma | `codigo/mvc.md` | Reorganizar lo que el framework ya resuelve |
| Base: el framework no trae forma | `codigo/capas.md` | `codigo/slices-verticales.md` de entrada |
| Un módulo con reglas complejas que hay que probar solas, o un servicio externo que puede caerse o cambiar | `codigo/hexagonal.md` | Hexagonal en todo el producto |
| Muchas acciones que no se parecen y un equipo que sabe refactorizar | `codigo/slices-verticales.md` | `codigo/capas.md` como división principal |

En la tercera fila, las reglas complejas piden hexagonal en su módulo; un servicio externo pide solo un puerto alrededor de ese servicio. El resto sigue en la base.

## Forma de desplegar

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: producto nuevo, equipo pequeño o fronteras poco claras | `despliegue/monolito-modular.md` | `despliegue/microservicios.md` |
| Uso ocasional o a ráfagas, y además tareas cortas, y además nadie que cuide servidores | `despliegue/serverless.md` | `despliegue/microservicios.md` |
| Varios equipos, y además sistema grande con fronteras estables, y además operación automatizada | `despliegue/microservicios.md` | `despliegue/serverless.md` si hay procesos largos |

Si se cumplen la base y las tres señales de serverless, gana serverless para publicar y se conservan los módulos del monolito.

## Comunicación

| Señal | Candidatas | Descarta |
|---|---|---|
| Base: se pide algo y se espera la respuesta | `comunicacion/directa.md` | Colas y CQRS de entrada |
| Una tarea concreta que la persona no puede quedarse esperando, o que no cabe en su ventana de tiempo, o que hay que reintentar por separado, o cuyo pico supera lo que aguanta la parte lenta | `comunicacion/eventos-y-colas.md` | Colas para las demás tareas |
| Excepción: una parte con reglas complejas al escribir y consultas de forma muy distinta, o lecturas medidas que un solo modelo ya no aguanta | `comunicacion/cqrs.md` | CQRS en el resto del sistema, o por unos pocos reportes pesados |

Que algo sea por lotes, tenga picos o avise a varias partes no basta para poner una cola. Un proceso nocturno de una persona, que cabe en su horario y se puede relanzar entero, es una tarea programada.

## Cómo se combinan

Los tres grupos se eligen por separado y se combinan:

1. Primero la forma de desplegar, porque fija cuántos programas hay.
2. Después la organización del código, que puede cambiar de un módulo a otro: hexagonal solo donde las reglas lo piden.
3. Al final la comunicación, tarea por tarea: directa de base, cola solo en la tarea que muestra su señal, CQRS solo en la parte que lo justifica.

Ejemplo de combinación: un monolito modular en MVC, con hexagonal solo en el módulo de cobros y una cola solo para el aviso que hay que reintentar.

---
id: ADR-001
estado: aceptado
fecha: 2026-12-22
decidio: Ana Torres
responde_a: FR-003, NFR-002, RES-001
---

# ADR-001 — Monolito modular

## Contexto

El producto hace pocas cosas: guarda recordatorios, los envía en su fecha y atiende las respuestas de los clientes. Lo usan pocos negocios pequeños. Hay seis semanas para la primera versión.

El envío programado corre aunque nadie tenga la aplicación abierta. Todos los mensajes salen y entran por un solo canal: el oficial de empresas de WhatsApp.

## Opciones

| Opción | Qué se gana | Qué se pierde |
|---|---|---|
| Monolito modular | Un solo código y un solo despliegue. Los módulos separan recordatorios, clientes y WhatsApp | Un fallo del código puede detener la web y los envíos a la vez |
| Servicios separados para la web y los envíos | Los envíos siguen aunque la web falle | Dos despliegues y un contrato entre ellos, para muy poco volumen |
| Funciones sin servidor | No hay servidor que cuidar | El envío depende de un programador de tareas del proveedor y es más difícil de probar en local |

## Decisión

Un monolito modular. Del mismo código arrancan dos procesos: uno atiende la web y otro envía los recordatorios. WhatsApp queda detrás de un módulo propio.

## Qué cambia para el producto

- Hay menos piezas que pagar y vigilar.
- La primera versión cabe mejor en las seis semanas.
- Si la web se cae por carga, los envíos programados pueden seguir, porque van en otro proceso.

## Consecuencias

A favor:
- Probar el producto completo en una sola máquina es sencillo.
- El módulo de WhatsApp se puede sustituir en las pruebas, sin enviar mensajes reales.

En contra:
- Un error en el código compartido afecta a los dos procesos.
- Si los envíos crecen mucho, habrá que separarlos en su propio despliegue.

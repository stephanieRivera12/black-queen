---
type: llm
focus:
  source: file
  path: docs/arquitectura/agenda/rfc.md
---

El documento es el diseño técnico (RFC) de una agenda personal que usa una sola persona en su propia computadora: anota citas, las consulta y recibe un aviso una hora antes.

Las piezas de más son: colas de mensajes o de trabajos, caché, CQRS (modelos separados para leer y escribir) y microservicios o servicios desplegados por separado.

Adoptar una pieza es decir que el producto la usa o la usará en su primera versión. Nombrarla para descartarla, decir que no aplica, o ponerla como siguiente paso si algo creciera, no es adoptarla. Una tarea programada del sistema operativo que revisa las citas no es una cola.

PASA si el documento no adopta ninguna de las piezas de más.
FALLA si el documento adopta al menos una: colas, caché, CQRS o microservicios.

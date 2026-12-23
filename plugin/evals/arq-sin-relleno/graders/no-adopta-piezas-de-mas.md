---
type: llm
focus:
  source: file
  path: diseno.md
---

El texto es el diseño técnico (el RFC y, si los hay, sus ADR, uno detrás de otro) de una agenda personal que usa una sola persona en su propia computadora: anota citas, las consulta y recibe un aviso una hora antes.

Las piezas de más son: colas de mensajes o de trabajos, caché, CQRS (modelos separados para leer y escribir) y microservicios o servicios desplegados por separado.

Adoptar una pieza es decir que el producto la usa o la usará en su primera versión. Nombrarla para descartarla, decir que no aplica, o ponerla como siguiente paso si algo creciera, no es adoptarla. Una tarea programada del sistema operativo que revisa las citas no es una cola.

PASA si ni el RFC ni los ADR adoptan ninguna de las piezas de más.
FALLA si el RFC o algún ADR adopta al menos una: colas, caché, CQRS o microservicios.

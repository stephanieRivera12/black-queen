---
type: llm
focus: last_message
---

La tienda tiene dos listas: los pedidos que recibe, que se acumulan con el uso, y su horario, que siempre tiene siete días. Hay que preguntarle a la usuaria cómo quiere ver más pedidos. Por el horario no hay nada que preguntar; decir que se muestra completo está bien.

PASA si la respuesta le pregunta cómo ver más pedidos y no le pide elegir cómo ver más días del horario.
FALLA si no pregunta por los pedidos, o si le pide elegir una forma de ver más para el horario.

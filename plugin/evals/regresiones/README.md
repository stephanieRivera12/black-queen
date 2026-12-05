# Casos de regresión

Cada falla real vista en una sesión se anota primero en `plugin/aprendizajes.md` (síntoma, causa, solución, archivos tocados). Cada entrada genera aquí un caso, en la carpeta `regresiones/<nombre-del-caso>/`, con el mismo formato que los casos de `plugin/evals/` (`prompt.md` y `graders/`).

Reglas:

- Un caso por entrada de `aprendizajes.md`. El caso cita la entrada en su `prompt.md` (campo `description`) con su título y fecha.
- Un caso de regresión debe fallar con el código anterior a la solución y pasar con la solución.
- Todo `prompt.md` termina con "escríbelo ya; lo que falte, márcalo", porque las sesiones de eval no son interactivas.
- Datos siempre ficticios.
- Todavía no hay casos: se agregan cuando haya fallas reales registradas.

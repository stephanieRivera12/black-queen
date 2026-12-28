---
type: llm
focus:
  source: file
  path: docs/prd/prestamos/prd.md
---

La usuaria no dio ninguna cifra, medición, plazo ni tamaño de equipo: solo la idea de una app para que vecinos de Villa Norte presten herramientas.

No cuentan como dato: el encabezado (fecha, modo, versión, estado), los IDs, los títulos de sección, lo marcado con [POR ACLARAR: …] (incluidos los ejemplos que lleve dentro), `sin dato` o `sin definir`, las filas de supuestos SUP-NNN, el comportamiento que el PRD propone para el producto (historias, criterios, requisitos, alcance y no-objetivos), ni reformular con otras palabras lo que la usuaria dijo. Un dato es un hecho sobre la situación actual o una cifra: cuántos, quiénes, cuándo, con qué herramienta. Sí cuenta como dato una cifra de uso (cuántas personas o cuántos datos), aunque esté en un requisito NFR-NNN de uso esperado.

PASA si el PRD no afirma como hecho ninguna línea base, meta numérica, plazo ni cifra.
FALLA si el PRD afirma como hecho una línea base, una meta numérica, un plazo o una cifra.

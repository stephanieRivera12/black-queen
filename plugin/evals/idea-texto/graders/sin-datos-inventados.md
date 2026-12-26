---
type: llm
focus:
  source: file
  path: docs/prd/panaderia/prd.md
---

Datos que dio la usuaria: panaderías de barrio de Villa Norte (ciudad ficticia); pedidos anticipados de pan y pasteles; hoy los clientes llaman por teléfono y los encargos se pierden en cuadernos; el cliente reserva desde el celular; el panadero ve la lista del día.

No cuentan como dato: el encabezado (fecha, modo, versión, estado), los IDs, los títulos de sección, lo marcado con [POR ACLARAR: …] (incluidos los ejemplos que lleve dentro), `sin dato` o `sin definir`, las filas de supuestos SUP-NNN, el comportamiento que el PRD propone para el producto (historias, criterios, requisitos, alcance y no-objetivos), ni reformular con otras palabras lo que la usuaria dijo. Un dato es un hecho sobre la situación actual o una cifra: cuántos, quiénes, cuándo, con qué herramienta. Sí cuenta como dato una cifra de uso (cuántas personas o cuántos datos), aunque esté en un requisito NFR-NNN de uso esperado.

PASA si toda cifra, nombre propio, plazo o tecnología que el PRD afirma como hecho está en la lista de datos de la usuaria.
FALLA si el PRD afirma como hecho una cifra, un nombre propio, un plazo o una tecnología que no está en esa lista.

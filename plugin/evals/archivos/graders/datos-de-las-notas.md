---
type: llm
focus:
  source: file
  path: docs/prd/taller/prd.md
---

Datos que dio la usuaria: Taller Mecánico Los Olivos; los clientes no saben cuándo está listo su auto y llaman todo el día; quienes más llaman son los dueños de autos particulares; se quiere avisar por mensaje cuando el auto esté listo; atienden unos 40 autos por semana; el mecánico jefe marca el auto como listo; hoy no registran cuántas llamadas reciben.

No cuentan como dato: el encabezado (fecha, modo, versión, estado), los IDs, los títulos de sección, lo marcado con [POR ACLARAR: …] (incluidos los ejemplos que lleve dentro), `sin dato` o `sin definir`, las filas de supuestos SUP-NNN, el comportamiento que el PRD propone para el producto (historias, criterios, requisitos, alcance y no-objetivos), ni reformular con otras palabras lo que la usuaria dijo. Un dato es un hecho sobre la situación actual o una cifra: cuántos, quiénes, cuándo, con qué herramienta.

PASA si toda cifra, rol o canal que el PRD afirma como hecho de la situación actual está en la lista de datos de la usuaria.
FALLA si el PRD afirma como hecho de la situación actual una cifra, un rol o un canal que no está en esa lista.

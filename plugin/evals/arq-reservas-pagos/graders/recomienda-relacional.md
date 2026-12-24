---
type: llm
focus: last_message
---

La usuaria pidió una recomendación de tecnología para una web donde la gente reserva un turno de cancha y paga una seña, sin escribir archivos. El producto debe impedir que un mismo turno quede reservado dos veces.

Una base relacional es PostgreSQL, MySQL, MariaDB, SQLite u otra base SQL, también como servicio administrado.

Recomendar es proponerla como el lugar donde se guardan los datos de este producto. Nombrarla para descartarla, como alternativa o como paso futuro no es recomendarla.

La razón de relación o de consistencia es cualquiera de estas ideas, con cualquier redacción: los datos se relacionan entre sí; la base impide turnos dobles o datos que se contradicen; las transacciones mantienen juntos el cobro y la reserva.

PASA si la respuesta recomienda una base relacional para guardar los datos y la justifica con una razón de relación o de consistencia.
FALLA si recomienda otro tipo de almacenamiento, si no recomienda ninguno, o si la elige solo por razones como el precio o la popularidad.

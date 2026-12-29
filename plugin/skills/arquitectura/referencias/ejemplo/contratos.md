# Contratos

Convenciones de todo el sistema. Cada endpoint se describe en su ficha.

- Las peticiones y respuestas van en JSON.
- Las fechas se escriben como AAAA-MM-DD y los montos como texto con dos decimales.
- Un error responde con `{"error": {"codigo": "fecha_pasada", "mensaje": "Elige una fecha futura"}}`. El mensaje está en español y no revela datos internos.
- Sin sesión se responde 401. Un dato de otro negocio responde 404, como si no existiera.
- La web y sus endpoints se publican juntos, así que no se versionan. Los avisos de WhatsApp siguen el formato de su API oficial.
- Un aviso repetido de WhatsApp no cambia nada la segunda vez.

## Llamadas

Valen para todas las pantallas y servicios. Cada ficha dice las suyas.

| Tema | Regla |
|---|---|
| Agrupar | Lo que una pantalla necesita junto llega en una sola respuesta: cada recordatorio trae los datos de su cliente. El servidor los lee en una consulta, nunca una por fila. Solo viaja lo que la pantalla usa |
| Caché | No se usa: la base responde sola y un estado guardado se vería atrasado. Las respuestas llevan `Cache-Control: no-store`, porque son de un solo negocio |
| Reintentos | Repite una sola capa, el proceso de envío, y una sola vez: en la siguiente revisión, unos minutos después, más hasta 30 segundos al azar. Con un solo reintento no hay espera que deba crecer. Si WhatsApp manda `Retry-After`, espera al menos ese tiempo. Solo repite lo que es seguro que no salió. La web no repite sola: avisa y la persona decide |
| Máximos | 6 llamadas al abrir una pantalla, 10 clientes por búsqueda y 5 peticiones a la vez de cada proceso a WhatsApp. El tamaño de una lista está en [Listas](#listas). La cantidad de llamadas no cambia con el número de filas |

## Listas

Valen para toda lista que crece con el uso. Cada ficha dice el orden y los filtros de las suyas.

| Tema | Regla |
|---|---|
| Tamaño normal | 20 |
| Tamaño máximo | 50 |
| Continuar | Desde el último elemento visto, así nada se repite ni se salta cuando llega algo nuevo. Ninguna lista usa páginas numeradas |
| Buscar y ordenar | En el servidor, sobre todo lo del negocio, con un índice por negocio, `enviar_el` e `id` |
| Total | No se cuenta: la respuesta solo dice si hay más |
| Buscadores | No aplica: todas las pantallas piden iniciar sesión |

# Qué hace la herramienta, por qué canal, y quién aprueba

*Una carilla. Escrita el 23/9/2026 con lo probado ese día. Es el insumo del modo composición y de la pestaña "Publicar".*

## La idea en una frase

La herramienta resuelve lo administrativo de publicar para que quien conoce el contenido esté en el contenido. **Nada sale sin que una persona lo apruebe**, pero aprobar es un clic, no un trámite.

## Dos circuitos distintos

**El reloj.** Contenido ya revisado que sale solo, a fecha fija. Se configura una vez y queda en loop. Hoy: la Frase del día (491 frases validadas, una por día durante un año, programadas en WordPress). No pasa por el chatbot ni por nadie.

**La cola.** Contenido nuevo que alguien crea en el chat (un posteo, un newsletter, cinco reels). Cada pieza recibe canal y fecha, y el sistema la saca cuando toca. **Ponerle fecha es aprobarla.** Hoy la cola no existe todavía (propuesta en Trello); hasta que exista, la pieza se publica a mano con la herramienta en el modo que corresponda.

## Por canal

| Canal | Qué puede hacer la herramienta | Modo de arranque | Quién aprueba y cómo | Qué falta |
|---|---|---|---|---|
| **WordPress** (sitio) | Crear entradas, con imagen y categoría. Programarlas a fecha futura. Subir imágenes a la biblioteca de medios. | **borrador** | Julián, con el botón Publicar de WordPress. Publicar una entrada dispara el newsletter. | Nada técnico. Julián define el formato de cada tipo de pieza. |
| **Newsletter** (WordPress.com) | Es una consecuencia de WordPress: cada entrada publicada se manda a los suscriptores. Se puede excluir una categoría del envío. | (va con WordPress) | El mismo botón Publicar. | **Nunca se probó.** Primera prueba: una publicación real en categoría de prueba, con Julián. Decidir si la Frase del día va por mail o solo al sitio. |
| **Instagram** (@vivir.agradecidos) | Publicar imagen + texto. La imagen tiene que estar en internet (se usa la biblioteca de WordPress). Sin borradores ni programación en la API. | **simulado** | Hoy: Julián sube a mano lo que la herramienta armó. Después de 3-4 piezas sin correcciones: modo real, y la primera con Franco presente. | La cola, para poder programar. Renovar el token cada 60 días (próximo: ~22/11). |
| **YouTube** | Subir videos (privados o públicos). | apagado | — | Sin empezar. Verificar si con la app sin auditar los videos quedan forzados a privado. |
| **WhatsApp** | — | — | — | Descartado en el plan de distribución. |

## El switch

Cada canal tiene un interruptor con cuatro posiciones: `apagado` (no está), `simulado` (arma y muestra, no manda), `borrador` (solo WordPress: crea sin publicar), `real` (publica). Lo cambia Franco en la configuración, sin tocar código. Regla en el código: si no dice exactamente `real`, no se puede publicar. Todo lo que se intenta, simulado o real, queda en un registro con fecha, canal, modo y quién.

## Las imágenes

Toda imagen pasa por la biblioteca de medios de WordPress y de ahí sirve para todos los canales. Cada una queda guardada con título, fecha, pieza y etiquetas de la taxonomía: en unos meses eso es el banco de imágenes, sin haberlo construido.

## Lo que decide el equipo de Contenidos (no la herramienta)

Qué formatos existen y qué partes tiene cada uno (plantillas, Julián). Cómo se ve la Frase del día y si va por mail. Qué pieza es la primera prueba de cada canal. Cuándo Instagram pasa de simulado a real.

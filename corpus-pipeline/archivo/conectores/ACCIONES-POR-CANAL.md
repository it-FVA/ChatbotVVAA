# Qué hace la herramienta, por qué canal, y quién aprueba

*Una carilla. Escrita el 23/9/2026; actualizada el 25/9 con lo construido el 24/9 (publicar desde el chat, Facebook, la cola, YouTube).*

## La idea en una frase

La herramienta resuelve lo administrativo de publicar para que quien conoce el contenido esté en el contenido. **Nada sale sin que una persona lo apruebe**, pero aprobar es un clic, no un trámite.

## Cómo se publica (desde el 24/9)

Todo pasa **dentro del chat**. Se conversa con el bot hasta que la pieza queda; cuando entrega un borrador terminado pregunta "¿lo dejamos así y lo publicamos?". Con un "dale" (o "programalo para el sábado en Facebook") aparece **debajo de su respuesta el recuadro "Publicar esta pieza"**, ya cargado: título, texto sobre la imagen, caption listo para pegar, canal (si se dijo), fecha, y hasta seis imágenes del banco para elegir con un clic. Se ajusta lo que haga falta y se aprieta Enviar. Nadie sale del chat ni copia nada. Lo ven solo los usuarios habilitados (hoy Franco y Julián).

## Dos circuitos distintos

**El reloj.** Contenido ya revisado que sale solo, a fecha fija. Se configura una vez y queda en loop. Hoy: la Frase del día (491 frases validadas, una por día durante un año, programadas en WordPress). No pasa por el chatbot ni por nadie. Espera la decisión de formato de Julián.

**La cola.** Contenido nuevo que alguien crea en el chat. Cada pieza recibe canal y fecha; **ponerle fecha es aprobarla**. Existe desde el 24/9: si el canal no programa solo (Instagram siempre; Facebook mientras no esté en real), la pieza queda `pendiente` y un proceso que corre **cada hora en GitHub Actions** la saca cuando vence, con el modo que tenga el canal en ese momento. En la barra lateral se ven las piezas en cola y se pueden cancelar. WordPress y YouTube programan solos, no pasan por la cola.

## Por canal

| Canal | Qué puede hacer la herramienta | Modo hoy | Quién aprueba y cómo | Qué falta |
|---|---|---|---|---|
| **WordPress** (sitio) | Crear entradas con imagen; programarlas a fecha futura; subir imágenes a la biblioteca de medios. | **borrador** | Julián, con el botón Publicar de WordPress. Publicar una entrada dispara el mail de Jetpack a sus suscriptores. | Nada técnico. Julián define el formato de cada tipo de pieza. |
| **Newsletter** | Jetpack manda un mail por entrada publicada, sin plantilla, solo a los suscriptores del blog. **No sirve para campañas** a las bases de Perfit (~250 c/u). | (va con WordPress) | El mismo botón Publicar. | Decidir con qué se reemplaza Perfit (MailPoet o MailerLite): card en Decisiones, Julián investiga. |
| **Instagram** (@vivir.agradecidos) | Publicar imagen + texto. La imagen tiene que estar en internet (banco = biblioteca de WordPress). La API no programa: **programar = cola**. | **simulado** | Hoy: Julián sube a mano lo que la herramienta armó. Después de 3-4 piezas sin correcciones: modo real, la primera con Franco presente. | Renovar el token cada 60 días (próximo: ~22/11; recordatorio puesto). Al pasar a real, cambiar el switch en Streamlit **y** en GitHub. |
| **Facebook** (página Vivir Agradecidos) | Publicar foto + texto o solo texto. **Programa por API** en modo real (mínimo 10 min). | **simulado** | Mismo criterio que Instagram. | Nada técnico: token de página sin vencimiento, conectado el 24/9. |
| **YouTube** (canal de la Fundación) | Subir videos con título y descripción; programar la publicación en modo real. Modo **privado** = sube como privado y se publica desde YouTube Studio. | **simulado** (código listo, sin autorizar) | Julián, desde YouTube Studio (privado) o con la fecha (real). | La autorización con la cuenta del canal, trabada por la passkey de esa cuenta. Con la app de Google en modo Prueba, los videos subidos por API quedan privados hasta verificar la app. |
| **WhatsApp** | — | — | — | Descartado en el plan de distribución. |

## El switch

Cada canal tiene un interruptor: `apagado` (no está), `simulado` (arma y muestra, no manda), `borrador` (WordPress: crea sin publicar) / `privado` (YouTube: sube sin publicar), `real` (publica). Lo cambia Franco en la configuración, sin tocar código; vive en Streamlit Cloud (la app) y en los secrets de GitHub (la cola): **cambiar uno sin el otro deja los dos circuitos en modos distintos.** Regla en el código: si no dice exactamente `real`, no se puede publicar. Todo lo que se intenta, simulado o real, queda registrado en la base (quién, qué, canal, modo, imagen, fecha, resultado).

## Las imágenes

El banco es la **biblioteca de medios de WordPress**: URL pública (Instagram la exige), una imagen sirve para todos los canales, las etiquetas van en el título. El bot busca ahí con las palabras que propone y muestra hasta seis opciones; se puede cambiar la búsqueda. Julián arma sus carpetas en Drive con etiquetas en el nombre del archivo; un script las sube al banco. Subir un archivo a mano queda como excepción, y lo que se sube también entra al banco.

## Datos fijos

Eventos próximos, lugares, facilitadores, cómo se escriben los nombres: viven en `datos_fijos.md` y el bot los tiene en toda conversación. Los edita quien tenga los datos; no hace falta Franco. (22/12) Desde ahora viven en la planilla «Datos fijos de la Fundación (chatbot)» de la carpeta del proyecto en Drive; `datos_fijos.md` queda de respaldo.

## Lo que decide el equipo de Contenidos (no la herramienta)

Qué formatos existen y qué partes tiene cada uno (plantillas, Julián). Cómo se ve la Frase del día y si va por mail. Con qué se reemplaza Perfit. Qué pieza es la primera prueba de cada canal. Cuándo Instagram y Facebook pasan de simulado a real.

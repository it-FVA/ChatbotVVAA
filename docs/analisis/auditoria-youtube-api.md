# Auditoría de YouTube API Services — respuestas listas para pegar (16/10/2026; verificado contra el formulario el 5/11/2026)

**Verificación 5/11 (formulario leído de nuevo):** NO pide CUIT, número de registro ni firma de un representante con cargo. De la
Fundación solo hacen falta la razón social exacta y el domicilio legal (lo demás lo completa Franco). Lo que SÍ pide y es de Franco:
- Sección 2: «Organization size/type» (desplegable) además de la categoría.
- Sección 4: cuenta demo con usuario y contraseña de acceso completo para que Google pruebe la app (crear un usuario `google-audit`
  en Administración → Usuarios, rol creador), URL de login, y aceptar que Google no queda atado a los términos de la cuenta.
- Sección 5, archivos obligatorios: captura de la política de privacidad; captura de la home con el link a la política y la marca de
  YouTube; los términos y condiciones (captura o PDF). Como subimos video: capturas de la pantalla de subida (Diseñar → YouTube) y,
  obligatorio para subida o herramienta interna, **un script de subida completo o un screencast de punta a punta** mostrando el video
  apareciendo en YouTube; las capturas solas no alcanzan. Como usamos OAuth: capturas de la pantalla de consentimiento, los scopes y
  cómo se revoca el acceso.
- Sección 5, cuota: por proyecto, número de proyecto de Google Cloud, categorías de uso, volumen esperado, y cuota por día con
  justificación, separada para `videos.insert` (y `search.list` si se marcara; no lo usamos).


Formulario: https://support.google.com/youtube/contact/yt_api_form?hl=en
(abrirlo con la cuenta franco@viviragradecidos.org, que es la dueña del proyecto de Google Cloud; es un formulario
largo, siete secciones, y las últimas son declaraciones que tiene que firmar una persona de la Fundación).

**Para qué:** mientras Google no audite el proyecto, todo video que el bot sube por API queda **privado**.
Con la auditoría aprobada, se cambia `PUBLICAR_YOUTUBE` a `real` y los recortes salen públicos directo.
No se pide más cuota: la cuota por defecto (10.000 unidades/día, ~6 subidas diarias) alcanza de sobra.

Lo que yo no sé y tiene que completar Franco está marcado con **[FRANCO]**.

---

## Sección 1 · Request Type
- ☑ Complete a compliance audit to request for additional quota
  (es la opción para una auditoría nueva; en la sección 5 se aclara que no hace falta más cuota).

## Sección 2 · Organization and Contact Information
- ☑ As an organization or on behalf of an organization or registered entity
- Your Full Legal Name: Franco Manochi **[FRANCO: confirmar que es el nombre completo como figura en el documento]**
- Your Organization's Legal Name: `Fundación Juan y María` (razón social ACTUAL, confirmada por Franco el 5/11; CUIT 33-71604174-9, fuente
  W20 Argentina. El nombre anterior era «Fundación Vivir Agradecidos para la Difusión de la Gratitud como una Forma que nos Permita Vivir
  Más Plenamente», que todavía aparece en Dateas. «Vivir Agradecidos» es el nombre de fantasía / la marca.)
- Parent Company Name: *(vacío)*
- Your Organization's Primary Website: `https://viviragradecidos.org`
- Country: Argentina
- Street Address / City / State / Postal Code: `Ciudad de la Paz 1234, Piso 7, Dpto. B` / `Ciudad Autónoma de Buenos Aires` / `Ciudad Autónoma de Buenos Aires` / `1426`
  (domicilio legal: es el que fijan los Términos y condiciones del propio sitio, y coincide con el domicilio registrado en el Registro
  Nacional de Sociedades según W20 Argentina, contrato del 25/11/2014; el CP 1426 sale de esa misma fuente. El domicilio FISCAL es otro:
  Arenales 605, Vicente López, CP 1638; no va acá.)
- CUIT (no lo pide el formulario; por si lo piden por mail): 33-71604174-9
- Category: ☑ Non-Profit Organization
- Primary Contact — Name: **[FRANCO]** · Email: `franco@viviragradecidos.org`
- Technical Contact: ☑ Same as Primary Contact
- Business/Legal Contact: "Same as Primary Contact" (salvo que la Fundación quiera que figure otra persona)

## Sección 3 · Business Model and Google Contacts
- Describe your organization's work as it relates to YouTube:

  > Fundación Vivir Agradecidos is a non-profit organization based in Argentina that shares the teachings of
  > Br. David Steindl-Rast on gratitude. We run the YouTube channel "Vivir Agradecidos"
  > (webviviragradecidos@gmail.com, ~19,500 subscribers, ~750 videos) where we publish our own talks,
  > meditations and interviews. The API client is an internal content tool used only by our three content
  > editors to cut short clips from our own videos and upload them to our own channel.

- Who are your users: ☑ Internal Users
- Business model: ☑ Free service (we do not charge users)
- Do you sell ads on/within YouTube content: ☑ Not applicable
- Google contacts / written approval: ☑ No, we have not received approval (no tenemos contacto en Google)

## Sección 4 · API Client Overview and Access Information
- API Client name: `Chatbot Vivir Agradecidos`
- Google Cloud project: `n8n1` · Project number: `975482475680` · Project ID: `n8n1-464819`
- OAuth client ID: `975482475680-jgag5fl31nh3sq55704mbolgbbdm4pev.apps.googleusercontent.com`
- Type of client: internal web application (React, en Vercel) + API (Render) + scheduled job (GitHub Actions). Not distributed to the public.
- URL of the client: `https://chatbot-vvaa.vercel.app` (requiere usuario y contraseña o login con Google del dominio; solo el equipo de la Fundación). (5/11: la app de Streamlit se dio de baja el 2/11.)
- Privacy policy: `https://viviragradecidos.org/politica-de-privacidad/politica-de-privacidad-youtube/` (5/11: página publicada por la API de WordPress, hija de la política general, con la sección «Uso de los servicios de la API de YouTube» que exige III.A.2: aviso de uso de la API, link a la Política de Google, cómo revocar. La política general es una página de Elementor y no se pudo tocar por API: **Julián o Franco le agregan un link a esta página hija** desde el editor de Elementor. La línea en Términos y condiciones sí quedó agregada por API el 5/11.)
- Terms of service: `https://viviragradecidos.org/terminos-y-condiciones/`
- Access for the audit team: la app es interna con login. Si piden acceso de prueba, crear un usuario `google-audit`
  desde Administración → Usuarios (rol creador) y darles la contraseña por el formulario. **[FRANCO: decidir]**
- API Services used: YouTube Data API v3 — `videos.insert` (subir un clip al canal propio), `channels.list`
  (`mine=true`, para confirmar el canal conectado). Nada más.
- Scopes: `https://www.googleapis.com/auth/youtube.upload`, `https://www.googleapis.com/auth/youtube.readonly`
- Number of users: 3 (los editores de contenido de la Fundación). Number of channels: 1 (el propio).

## Sección 5 · Use Cases and Quota Extension Details
- Describe each use case:

  > Use case 1 — Upload clips to our own channel. Our editors search our own transcribed talks in an internal
  > chatbot, pick an exact passage, and the tool cuts that passage from the original video file (which we own
  > and keep in our Google Drive) and uploads the resulting clip to our own YouTube channel with
  > videos.insert, with a title and description written by the editor. Every upload is reviewed and approved
  > by an editor before it is sent; nothing is uploaded automatically without a human decision.
  >
  > Use case 2 — Read our own channel info. channels.list with mine=true is called once per upload to confirm
  > the connected channel. We do not read, store, display or analyze any data about other channels, videos
  > or users. We do not display YouTube content inside the tool; the tool only produces our own clips.

- Quota requested: **no additional quota** — el default de 10.000 unidades/día alcanza (cada subida cuesta
  ~1.600 unidades; hacemos como mucho unas pocas por día). Si el formulario obliga a poner un número, poner `10000`
  y aclarar en el texto que es la cuota actual.
- Expected daily calls: 1–10 uploads per day at most; typically fewer than 5.

## Sección 6 · Additional Evidence and Documentation
Piden capturas o un video corto que muestre el uso de la API dentro del producto. Material disponible:
- Captura de la tarjeta del chat con el botón "📣 Publicar el vertical" y el formulario con el video cargado
  (canal YouTube seleccionado). **[FRANCO: sacar las capturas desde chatbot-vvaa.vercel.app (Diseñar → YouTube, paso 2 con el video elegido), o pedírmelas]**
- Captura de YouTube Studio con el video de prueba subido por API (id 3VkrwhKvToQ, "PRUEBA bot…", privado).
- Si piden un video demo: grabar la pantalla pidiendo un recorte, mandándolo a YouTube y viéndolo aparecer en Studio
  (2 minutos).

## Sección 7 · Attestations and Submission
Declaraciones de cumplimiento de las YouTube API Services Terms of Service y Developer Policies. Las firma Franco
(o quien represente a la Fundación). Todas aplican: no almacenamos datos de usuarios de YouTube, no mostramos
contenido de terceros, no vendemos publicidad sobre contenido de YouTube, respetamos la marca.

---

Plazo típico de respuesta de Google: 1 a 2 semanas; a veces piden más información por mail a la dirección de contacto.
Cuando llegue la aprobación: poner `PUBLICAR_YOUTUBE = "real"` en local, Render y GitHub (secret). Sin cambios de código.


---
## Checklist para mandar el formulario (estado al 5/11, 03:00)

| # | Qué | Estado | Quién |
|---|---|---|---|
| 1 | Datos legales (razón social Fundación Juan y María, domicilio Ciudad de la Paz 1234 7º B CABA 1426, contacto Franco) | listo | — |
| 2 | Página de política con la sección de la API de YouTube publicada: https://viviragradecidos.org/politica-de-privacidad/politica-de-privacidad-youtube/ | listo (por API, 5/11) | — |
| 3 | Línea en Términos y condiciones que remite a los Términos de YouTube | listo (por API, 5/11) | — |
| 4 | Link desde la política general (página de Elementor) a la página hija de YouTube | listo (5/11 9:30, por la API JS de Elementor desde el Chrome de admin; la general ya tiene la sección «Uso de los servicios de la API de YouTube» con los tres links) | — |
| 5 | Lo mismo en el WordPress de testing/staging (staging-3803-viviragradecidosdotorg.wpcomstaging.com) | listo (5/11 9:25, por API con las mismas credenciales: página hija 65912 + línea en términos; la sección de Elementor en la política general de staging NO se copió, queda para cuando se sincronice desde producción) | — |
| 6 | Links legales en la app (login y Diseñar → YouTube) | listo, en producción (commit 9566de5) | — |
| 7 | Capturas: política con la sección de la API, Diseñar → YouTube con los links, términos | listas en `analisis/auditoria-youtube/` (01, 02, 03) | — |
| 8 | Captura de la pantalla de consentimiento de Google (OAuth), de los scopes y de cómo se revoca | listo: Franco aceptó el consentimiento (2FA) y se adjuntó la captura de la app vinculada en la cuenta de Google con sus permisos (04). El script guardó un token nuevo en el secrets local; el de Render y GitHub sigue válido | Franco: `python autorizar_youtube.py` en ChatbotVVAA imprime el link; abrirlo con la cuenta del canal (webviviragradecidos@gmail.com), sacar la captura de la pantalla de permisos ANTES de aceptar (y una de Google → Seguridad → Accesos de terceros → la app). Armar el link a mano no sirve: da redirect_uri_mismatch, el script usa el puerto 8767 con su servidor local |
| 9 | Usuario de prueba para Google (`google-audit`, rol creador) | listo (Franco, 5/11) | — |
| 10 | Screencast o script de subida | listo: se adjuntó el script de subida (extracto de `publicar.py`) en PDF, más diagramas de arquitectura y flujo | — |
| 11 | Completar y enviar el formulario con la cuenta franco@ | **ENVIADO el 5/11** (la sesión lo completó con siete adjuntos; Franco cargó el usuario demo, las declaraciones y envió). Esperar 1 a 2 semanas; si piden screencast, grabar 2 min | — |
| 12 | Acuse de Google | **recibido el 6/11, 7:52** desde youtube-disputes+…@google.com: «We are already in the process of reviewing your request», vieron Project Key y Attachments; si necesitan algo más, lo piden por el mismo hilo. Responder solo si piden algo; el hilo es el canal | Franco (mirar el mail) |

**Cuando llegue la aprobación:** `PUBLICAR_YOUTUBE=real` en Render y en los secrets de GitHub Actions (cola), probar una subida privada desde Diseñar → YouTube, y después pasar los videos subidos por API a públicos desde YouTube Studio si corresponde.
| 13 | Cierre de Google | **12/11, 4:26**: «videos uploaded via the API are not automatically marked as private… We are closing this request». No hace falta nada más: la API respeta la privacidad pedida (probado el 12/11, «unlisted» devuelto). Canal a `real` en Render y GitHub | — |

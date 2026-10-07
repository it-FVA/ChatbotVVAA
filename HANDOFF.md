# HANDOFF — actualizado al 5/10/2026

*De un Claude al siguiente. Este documento dice **qué se hizo, qué está verificado y qué no**.*

> **Actualizado al cierre de la sesión.** Las secciones marcadas ~~así~~ quedaron resueltas durante el día; se dejan por trazabilidad. **Leer primero el bloque "Estado al cierre" de abajo, después `ESTADO.md`, `FOCO.md` y `ARQUITECTURA-BUSCADOR.md`.**

---

## Estado al cierre (24/9, tarde) — leer esto primero

**Lo que cambió el 24/9** (detalle en `ESTADO.md` §12 pre-d; plugins en `analisis/plugins-*.md`):

- **Reunión Franco–Julián** (transcript Granola, resumido en ESTADO §12 pre-d). Tres cosas dichas en la reunión no eran ciertas a la mañana y se arreglaron a la tarde: la pestaña Publicar, Facebook, y la licencia de Elementor Pro.
- **Pestaña "Publicar" en `ChatbotVVAA`, en vivo.** `publicar_ui.py` (pantalla), `publicar.py` (copia del módulo de conectores + Facebook + hook `REGISTRAR_EXTRA`), `db.py` (`registrar_publicacion`, `listar_publicaciones` → tabla `publicaciones` en Supabase), `app.py` (radio "Vista" en el sidebar, `PUBLICAR_USUARIOS`, botón "Llevar a Publicar" bajo cada respuesta → `st.session_state.pub_prefill`). Probada con `AppTest`, en local y en la nube. **Secrets de Streamlit Cloud = copia del `secrets.toml` local**, que se reescribió en TOML válido (antes tenía líneas formato env y duplicados); Franco lo pega a mano en Settings → Secrets y hace Reboot. Sesión de Streamlit es por pestaña del navegador: para probar la app en la nube con Claude in Chrome, Franco tiene que loguearse en la pestaña que maneja Claude.
- **Facebook conectado (modo simulado).** App de Meta "Vivir Agradecidos" (1365474177851120), la misma de Instagram y WhatsApp. Faltaban los permisos en el caso de uso "Administrar páginas": se agregaron `pages_manage_posts` y `pages_read_engagement` desde developers.facebook.com → Casos de uso → Personalizar. Token: Explorador de la API Graph → "Obtener token de acceso a la página" (popup de Facebook que aprueba Franco, solo la página Vivir Agradecidos) → Depurador → "Ampliar" (60 días) → `GET /me/accounts?fields=id,name,access_token` con ese token → token de página con `expires_at: 0`. Página ID `267335090073960`. Claves `META_FB_PAGE_ID` / `META_FB_PAGE_TOKEN` en `clave.env`, secrets local y Cloud (Franco las pegó; verificadas: mismo largo, sin comillas de más). **El sandbox de Claude no llega a graph.facebook.com** (403 del proxy): las llamadas reales se prueban desde PowerShell de Franco o desde el navegador. Cambios de Facebook en `publicar.py`/`publicar_ui.py` **pendientes de commit** al cierre (comandos dados).
- **Staging del sitio (WordPress.com Business):** purga de plugins 68 → 31 hecha el 23/9 con acta (`analisis/plugins-registro-de-bajas-2026-09-23.md` + PDF) y explicación de los 31 que quedan; producción solo con Cleverwise y amr desactivados. Performance base 73/100. Jetpack Scan marca MEC con amenaza; el "corregir" borra el plugin → espera a Julián. **Elementor Pro activado en el staging** (cuenta administracion@, Advanced, vence abr 2027), producción intacta.
- **Páginas del sitio:** 207 páginas; 24 en el menú, ~181 huérfanas, 9 con visitas en 2026 (Jetpack Stats). Sheet "Páginas del sitio — revisión" (`1njTozjHgEmMXeVt-5j_ISSCfhTbcR6EXXWPB7OitpXY`) para que Julián decida. Se hizo pasando el CSV por una tabla temporal de Supabase (ya borrada) porque el output del navegador bloqueaba slugs largos.
- **Trello:** pestaña Publicar → Hecho; card de Conectores con estado de los tres canales y cómo renovar tokens; card de licencia en Hecho; card de 181 páginas con el Sheet. Reunión semanal: lunes 10:30.
- **Cierre del 24/9 (noche):** todo lo anterior hecho (push de los dos repos, Facebook responde con 663.687 seguidores, borradores de prueba en la papelera, mensaje a Juli enviado). Recordatorio programado en la app de Claude para el 15/11: renovar token de Instagram. **Vigilancia:** Pato sin cambios en Sheets desde el 23/9 (3 conversaciones de búsqueda en el bot). **Julián hizo su primera pieza real** (conv. "Primavera entre aromas y vendavales", 24/9 13:00, 14 mensajes: carrusel del evento "La espiral de la vida" 15/11) y corrigió al bot en el chat cuando parafraseó su artículo como si fuera textual. De ahí salieron dos cambios en `ChatbotVVAA` (**pendientes de commit**): `datos_fijos.md` + `nucleo.datos_fijos()` (bloque "DATOS FIJOS" sumado al system message, relectura cada 10 min, opcional `DATOS_FIJOS_URL` a un Sheet publicado) y la regla "TEXTO QUE LA PERSONA TE PEGA" (si adapta, lo dice). `system_msg()` ahora devuelve base (V1 o V2, intactos) + regla + datos fijos. Card "Datos fijos" en En progreso; falta que Julián diga dónde prefiere editarlos y complete el link de inscripción. (Commit hecho: `9b92028`.)
- **Última hora del 24/9:** subida de imagen por archivo probada en la nube (funciona; imagen de prueba borrada de la biblioteca). **Franco corrigió el rumbo de la UX:** publicar tiene que pasar *dentro* del chat, no en otra pantalla, y el bot tiene que proponerlo cuando la pieza está sólida. **Hecho esa misma noche y probado con el modelo real:** herramienta `proponer_publicacion` en `nucleo.TOOLS` (el bot la llama solo con el ok de la persona; regla `_REGLA_PUBLICAR` en el system message: entrega el borrador terminado y pregunta "¿lo dejamos así y lo publicamos?"); `responder_con_pieza()` devuelve 4 valores (texto, mats, query, pieza) y `responder()` queda compatible con 3; `publicar_ui.formulario()` es el único formulario, `recuadro()` lo dibuja bajo el mensaje del bot (expander abierto en el último), precargado con título, `texto_imagen` (lo que va sobre la foto), caption en texto plano (`_texto_plano` limpia markdown/links como red), canal solo si se dijo (radio sin selección + botón deshabilitado hasta elegir), fecha/hora, y hasta 6 imágenes de `publicar.buscar_imagenes_banco()` (= biblioteca de medios de WP, con caché por recuadro en `banco_cache`). `db.normalizar` conserva `pieza`. Sidebar sin pestaña Publicar; la pantalla suelta solo con `?vista=publicar`. Primer intento con un extractor por atrás (`proponer_pieza`) se descartó: saltaba en respuestas que no eran piezas. **El sandbox de Claude no llega a OpenAI ni a WordPress: las pruebas reales las corre Franco en local; en el sandbox solo `AppTest` con mocks.** Ojo: `git status` desde el sandbox deja `index.lock` en el repo. **Más tarde esa misma noche (24/9):** (1) **Cola hecha y probada:** migración `cola_publicaciones` (`procesado_en`, `intentos`, índice parcial); `db.encolar_publicacion / listar_pendientes / actualizar_publicacion / cancelar_publicacion`; en `publicar_ui._enviar`, si hay fecha y `_va_a_la_cola(canal, modo)` (Instagram siempre; Facebook si no es real), la pieza queda `pendiente` con fecha `+ZONA_HORARIA` (-03:00) y no se manda; sidebar `piezas_en_cola_sidebar` con Cancelar; `ChatbotVVAA/procesar_cola.py` (lee secrets.toml o clave.env fuera de Actions; `--simular`) y `.github/workflows/cola.yml` cada hora al minuto 5 con secrets del repo (**Franco tiene que cargarlos en GitHub**; lista en la card). Prueba real: pieza pendiente → `simulada`. (2) **YouTube casi:** Google Cloud armado con Claude in Chrome y la cuenta del canal `webviviragradecidos@gmail.com` (proyecto `vivir-agradecidos-publicacion`, API habilitada, consentimiento Prueba, usuario de prueba, cliente OAuth escritorio → `fva-transcripcion/client_secret_youtube.json`, gitignored junto a `youtube_token.json`); `publicar_youtube()` con modos apagado/simulado/privado/real (subida reanudable con urllib, refresh del token sin librerías de Google; `YOUTUBE_TOKEN_JSON` en secrets o archivo); cuarto canal en `publicar_ui` y en la herramienta del bot; `conectores/probar_youtube.py` para autorizar una vez (usa google-auth-oauthlib, ya instalado en la máquina de Franco). **Bloqueado en la autorización:** Google exige la passkey de esa cuenta (en el teléfono de quien la administra) y bloqueó temporalmente los otros métodos tras varios intentos. Salida en la card de Conectores. `PUBLICAR_YOUTUBE=simulado` agregado a clave.env y secrets.toml local (no a Cloud todavía). (3) **Cierre 25/9 00:15 ART:** push de ChatbotVVAA hecho (el primer intento del commit de la cola no entró por `index.lock`; se repitió). Franco cargó los 12 secrets en GitHub; corrida manual #1 del workflow en verde (los modos salen como `***` porque GitHub tapa valores de secrets: si estuvieran mal se vería `apagado` sin tapar; "pendientes vencidas: 0" = Supabase ok). Cola en Hecho. **Trello, asignación real de miembros:** la herramienta MCP no asigna miembros (solo crea/mueve/etiqueta); se hace por Claude in Chrome con la sesión de Trello: abrir la card → botón "Members" (un solo clic; el segundo la cierra) → `find "Add Julián"` → clic → Escape. Julián (`julian295`) quedó asignado a sus 7 cards abiertas. Franco entró al tablero como `francomanochi` (`ari:cloud:trello::user/69a8674d72afa07f606e0e09`); el admin `viviragradecidos` es la cuenta de la Fundación, no Franco.

**25/9 (día):** Trello con miembros reales (Franco 22 cards, Pato 6, Julián 7; rutina por Chrome con JS: botón "Members" o "Add members to card" → botón con aria-label "Add <nombre>"). Vigilancia diaria creada en el scheduler de la app (`vigilancia-fva-diaria`, 11:05, lee Supabase + Drive y resume Pato/Julián). `ACCIONES-POR-CANAL.md` reescrito con los 4 canales, la cola y el switch en dos lugares. **Corpus 25.830** (+31 es, +27 en): "Reflexiones sobre la Dignidad Humana" (Br. David, 2019), subido por Pato al 📥; originales en `libros/originales/`, txt en `libros/`; el `.npy` pasó los 50 MB (límite duro de GitHub 100 MB: mover fuera de git antes de ~50.000 fragmentos). **Pato subió también "Despertar lo humano" (28 docx, programa de 9 encuentros de abril 2025 para el bot en GPT): NO va al corpus** — trae citas atribuidas a Br. David que no están en ninguna fuente (ej. "Todo comienza cuando me detengo de verdad"); carpeta renombrada en Drive como referencia, contrato marcado para borrar (Pato es dueño: Franco no puede mover ni borrar); Franco le pregunta a Pato si se generó con IA. **Cola puntual:** el cron de GitHub corrió cada ~6 h, así que Franco creó cuenta en cron-job.org y un token fine-grained (Actions RW, solo ChatbotVVAA); el cronjob "Cola de publicacion FVA" hace POST a `/dispatches` cada 15 min (armado por Claude en el Chrome de it@; el token lo pegó Franco); test run 204, corrida #5 en Actions. Parte del token quedó visible en una captura del chat: regenerarlo cuando se pueda. YouTube: Google bloquea acciones sensibles 7 días sin verificar → reintentar 1/10 (due en la card). Cron de GitHub subido a `*/15`.

**25/9 (tarde), tres cards de Técnica que no dependían de nadie:** (1) **Un solo system message:** `nucleo.py` quedó con el unificado (ex V2) + reglas comunes; V1 e interruptor borrados de `nucleo.py`, `app.py`, `secrets.toml` local; `ARQUITECTURA-BUSCADOR.md` al día. **Hallazgo: el secrets.toml pegado en Cloud el 24/9 tenía `SYSTEM_MSG_V2="0"` → producción corría el V1 hasta este cambio.** Falta `comparar_busqueda.py` (Franco) y borrar la línea en Cloud. (2) **`conectores/subir_banco.py`:** sube la carpeta de Julián (subcarpetas + etiquetas en el nombre) a la biblioteca de WP con título = etiquetas; registro `conectores/banco_subidas.json` (gitignored); probado en seco. (3) **Duplicados del corpus:** medidos por contención de 6-gramas (los duplicados tienen distinto corte; el hash exacto no los ve): 74 pares ≥50 %; aplicados los ≥85 % → **28 docs, 173 fragmentos fuera; 25.830 → 25.657**, npy alineado, backups `corpus/*.backup-2026-09-25-*`, acta `analisis/duplicados-sacados-2026-09-25.md` con los 46 pares de 50-85 % sin tocar. Dos docs de Gawel heredaron autor. Copiado a `ChatbotVVAA`. **Falta `banco_de_pruebas.py` (Franco, OpenAI) antes del push.** Script de detección con contención: está inline en el transcript del 25/9; conviene volcarlo a `sacar_duplicados.py` si se repite.

**26/9:** push de duplicados + system message único (`2795b67`); banco bm25 sin cambio entre corpus; Trello: cards de system message y duplicados en Hecho; taxonomía mecánica hecha en el Sheet por Chrome (F067/F068 duplicados → F112/F113; "Orientacion"→"Orientación" ×26; "Detenerse"→"Detenernos" solo en Obra F86 — ojo: "Detenerse" es también el subtema de los tres pasos, un reemplazo global lo pisó y se deshizo con Ctrl+Z). **La vigilancia diaria corrió por primera vez** (Franco apretó Run now; las sesiones se listan con `session_info` y se leen con `read_transcript`, así se recuperan sus hallazgos). **Hallazgo clave:** `nucleo.contexto()` mandaba al modelo solo `texto[:280]` de cada fragmento (los fragmentos tienen ~950): el bot no podía citar lo que no veía ("el pasaje aparece recortado", consulta de Pato sobre Dignidad Humana). Ahora manda el fragmento entero, perilla `CONTEXTO_CHARS` (default 1200) en `app.py`/secrets. Fragmento de firma de Dignidad Humana fuera → **corpus 25.656**. Pendiente de push al cierre (comandos dados). Otras alertas de la vigilancia: el bot afirmó que el 15/11 es "posterior a la primavera" (falso; conocimiento general fuera del material); paráfrasis sin aviso en la conv. de Julián del 24/9 (anterior a la regla). `SYSTEM_MSG_V2` borrado también de los secrets de Cloud por Franco.

**28/9 (lunes, reunión semanal Franco+Pato+Julián, 97 min, Fathom):** resumen en la card 📅 de Trello. **Código:** `nucleo.py` suma a `_REGLA_TEXTO_PROPIO` dos bloques: "LO QUE ES TUYO SE MARCA EN EL MOMENTO" (reflexiones/prácticas propias etiquetadas en el mismo mensaje; salió de dos conversaciones de Julián del 28/9 donde el bot puso un párrafo propio debajo de una cita) y "LO QUE NO HACÉS" (no pedir subir imágenes al chat, no tutoriales de Canva/diseño, carrusel = placas numeradas como texto, se publica una imagen). System message 13.564 chars. **Base:** tabla `publicaciones` (no `cola_publicaciones`): los 3 intentos de Facebook de Julián quedaron `simulado` porque `PUBLICAR_FACEBOOK` sigue en simulado en Cloud → **pendiente de Franco: ponerlo en `real` para la prueba de mañana** (card nueva en En progreso). **Trello:** cards nuevas Facebook real, texto sobre imagen (Pillow, Canva no entra), decisión carruseles, decisión cuenta YouTube en Gmail personal; fecha 13/10 en las 3 de Pato; card de taxonomía con columnas por pestaña (Facetas col. I; Sugerencias col. E; Revisar col. D; Distinciones ✅ hecha por Pato). **YouTube:** cuenta destrabada en la reunión (Julián borró las 3 passkeys, Franco entró con SMS y configuró autenticador); falta `python conectores\probar_youtube.py` y cargar `YOUTUBE_TOKEN_JSON` en secrets. **Vigilancia de conversaciones nuevas (26/9 17:00 → 28/9):** Julián ×2 (carrusel Ecos 45 msjs; posteo IG "Luz en la oscuridad"), Pato ×1 ("Desarraigo", bien citado: Mirar p.9 + Echar raíces). Push hecho (`e3f57d7`, `c7eeddc`). **Tarde del 28/9:** Facebook en `real` en local y Cloud; YouTube autorizado (`probar_youtube.py` ok: canal Vivir Agradecidos, 748 videos), token en `YOUTUBE_TOKEN_JSON` local y Cloud, `PUBLICAR_YOUTUBE` sigue `simulado`. **Vigilancia diaria deshabilitada** a pedido de Franco: las revisiones se piden a mano ("revisá conversaciones y Drive"). Beto mandó "Una corriente sin orillas" (texto para Br. David sobre redes): guardado en Drive/Documentos como Google Doc y en `analisis/` (.docx + .txt); card en backlog de Contenidos; su criterio de piezas ya está en el system message desde el 24/9, lo que puede cambiar son las respuestas de Br. David a sus 4 preguntas. **Texto sobre imagen:** `ChatbotVVAA/imagen.py` con `componer_imagen(foto, texto, firma, formato)` (Pillow; recorte cover, velo degradado, tamaño de letra automático hasta 9 líneas, firma en cursiva; formatos cuadrado/vertical/historia), fuentes Lora + Lato en `ChatbotVVAA/fuentes/` (OFL), `pillow` en requirements. Probado con foto sintética (muestras en Downloads). **Enganchado al recuadro esa misma noche** (`publicar_ui.py`): si el canal es Instagram/Facebook, hay imagen elegida y "texto sobre la imagen", aparece el bloque "Con la frase encima" con Firma (default "— Br. David"; el bot ahora pasa `firma` en `proponer_publicacion`), Formato (cuadrado/vertical/historia) y "Publicar así" (tildado). `_componer()` cachea por contenido en `session_state`; `_sin_firma_repetida()` evita duplicar la firma si el bot ya la puso en el texto. Al enviar, `_enviar(..., compuesta=)` sube el JPG compuesto a la biblioteca de WP (`subir_imagen_wordpress`, etiqueta `pieza-compuesta`; requiere WP en borrador/real) y esa URL es la que va a IG/FB o a la cola; si la subida falla, avisa y publica la foto sola. Probado con AppTest (formulario) y con mocks (`_enviar`). **No probado con la app real ni con fotos de WordPress** (el sandbox no llega): primera prueba real la hace Julián/Franco en Cloud. **Sheet Distinciones:** fila "Pobreza voluntaria" borrada, "propólsitos" corregido, renumerado 1–22.

**Distinciones vivas (28/9, último de la noche):** Franco preguntó si lo de Pato se había tomado como feedback y faltaba esto: la pestaña Distinciones (22 pares con síntesis, terminada por Pato) no llegaba al bot, que tenía 7 escritas a mano. Ahora `nucleo.distinciones()` lee `DISTINCIONES_URL` (pestaña publicada como CSV; columnas por nombre: Concepto, Se distingue de, Síntesis…, Estado; saltea "Descartar"), caché 10 min, y `_bloque_distinciones()` se inyecta en `{DISTINCIONES}` del system message; sin URL quedan las 7 de respaldo (`_DISTINCIONES_RESPALDO`). Perilla en `app.py`, clave vacía en secrets local. **Franco: publicar la pestaña (Archivo → Compartir → Publicar en la web → Distinciones, CSV) y pegar el link en secrets local y Cloud.** Regla para las revisiones a mano: mirar no solo qué preguntó cada uno sino qué terminó en los Sheets y todavía no está en el bot.

**Secrets normalizados (28/9, cierre):** comparados local vs Cloud por nombre y, para las de configuración, por valor (13 idénticas; `SUPABASE_KEY` misma huella; `[usuarios]` los mismos 6). Cargado en Cloud con Claude in Chrome (JS sobre el editor, insertando antes de `[usuarios]`): `DISTINCIONES_URL`, `PUBLICAR_YOUTUBE = "simulado"`; Franco pegó `YOUTUBE_TOKEN_JSON`. Regla: las claves sueltas van antes de cualquier `[sección]`. Ahora local y Cloud tienen las mismas 23 claves.

**29/9:** **Primer posteo real en Facebook desde el chat** (Julián, 12:10 ART, "Acompañar en la oscuridad", foto del banco + frase encima; id 267335090073960_1104630501959583). Julián no lo veía en la grilla de la página pero sí en Fotos: demora de Facebook, a las horas apareció. **Bug de zona horaria:** programar para las 12:50 daba "Facebook exige 10 minutos de anticipación" porque la fecha del recuadro viaja sin zona y Cloud está en UTC → `publicar._fecha_local()` / `_ahora_local()` (asumen -03:00) en Facebook, WordPress y YouTube; `publicar_ui._con_zona()` para que el registro en la base guarde la fecha con -03:00 (las de hoy quedaron como "+00", son 2 filas de intentos fallidos). **Copias duplicadas:** cada intento subía la compuesta de nuevo a WP (ids 65913–65915, iguales); ahora caché md5→url en `session_state["compuesta_subidas"]`. Pedido de Julián: **logo sobre la imagen** con versiones por fondo (anotado en la card de texto sobre imagen; propuesta `fuentes/logos/` + selector en el recuadro). Julián confirmó que la frase encima "ayer no aparecía, hoy sí".

**Revisión 29/9 (a mano):** Pato: 2 conversaciones (34 msjs) pidiendo conceptos relacionados faceta por faceta, sin errores del bot (usó las distinciones nuevas con cita); en el Sheet, Conceptos relacionados F001–F007 completas (al menos; Drive solo muestra las primeras filas), Sugerencias y Revisar vacías. Observación anotada en su card: carga frases largas (8 por faceta) en vez de 2-3 términos cortos; sirve igual, charlarlo el lunes. Julián: posteo real en Facebook (ver arriba). Chrome no estaba conectado al final; la cuenta por columna completa se hace con `fetch` del export CSV desde la sesión de Chrome o con `download_file_content` (xlsx, 445k chars: procesar por script, no leer).

**Revisión 5/10 (a mano, primera desde Claude Code; Cowork dejó de estar disponible el 5/10 y las conversaciones viejas quedaron extraídas en texto en la carpeta de caché de la app, `migracion/`):** cubre 1/10 mediodía → 5/10. **Conversaciones:** Pato ×2 el viernes 3/10 (38 msjs, 19 preguntas "qué conceptos de Br. David se relacionan con…": responsabilidad, integridad, arraigo, Misterio en 4 variantes, corazón, Sí Mismo, ego, Dios como gran Tú, obediencia, religión/religiosidad, oración, paz, sentido, ocio, silencio, vocación). Sin errores de atribución; marca "Lectura mía / Síntesis mía, no cita textual" cuando interpreta. **Señal para el buscador:** en las preguntas abstractas el bot recicla siempre los mismos 4-5 fragmentos (*Responder* pág. 56 y "El monje en nosotros 3" aparecen en casi todas las respuestas de la primera conversación): poca diversidad de recuperación cuando la consulta es un concepto y no una frase. Beto ×1 el 2/10: retomó su conversación del 3/9 y preguntó qué es "The System" para Br. David; primero preguntó a secas "qué significa the system" y el bot respondió como traductor genérico (pidió contexto) en vez de asumir el marco Br. David; al reformular, respondió bien (*Orientación* pág. 48 + *You Are Here* pág. 34). **Piezas:** ninguna desde el posteo real del 29/9; Julián no volvió a probar programar en Facebook (sigue pendiente validar el fix de zona horaria). **Sheet Taxonomía — MAESTRO (modificado 3/10 11:47 ART, mientras Pato chateaba con el bot):** Conceptos relacionados pasó de 7 a **44 de 111 facetas** (F001–F011 y salteadas hasta F108), 334 términos, promedio 2,8 palabras: Pato ya está cargando términos cortos (lo que se le iba a pedir el lunes). Seis "Notas del panel" nuevas (F063, F064, F067, F068, F081, F089: dos marcan facetas repetidas). Sugerencias y Revisar siguen sin decisión. **Lo que está en el Sheet y no en el bot:** `nucleo.py` no lee la columna Conceptos relacionados (la "mitad (b)" de distinciones, traducir la consulta al vocabulario de Br. David, estaba esperando justamente esta columna). Con 40 % cargado conviene empezar a diseñarlo; con 111 habría que tenerlo listo. Método para contar por columna: `download_file_content` del Sheet como xlsx + openpyxl (funciona sin Chrome; el JSON hay que copiarlo a una ruta corta antes de abrirlo en Python por el límite de 260 caracteres de Windows).

**5/10 (lunes, reunión semanal Franco+Pato+Julián, 28 min, Fathom: https://fathom.video/share/uqtHXGTTVsAqJDxUbAUSzZgkFx_xdzxc):** (1) **El posteo real de Facebook del 29/9 solo lo ve Franco** en el muro de la página; Julián y Pato lo ven únicamente en Fotos. **Diagnóstico (5/10, tarde):** la Graph API dice que el post está `is_published: true`, `is_hidden: false`, privacidad `EVERYONE`, `status_type: added_photos`; pero abierto sin sesión (navegador de Claude) el permalink `facebook.com/1110151164740850/posts/1104630501959583` da "Este contenido no está disponible", mientras el reel que Julián subió a mano el 1/10 sí se ve deslogueado. Es el comportamiento de una **app de Meta en modo Desarrollo**: lo que publica una app en desarrollo solo lo ven las personas con rol en la app (Franco es admin). **Arreglo:** developers.facebook.com → app "Vivir Agradecidos" (1365474177851120) → interruptor de **Modo de la app a Live/Activo** (pide URL de política de privacidad y categoría; no pide App Review mientras la usen solo personas con rol en la app). Después, el post del 29/9 debería aparecer para todos sin republicar; si no, se republica. **Hacerlo antes de habilitar Instagram real**, que tendría el mismo problema. Token de página verificado: válido, sin vencimiento, scopes `pages_manage_posts` + `pages_read_engagement`. (2) **Instagram real:** Julián prueba esta semana una frase + imagen. Pasos de Franco, en orden: app en Live (punto 1) → `PUBLICAR_INSTAGRAM = "real"` en secrets local, en Streamlit Cloud (Settings → Secrets) y en los secrets del repo de GitHub (lo usa la cola `cola.yml`). El código no cambia. (3) **Banco de imágenes:** Julián lo arma en Drive en tres carpetas por formato (FB cuadrado, IG post, Stories) con las medidas y las etiquetas en el nombre (`1080x1080_mano_flor_naturaleza`) y subcarpetas por categoría ("Brother David"). `conectores/subir_banco.py` ahora deduce el **formato** (cuadrado / vertical / historia) de las medidas o de la carpeta y lo suma como etiqueta; `publicar_ui._banco()` busca primero las imágenes del formato que corresponde (selector "Formato" si ya se eligió; si no, Facebook→cuadrado, Instagram→vertical) y cae a la búsqueda normal si no hay (push `ChatbotVVAA` ef5c41c, probado con mocks; sin probar contra WP real). **El "repositorio oculto" no es oculto todavía:** cada imagen de la biblioteca tiene una página pública de adjunto (ej. `viviragradecidos.org/pieza-2026-09-29-acompac3b1ar-en-la-oscuridad-2/` responde 200). Para que solo se llegue por el link directo del archivo: desactivar las páginas de adjuntos, en WordPress.com Business por SSH/WP-CLI `wp option update wp_attachment_pages_enabled 0` (WordPress 6.4+), o un plugin de redirección de adjuntos; conviene hacerlo en producción antes de subir el banco. (4) **Pato dijo "los conceptos relacionados los terminé"** y marcó su card como completa el 4/10, pero la columna tiene 44 de 111; probablemente considera terminado lo pedido (la card decía "al menos temas 1 y 3"). Aclarar con él qué cubre y si sigue con el resto; ahora pasa a autores (~700 artículos sin autor, muchos son reflexiones de la Fundación sobre citas ajenas: los va a marcar como "Vivir Agradecidos" y sugiere que pesen menos) y después al set dorado. Propone **dos grandes temas nuevos** para la taxonomía: *arraigo/desarraigo* y *el cuidado del mundo* (ya se lo comentó a Beto; decide Beto). **Ranking de autores** para el buscador (Br. David > facilitadores > Fundación) lo define el equipo; es insumo de la card T5 "Procedencia: peso en el ranking". (5) **Julián:** la newsletter le comió la semana pasada; esta semana sigue con el banco y arranca las "landings fantasmas" (clasifica: borrar / backup / decisión de Beto o Lizzie). Caso de uso: con el bot encontró artículos de Fabi Fondevila sobre ciclos y renovación y de ahí salió el guion de un reel para "La espiral de la vida" (15/11). (6) Reunión queda semanal de 30 min hasta "estado estacionario"; después quincenal. (7) **Trello (5/10, tarde):** cargado por Claude in Chrome con la sesión de Franco (la API de Trello sigue bloqueada por el modo automático): comentarios del 5/10 en las cards de Pato (taxonomía y autores), Facebook, Circuito seguro y Banco; card 📅 renombrada a "Próxima: lunes 12/10" con el resumen (el editor de Trello anida las viñetas y se come las barras seguidas de espacio: contenido completo, formato feo); card nueva en Decisiones pendientes para los dos temas de Pato. Textos originales en `analisis/trello-pendiente-2026-10-05.md`. **(8) Facebook RESUELTO (5/10, 11:45 ART):** Franco publicó la app de Meta (pasó de "Sin publicar" a Live desde el panel); el post del 29/9 ahora abre sin sesión. Confirma el diagnóstico de modo Desarrollo. **(9) Instagram real (5/10):** `PUBLICAR_INSTAGRAM = "real"` hecho en secrets local; en Streamlit Cloud se cargó por Chrome y se apretó Save changes pero **la verificación quedó bloqueada por permisos: Franco confirma en Settings → Secrets**; en GitHub (secrets del repo, para la cola) el valor quedó tipeado en la pestaña abierta pero el clic en "Update secret" fue bloqueado: **lo hace Franco**. Hasta que GitHub esté en real, las piezas de Instagram con fecha (cola) salen simuladas; las inmediatas desde la app ya salen reales si Cloud quedó bien. Token de Instagram verificado contra graph.instagram.com (usuario vivir.agradecidos, 3.478 medias); ojo: contra graph.facebook.com da "Cannot parse access token", es normal, es un token de Instagram Login. **(10) Expansión de consulta (card B2) HECHA en código (5/10, tarde; ChatbotVVAA):** `nucleo.conceptos()` lee `CONCEPTOS_URL` (la pestaña **Facetas** publicada como CSV, igual que Distinciones; caché 10 min) y `expandir_consulta()` suma a la búsqueda los "Conceptos relacionados" de las filas cuyo subtema (entero o una palabra de 7+ letras), faceta o término de 2+ palabras aparece en la consulta; las filas que matchean por subtema entero van primero; tope 8 términos; una palabra suelta tipo "gratitud" no dispara nada. En `buscar()`: segundo embedding (consulta + extra) fusionado por máximo, y los términos entran a BM25. Interruptor `EXPANSION_CONSULTA` ("0" apaga); sin URL no hace nada. Probado con la planilla real exportada: "responsabilidad" → La Vida como llamado, Escuchar y responder…; "vocación" → Llamado, Escucha, Dones personales…; "desarraigo" → Pertenencia, Alienación, Casa… **Falta Franco:** publicar la pestaña Facetas en la web como CSV (Archivo → Compartir → Publicar en la web → Facetas, CSV) y pegar el link como `CONCEPTOS_URL` en secrets local y Cloud. Sin eso el bot sigue igual que antes. Pendiente medir con el banco de pruebas antes de darlo por bueno (card T1). **Estado 5/10, 13:00:** GitHub `PUBLICAR_INSTAGRAM` = real (lo hizo Franco; verificado "Last updated 10/5"); Cloud verificado en real. `CONCEPTOS_URL` ya está cargada en secrets local y Cloud con el link de la pestaña Facetas (gid **528104219**, mismo documento publicado que Distinciones) y `EXPANSION_CONSULTA = "1"`; **pero la pestaña Facetas todavía no está publicada** (la URL devuelve HTML): en cuanto Franco la publique (Archivo → Compartir → Publicar en la web → Facetas, CSV; o "Todo el documento"), la expansión arranca sola sin tocar nada más. Hasta entonces el loader falla en silencio y el bot busca como antes. **Facetas publicada por Franco a las 13:10: la URL devuelve CSV (231 líneas), `conceptos()` carga 44 filas desde la URL real, expansión VIVA en local y en Cloud (la toma en la próxima consulta, caché 10 min).** **Páginas de adjunto de WordPress (5/10):** camino elegido: SSH + WP-CLI. En my.wordpress.com → sitio → Ajustes → SFTP/SSH: activar SSH, restablecer la contraseña SFTP (es la misma para SSH), y desde PowerShell `ssh <usuario>@sftp.wp.com` → `wp option update wp_attachment_pages_enabled 0`. Verificación: `viviragradecidos.org/pieza-2026-09-29-acompac3b1ar-en-la-oscuridad-2/` debe dejar de responder 200 (redirige o 404); la imagen directa en `/wp-content/uploads/...` sigue sirviendo. Alternativa sin SSH: plugin "Attachment Pages Redirect". **HECHO por Franco (5/10, 13:40) por SSH:** `wp option update wp_attachment_pages_enabled 0` → Success. Verificado: las páginas de adjunto (65913, 65915) ahora responden **301 al archivo** y la imagen directa sigue 200 (245 KB). SSH del sitio queda activado (usuario `viviragradecidosdotorg.wordpress.com@ssh.wp.com`, contraseña = la de SFTP, la tiene Franco). El banco de imágenes ya puede subirse sin exponer páginas. **(12) Medición de la expansión (5/10, 14:15; `python comparar_busqueda.py --expansion` → `comparacion-expansion.md`, ChatbotVVAA 1d6e51d):** 8 consultas, producción con y sin expansión, 6 resultados cada una. Resultado: la expansión cambia entre 1 y 4 de los 6 pasajes por consulta, **pero el ruido de base es ~2** (la consulta de voluntariado, que no dispara ninguna faceta, también cambió 2 por el reranker/embedding no determinista), así que no hay mejora demostrable. Un caso claro en contra: "¿Qué significa el ego?" sin expansión trae "El ego y el verdadero Ser" y "Del «yo» al «nosotros»"; con expansión los pierde a cambio de "Elección" y "El precio de la paz" (los términos genéricos Pertenencia/Amor/Miedo diluyen la consulta). Casos a favor, leves: responsabilidad gana "Las preguntas ¿Qué? ¿Cómo?" y *Mirar*. **Decisión: `EXPANSION_CONSULTA = "0"` en local y en Cloud** (CONCEPTOS_URL queda cargada); el código sigue en producción apagado. Para volver a prenderla: (a) medir con el set dorado y varias corridas por consulta para separar el ruido, (b) probar la variante "solo léxica" (términos solo a BM25, sin el segundo embedding) o pesar menos los términos de una palabra. **Revisión 7/10 (a mano), cubre 5/10 tarde → 7/10 mañana:** **Conversaciones:** Julián ×2 el 6/10. (a) "Análisis del contenido de ECOS" (12 msjs): pidió un carrusel para captar suscriptores al podcast; el bot preguntó dos veces antes de buscar ("¿querés que primero haga el relevamiento?") —el viejo balance buscar-vs-preguntar que anotó Beto el 3/9—, después hizo un relevamiento correcto (410 fragmentos, 12 referentes, aclaró que no tiene métricas de YouTube/Spotify) y Julián le pegó su plan de recirculación con métricas reales; salió un carrusel de 5 placas con la quinta reservada al CTA, marcado como síntesis editorial. Buen uso. (b) "Biografía de Gustavo Rodio" (2 msjs): el bot respondió bien pero dijo que no hay artículos atribuidos a él: era el agujero de autores, resuelto hoy (ver abajo). **Piezas:** ninguna; Julián todavía no probó Instagram real. **Sheets:** Inventario de material modificado el 6/10 21:58 por Pato: pestaña Artículos web 1.387/1.388 con autor (43 "sin identificar"), Videos 580/580; la pestaña "Propuestas de autor" quedó sin usar (Pato cargó directo en las pestañas principales). Taxonomía sin cambios. **(19) Trello ordenado (7/10, 11:00), criterio acordado con Franco: lo terminado va a Hecho; lo avanzado lleva ✅ fecha + "· queda X" en el título (convención del tablero).** A Hecho: Autores sin identificar (Pato), Conectores de publicación, Prueba real en Facebook (programar con fecha sigue en Circuito). Títulos con ✅ en En progreso: Circuito seguro (IG real · queda prueba de Julián), Banco de imágenes (· queda la carpeta), Decisiones de taxonomía (· quedan Sugerencias/Revisar/temas nuevos), Limpieza de plugins (· quedan huérfanas y producción). De Técnica a En progreso: Línea de base T1 (41/50 · queda set validado), Expansión de consulta (apagada · queda medir con set validado). Todo por Chrome con la sesión de Franco (el editor de título se abre con clic por coordenada, no por ref; el selector "Change list" abre un popover con combobox List + botón Move; verificar cada paso por la API porque los clics encadenados tras navigate se pierden). **(20) Card de Pato separada (7/10, 11:05):** Pato había marcado como completa la card "Decisiones de contenido de la taxonomía" porque mezclaba su trabajo (Distinciones, Conceptos relacionados: hecho) con decisiones del panel (Sugerencias, Revisar). Se separó: su card renombrada "Taxonomía: Distinciones y Conceptos relacionados — Pato ✅ 5/10 · pregunta del 12/10: ¿las otras 67 facetas faltan o no hacen falta?" y movida a Hecho; la card de Decisiones pendientes "Taxonomía · Decisiones del panel" ahora junta Sugerencias (12, columna E), Revisar (4, columna D) y los dos temas nuevos, decide Beto con Pato, con su "está cuando". **(21) Comunidades inglesa y alemana (7/10, 11:30; pedido de Beto por audio desde Madrid):** Beto pide dos usuarios del chatbot, `dankbarleben` (comunidad alemana, dankbar-leben.org) y `gratefulness` (comunidad inglesa, gratefulness.org), y pregunta si tiene sentido en esos idiomas. **Datos:** el corpus tiene 2.283 fragmentos en inglés (6 libros de Br. David: You Are Here, Common Sense Spirituality, 99 Names of God, Credo, i am through you so i, May Cause Happiness; 83 videos; 1 artículo) y 1 fragmento en alemán. **Prueba antes de tocar nada:** el bot ya respondía en inglés y en alemán, pero a los angloparlantes les daba citas en español (traducciones) teniendo el original en inglés. **Hecho (ChatbotVVAA, push):** bloque IDIOMA en el system message (responder en el idioma de la persona; citas siempre textuales en el idioma original, traducción propia marcada aparte; en inglés buscar con idioma="en"; en alemán avisar que no hay original); parámetro `idioma` en la herramienta buscar_material y en `nucleo.buscar()` (preferencia, no filtro duro: completa con otros idiomas si no alcanza). Probado con el modelo real: "hope and expectation" en inglés → cita textual de la charla de Patagonia en inglés con timestamp; en alemán → responde en alemán, avisa que no hay original alemán y cita *May Cause Happiness* en inglés marcando "Meine Zusammenfassung, kein wörtliches Zitat". **Usuarios `dankbarleben` y `gratefulness` CREADOS (7/10, 15:30)** en secrets local (líneas 87-88, con comentario) y en Streamlit Cloud (por Chrome, insertados después de `patricio` dentro de `[usuarios]`, Save changes); contraseñas generadas al azar, están solo en el secrets.toml local: Franco las copia de ahí para mandárselas a Beto. `PUBLICAR_USUARIOS` sigue en franco,julian: esas cuentas solo chatean. **Material en alemán, respuesta a Franco:** sí hay, pero poco y sin vectorizar, por la regla del 10/9 "solo inglés, una versión por obra; alemán e italiano archivados": en la Biblioteca de Drive están *99 Namen Gottes* (versión alemana de *99 Names of God*), *Bendiciones 1-99* (alemán) y *Mit Worten beten / Prayers for Waking Up* (borrador bilingüe alemán-inglés, 7k palabras, "a decidir"); más un Credo en italiano. Ver `analisis/libros-ingles-inventario.md` y la pestaña Libros del Inventario. Si la comunidad alemana va a usar el bot en serio, conviene (a) vectorizar esos 2-3 textos en alemán (`agregar_al_corpus.py --idioma de`, el buscador ya es multilingüe por embeddings) y (b) pedirle a dankbar-leben.org las traducciones oficiales de los libros que ya están en español/inglés. Decisión de Beto. **Límites a decirle a Beto:** la interfaz (login, botones) está en español; sin material en alemán el bot cita en inglés/español y traduce marcado; las citas en inglés de los videos son transcripciones automáticas (pueden tener errores de puntuación); las comunidades no publican. **(22) Corpus multilingüe (7/10, 15:30-16:00), decisión de Franco: "vectoricemos todo, pero inventariado":** `agregar_al_corpus.py` ×3: *99 Namen Gottes* (de, Lektorenkopie Tyrolia 2019, 177 fragmentos), *Segenstexte 1-99 (Quellgrund allen Segens)* (de, compilado por Beto 2020, 56), *Credo. Una fede che unisce tutti* (it, 546). **Corpus 25.656 → 26.435**, npy alineado, backups `corpus/*.backup-2026-10-07-1533.*`. Queda fuera *Mit Worten beten / Prayers for Waking Up*: borrador bilingüe mezclado (y pdftotext no lo abre: el nombre tiene un carácter raro; está en `libros/ingles/`). **Medición después:** set dorado B2 41→39 y C 40→40; las dos que bajaron (19, 37) estaban en el puesto 6 (ruido del reranker ±2) y **0 de 50 consultas en español traen fragmentos alemanes o italianos en el top 6** sin reranker: no hay contaminación. **Inventario:** filas nuevas en `analisis/inventario-libros-para-pegar.csv` (3 libros + nota de Mit Worten) → **cargadas en la pestaña Libros del Sheet Inventario (filas 19-21) por Chrome** (truco: cuadro de nombre → A19, y entre celdas la tecla Tab con `key`, no `	` en el texto, que va todo a una celda); Resumen B7 Libros = 18. La columna PDF tiene la ruta en Biblioteca, no el link de Drive (los archivos subieron por Drive de escritorio; si se quiere el link, abrirlos en Drive y pegarlo). **Biblioteca de Drive:** carpetas Alemán e Italiano creadas (API) y los 3 PDF copiados por Google Drive de escritorio (`G:\Mi unidad\VIVIR AGRADECIDOS\FVA · Automatización de contenidos\Biblioteca\…`) con nombre limpio. Pusheado a ChatbotVVAA (7445d12; el npy quedó en 54 MB: el límite duro de GitHub es 100 MB, pensar en sacarlo de git antes de ~45.000 fragmentos). **(23) Idioma por usuario (7/10):** `app.py` lee `[idiomas]` de secrets (usuario = "en"|"de"; default gratefulness→en, dankbarleben→de) y traduce los textos fijos (botones del sidebar, subtítulo, placeholder, "Pensando…"); el login queda en español (todavía no se sabe quién entra). `nucleo.responder_con_pieza(historial, idioma=)` agrega una NOTA DE CUENTA al system message: inglés → responder en inglés y buscar idioma="en"; alemán → responder en alemán, mostrar primero el material alemán si lo hay, el resto en su idioma con traducción marcada. **Contraseñas** de las dos cuentas: `david.deutschland.2026` y `david.english.2026` (16:40; en secrets local y Cloud, verificadas leyendo el editor de Cloud; Franco se las manda a Beto). Ojo con Streamlit Cloud desde Chrome: la pestaña se congela con las capturas de pantalla; ir por `find` + refs y leer el textarea con JS. Un guardado anterior (16:00) no había entrado por eso: siempre verificar releyendo. **(18) Cola, mails "All jobs were cancelled" del 5/10 (revisado 7/10):** fueron 4 corridas (#1005, #1007, #1009, #1010; 19:30–20:45 UTC = 16:30–17:45 ART) con la anotación "The job was not acquired by Runner of type hosted even after multiple attempts": GitHub no tuvo runner disponible; el job nunca arrancó (0 pasos). No es nuestro: ni código, ni secrets, ni timeout. La cola estaba vacía (0 pendientes), las corridas de los 15 minutos siguientes salieron bien y desde entonces 1.178 corridas, las últimas todas en verde (15-20 s). Si vuelve a pasar con una pieza pendiente, la saca la corrida siguiente: la cola reintenta hasta 3 veces. Detalle preventivo: la otra anotación avisa que `ubuntu-latest` pasa a Ubuntu 26 el 19/10; fijé `runs-on: ubuntu-24.04` en `cola.yml` para que el cambio no nos agarre sin aviso. **(17) Seguridad Supabase (7/10, 10:15):** llegó el aviso de Supabase "Table publicly accessible: rls_disabled_in_public" para `public.publicaciones` (conversaciones ya tenía RLS desde antes). La app, la cola de GitHub Actions y los scripts usan la clave **secreta** (`sb_secret_…`, equivalente a service_role), que no pasa por RLS; la clave pública (anon) sí, y sin RLS podía leer/editar/borrar la tabla. Migración `rls_publicaciones`: `alter table public.publicaciones enable row level security;` sin políticas (= nadie con la anon entra). Verificado: el advisor queda sin ERROR y la app sigue leyendo con su clave. Si algún día se usa la clave pública desde un front (p. ej. `servidor.py` público), habrá que escribir políticas. **(16) Buscar antes de preguntar (7/10, 9:30; ChatbotVVAA):** regla nueva en HERRAMIENTAS del system message: "analizame / relevame / qué hay sobre X" es pedido directo aunque venga en condicional o con un objetivo largo; llamar analizar_corpus/buscar_material de una; nunca "¿querés que primero haga el relevamiento?"; la única pregunta válida antes de buscar es la que cambia QUÉ buscar. Probado con el modelo real (gpt-5.6-sol) sobre los dos mensajes de Julián del 6/10: ahora busca en los dos (445 fragmentos / 77 fuentes; 12 materiales para el carrusel y aclara que no tiene métricas de YouTube/Spotify) y en "¿por dónde arrancarías?" sigue conversando sin buscar, como corresponde. System message 17.690 chars. Pusheado. **(15) AUTORES APLICADOS AL CORPUS (7/10, 8:45):** `fva-transcripcion/aplicar_autores_inventario.py` cruza el Inventario (export xlsx) con el corpus por URL (web) y por id de video (YouTube), normaliza variantes (ALIAS: "David Steindl-Rast"→"Br. David", "Joaquin Grehan"→"Joaquín Grehan", "Adm VA"→"Vivir Agradecidos (institucional)", Saporiti→"Andy/Andrea Saporiti" como en `nucleo._AUTORES`) y no aplica valores que no son autor (NO_SON_AUTOR: nombres de ciclos, "(sin identificar)"). Resultado: **910 documentos completados, 0 corregidos (ningún conflicto con lo que ya había), 8.200 fragmentos**; quedan 47 documentos sin autor (44 web, 3 YouTube; 138 fragmentos) porque el Inventario los tiene como "(sin identificar)" o no los lista. Sin autor pasó de 957 docs (49 %) a 47 (2,4 %). Orden y cantidad de líneas intactos (25.656 = filas del .npy), así que no hubo que re-embeddear. Backup `corpus/fragmentos.backup-2026-10-07-0845.jsonl`. Copiado a ChatbotVVAA y pusheado (267b287): producción ya responde con autor. **Pendiente:** card "Autores sin identificar" de Pato → puede pasar a Hecho en la reunión del 12/10 (las 3 decisiones las resolvió cargando directo); los 43 "(sin identificar)" son el resto; y la card T5 "Procedencia: peso en el ranking" ya tiene su insumo. **(13) Recordatorio del 15/11** recreado en el programador de la app de Claude Code (tarea `renovar-token-instagram`, 15/11/2026 10:00, con los 4 lugares del token y la verificación contra graph.instagram.com). **(14) LÍNEA DE BASE MEDIDA (T1, 5/10 tarde; ChatbotVVAA `medir_set_dorado.py`, informes `medicion-set-dorado.md` y `medicion-set-dorado-plan.md`, commits d7c08a0 y siguiente):** métrica = acierto@6 sobre las 50 consultas del borrador del set dorado (al menos un "Título del contenido" esperado entre los 6 resultados; títulos comparados normalizados y por contención; sin filtro de autor). **Resultados:** A (solo vectorial, lo que había en septiembre) **33/50** · B (híbrida) 40 · **B2 (híbrida + limpieza = producción hoy) 41/50** · C (híbrida + reranker ampliado, RERANK_CANDIDATOS=50/CHARS=400) 40. Expansión de consulta sobre B2: P (sin) 40 con reranker / 38 sin · L (solo léxica) 40 / 38 · X (léxica + embedding) 40 / 39. **Conclusiones:** (a) la híbrida de septiembre valió +8 consultas; (b) ni la expansión ni el reranker ampliado mejoran el total (C gana las genéricas 2 y 36 pero pierde 7 y 29); (c) el ruido del reranker es ±2 consultas entre corridas, así que diferencias de 1 no significan nada. **Las 9 que producción no acierta** son casi todas "Material para un posteo sobre gratitud y felicidad / vínculos / paz interior / alegría": consultas genéricas donde el set dorado espera títulos puntuales. Antes de optimizar contra eso hace falta que **Pato valide el set dorado** (columna Validación vacía; card C1, 13/10): puede que el título esperado no sea el único válido. **Decisiones:** EXPANSION_CONSULTA queda en 0; RERANK_CANDIDATOS/CHARS quedan en 15/150. Las cards T1 (línea de base) y "Expansión" pasan a medidas; T3 (reranker) medido sin mejora. Regla de ahora en más: cualquier cambio del buscador se mide con `python medir_set_dorado.py --con-reranker` antes de prenderlo. Ojo: `fva-transcripcion/banco_de_pruebas.py` (T1 original) replica el buscador sin reranker y da recall@10/20 y MRR; `medir_set_dorado.py` mide la app real con reranker. Son complementarios; para decidir cambios de producción vale el segundo.**(11) Historias de Instagram (5/10, tarde; ChatbotVVAA b8ec905):** `publicar_instagram(..., historia=True)` publica con `media_type=STORIES` (sin caption: Instagram no lo acepta por API; la frase va en la imagen 1080x1920). El recuadro lo manda cuando el canal es Instagram, hay "Con la frase encima" y el Formato elegido es **historia**; la cola guarda `formato` en `resultado` y `procesar_cola.py` lo respeta. Probado con mocks (simulado y real); sin probar contra Instagram real. Facebook no tiene historias por API para fotos: queda como posteo normal.

**Pendientes al cierre del 24/9 (para el 25/9):**
1. Asignar a Franco (`francomanochi`) sus cards abiertas de Técnica/En progreso por Chrome; a Pato cuando entre al tablero.
2. **Corrida de vigilancia programada** (Franco la pidió): una tarea diaria a una hora fija que revise Sheets modificados (Inventario, Taxonomía, Set dorado, Páginas del sitio, Frases) y conversaciones nuevas en Supabase, y resuma qué hicieron Pato y Julián. Definir hora con Franco y crearla con el scheduler de la app.
3. YouTube: autorización (passkey de `webviviragradecidos@gmail.com`); después `YOUTUBE_TOKEN_JSON` a secrets de Streamlit.
4. Sumar YouTube y la cola a `conectores/ACCIONES-POR-CANAL.md`. **Antes del plan del 25/9:** (2) YouTube cuando lleguen las credenciales que Franco pidió (`PUBLICAR_YOUTUBE`, videos privados hasta verificación de la app). Frase del día por mail: limitada (Jetpack manda un mail pelado por entrada, solo a sus suscriptores); en la web no cambia nada; ambas esperan formato y decisión de Julián.
- **Esperando a otros:** Pato (3 decisiones de autores); Julián (WPForms, MEC, tienda, ACF/Meta Box, huérfanas, 7 páginas del menú, formato de Frase del día, newsletter). Sin empezar: YouTube, cola de publicación, Frase del día script, tandas de plugins en producción.

---

## Estado al cierre (23/9, tarde) — leer esto primero

**Lo que cambió el 23/9** (detalle en `ESTADO.md` §12 pre-c y §11 "Conectores"):

- **Conectores probados.** WordPress por API REST con contraseña de aplicación (borrador 65904 creado; Franco lo borra a mano). Instagram con token de Instagram Login: responde `@vivir.agradecidos`, Business; **no hace falta App Review**. Token de 60 días generado el 23/9, vence ~22/11 (confirmar el 24/9 corriendo `probar_instagram.py`: si sigue vivo, es de 60 días). YouTube sin empezar.
- **`conectores/publicar.py` = el módulo de publicación con switch por canal.** `PUBLICAR_WORDPRESS` (apagado/simulado/**borrador**/real) y `PUBLICAR_INSTAGRAM` (apagado/**simulado**/real), en `clave.env` (ya puestos) y en el `secrets.toml` de la app (todavía no). Sin `real` exacto no se llama al endpoint de publicar. Imágenes: suben a la biblioteca de medios de WP (Instagram exige URL pública). Registro en `conectores/registro_publicaciones.jsonl` (gitignored). `probar_publicar.py` lo maneja desde la terminal; `COMO-PROBAR.md` es el paso a paso para Julián. **Decisión:** WP en borrador es el circuito definitivo (la herramienta escribe, Julián publica desde WP = newsletter); IG simulado hasta 3-4 piezas a mano sin correcciones. Pestaña "Publicar" en la app: pendiente, pensarla con la card de plantillas de Julián.
- **Autores del Inventario.** Pato hizo ~70 a mano y están en el maestro. `proponer_autores_inventario.py` → pestaña **"Propuestas de autor"** en el Sheet Inventario (807 filas, ordenada por "De dónde sale", con el formato de las otras pestañas). Se le pidió a Pato **3 decisiones** en vez de 800 tildes: sacar del corpus las ~330 páginas de eventos/tienda (también a Beto), regla "autor = el pensador cuyas ideas trae" para ~150, "Vivir Agradecidos (sin firma)" para ~260 sin firma. Con eso el script completa y Pato revisa ~80. **Esperando sus respuestas.** Pato también preguntó qué va en Estado de Distinciones: se le propuso "Con fuente / Sin fuente / Dudosa".
- **Cómo escribir en Sheets, actualizado:** el 23/9 funcionó **Claude in Chrome** (`mcp__claude-in-chrome__*`), con la sesión de Google de Franco. Lo que anduvo: importar un CSV como pestaña = subirlo a Drive (Nuevo → Subir archivo → el `input[type=file]` aparece en el DOM después de clickear el menú y `file_upload` lo llena) → Abrir con Hojas de cálculo → Ctrl+A/Ctrl+C en la hoja convertida → hoja nueva en el maestro → Ctrl+V → borrar los temporales. Formato: copiar A1 de otra pestaña y **Editar → Pegado especial → Formato solamente** por refs de menú (Ctrl+Alt+V no llegó). Inmovilizar y ordenar por menús con `find` + refs; los clics por coordenada en diálogos no siempre entran, los refs sí. El name box se encuentra con `find "Cuadro de nombre"`. El Picker de "Archivo → Importar" es un iframe inaccesible: no usarlo. Ojo: los screenshots cambian de escala entre llamadas; verificar la selección antes de tipear (una vez se pisó A1 y se deshizo con Ctrl+Z).
- **WordPress del sitio:** plugin Anti-Malware (GOTMLS) desactivado (rompía contraseñas de aplicación). 66 plugins instalados; card de limpieza en Técnica, no urgente.
- **Drive:** `Frases_consolidadas_591` ahora es Sheet en la carpeta maestra (Franco, 23/9). Pato abre los Sheets con su Gmail; "me pide hacer copia" era otra cuenta en el navegador.
- **Trello:** columna nueva **🔄 En progreso · los tres** (entre Propuestas y Hecho): Contenidos/Técnica/Propuestas son backlog; lo que se está haciendo va ahí. Hoy tiene 6 cards (3 de Pato, plantillas de Julián, conectores y circuito seguro de Franco). Card "Cómo funciona este tablero" actualizada. Card nueva de circuito seguro; card de autores reescrita con las 3 decisiones.
- **Reunión Franco–Julián 24/9:** punteo dado a Franco (qué hizo con el chatbot, cómo arma una pieza hoy e imágenes, circuito seguro, probar el newsletter de WP.com, los 3-4 formatos reales). Franco trae el Fathom.

**Vigilancia (última revisión 23/9 18:45 UTC):** Inventario modificado por Pato el 23/9 ~17:06 UTC (sus 70 autores) y por Claude después (pestaña nueva); Taxonomía: Pato está cargando citas en Distinciones (columnas I/J agregadas por Franco el 23/9 a la mañana); Set dorado y Validación sin cambios de Pato. Sheet nuevo: `Frases_consolidadas_591` (`1JBG4m2dBpsoZu5nE8Il1ElqMpEChbyYfixm52NnaN1A`).

---

## Estado al cierre anterior (21/9, mediodía)

**Dónde está todo ahora (cambió el 21/9):**

- Este proyecto es un repo git: **`github.com/it-FVA/fva-transcripcion`** (privado, rama `main`), copia de trabajo en **`Documents\GitHub\fva-transcripcion`** (movido desde Downloads el 21/9 a la tarde). Fuera de git: `clave.env`, `corpus/*.npy`, `youtube/crudos/` (660 MB). Drive para escritorio sincroniza `Documents` solo, así que el repo entero (crudos incluidos) tiene espejo automático en Drive; GitHub es la historia. La app sigue en `it-FVA/ChatbotVVAA` (último push `78906d0`).
- **Carpeta maestra del equipo en Drive**, dueño Franco, compartida con Pato y Beto: https://drive.google.com/drive/folders/1d7U_riu1dJrelimHAQ39C_-jSyyMbFRh — reordenada el 21/9: en la raíz, **los 4 Sheets** (se editan) · **Biblioteca/** (se lee: Español/ 8 PDFs originales, Inglés/ 8 obras una versión por obra) · **📥 SUBIR ACÁ el material faltante a procesar/** (se llena: lo que llega; al incorporarlo, Franco lo mueve a Biblioteca) · **Documentos/** (Plan, Metodología, Diccionario, Transmitir, Resumen 8/9). Los IDs de los Sheets y de la bandeja no cambiaron. **Regla: Drive = versión viva; los xlsx de `analisis/` = fotos con fecha.** Links en `ESTADO.md` §4 y en la card "📂 Dónde vive cada cosa" de Trello.
- **Reunión Franco–Pato 21/9 16:30** (resumen en `ESTADO.md` §12 pre-b): Pato arranca set dorado, facetas y taxonomía; próxima reunión **lunes 28/9 10:30**. Pedido de Pato resuelto: `analisis/set-dorado-links.csv` (200 filas con link; clips con minuto; libros al PDF de Biblioteca). Compromiso de Franco resuelto: `analisis/inventario-libros-para-pegar.csv`. Las dos columnas se pegan a mano en los Sheets (el conector no escribe celdas). Decisiones nuevas para Beto en Trello (alcance del corpus: Rilke, etapas de vida, traducción).
- **"La música del silencio"** (Steindl-Rast con Sharon Lebell, 1995): Pato lo subió a la bandeja, extraído a `libros/La musica del silencio.txt` (22.302 palabras, verificado carácter a carácter), en `_autores.json` como Br. David (decisión de Pato 21/9 16:13). **Falta sumarlo al corpus** junto con los libros en inglés, en una sola pasada.
- **Distinción #22** (pobreza voluntaria ≠ miseria): 0 apariciones en corpus y libros en inglés; nació sin fuente en la reestructuración del 8/9. Pato duda; queda para que él la saque o Beto la conserve como "sin fuente".
- **Hallazgo del 21/9:** la taxonomía v0.2 nunca había sido un Google Sheet compartido; circulaba como xlsx por mail y Amalia y Pato editaron copias distintas. Se fusionaron en `analisis/Taxonomia_v02_normalizada.xlsx` y de ahí nació el Sheet maestro. Ya tiene las 7 distinciones de Pato (#16-21, #23; #22 vacía).
- **Medido el 21/9:** set dorado 0/200 validados; validación de facetas 0/242. Nadie validó nada todavía. T1 (línea de base) sigue sin poder cerrarse.
- 45/45 conversaciones de Supabase revisadas (última 19/9). 34 consultas reales extraídas a `analisis/consultas-reales-2026-09-21.csv` para que Pato decida cuáles entran al set dorado. Dato: Pato probó sus distinciones #17-23 en el chatbot (17-19/9).
- Conector de Drive: hoy es la cuenta de Franco (`franco@viviragradecidos.org`). Antes estaba con una cuenta ajena; por eso nunca se veían los archivos del equipo. Lee y mueve archivos, **no edita celdas** de un Sheet.
- Trello al día (21/9): card "📂 Dónde vive cada cosa" en Referencia; cards de set dorado y taxonomía apuntan al Sheet; card nueva para el libro de Pato; card en Hecho con el orden del día.

**Pendiente de otros (no se puede adelantar sin inventar criterio):** Pato valida set dorado, llena "De dónde sale" y #22, sube "La música del silencio" a `Material para el corpus/`. Beto: autor por defecto, Go → Responder. Reunión de sync propuesta para la tarde del 21/9.

**Pendiente nuestro, sin bloqueo:** (a) agenda de una carilla para la reunión; (b) script para sumar los libros en inglés al corpus sin regenerarlo — espera que Franco confirme las 6 versiones de `analisis/libros-ingles-inventario.md`; (c) propuesta "la app lee la taxonomía directo del Sheet maestro" (card en Propuestas de Trello); (d) borrar `SYSTEM_MSG` viejo cuando Franco diga "va"; (e) `analisis/mensaje-beto-borrador.md` está obsoleto (11/9): reescribir o reemplazar por la reunión.

**Cómo escribir en los Sheets del equipo (probado 22/9, funciona).** El conector de Drive lee, crea, mueve, renombra y copia archivos, pero **no escribe celdas** ni comparte. Para escribir:
1. Navegador integrado de la app (`mcp__Claude_Browser__preview_start` con la URL del Sheet). Tiene sesión de Google con **`it@viviragradecidos.org`**, que es editor de toda la carpeta maestra (Franco la compartió el 22/9). La extensión Claude in Chrome no estaba conectada; no hizo falta.
2. Cambiar de hoja clickeando la pestaña abajo. Verificar la hoja activa con JS: `document.querySelector('.docs-sheet-active-tab .docs-sheet-tab-name').innerText`.
3. Ir a una celda con JS sobre el name box: `nb=document.querySelector('#t-name-box'); nb.value='J1'; dispatch input + keydown Enter`. Leer la celda activa: `document.querySelector('#t-formula-bar-input').innerText`. (Las flechas del teclado no movían la selección; el name box por JS sí.)
4. Pegar: `navigator.clipboard.writeText` está bloqueado; lo que funciona es **despachar un `ClipboardEvent('paste')` con un `DataTransfer` que lleva TSV en `text/plain`** sobre `document.activeElement`. Sheets lo toma como pegado normal: filas por `\n`, columnas por `\t`, y un texto que empieza con `=` entra como fórmula. Sheets recorta líneas vacías al final.
5. Verificar leyendo celdas con el formula bar (paso 3) o con `read_file_content` del conector.
6. Nombrar la versión: Archivo → Historial de versiones → Asignar nombre.
**Antes de pegar valores, mirar si la celda tiene fórmula** (el 22/9 "Filas" y "Pendientes" de Temas eran COUNTIF/COUNTIFS y el Excel de Beto las mostraba como números). Si la ventana de Claude queda detrás de otra, los screenshots dan timeout; JS y el formula bar siguen funcionando.

**Rutina de vigilancia (pedido de Franco, 21/9), igual que las conversaciones.** Cuando Franco pida "revisá si actualizaron los archivos", comparar `modifiedTime` de estos cinco contra la última línea de base y leer lo que cambió:

| Archivo | id de Drive | Última modificación conocida |
|---|---|---|
| Taxonomía — MAESTRO (renombrada 22/9, sin versión en el nombre) | `1_bJHpAHMIGyQ582SVRQgV3oCqlF0o5Y5HB3jReGkzhw` | 2026-09-22 13:10 UTC — v0.3 de Beto incorporado por Claude (versión nombrada). Sin ediciones de Pato |
| Set dorado — 50 consultas | `1HeUiuNwTyTswcCUQFa1cTdYr-8o36mtmWh0n20PxRIU` | 2026-09-22 12:40 UTC — columna J Link pegada por Claude. **0/200 validados** |
| Validación de facetas | `1XKRa_ymiawEJ0dRqDI6N9V0W8eK1thYc0PqWygaL5ng` | 2026-09-21 13:46 UTC — 0/242 |
| Inventario de material | `1NEAWoTQJGG_wvgs8OwQwv4ormglo7IgrGyV8eI_SKf4` | 2026-09-22 12:42 UTC — pestaña Libros ampliada por Claude (4 columnas + 9 libros) |

Última revisión: **23/9** — sin cambios de Pato en planillas ni conversaciones nuevas en Supabase desde el 19/9.
| Material nuevo (bandeja de entrada)/ | `1NYo6k-RoHf9Aw3iu15AI12JlwPgRd7Nw` | 2026-09-21 15:39 UTC — 1 archivo: `La música del silencio COMPLETO (1).docx` (Pato), ya extraído |

Consulta: los 4 Sheets están en la raíz de la carpeta maestra → `parentId = '1d7U_riu1dJrelimHAQ39C_-jSyyMbFRh'` (Franco sacó la subcarpeta Planillas el 21/9 a la noche); la bandeja, renombrada "📥 SUBIR ACÁ el material faltante a procesar" → `parentId = '1NYo6k-RoHf9Aw3iu15AI12JlwPgRd7Nw'`. **Buscar siempre dentro de la carpeta del equipo, nunca en todo el Drive:** Drive para escritorio sincroniza Documents y Downloads, así que cada xlsx del repo aparece también en Drive y confunde. Conversaciones: `select usuario, creado from conversaciones where revisado=false`. Después de cada revisión, actualizar esta tabla.

**Limpieza opcional en la máquina de Franco** (nada de esto está en git): `corpus/fragmentos_vectores.npy` (71 MB, motor e5 viejo), `corpus/fragmentos.backup-2026-09-10.jsonl` (git es el backup ahora), `libros/ingles/txt/_lo/`, los `.~lock` y `.tmp` de `analisis/`, `Downloads/distinciones-16-23-para-pegar.txt` (ya cumplió).

---

## Estado al cierre anterior (10/9, noche) — histórico

**Documentos del proyecto** (todos en la raíz de `fva-transcripcion`):

| Archivo | Para qué |
|---|---|
| `ESTADO.md` | El proyecto completo: objetivo, actores, decisiones, plan, taxonomía, blockers |
| `FOCO.md` | Qué nos pidieron, estado de cada cosa, y qué hacer en orden |
| `ARQUITECTURA-BUSCADOR.md` | El pipeline de búsqueda como capas con interruptor, y cómo entra el input del panel |
| `SUGERENCIAS.md` | Observaciones mías, separadas de lo que pidió el equipo. **Esperan feedback de Franco** |
| `HANDOFF.md` | Este |

**Scripts escritos hoy, y si se corrieron:**

| Script | Dónde | Corrido | Resultado |
|---|---|---|---|
| `banco_de_pruebas.py` | fva-transcripcion | ✅ 3 veces | Funciona. Última versión (con bilingüe) **sin correr** |
| `comparar_busqueda.py` | ChatbotVVAA | ✅ | Prueba de humo OK; informe leído |
| `medir_basura_y_duplicados.py` | fva-transcripcion | ✅ | Leído; conclusiones en chat y SUGERENCIAS §13-14 |
| `inventario_libros_ingles.py` | fva-transcripcion | ❌ nunca | Puede tener errores |
| `cobertura_catalogacion.py` | fva-transcripcion | ❌ nunca | Parcialmente superado: el conteo por documento se hizo a mano desde el inventario |

**Cambios en el repo de la app (`ChatbotVVAA`), sin commitear al cierre:**

- `nucleo.py` — búsqueda híbrida detrás de `BUSQUEDA_HIBRIDA=1` (apagada por defecto) + perillas `RERANK_CANDIDATOS` / `RERANK_CHARS` con defaults iguales a hoy. **Verificado corriendo en los dos modos.**
- `app.py` — pasa los tres interruptores de secrets al entorno. **Sin verificar: solo corre en Streamlit Cloud.**
- `requirements.txt` — `rank_bm25`.
- `comparar_busqueda.py` + `comparacion-busqueda.md`.

**Resultado principal del día:** la híbrida nunca es peor que la búsqueda actual y es claramente mejor en "Día del Voluntariado" y "gratitud vs autoayuda" (comparado por contenido, 6 consultas). Recomendación: pushear (no cambia nada para los usuarios) y prenderla desde secrets cuando Lizzie o Beto vean el informe.

**Pendientes al cierre:**

1. ~~Correr el banco con bilingüe~~ **Hecho.** Resultado: el bilingüe **no cambia** el orden de las configuraciones (híbrida > BM25 > vectorial por documento, en tres corridas). `vectorial` sigue en 0,733 por documento, no cerca de 1,0. **Explicación:** el script que generó el set dorado **no existe en disco** — se hizo en la sesión perdida y no se guardó. No se puede reproducir su pipeline exacto, así que ese hueco es inexplicable con lo que hay, y no vale la pena seguir persiguiéndolo. Es el segundo script perdido (el primero: el de paginación).
2. ~~Dedup por texto + patrones de basura~~ **Hecho** (11/9): `LIMPIEZA_EXTRA=1` en `nucleo.py`. Verificado por contenido: la solapa de *Responder* pág. 5 desaparece. **Lo que NO atrapa:** documentos completos duplicados con distinto corte (ej. "Detenernos, mirar, actuar" ×2). Eso se arregla en el corpus sacando el documento repetido — y hay que sacar las mismas filas de `fragmentos_openai.npy` para que no se desalineen. Pendiente, con cuidado.
3. ~~Copia de seguridad~~ **Hecha** (10/9): `corpus/fragmentos.backup-2026-09-10.jsonl`.
4. **System message V2 — UNIFICADO** (11/9, tarde): ya no es un bloque agregado sino **un mensaje completo** (`SYSTEM_MSG_V2` en `nucleo.py`) que reemplaza al viejo cuando `SYSTEM_MSG_V2=1`. Integra sin duplicar: fidelidad (sin cambios), quién habla (+ procedencia "—", palabra directa, aviso de inglés), 7 distinciones, copiloto y herramientas (+ título literal sin filtro de autor, + texto largo → consulta corta), línea editorial de Beto. **Hay dos mensajes en el código a propósito y de forma temporal**: el viejo queda como red de seguridad. Cuando Franco lo pruebe y le cierre, **borrar `SYSTEM_MSG` viejo y el interruptor**, dejando uno solo. Sin verificar por contenido todavía; prueba sugerida: "un fragmento sobre cultivar la esperanza" → el segundo fragmento debe salir como *sin autor atribuido*.
4b. **Circuito de revisión de conversaciones** (11/9): las 35 conversaciones de Supabase están revisadas con nota (`revisado=true`, columna `nota`, formato "Rev Claude dd/mm: …"). Las de Franco son pruebas, marcadas "fuera del feedback". **De acá en adelante: revisar las nuevas a medida que entran.** Consulta útil: `select usuario, titulo, actualizado from conversaciones where revisado=false`. Hallazgos de esta semana en las notas y en el chat: atribución es el dolor nº1 de los usuarios; known-item miss ("Decir sí a la vida" existe en el corpus); "—" enmascarado; consulta larga diluye. Pregunta abierta para Contenidos: ¿Br. David como autor por defecto cuando no se aclara?
4c. **Borrador de mensaje a Beto**: `analisis/mensaje-beto-borrador.md`. Ajustar con feedback y mandar. Antes de mandarlo, prender los interruptores que el mensaje dice que están prendidos.
5. **Interruptores vigentes** (cinco, todos en `app.py` y `secrets.toml` con comentarios): `BUSQUEDA_HIBRIDA`, `LIMPIEZA_EXTRA`, `SYSTEM_MSG_V2`, `RERANK_CANDIDATOS`, `RERANK_CHARS`. Independientes entre sí. **Regla TOML que ya mordió una vez:** las claves sueltas van antes de `[usuarios]`, si no quedan adentro de esa sección y la app no las ve.
4. El sandbox de Linux estuvo caído toda la sesión. Todo se verificó con Franco corriendo los scripts en su máquina y pegando la salida.

---

> **Regla que ordena todo:** no inventar nada. Todo con datos.
> Es criterio explícito de Franco (10/9). Si algo de acá no dice "verificado", **no se asume**: se mide o se pregunta.
> Un dato que aparece en un documento de trabajo **no es un dato verificado**: es lo que alguien escribió en su momento.

---

## 0. Antes de nada

1. **Probar el shell** con un `echo ok`. En la sesión del 10-11/9 estuvo caído de punta a punta (error de montaje del workspace); el 21/9 volvió y se corrió todo lo que había quedado pendiente. Sin shell no se puede: extraer texto de PDFs, abrir .docx/.xlsx, correr el pipeline, contar el corpus. Si está caído, Franco corre los scripts en su máquina y pega la salida — funcionó.
2. **Leer `ESTADO.md`** (misma carpeta). Es el estado del proyecto: objetivo, actores, decisiones, plan de las 6 tareas, taxonomías, blockers.
3. **Leer este documento entero** antes de tocar nada.

**Carpeta del proyecto:** `Documents\GitHub\fva-transcripcion` (desde el 21/9; antes vivía en `Downloads`). Al lado, `Documents\GitHub\ChatbotVVAA`. Si en la app no aparece conectada, pedirla con ese path.
(ojo: se llama `fva-transcripcion`, no `fva-transcript`)

---

## 1. Contexto de por qué existe este handoff

Franco perdió el historial de una conversación larga sobre este proyecto en una reinstalación de la app en Windows. Esta sesión fue **ingeniería inversa** para reconstruir el contexto desde la carpeta y desde el canal de Slack #automatización-de-contenidos, que Franco pegó en el chat.

Ahora cambia de computadora. De ahí este documento.

---

## 2. Lo que se hizo en esta sesión

Tres archivos nuevos, todos en la raíz del proyecto:

| Archivo | Qué es | Estado |
|---|---|---|
| `ESTADO.md` | Estado del proyecto reconstruido | Escrito. **Ninguna cifra fue verificada contra los datos** (ver §5) |
| `inventario_libros_ingles.py` | Mide los 18 archivos de `libros/ingles/`: páginas, palabras, idioma detectado, capa de texto, duplicados exactos por hash, similitud Jaccard entre pares. **Solo mide, no decide** | Escrito, **nunca ejecutado** |
| `cobertura_catalogacion.py` | Mide cuántos de los 15 campos de la metodología de catalogación se llenan hoy con datos del corpus, por fuente. Contrasta idioma declarado vs. detectado. Detecta duplicados | Escrito, **nunca ejecutado** |

Ninguno de los dos scripts fue ejecutado ni probado. **Pueden tener errores.**

---

## 3. ~~Archivos que Franco subió y que NUNCA se pudieron leer~~ — RESUELTO

**Al cierre, todos leídos** salvo que se indique. Franco los convirtió a CSV/TXT y los dejó en `analisis/`:

- `Plan-Busqueda-Corpus-FVA.txt` ✅ · `Resumen-Reunion-Corpus-FVA.txt` (en carpeta, **no leído**) · `Transmitir-el-mensaje-era-del-algoritmo` ✅ (pegado en chat) · `Diccionario de terminos tecnicos` ✅ (pegado en chat)
- Taxonomía v0.2: hojas Temas, Distinciones, Conceptos propuestos, Panel ✅ · **`Taxonomia_v02_normalizada (FACETAS).csv` ✅** — las 83 filas
- `Set-dorado-BORRADOR` (Borrador + Instrucciones) ✅ · `Validacion-etiquetado-facetas` ✅ · `Inventario-material-FVA` (Resumen, Web, Videos, Libros) ✅
- **Sigue faltando:** el libro de las 100 preguntas (nunca se lo mandaron a Franco).

*Lo que sigue en esta sección es el estado de la mañana, por trazabilidad.*

Nueve, en dos tandas. El shell estaba caído, así que **ninguno fue abierto**. Un .docx o .xlsx no se puede leer sin shell.

**Tanda 1:**

1. `Plan-Busqueda-Corpus-FVA.docx` — el plan de Beto. **El más importante de todos.**
2. `Resumen-Reunion-Corpus-FVA.docx` — nota de Beto situando el proyecto
3. `Transmitir-el-mensaje-era-del-algoritmo.docx` — criterio editorial de Beto
4. `Diccionario de terminos tecnicos.docx`
5. `Taxonomia_v02_normalizada.xlsx` — la taxonomía vigente
6. `Taxonomia v.01 .xlsx` — la de Amalia

**Tanda 2:**

7. `Inventario-material-FVA.xlsx`
8. `Set-dorado-BORRADOR.xlsx`
9. `Validacion-etiquetado-facetas.xlsx`

> **AVISO PARA LA MÁQUINA NUEVA:** los archivos subidos a una sesión **no viajan** con ella. Franco tiene que volver a subirlos. Y la carpeta `fva-transcripcion` entera tiene que estar en la computadora nueva, o nada de esto funciona.
>
> **Si el shell no arranca en la máquina nueva:** los PDF sí se pueden leer sin shell, con la herramienta de lectura de archivos. Pedirle a Franco que exporte esos nueve a PDF es el plan B.

Los puntos 5, 6, 8 y 9 **ya existen dentro de la carpeta** (`analisis/`), así que esos se pueden abrir de ahí en cuanto haya shell, sin re-subir nada.

---

## 4. Lo que SÍ está verificado

Leído directamente, con mis propios ojos, en esta sesión:

- **Estructura de la carpeta**: `corpus/`, `libros/` (+ `libros/originales/`, `libros/ingles/`), `web/`, `youtube/` (+ `crudos/`, `transcripts/`), `analisis/`, `distribucion/`, `marca/`, `Trash Can/`.
- **Scripts que existen**: `armar_corpus.py`, `transcribir_youtube.py`, `reembed_openai.py`, `etiquetar_temas.py`, `etiquetar_taxonomia_v2.py`, `buscar.py`, `vectorizar.py`, `distribucion/enviar_frase_del_dia.py`.
- **Archivos en `corpus/`**: `fragmentos.jsonl`, `fragmentos_openai.npy`, `fragmentos_vectores.npy` (legacy), `fragmentos_con_temas.jsonl`, `fragmentos_con_taxonomia.jsonl`.
- **Esquema real de un fragmento** (leí la primera línea de `fragmentos_con_taxonomia.jsonl`):
  `fragmento_id · documento_id · fuente · tipo · titulo · url · fecha · autor · idioma · speaker · inicio_ms · fin_ms · texto · tema · tema_score · temas_sec · faceta_id · faceta · faceta_score`
- **`libros/ingles/` tiene 18 archivos**, con estos nombres exactos (17 PDF + 1 .doc):
  `ENGLISH TRANSLATION by Dd..pdf` · `99 Names ENGLISH.pdf` · `2022 Mit Worten beten.pdf` · `1 to 99 blessing in German merged by Beto October 2020.pdf` · `ORIENTATION Final First part.pdf` · `May Cause Happiness EDITED.pdf` · `WORDS OF COMMON SENSE.pdf` · `Steindl-Rast May Cause Happiness 032817.pdf` · `The Apostles Creed.pdf` · `CREDO_ITA_reviewedFT.pdf` · `AWAKENING THE CREED -Word 2003.pdf` · `01 Steindl-Rast-99 Names of God Text rev..pdf` · `Common Sense - Manuscript as of 11 12 07.doc` · `You Are Here_SteindlRast.pdf` · `FINAL -Brother David - Formatted text with edits 2017-04-23-1845.pdf` · `99 NAMEN TEXT FÜR K. GASPERI.pdf` · `CREDO -- clean version of text.pdf` · `I Am Because OHNE BILDER.pdf`
- **`libros/_autores.json`** mapea 8 libros en español. Siete a "Br. David", uno a "Gary Fiedel y Karie Jacobson".
- **`armar_corpus.py`**: lee `libros/*.txt` con glob **no recursivo** (no ve subcarpetas), fija `"idioma": "es"` para todo libro, y usa `autores_libros.get(titulo, "Br. David")` — o sea, **cualquier libro sin entrada en `_autores.json` queda atribuido a Br. David por defecto**. Con material multilingüe eso es inventar procedencia. Hay que sacarlo.
- **`etiquetar_taxonomia_v2.py`**: usa `text-embedding-3-small` con `DIM = 512`; umbrales `0.28` (tema), `0.30` (tema secundario), `0.30` (faceta); lee `analisis/Taxonomia_v02_normalizada.xlsx` con hojas `Temas` y `Facetas`; escribe `corpus/fragmentos_con_taxonomia.jsonl`. Tiene modo `--dry`.
- **El libro de las 100 preguntas NO está en Downloads.** Busqué en toda la carpeta. Venía adjunto al mail de Guada del 9/9 pero nunca se guardó.
- **`Metodología para la catalogación de obra de Brother David.pdf`** está suelto en `Downloads`, fuera del proyecto. **Su contenido completo sí lo tengo**: Franco lo pegó en el chat.
- **El shell estuvo caído toda la sesión.** Error: falla el montaje del share de Windows.

---

## 5. Lo que NO está verificado — no asumir ninguna de estas

Esto es lo importante de este documento.

### 5.1 Cifras del corpus — RESUELTO (medido el 10/9)

Contado sobre `corpus/fragmentos.jsonl` con búsqueda de texto (sin shell):

| Fuente | Fragmentos |
|---|---|
| YouTube | **15.367** |
| Web | **6.999** |
| Libros | **1.708** |
| **Total** | **24.074** |

Las tres partes suman exacto el total, así que el conteo cierra.

El "12.456" de `analisis/ordenamiento-de-ideas.md` quedó viejo: web y libros no cambiaron (6.999 y 1.708), lo que creció fue YouTube, de 3.749 a 15.367. **La cifra de 24k que Franco le pasó a Beto es correcta.**

### 5.2 Videos transcriptos — RESUELTO EN PARTE (medido el 10/9)

- `youtube/videos.json` lista **614 videos**.
- Hay **587 archivos** en `youtube/transcripts/`.
- De esos, **3 tienen campo `nota`** y `armar_corpus.py` los saltea: `6U-G6wWmLdo`, `wEme_sWD6qo`, `mVF1lqTt6rw`.
- Quedan **584 transcripciones utilizables** de 614 videos → **faltan ~30, no ~500.**

**Lo de "~500 videos restantes" de las notas de reunión ya no aplica.**

*Sin verificar:* si los 584 están efectivamente dentro del corpus actual, o si algunas transcripciones llegaron después de generarlo. La proporción lo sugiere (15.367 ÷ 584 ≈ 26 fragmentos por video, razonable para trozos de 45 s; si solo hubiera 96 videos serían 160 por video, implausible) — **pero es inferencia, no conteo.** Para confirmarlo hay que contar `documento_id` únicos, y eso necesita shell.

### 5.3 ~~Taxonomía v0.2 — nunca la vi~~ — RESUELTO, ver ESTADO.md §6

Leída completa. 6 temas confirmados, 83 facetas confirmadas. **49 con texto (temas 1-2), 34 vacías (temas 3-6): solo tienen el nombre del subtema.** Procedencia, Se distingue de y Conceptos relacionados vacías en las 83. Detalle y consecuencias en `ESTADO.md`.

*Estado de la mañana, por trazabilidad:*

- **"83 facetas"** sale del mensaje de Franco a Beto ("81 de 83 facetas tienen material"). No lo verifiqué.
- **"6 temas"** es **inferencia mía leyendo el código**, no el archivo. `etiquetar_taxonomia_v2.py` comenta: *"solo filas de tema real: las que tienen número (1..6) en la columna #"*. De ahí deduje 6. **Puede estar mal.**
- **No sé cómo se llaman los 6 temas ni qué dicen las 83 facetas.** Todo el trabajo de etiquetado, las distinciones y el caso "voluntariado" se apoyan en ese contenido y yo no lo leí.
- El único nombre de tema que vi es el de la primera línea del corpus: *"Gratitud como práctica espiritual y camino hacia una vida plena/hacia la felicidad"*, y una faceta: *F005 — "Detenerse · Como entrada al silencio"*.

### 5.4 Los porcentajes del etiquetado

"97,5% con tema", "81 de 83 facetas", "~50% en Gratitud", "93% toca varios temas" salen **todos del mensaje de Franco a Beto**. Son creíbles pero no los recalculé.

### 5.5 El 35% sin autor — RESUELTO (medido el 10/9)

Contando `"autor": null` en `corpus/fragmentos.jsonl`:

| Fuente | Sin autor | Total | % |
|---|---|---|---|
| Web | 3.268 | 6.999 | **46,7%** |
| YouTube | 5.129 | 15.367 | **33,4%** |
| Libros | 0 | 1.708 | 0% |
| **Total** | **8.397** | **24.074** | **34,9%** |

**El 35% que Franco le pasó a Beto es exacto.** Lo nuevo es el desglose: **la web está peor que los videos** en proporción, aunque en volumen absoluto los videos aportan más fragmentos sin atribuir.

Libros da 0% pero **eso no significa que la procedencia esté bien**: `armar_corpus.py` le pone `"Br. David"` por defecto a todo libro sin entrada en `_autores.json`. Es un valor puesto por default, no verificado.

Esta medición es **por fragmento**. `cobertura_catalogacion.py` la calcula **por documento**, que es la unidad de la catalogación y la que hace falta para repartir el trabajo. Sigue sin correr.

### 5.6 Página en libros — RESUELTO, y aparece un riesgo (medido el 10/9)

**El campo `pagina` SÍ está en el corpus.** Leí un fragmento de libro real (línea 22367):

```
{"fragmento_id": "libro:Confiar plenamente en la vida:0000", ..., "pagina": 6}
```

**Pero `armar_corpus.py` no puede generarlo.** Su `frag_base()` no incluye `pagina` y el bucle de libros solo hace `b.update({"texto": chunk})`.

**Cobertura:** 1.696 de los 1.708 fragmentos de libro tienen `pagina`. Faltan 12.

**El generador del campo no está en disco.** Rastreo hecho el 10/9:

- Ningún `.py` de `fva-transcripcion` escribe `pagina` (fuera del que escribí yo esta sesión).
- En `ChatbotVVAA`, `nucleo.py` **consume** `pagina` para mostrar "pág. N", pero no la genera. *(Verificado solo sobre archivos `.py` del repo; un notebook u otro formato no habría aparecido.)*
- `Trash Can/`: la búsqueda no devolvió nada. *(No distingue entre carpeta vacía y carpeta inexistente.)*

Franco dice que no recuerda haber editado `armar_corpus.py`. **Hipótesis, no confirmada:** se generó con un script suelto durante la conversación que se perdió.

**PERO el dato de origen sí está, y eso baja mucho el riesgo.** Los `.txt` de `libros/` **conservan los números de página como líneas sueltas**, restos de la extracción del PDF. Verificado en los 8 libros; ejemplo en `La gratitud, corazon de la plegaria.txt`:

```
39  Amor: un sí a la pertenencia
40  2
41
```

Cantidad de líneas de ese tipo por libro: Confiar 14 · Detenernos 20 · El Arte 6 · El Padrenuestro 8 · **La gratitud 155** · Mirar 16 · Orientación 4 · Responder 22.

*(La dispersión es grande. Sin verificar: si todos los libros están igual de bien paginados, o si algunos perdieron los marcadores en la extracción. Explicaría por qué 12 fragmentos quedaron sin `pagina`.)*

> ### ⚠ RIESGO — real pero acotado
> **El `armar_corpus.py` de la carpeta no reproduce el corpus actual.** Correrlo tal como está borraría `pagina` de 1.696 fragmentos, en silencio.
>
> **Pero es reconstruible**: los marcadores están en los `.txt`, así que se puede reescribir la lógica sin volver a los PDF.
>
> **Antes de tocar el pipeline: copia de seguridad de `corpus/fragmentos.jsonl`.**
> Para los libros en inglés, el camino de menor riesgo sigue siendo **agregarlos al corpus existente sin regenerarlo**.

### 5.7 ~~Los 3 adjuntos del mensaje del 9/9~~ — CONFIRMADO por Franco

Son `Inventario-material-FVA.xlsx`, `Set-dorado-BORRADOR.xlsx` y `Validacion-etiquetado-facetas.xlsx`. Franco no reconoce `Set-dorado-plantilla.xlsx`; puede ser de la sesión perdida.

### 5.8 Archivos que nunca abrí, existiendo en la carpeta

- `distribucion/README.md`
- `web/articulos.jsonl`
- ~~`reembed_openai.py`~~ — **RESUELTO (leído el 10/9).** Usa `text-embedding-3-small` a `DIM = 512` y normaliza los vectores para búsqueda por coseno. **Coincide exactamente con `etiquetar_taxonomia_v2.py`**, así que el etiquetado por taxonomía está corriendo sobre el mismo espacio vectorial. Costo declarado del re-embed completo: ~US$0,10.
- `etiquetar_temas.py` y su salida `fragmentos_con_temas.jsonl` — **probablemente** el paso anterior, superado por la v2. No confirmado.
- `transcribir_youtube.py`, `buscar.py`, `vectorizar.py`, `enviar_frase_del_dia.py`
- `analisis/Set-dorado-plantilla.xlsx` vs `Set-dorado-BORRADOR.xlsx` — **supongo** que plantilla es la que se armó para Amalia y BORRADOR los ~50 casos. No confirmado.
- `Mapa-buscador-actual-vs-plan.docx` y su `-v2`. Del primero conozco el contenido porque leí `analisis/_mapa.js`, que es el script que lo generó. **De la v2 no sé qué cambió.**
- `marca/`, `Trash Can/`

### 5.9 Sincronización con la app — RESUELTO EN PARTE (medido el 10/9)

`ChatbotVVAA\fragmentos.jsonl` tiene **24.074 fragmentos**: el mismo número que el corpus local. **Coinciden en cantidad, que no es lo mismo que estar sincronizados.**

*Sin verificar:* si el contenido es idéntico línea por línea, y la fecha del último push. Eso necesita shell.

**Hallazgo aparte:** el repo de la app tiene dos prototipos que no estaban documentados en ningún lado. **Leí sus docstrings, no el código, y no los corrí: están escritos, no verificados.**

- `prototipo_hibrida.py` — compara tres formas de recuperar sobre el corpus real: vectorial solo (lo de hoy), BM25 solo, e híbrida por **fusión RRF**. Su docstring aclara que **no modifica nada del sistema**: es para ver diferencias y decidir con ejemplos. Necesita `rank_bm25` y la `OPENAI_API_KEY`; sin la key corre igual mostrando solo BM25. Usa `text-embedding-3-small` a 512 dim, igual que el resto.
- `prototipo_distinciones.py` — la penalización por distinciones (tarea 5°). Su docstring aclara que es **la mitad (a) del paso 3**: baja los pasajes que hablan del concepto opuesto. **La mitad (b) —traducir la consulta al vocabulario de Br. David— está pendiente hasta que el panel cargue la columna "Conceptos relacionados".** Corre offline con BM25, sin API; la versión de producción haría lo mismo sobre el espacio vectorial.

De paso, esto confirma que **la taxonomía v0.2 tiene una tabla de Distinciones**, además de Temas y Facetas.

### 5.10 Las cuatro preguntas que Franco dio por cerradas

Franco confirmó (10/9) que están resueltas: los dos archivos que pidió Beto · qué se aprendió del chatbot de Br. David que ya existía · la pregunta disparadora por frase (Lizzie) · la web vista desde UK.

**Sé que están cerradas. No sé con qué respuesta.** La del chatbot anterior podría tener contenido útil.

### 5.11 Archivos bloqueados por LibreOffice

En `analisis/` hay archivos `.~lock.*#`: `Inventario-material-FVA.xlsx`, `Mapa-buscador-actual-vs-plan.pdf`, `Mapa-buscador-actual-vs-plan-v2.pdf`. Puede que estén abiertos en otra máquina con cambios sin guardar. Chequear antes de sobrescribir.

### 5.12 Roles después de la licencia de Amalia

Las notas de reunión dicen que si Amalia no está, Beto continúa la coordinación con los asesores. **No sé si eso está pasando efectivamente.** Amalia entró en licencia el 11/9.

### 5.13 Lo que ningún archivo va a resolver

Lo hablado en las reuniones, el audio de Beto de 3:32, y el razonamiento de Franco sobre qué probó y descartó. Eso se reconstruye preguntándole a él.

---

## 6. Orden de trabajo sugerido

**Con shell:**

1. `wc -l corpus/fragmentos.jsonl` y contar `youtube/transcripts/*.json` → cerrar §5.1 y §5.2.
2. Leer `analisis/Taxonomia_v02_normalizada.xlsx` → cerrar §5.3. Se puede con `python etiquetar_taxonomia_v2.py --dry`, que imprime temas y facetas **sin usar la API**.
3. Leer los .docx de Beto, empezando por `Plan-Busqueda-Corpus-FVA.docx`.
4. Verificar §5.6 (página en libros): `grep -m1 '"fuente": "libro"' corpus/fragmentos.jsonl`.
5. Leer `reembed_openai.py` → confirmar modelo y dimensión (§5.8).
6. Correr `inventario_libros_ingles.py` (necesita `pip install pdfplumber`). **Está sin probar: puede fallar.**
7. Con ese inventario, elegir con evidencia qué versión entra por obra. Decisión ya tomada por Franco: **solo inglés, una versión por obra**; alemán e italiano se archivan sin vectorizar.
8. Correr `cobertura_catalogacion.py`. **Está sin probar: puede fallar.**
9. Extender `armar_corpus.py` para libros multilingües, **sacando el default `autor = "Br. David"`**.
10. Actualizar `ESTADO.md` con las cifras reales y borrar de este handoff cada agujero que se cierre.

**Sin shell:** pedirle a Franco los documentos en PDF y avanzar solo en lectura y redacción. No prometer nada que requiera correr código.

---

## 7. Cómo trabajar con Franco

- Es PM del proyecto, no ingeniero. Explicaciones claras, sin jerga innecesaria.
- Escribe en español rioplatense y prefiere respuestas concisas y directas.
- **Su criterio explícito es no inventar.** Si algo no se puede medir, se dice que no se puede medir. No rellenar con estimaciones.
- Lo que escribe le llega a Beto, a Amalia y a los asesores de contenido. Un número mal citado se propaga.

# Plan: interfaz propia para el chatbot (salir de Streamlit)

*19/10/2026. Para Franco y Beto. Sale de la decisión de Franco del 19/10 («estamos llegando al límite con Streamlit, vamos a tener que migrar en poco a un HTML») y de las cards de Trello «Salir de Streamlit: nueva interfaz», «Montar la herramienta en el VPS de Hostinger» e «Interfaz propia + VPS». Es un plan: no hay código escrito. Los esfuerzos son estimaciones; los precios de hosting son de fuentes de terceros de mediados de 2026 y hay que confirmarlos en la página de cada proveedor antes de pagar.*

---

## 1. Por qué

Streamlit nos sirvió para llegar rápido a una herramienta que funciona de punta a punta. Pero dibuja la pantalla entera de nuevo con cada clic y no deja poner controles propios, y el 19/10 chocamos con ese techo varias veces el mismo día:

- **Editar recorte sin editor visual.** El «Tramo» se edita con cajas de minutos y segundos y botones −1 s / +1 s; no hay línea de tiempo con manijas, ni partir el clip, ni sacar un tramo del medio. Los subtítulos se corrigen en una caja por línea, sin ver el video al lado.
- **Vista previa que no es la real.** La vista previa del estilo de subtítulos es un recuadro HTML aproximado (el video lo dibuja otro programa, libass). El 19/10 Franco notó que «no funcionaba»: el estilo se cortaba por unas comillas y no se aplicaba nada. Se arregló, pero sigue siendo una aproximación, no un cuadro del video.
- **Calendario de la Frase del día sin arrastrar y soltar.** Para mover una frase hay que abrirla, ir a la solapa «Mover / intercambiar» y elegir la fecha en un selector. Streamlit no tiene arrastrar y soltar.
- **La sesión se pierde al recargar.** Recargar la página (F5) o entrar por un link `?vista=` vuelve a pedir usuario y contraseña. No se puede mandar a alguien un link a «este recorte» o «esta pieza para aprobar».
- **Lo que tarda no se actualiza solo.** La tarjeta de un recorte pedido no se refresca cuando el recorte está listo: aparece recién cuando la persona manda otro mensaje o recarga (visto en la prueba del 16/10).
- **La respuesta del chat llega toda junta** después de «Pensando…», en vez de ir apareciendo mientras se escribe.
- **La estética.** Julián lo dijo en la reunión del 19/10: la estética queda para la plataforma nueva. Con Streamlit hay que pelear con CSS inyectado para cada detalle.

**Qué se gana con una interfaz propia:** sesión que sobrevive a recargas y a cerrar la pestaña; links directos a cada pantalla, pieza o recorte; un editor de clips de verdad (línea de tiempo, manijas, partir, quitar tramos, subtítulos al lado del video); arrastrar y soltar en el calendario; vistas previas reales (un cuadro del video con el estilo quemado por el mismo programa que lo corta); respuestas del chat que aparecen a medida que se escriben; tarjetas que se actualizan solas; y diseño propio con la marca de la Fundación.

---

## 2. Qué queda igual y qué cambia

### Lo que NO se toca

El cerebro sigue en Python, tal cual:

| Módulo | Qué hace | Queda |
|---|---|---|
| `nucleo.py` | buscador, system message, herramientas del bot, respuestas | igual (un agregado chico, ver abajo) |
| `db.py` | todo lo que lee y escribe en Supabase | igual |
| `publicar.py` | conectores de WordPress, Instagram, Facebook, YouTube; banco de imágenes | igual |
| `imagen.py` | frase sobre la foto (composición) | igual |
| `newsletter.py` | plantillas, redacción con IA, HTML del mail | igual |
| `recortar_clip.py` | corta, subtitula y da estilo con ffmpeg/libass | igual + cortes múltiples (fase 1) |
| `procesar_clips.py`, `procesar_cola.py`, `programar_frases.py` | los procesos de la nube (cola cada 15 min, recortes, Frase del día) | igual, siguen en GitHub Actions |
| Supabase | tablas `conversaciones`, `publicaciones`, `clips`, `frases`, `config` | igual, sin migraciones nuevas salvo lo de fase 1 |

### Lo que cambia

1. **Se agrega una API** (`api.py`, FastAPI): un archivo de Python que recibe los pedidos de la interfaz nueva y llama a las mismas funciones que hoy llama Streamlit.
2. **Se saca la lógica que hoy vive mezclada con la pantalla.** Hay piezas que no son dibujo y están dentro de los `*_ui.py`: `publicar_ui.roles`, `_cfg`, `_enviar` (sube la imagen compuesta y publica o manda a aprobación), `_hook_registro`, `_con_zona`; `app.guardar` (crea o actualiza la conversación), `app._citadas`; `frases_ui.repartir`; el armado de `clips.edicion` y la nota en `_editor_recorte`. Pasan a un módulo nuevo `servicios.py` que usan las dos interfaces. **Es el trabajo escondido de la fase 0**, y la condición para que Streamlit y la interfaz nueva convivan sin duplicar reglas.
3. **Tres variables globales** que en Streamlit no molestan (un proceso por persona) pero en una API sí (varias personas a la vez en el mismo proceso): `nucleo.USUARIO_ACTUAL` (firma los recortes que pide el bot), `publicar.REGISTRAR_EXTRA` y `publicar_ui.CONTEXTO_REGISTRO`. Pasan a ser parámetros. Si no se cambian, un recorte pedido por Julián podría quedar firmado por Pato.
4. **Streaming del chat:** `nucleo.responder_con_pieza` hoy hace dos llamadas al modelo (decide herramienta → responde). Se agrega una versión que, en la segunda llamada, va devolviendo el texto a medida que llega, y antes avisa «buscando…» y manda las tarjetas.
5. **Configuración:** los usuarios, roles (`APROBADORES`, `PUBLICACION_DIRECTA`), idiomas y switches de canal hoy se leen de `st.secrets`. Pasan a variables de entorno del servidor con los mismos nombres. Los textos fijos en es/en/de (`app._T`) pasan a archivos de traducción de la interfaz.

### Inventario de hoy y cómo se expone

| Pantalla / función de hoy | Funciones de Python que usa | Endpoint propuesto |
|---|---|---|
| **Login** (usuario y contraseña de `[usuarios]` en secrets) y **roles** creador / aprobador / publicación directa | `publicar_ui.roles` → `servicios.roles` | `POST /api/login`, `POST /api/logout`, `GET /api/yo` (usuario, rol, idioma) |
| **Idiomas es/en/de** por usuario (`[idiomas]`; gratefulness = en, dankbarleben = de): textos fijos traducidos, nota de cuenta al bot, tarjetas traducidas, sin newsletter ni botones de recorte en en/de | `nucleo._NOTA_IDIOMA`, `nucleo.traducir_tarjetas` | idioma dentro de `GET /api/yo`; `POST /api/tarjetas/traducir` |
| **Barra lateral: conversaciones** (abrir, renombrar, borrar a la papelera, nueva) | `db.listar_conversaciones`, `cargar_conversacion`, `renombrar`, `borrar_conversacion` | `GET /api/conversaciones`, `GET/PATCH/DELETE /api/conversaciones/{id}` |
| **Chat** con respuesta, «📚 Fuentes (n)» plegadas, tarjetas compactas y «citado en la respuesta» | `nucleo.responder_con_pieza`, `nucleo.titular`, `db.crear_conversacion` / `actualizar_conversacion`, `app._citadas` | `POST /api/chat` (streaming: eventos `estado`, `tarjetas`, `texto`, `pieza`, `fin`) |
| **Tarjetas de video:** «✂️ Pedir el recorte», «📱 Pedir en vertical», «Ver el recorte», «📣 Publicar» | `db.clips_de`, `db.pedir_clip` | `GET /api/clips?videos=…`, `POST /api/clips` |
| **Recuadro de publicar** bajo la respuesta (pieza propuesta por el bot) y **formulario en 3 pasos** (1 · Qué se publica; 2 · Foto y diseño o Formato del video; 3 · Cuándo y enviar), «✉️ Llevar al newsletter» | `publicar.buscar_imagenes_banco`, `imagenes_recientes_banco`, `imagen.componer_imagen`, `publicar.subir_imagen_wordpress`, `publicar.publicar_*`, `db.proponer_publicacion`, `guardar_borrador`, `encolar_publicacion` (vía `servicios.enviar`) | `GET /api/banco?q=&formato=`, `POST /api/imagen/componer` (devuelve la imagen), `POST /api/piezas` (acción: borrador / a aprobación / ver simulado / publicar), `PUT /api/piezas/{id}` |
| **Mis publicaciones** con solapas (Todas · Pendientes · Aprobadas · Publicadas · Borradores · Rechazadas · Pruebas), retomar borrador, descargar HTML del newsletter | `db.listar_mias`, `eliminar_publicacion`, `cancelar_publicacion` | `GET /api/piezas?mias=1&estado=`, `DELETE /api/piezas/{id}`, `POST /api/piezas/{id}/cancelar` |
| **Mis recortes** (tarjetas con estado, video, Abrir, Publicar, confirmo + Borrar) y **Editar recorte** (Tramo, Subtítulos, Estilo, «🔁 Regenerar») | `db.listar_clips`, `db.actualizar_clip`, `db.borrar_clip`, `db.publicaciones_con_video`, `publicar.borrar_media_por_url`, `recortar_clip.leer_srt` / `armar_srt_de_lineas` / `normalizar_estilo` | `GET /api/clips?mios=1`, `GET /api/clips/{id}`, `POST /api/clips/{id}/regenerar` (con la `edicion`), `DELETE /api/clips/{id}`, `GET /api/clips/{id}/cuadro?t=&estilo=` (nuevo: cuadro real) |
| **Newsletter** (plantillas, redactar con IA, editor por bloques, bloque de video, fotos del banco, vista previa, guardar borrador, mandar a aprobación) | `newsletter.vacio`, `redactar`, `armar_html`, `PLANTILLAS`; banco; `db.guardar_borrador`, `proponer_publicacion` | `GET /api/newsletter/plantillas`, `POST /api/newsletter/redactar`, `POST /api/newsletter/html`, `POST /api/piezas` |
| **Panel admin → ⏳ Para aprobar** (cambiar fecha y hora, aprobar, rechazar con nota; newsletter → «lista» + descargar HTML) | `db.listar_a_aprobar`, `aprobar_publicacion`, `rechazar_publicacion`, `actualizar_publicacion` | `GET /api/aprobar`, `POST /api/piezas/{id}/aprobar`, `POST /api/piezas/{id}/rechazar` |
| **Panel admin → 🗓 En cola** (cancelar) | `db.listar_pendientes`, `cancelar_publicacion` | `GET /api/cola`, `POST /api/piezas/{id}/cancelar` |
| **Panel admin → 📒 Registro** (últimas 60) | `db.listar_registro` | `GET /api/registro` |
| **Panel admin → 🗑 Papelera** (restaurar 30 días) | `db.listar_papelera`, `restaurar_conversacion` | `GET /api/papelera`, `POST /api/papelera/{id}/restaurar` |
| **Panel admin → 🎬 Clips** (todo el equipo, Reintentar, estilo por defecto) | `db.listar_clips`, `actualizar_clip`, `obtener_config` / `guardar_config` (`clips_estilo`) | `GET /api/clips?todos=1`, `POST /api/clips/{id}/reintentar`, `GET/PUT /api/config/clips_estilo` |
| **Panel admin → 📅 Frase del día** (interruptor, cómo sale cada día, próximas 14, backlog, repartir, vaciar, agregar, calendario por mes, detalle: texto, mover/intercambiar, cambiar por otra, foto, saltar, vista previa compuesta) | `db.listar_frases`, `frases_sin_fecha`, `frases_pendientes_validacion`, `actualizar_frase`, `crear_frase`, `mover_frase`, `intercambiar_frases`, `fechas_ocupadas`, `candidatas_rotacion`, `resumen_frases`; `frases_ui.repartir` → `servicios`; `programar_frases.componer` | `GET /api/frases?desde=&hasta=`, `GET /api/frases/backlog`, `POST /api/frases`, `PATCH /api/frases/{id}`, `POST /api/frases/{id}/mover`, `POST /api/frases/intercambiar`, `POST /api/frases/repartir`, `POST /api/frases/vaciar`, `GET /api/frases/{id}/vista-previa`, `GET/PUT /api/config/frase_*` |
| **Procesos de la nube** (cola cada 15 min, recortes 4 veces por hora, Frase del día al final de la cola) | `procesar_cola.py`, `procesar_clips.py`, `programar_frases.py` | sin endpoint: siguen en GitHub Actions |

Son unas 45 rutas, casi todas de una o dos líneas que llaman a una función que ya existe.

---

## 3. Arquitectura propuesta

```
navegador ──► herramienta.viviragradecidos.org
                 ├─ /        interfaz web (archivos estáticos: React)
                 └─ /api/…   API FastAPI ─► nucleo · db · publicar · imagen · newsletter · recortar_clip
                                              │
                                              ├─► Supabase (igual que hoy)
                                              ├─► OpenAI (igual que hoy)
                                              └─► WordPress / Meta / YouTube (igual que hoy)
GitHub Actions (igual que hoy): cola cada 15 min · recortes · Frase del día
```

### Interfaz: React con Vite (y TypeScript)

**Recomendación: React + Vite**, con Tailwind para los estilos. Por qué, en cinco líneas:
1. El editor de clips y el calendario son pantallas con mucho estado (manijas, tramos, arrastre); en HTML/JS plano eso se vuelve inmanejable rápido, y React es la forma más común de ordenarlo.
2. Las piezas difíciles ya existen como librerías probadas: wavesurfer.js (línea de tiempo con regiones y manijas), dnd-kit (arrastrar y soltar), React Router (links a cada pantalla).
3. Es lo que la IA escribe mejor: es el stack con más ejemplos, y eso pesa cuando el equipo es una persona asistida por IA.
4. Vite compila a archivos estáticos: no hace falta un servidor de Node; los sirve el mismo servidor de la API.
5. No Next.js: duplica lo que ya hace FastAPI y agrega un segundo servidor que mantener.

TypeScript (en vez de JavaScript) porque el compilador detecta errores del código que escribe la IA antes de que lleguen a la pantalla; no suma complejidad para quien usa la herramienta.

### Autenticación

- **Fase 0:** sesión con **cookie** firmada (httpOnly, segura, dura 30 días). Mismos usuarios que hoy, pero las contraseñas guardadas como hash (la card del VPS ya lo pedía) y una por persona (hoy es una sola para todos). Recargar o volver al otro día no pide login.
- **Objetivo: login con Google restringido a `viviragradecidos.org`.** El servidor verifica el dominio de la cuenta (no alcanza con filtrarlo en la pantalla). Hace falta una **lista corta de excepciones**: la card de Trello menciona `patricio.grehan@gmail.com`, y las cuentas de las comunidades inglesa y alemana (`gratefulness`, `dankbarleben`) no son del dominio: o siguen con contraseña o se agregan por email. El usuario en Supabase pasa a ser el email; hay que mapear los nombres actuales (franco, julian…) para no perder el historial.

### Dónde corre: VPS de Hostinger vs. Render + Vercel

**Dato medido el 19/10** (en la máquina de Franco): el proceso de Python con el corpus cargado (26.435 fragmentos + embeddings) ocupa **~200 MB**, y **~400 MB** con la búsqueda híbrida (BM25) prendida. Sin contar el servidor web, la composición de imágenes ni los picos de cada pedido.

| | **VPS Hostinger (el que ya paga la Fundación)** | **Render (API) + Vercel (interfaz)** |
|---|---|---|
| Costo mensual extra | **$0**: ya está pagado. La card del 23/9 dice que es un **KVM 2** (2 vCPU, 8 GB, 100 GB); la del 1/10 dice KVM 1 (4 GB). **Confirmar en hPanel**; cualquiera de los dos alcanza. Renovación de referencia: KVM 1 ~US$12/mes, KVM 2 ~US$15/mes | Render gratis **no sirve** (ver abajo) → Render Standard **US$25/mes** (2 GB). Vercel Hobby $0, pero sus condiciones lo limitan a uso personal y no comercial; si se interpreta que una fundación no entra, Pro **US$20/mes por usuario**. Total realista: **US$25-45/mes** |
| Plan gratuito | no aplica | Render Free: **512 MB** y se **duerme a los 15 min** sin uso; despertar tarda ~1 min y recarga el corpus. Con ~400 MB medidos, queda al límite de memoria. Render Starter (US$7) tiene los mismos 512 MB: no despierta tarde, pero tampoco alcanza la memoria con holgura |
| Arranque | siempre prendido | Standard: siempre prendido |
| Vista previa real de subtítulos (ffmpeg en el servidor) | sí, se instala ffmpeg | posible en Render con Docker; más trabajo |
| Cookie de sesión | mismo dominio para interfaz y API: sin problemas | dos dominios distintos; los navegadores bloquean cookies entre sitios → hace falta poner los dos bajo `viviragradecidos.org` (subdominios) o un proxy |
| Mantenimiento | **nuestro**: actualizaciones, HTTPS, firewall, backups (la card del VPS tiene la checklist de seguridad). Estimado 1-2 h por mes | lo hacen ellos |
| Deploy | push a `main` → una GitHub Action entra por SSH, baja el código, compila la interfaz y reinicia el servicio (~1 min) | push a `main` → cada uno redespliega solo |
| Cola de GitHub Actions | sigue igual; más adelante se puede pasar a `cron` del VPS | sigue igual |

Fuentes de precios (terceros, julio-septiembre 2026; confirmar en render.com/pricing, vercel.com/pricing y en hPanel): [Render pricing 2026 (temps.sh)](https://temps.sh/blog/render-pricing-2026), [Render pricing explained (livemy.app)](https://livemy.app/blog/render-pricing), [Vercel pricing 2026 (devcloudsoftware)](https://deploycloud-shopify.devcloudsoftware.com/blog/vercel-pricing), [Vercel pricing (schematichq)](https://schematichq.com/blog/vercel-pricing), [Hostinger KVM 1 vs KVM 2 (findstack)](https://findstack.com/resources/hostinger-vps-for-ai-agents), [Hostinger VPS review (desking.app)](https://desking.app/review/hostinger-vps).

**Recomendación: el VPS de Hostinger.** Ya está pagado, la memoria sobra, todo vive en un solo dominio (la cookie y el streaming andan sin vueltas), y es el único que deja hacer la vista previa real de subtítulos sin trabajo extra. El costo es el mantenimiento, que es real pero acotado: el servidor no guarda nada único (código en GitHub, datos en Supabase, videos en WordPress y Drive); si se rompe, se reinstala en una hora. La card del 1/10 ya había llegado a la misma conclusión («no Vercel: el corpus en memoria no entra en serverless»).

**Cola: queda en GitHub Actions.** Funciona, es gratis (el repo es público), y los recortes necesitan hasta 30 min de ffmpeg por pasada. Moverla al VPS no es parte de esta migración.

**Dominio:** `herramienta.viviragradecidos.org` (la card del 23/9 dice `vivir-agradecidos.org`: confirmar cuál). Hace falta acceso al DNS del dominio para crear el subdominio: **averiguar quién lo administra**.

### Streaming de las respuestas

`POST /api/chat` responde con un flujo de eventos (Server-Sent Events): primero «buscando en el material…», después las tarjetas de fuentes (aparecen mientras el bot todavía escribe), después el texto palabra por palabra, al final la pieza propuesta si la hay y el id de la conversación. Si la persona cierra la pestaña a mitad de camino, la conversación se guarda igual cuando termina. En el VPS, nginx lleva una línea de configuración para no retener el flujo.

### Cómo se despliega

Igual que hoy: **push a `main`**. Streamlit Cloud sigue redesplegando la app vieja como hasta ahora, y una GitHub Action nueva actualiza el VPS. Las dos interfaces corren el mismo código de Python, así que un arreglo en `nucleo.py` llega a las dos a la vez.

---

## 4. Orden de migración, pantalla por pantalla

Streamlit sigue funcionando en paralelo durante todas las fases. Las dos usan la misma base: una pieza armada en una aparece en la otra. Las estimaciones son en **días de trabajo asistido por IA** (Claude escribe, Franco prueba y decide), con la vara de lo hecho en octubre (p. ej. el calendario de la Frase del día salió en una tarde en Streamlit); incluyen probar, no las esperas de respuesta del equipo.

### Fase 0 · API, login y servidor — **3 a 4 días**
- **Incluye:** montar el VPS con la checklist de seguridad de la card (usuario sin privilegios, firewall, HTTPS con Let's Encrypt, nginx); `servicios.py` con la lógica que hoy está en los `*_ui.py`; sacar las tres variables globales; `api.py` con login por cookie, `GET /api/yo` y las rutas de lectura; esqueleto de la interfaz (barra lateral, rutas con link propio, idiomas es/en/de, marca); deploy automático con push a `main`.
- **Se puede probar:** entrar, recargar y seguir adentro; abrir un link directo; ver la lista de conversaciones. Streamlit sigue andando igual (se prueba que no se rompió nada: es el riesgo de mover la lógica).
- **Riesgos:** romper Streamlit al mover lógica a `servicios.py` (se mitiga probando cada pantalla de Streamlit con AppTest, como se viene haciendo); acceso al DNS; que el VPS ya tenga otra cosa corriendo (confirmar).

### Fase 1 · Mis recortes con editor visual — **6 a 8 días**
- **Incluye:** lista de recortes que se actualiza sola (sin recargar); editor con el video al lado:
  - **línea de tiempo** con la forma de onda y **manijas** de inicio y fin;
  - **partir** el clip en un punto y **quitar tramos** del medio (p. ej. una pausa o una muletilla);
  - **subtítulos por línea** al lado del video: clic en una línea salta a ese momento; se corrige el texto y, si se quiere, el momento en que entra y sale;
  - **estilo** con **vista previa real**: un cuadro del video con los subtítulos quemados por el mismo libass que hace el corte (`GET /api/clips/{id}/cuadro`), además de una vista aproximada instantánea mientras se tocan los controles.
- **Cambios en Python que hacen falta:** `recortar_clip.cortar` acepta una lista de tramos (hoy uno solo) y los une; los subtítulos se re-sincronizan al unir; `clips.edicion` guarda `tramos: [[ini, fin], …]` en vez de `inicio_ms`/`fin_ms` (los recortes viejos siguen andando). Para mover las manijas **fuera** del recorte actual y para el cuadro real hace falta una copia liviana del video sin subtítulos y con margen antes y después: `procesar_clips.py` la sube al cortar (un archivo chico más por recorte en WordPress). Los recortes hechos antes de eso se editan solo dentro de su tramo.
- **Se puede probar:** Julián corrige una palabra, saca una pausa del medio y cambia el estilo viendo el cuadro real; a los ~15 min tiene el video nuevo. Es la primera pantalla para el equipo: se le pasa el link a Julián y Pato mientras el resto sigue en Streamlit.
- **Riesgos:** el corte con varios tramos es lo más delicado (sincronía de audio y subtítulos en los empalmes); el espacio en WordPress por las copias livianas (se borran junto con el recorte); la vista previa real tarda unos segundos por cuadro.

### Fase 2 · Chat — **3 a 4 días**
- **Incluye:** chat con streaming, conversaciones (nueva, abrir, renombrar, borrar a la papelera), fuentes plegadas con «citado en la respuesta», tarjetas traducidas en en/de, botones de recorte en las tarjetas de video que cambian solos a «Ver el recorte» cuando está listo, botón «Publicar» que por ahora abre la pieza en Streamlit (hasta la fase 3).
- **Se puede probar:** las mismas consultas del set dorado dan las mismas fuentes que Streamlit (el buscador no cambia); la respuesta aparece mientras se escribe; una cuenta en inglés ve todo en inglés.
- **Riesgos:** que el streaming cambie algo de lo que hoy hace `responder_con_pieza` (herramientas, pieza propuesta, recortes pedidos por el bot): se compara contra la versión sin streaming con las 51 consultas del set dorado.

### Fase 3 · Publicar, aprobar y Mis publicaciones — **5 a 6 días**
- **Incluye:** recuadro bajo la respuesta y formulario en 3 pasos (canal, texto, banco de imágenes, frase sobre la foto con vista previa real de `imagen.componer_imagen`, video de un recorte, fecha); Mis publicaciones con solapas y retomar borradores; Panel admin: Para aprobar, En cola, Registro, Papelera y Clips. Links directos a cada pieza (p. ej. el aprobador recibe «…/aprobar/123»).
- **Se puede probar:** la prueba de Julián (historia + post de IG + post de FB) hecha entera en la interfaz nueva, en simulado y después en real con Franco presente.
- **Riesgos:** es la pantalla más grande (`publicar_ui.py` tiene 1.265 líneas) y la que publica de verdad: Instagram y YouTube están en **real**. Arrancar con un usuario que solo tenga simulado y comparar pieza por pieza contra Streamlit antes de habilitar la publicación directa.

### Fase 4 · Newsletter y Frase del día — **4 a 5 días**
- **Incluye:** editor de newsletter con vista previa del mail tal cual (el mismo HTML de `newsletter.armar_html`) y descarga para Perfit; Frase del día con **calendario de arrastrar y soltar** (soltar una frase sobre un día libre la mueve, sobre uno ocupado las intercambia; desde el backlog se arrastra a un día), próximas 14, backlog con buscador, repartir, vista previa compuesta, interruptor y configuración.
- **Se puede probar:** Beto ve el mes, mueve tres frases arrastrando, y la cola publica la del día siguiente igual que hoy (la cola no cambia).
- **Riesgos:** pocos; la salida automática no depende de la pantalla. Si para entonces está definida la herramienta de mail para la Frase del día, entra como un canal más (eso es trabajo aparte).

### Fase 5 · Apagar Streamlit — **1 a 2 días + 2 semanas de convivencia**
- **Incluye:** dos semanas con todos usando solo la interfaz nueva y Streamlit como respaldo; después, apagar la app de Streamlit Cloud, borrar `app.py` y los `*_ui.py` (quedan en git), activar el login con Google si se decidió.
- **Se puede probar:** que nadie entró a Streamlit en esas dos semanas (se ve en `conversaciones` y `publicaciones` por origen, si se agrega esa marca en la fase 0).
- **Riesgos:** que alguien dependa de algo que no se migró; por eso el inventario de la sección 2 es la lista de control.

---

## 5. Costos

| | Hosting por mes | Notas |
|---|---|---|
| Hoy (Streamlit Cloud) | $0 | |
| **VPS Hostinger (recomendado)** | **$0 extra** (ya pagado; renovación de referencia ~US$12-15/mes según el plan) | + 1-2 h/mes de mantenimiento |
| Render Standard + Vercel Hobby | ~US$25 | Vercel Hobby con la duda del uso no comercial |
| Render Standard + Vercel Pro | ~US$45 (Pro es por usuario; con uno alcanza) | |
| Supabase, OpenAI, GitHub Actions, WordPress | sin cambios | |

**Tiempo total: 22 a 29 días de trabajo** (fases 0 a 5), más las dos semanas de convivencia. Con revisión de cada fase por Franco y el equipo, y sin pisar la campaña piloto, son **unas 7 a 9 semanas de calendario**. Fase 0 + fase 1 (lo que más pidieron: el editor de clips) son **9 a 12 días**.

---

## 6. Decisiones de Franco o Beto

1. **Hosting:** VPS de Hostinger (recomendado) o Render + Vercel (US$25-45/mes, sin mantenimiento propio). Confirmar en hPanel si es KVM 1 o KVM 2 y si ya corre algo ahí.
2. **Cuándo arrancar:** propuesta: fase 0 la semana del **2/11**, cuando la campaña «Gratitud en Acción» ya esté en marcha (plan el 26/10). Ojo con el **15/11** (evento; Julián tomado) y con el **token de Instagram que vence ~22/11** (renovarlo no depende de la migración).
3. **Login con Google:** sí o no, y cuándo (en la fase 0 o al apagar Streamlit). **Decidido por Franco el 19/10:** entran las cuentas que terminan en el dominio de la Fundación **más una lista de autorizados** (para Patricio, las comunidades en/de, etc.), administrable desde el Panel admin. Si es sí: quién crea el proyecto en Google Cloud con la cuenta de FVA, y la lista de excepciones (Patricio, cuentas en/de).
4. **Stack:** React + Vite (recomendado) o HTML/JS plano.
5. **Cola:** sigue en GitHub Actions (recomendado) o se muda al VPS más adelante.
6. **Dominio:** `viviragradecidos.org` o `vivir-agradecidos.org`, y quién da acceso al DNS.

---

## 7. Lo que NO entra en la migración

- **El buscador:** ni ranking, ni reranker, ni búsqueda híbrida, ni set dorado. `nucleo.py` responde igual en las dos interfaces.
- **El corpus:** ni fragmentos nuevos, ni re-vectorizar, ni libros multilingües.
- **Los conectores:** WordPress, Instagram, Facebook y YouTube quedan como están (`publicar.py`); tampoco WhatsApp ni el envío directo a Perfit.
- **El system message y las herramientas del bot** (salvo el streaming de la respuesta).
- **Funciones nuevas** que no existen hoy: el recorte **automático** de silencios (estilo Riverside), el componente «Gratitud en Acción» por frase, el modo composición (T6), el *input* sistematizado del chat que pidió Beto, el bot embebido en el sitio. La interfaz nueva las hace posibles, pero cada una es su propio trabajo después.
- **Mudar la cola** de GitHub Actions al VPS.
- **El nombre del bot** (sigue pendiente; no bloquea).

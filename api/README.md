# API HTTP del asistente

API en FastAPI (`api/`) sobre los módulos de negocio de la raíz del repo (`nucleo.py`, el paquete `db/`, `publicar.py`,
`programar_frases.py`…). La usa la web (`web/`, React en Vercel) y corre en Render con Docker (`api/Dockerfile`, `render.yaml`).
Hace login y sesión, el chat con streaming, conversaciones (papelera, Word/Excel), «Mis recortes» con el editor visual,
Publicar / Mis publicaciones / Aprobación, la Frase del día, el Newsletter, proyectos y compartidos, cuentas y lista blanca,
Administración (Dashboard, Servicios y costos, Salud). La cola de publicación (`procesar_cola.py`) corre aparte en GitHub Actions
(`.github/workflows/cola.yml`) con los mismos módulos. La app de Streamlit se dio de baja el 2/11/2026.

Plan original de la interfaz propia: `docs/analisis/plan-interfaz-propia-2026-10.md`. Cómo se hizo cada cosa y cuándo:
`docs/HANDOFF.md`.

## Qué hay

| Archivo | Qué hace |
|---|---|
| `main.py` | la app FastAPI: carga el corpus una vez al arrancar y define los endpoints |
| `chat.py` | el chat con streaming (SSE): réplica paso a paso de `nucleo.responder_con_pieza` con la segunda llamada al modelo en streaming; arma las tarjetas de fuentes (traducción en/de, estado de los recortes, «citada») |
| `auth.py` | cookie de sesión firmada (HttpOnly, SameSite, 30 días), login por usuario/contraseña (22/10: primero la tabla `usuarios`, después secrets), login con Google |
| `roles.py` | roles (creador → aprobador → admin) a partir de la columna `rol` de la tabla `usuarios` (3/11: ya no hay listas en el entorno); quien aprueba también publica sin aprobación |
| `cuentas.py` | (22/10) cuentas: «¿Primera vez?», cambiar mi contraseña, administración de usuarios y lista blanca (solo admins), registro de cambios |
| `migraciones/historicas/usuarios_y_lista_blanca.sql` | (22/10) tablas `usuarios` y `usuarios_cambios`; `autorizados` pasa a lista blanca (rol admin, nota) |
| `config.py` | variables de entorno; en local carga `.streamlit/secrets.toml` con `secretos.py` (el cargador único, también de la cola y los scripts) |
| `variables_entorno.py`, `generar_config.py` | (3/11) la lista ÚNICA de variables: de ahí salen `render.yaml` y `cola.yml` (`python api/generar_config.py`) y la fila «variables» de `/salud/servicios` |
| `migraciones/historicas/autorizados_login_google.sql` | tabla `autorizados` (email, rol, agregado_por, creado) para el login con Google |
| `recortes.py` | router de recortes (fase 1): validaciones del tramo y `edicion["segmentos"]` |
| `chat_rutas.py` | router del chat (fase 2): renombrar / papelera / restaurar, `GET …/mensajes/{n}/docx\|xlsx` (usa `documentos.py`, el módulo de Word/Excel), `POST /recortes` (= botones «Pedir el recorte» con las validaciones del chat), `GET /banco`, `GET /publicaciones/modos`, `POST /publicaciones/borrador` y `/a-aprobar`; (2/12) `GET`/`PUT /chat/preferencias` (el panel de preferencias del chat) |
| `preferencias.py` | (2/12, Franco) preferencias del chat por persona (`usuarios.preferencias`, jsonb): defaults, validación, los popes del corpus (autores con ≥ 100 fragmentos que no son Br. David) y la nota «PREFERENCIAS DE ESTA PERSONA» que `chat.generar` le suma al modelo |
| `publicar_rutas.py` | (22/10, fase 3) Publicar, Mis publicaciones y Aprobación desde la web: formulario, envío, Mis publicaciones y panel de aprobación sobre `publicar.py`, `imagen.py` y `db/`. Instala el hook de registro de `publicar.py` (`REGISTRAR_EXTRA`) UNA vez, leyendo de una contextvar quién envía |
| `salud.py` | (22/10) `GET /salud` (health check) y la base de la pantalla «Salud» / Dashboard de Administración: `/salud/servicios` (13 chequeos con ok / aviso / error y «qué hacer» + bloque `capacidad`), `/salud/historial`, `/salud/capacidad`. Guarda cada corrida en `salud_historial` |
| `admin_rutas.py` | (22/10, noche) lo que las pantallas Dashboard · Servicios y costos · Configuración de la web necesitan (solo admins): `GET /admin/resumen` (última corrida de Salud + costo del mes y del anterior), `GET /admin/uso?dias=7\|28\|90` o `?mes=AAAA-MM` (por persona, también quien no hizo nada; por semana; lo último; costo por persona), `GET /admin/costos` (por persona, por día, por modelo y para qué, 6 meses), `GET/PUT/DELETE /admin/servicios`, `GET/PUT /admin/config` (precios con fuente obligatoria, presupuesto, umbrales, uso manual de Vercel, Frase del día; cada cambio queda en `usuarios_cambios` con acción `config` / `servicio_*`, de → a). Pruebas en `tests/test_admin_rutas.py` (24, con `db` simulado); 132 en total |
| `metricas_rutas.py` | (8/11, Franco; pedido de Beto) pestaña «Métricas» de Gestión (Aprobación), para quienes aprueban y admins; contrato en `web/maquetas/metricas-contrato.md`: `GET /admin/metricas/campanas?dias=90\|mes=AAAA-MM` (campañas = Proyectos con sus piezas por canal y estado + última métrica de cada pieza), `GET /admin/metricas/canales` (una tarjeta por canal: estado de la conexión, números, enlace, lo anotado a mano), `POST /admin/metricas/actualizar` (captura Instagram y Facebook ahora; nunca 500 por Meta), `PUT /admin/metricas/manual` (anota números a mano, queda en `usuarios_cambios` como `metricas_manual:<ref>`), `GET/POST /admin/metricas/resumen` (resumen con IA de una campaña), `GET /admin/metricas/asesor/apertura?dias=` (mensaje del asesor al abrir, una vez por día) y `POST /admin/metricas/asesor` (conversación con el asesor de campañas). Lógica en `metricas.py`, `metricas_meta.py`, `metricas_asesor.py`; tabla `metricas` (migración `20261108_1200_metricas.sql`, a mano); la cola captura cada hora. Pruebas en `tests/test_metricas.py` |
| `migraciones/historicas/salud_historial.sql`, `migraciones/historicas/fragmentos_emb_pgvector.sql` | (22/10) tabla del historial de salud; extensión `vector`, tabla `fragmentos_emb`, índice HNSW y funciones `match_fragmentos*`, `match_lexico`, `tamano_base` (todas aplicadas en Supabase el 22/10) |
| `recortes.py` | router de recortes (fase 1): validaciones del tramo y `edicion["segmentos"]` (pedazos conservados, en orden de salida; 22/10: sin solaparse, ≥ 0,5 s cada uno, total 2 s–3 min) |
| `tests/` | pytest + httpx, sin OpenAI ni Supabase (Supabase simulada con monkeypatch sobre `db`); 1 prueba real marcada `real`. `servidor_simulado.py` levanta la API con la tabla en memoria para probar la web. `python -m pytest api/tests -q` desde la raíz; CI en `.github/workflows/ci.yml` |
| `ejemplos.http` | llamadas de ejemplo (REST Client / curl) |
| `Dockerfile` | (la lista de dependencias es `requirements.txt` de la raíz) para desplegar en cualquier hosting que acepte un contenedor |

En `db/` (antes `db.py`) se agregaron (sin cambiar las existentes): `cargar_conversacion_de`, `autorizado`,
`listar_autorizados`, `agregar_autorizado`, `quitar_autorizado`, `restaurar_conversacion_de`. En la raíz, `documentos.py` (22/10)
tiene `md_a_docx`, `tablas_md` y `tablas_a_xlsx`, que antes vivían en la app vieja.

## Endpoints

| Método y ruta | Quién | Qué devuelve |
|---|---|---|
| `GET /salud` | nadie | ok, fragmentos cargados, Supabase sí/no, modelo, si está configurado Google y el `google_client_id` (lo usa el botón de la web; no es secreto); (22/10) más `version`, `arranque`, `vectores` |
| `GET /salud/servicios` (`?guardar=0`) | admins, o `?token=SALUD_TOKEN` / cabecera `X-Salud-Token` | (22/10) `{creado, estado, chequeos: [{nombre, estado, detalle, que_hacer, desde, …}], capacidad: [...], ms}`; guarda la corrida en `salud_historial` |
| `GET /salud/capacidad` | ídem | solo el bloque `capacidad` (uso vs. límite del plan por proveedor) |
| `PUT /salud/capacidad/config` `{umbrales_planes?, presupuesto_openai_usd?, vercel_uso_manual_gb?}` | admins | guarda esas claves en `config` |
| `GET /salud/historial` (`?limite=`) | ídem | las últimas corridas guardadas (incluye las filas `arranque`) |
| `POST /login` `{usuario, clave}` | — | pone la cookie; devuelve lo mismo que `/yo` |
| `POST /login/google` `{id_token}` | — | verifica el token con Google; admite si el email termina en `DOMINIO_FVA` o está en `autorizados` |
| `POST /logout` | — | borra la cookie |
| `GET /yo` | con sesión | `{usuario, origen, idioma, rol: {nombre, crea, aprueba, publica}}` |
| `GET /conversaciones` | con sesión | `[{id, titulo, actualizado}]` de la persona (sin papelera) |
| `GET /conversaciones/{id}` | dueño | la conversación con los mensajes normalizados y, en cada respuesta, `tarjetas` |
| `POST /conversaciones/{id}/mensajes` `{texto, stream?}` | dueño (`id` = `nueva` abre una) | la respuesta del bot; con `stream: true` o `Accept: text/event-stream`, SSE |
| `PATCH /conversaciones/{id}` `{titulo}` · `DELETE /conversaciones/{id}` · `POST …/restaurar` | dueño | renombrar · a la papelera (30 días, `db.borrar_conversacion`) · sacarla de la papelera |
| `GET /conversaciones/{id}/mensajes/{n}/docx` · `…/xlsx` | dueño | la respuesta `n` como Word · sus tablas como Excel (una hoja por tabla); 404 si no es una respuesta del bot o no tiene tablas |
| `GET /conversaciones/{id}/recortes` | dueño | los clips (cualquier estado) de los videos citados en la conversación; la web lo consulta cada minuto mientras alguno está en proceso |
| `POST /recortes` `{video_id, inicio_ms, fin_ms, formato, titulo}` | con sesión | = «✂️ Pedir el recorte» / «📱 Pedir en vertical»: `db.pedir_clip` firmado por la persona; valida fin > inicio y menos de 15 min (como `nucleo` 'pedir_recorte'); si ya existía, `ya: true` con su estado |
| `GET /banco?consulta=&formato=` | con sesión | fotos del banco de WordPress (`publicar.buscar_imagenes_banco`); sin WordPress configurado, `[]` |
| `GET /publicaciones/modos` | con sesión | el modo de cada canal (`publicar.Config(os.environ)`), si la persona publica en real y a qué canales puede mandar a aprobación |
| `POST /publicaciones/borrador` · `POST /publicaciones/a-aprobar` (cuerpo: canal, titulo, texto, imagen_url, fecha, hora, texto_imagen, firma, imagen_busqueda, borrador_id) | con sesión | = «💾 Guardar borrador» (`db.guardar_borrador`, con el dict `pieza` que el formulario sabe retomar) · = «📨 Enviar a aprobación» (`db.proponer_publicacion`; solo WordPress/Instagram/Facebook con el canal real en `real` o `borrador`; texto plano en redes; el borrador retomado se elimina) |
| `GET /recortes` (`?equipo=1`, `?todos=1`, `?buscar=`) | con sesión (`todos`: aprobadores) | «Mis recortes» / «Del equipo» (listos de otras personas) / Panel admin → Clips, con `propio`, `puede_editar`, `puede_borrar`, `miniatura`, `duracion_ms`, `estado_texto` |
| `GET /recortes/opciones` | con sesión | tipografías, tamaños, colores, fondos, posiciones (`recortar_clip`), límites del tramo, estilo del equipo |
| `GET /recortes/estilo-defecto` · `PUT` | con sesión · aprobadores | config `clips_estilo` |
| `GET /recortes/{id}` | con sesión | el recorte + `lineas` (SRT parseado), `estilo_actual`, `srt_corregido` |
| `POST /recortes/{id}/edicion` | dueño o aprobador | = «🔁 Regenerar»: guarda `clips.edicion` (`inicio_ms`, `fin_ms`, `segmentos`, `lineas`/`srt`, `estilo`, `quitar_pausas`, `descartar_srt`), valida el tramo, estado 'pedido' |
| `DELETE /recortes/{id}` · `GET /recortes/{id}/usos` | dueño o aprobador | = «🗑 Borrar» (archivo de WordPress + fila) · piezas que usan el video |
| `POST /recortes/{id}/reintentar` | aprobadores | = «↻ Reintentar» |
| `GET /publicaciones` (`?todos=1`) | con sesión (`todos`: aprobadores) | «Mis publicaciones»: piezas + solapas por estado (o el registro completo) |
| `GET /autorizados` | aprobadores | la lista blanca (solo lectura; la administración está abajo) |
| `POST /cuentas/verificar` `{email}` | — | «¿Primera vez?» paso 1: si ese email puede crear cuenta (dominio o lista blanca), o si ya tiene una cuenta sin clave (`usuario` fijado) |
| `POST /cuentas/primera-vez` `{email, usuario, clave}` | — | paso 2: crea la fila en `usuarios` con el rol de la lista blanca (o creador) y pone la cookie |
| `POST /cuentas/clave` `{actual, nueva}` | con sesión | cambia mi contraseña (si estoy en la tabla y tengo clave) |
| `GET /admin/usuarios` | admins | `{usuarios: [...sin hash, con tiene_clave y clave_temporal]}` |
| `POST /admin/usuarios` `{usuario, email?, nombre?, rol, clave: sin|temporal}` | admins | crea; con `temporal` devuelve `clave_temporal` UNA vez |
| `PATCH /admin/usuarios/{id}` `{nombre?, email?, rol?, activo?}` | admins | cambia rol, nombre, email, activa/desactiva (no a uno mismo ni al último admin activo) |
| `POST /admin/usuarios/{id}/renombrar` `{usuario}` | admins | cambia el nombre de usuario y lo actualiza en conversaciones, publicaciones, clips y uso_openai |
| `POST /admin/usuarios/{id}/clave` `{modo: temporal|sin_clave}` | admins | resetea la contraseña: temporal (se muestra una vez, obliga a cambiarla) o sin clave (la crea desde «Primera vez») |
| `DELETE /admin/usuarios/{id}` | admins | borra la cuenta (no a uno mismo ni al último admin) |
| `GET /admin/lista-blanca` · `PUT` `{email, rol, nota}` · `DELETE /admin/lista-blanca/{email}` | admins | la lista blanca (emails de fuera del dominio que pueden crear cuenta / entrar con Google, con rol y nota) |
| `GET /admin/cambios` | admins | registro de quién hizo cada cambio (`usuarios_cambios`) |

| `GET /publicar/opciones` | con sesión | (fase 3) logos, tipografías, pesos, posiciones, alineaciones, formatos de `imagen.py`; por canal `modo_real` y `modo` (el que ve esta persona: quien no publica en real ve todo simulado), `a_aprobar`; `publica`, `aprobadores` |
| `POST /banco/subir` (multipart `archivo`, `titulo`) | con sesión | sube una imagen a la biblioteca de WordPress (`publicar.subir_imagen_wordpress`, modo real de WP); en simulado/apagado `ok: false` con el aviso |
| `POST /publicar/componer` `{imagen_url, texto_imagen, firma, formato, tipografia, peso, posicion, alineacion, logo, posicion_logo}` | con sesión | la foto con la frase encima (`imagen.componer_imagen`), `image/jpeg`; caché de las últimas 24 |
| `POST /publicar/borrador` (todos los campos del formulario + `borrador_id`) | con sesión | = «💾 Guardar borrador» con el diseño completo (el dict `pieza` que el formulario retoma) |
| `POST /publicar/a-aprobar` | con sesión | = «📨 Enviar a aprobación»: compone y sube la imagen a WordPress si hay frase/logo y «Publicar así», deja la pieza `a_aprobar` con `texto_imagen`, `formato` (cuadrado/vertical/historia o reel/historia) y `video_url`; elimina el borrador retomado |
| `POST /publicar/enviar` `{..., modo: real o simulado}` | con sesión (`real`: 403 siempre, desde el 5/11 nadie publica directo) | = «Enviar a <canal>» / «👁 Ver simulado»: compuesta a WP, cola si hay fecha y el canal no programa solo (Instagram siempre; Facebook fuera de real), o el conector; en simulado no sube nada y queda `prueba` en el registro. YouTube solo con un recorte (`video_url`); subir un archivo de video sigue en Streamlit |
| `GET /publicaciones/{id}` · `DELETE` | dueño o aprobador · dueño | la pieza decorada + `pieza` para retomar («✏️ Retomar») · = «🗑 Eliminar» (`db.eliminar_publicacion`: propias y en `db.ELIMINABLES`) |
| `GET /aprobacion/para-aprobar` | aprobadores | las `a_aprobar` con `fecha_sugerida`/`hora_sugerida` (la pedida o ahora + 20 min, hora Argentina) y el modo real de cada canal |
| `POST /aprobacion/{id}/aprobar` `{fecha, hora}` · `…/rechazar` `{nota}` | aprobadores | = «✅ Aprobar y programar» (pasa a `pendiente` con la fecha elegida y el modo real; newsletter → `lista`) · = «✖ Rechazar» |
| `GET /aprobacion/cola` · `POST /aprobacion/{id}/cancelar` | aprobadores | las `pendiente` · = «Cancelar» |
| `GET /aprobacion/registro` | aprobadores | las últimas 60 sin subidas/pruebas/borradores (`NO_SON_PIEZAS`) |
| `GET /aprobacion/papelera` · `POST /aprobacion/papelera/{id}/restaurar` | aprobadores | conversaciones borradas por cualquiera · = «↩ Restaurar» |

Las filas de `GET /publicaciones` (y las de arriba) vienen **decoradas** (`publicar_rutas.decorar`): `estado_texto`, `canal_texto` (Blogpost…),
`video_url`, `texto_imagen`, `formato`, `nota`, `propuesta_por`, `aprobada_por/en`, `rechazada_por/en`, `cancelada_por`, `ver_url` (permalink o link
de lo que salió), `link_editar`, `error_texto`, `eliminable`, `retomable`, `plantilla` (newsletter).

Documentación interactiva en `/docs` (Swagger) cuando la API está corriendo.

### El chat en streaming

`POST /conversaciones/nueva/mensajes` con `Accept: text/event-stream` manda eventos `event: …` / `data: {json}`:

1. `inicio` `{conversacion_id, titulo}` (null si es nueva)
2. `estado` `{texto: "pensando"}` y después `{texto: "buscando", herramienta: "buscar_material"}` por cada herramienta
3. `fuentes` `{tarjetas: [...]}` apenas termina la búsqueda, **antes** de que el bot escriba
4. `pieza` `{canal, titulo, texto, …}` si el bot llamó a `proponer_publicacion`
5. `texto` `{delta: "…"}` muchas veces: la respuesta a medida que llega
6. `fin` `{conversacion_id, titulo, texto, pieza, tarjetas, mensaje}`: la conversación ya quedó guardada en Supabase

Cada tarjeta trae lo que hoy dibuja la app: `tag`, `titulo`, `texto`, `autor`, `fuente`, `ir` (link al segundo o al
párrafo), `citada` (el bot la nombró en la respuesta), `traduccion` (cuentas en/de) y, en los videos, `recortes`
`{horizontal, vertical}` con el estado del clip de ese tramo (null si nadie lo pidió).

Las herramientas del asistente (`nucleo.TOOLS`): `buscar_material`, `proponer_publicacion`, `pedir_recorte`,
`estado_recortes`, `analizar_corpus`. Los recortes que pide el bot quedan firmados por la persona de la sesión.

## Usuarios, contraseñas y roles (22/10)

- **Tabla `usuarios`** (Supabase, migración `migraciones/historicas/usuarios_y_lista_blanca.sql`): `usuario` (único, minúsculas), `email`
  (único, puede faltar), `nombre`, `rol` (creador | aprobador | admin), `clave_hash` (bcrypt; null = «sin clave»),
  `clave_temporal`, `activo`, `creado`, `actualizado`, `ultimo_login`, `creado_por`. Las contraseñas nunca se guardan en claro.
- **Lista blanca** = tabla `autorizados` (email, rol, nota, agregado_por). Regla: un email `@DOMINIO_FVA` puede crear cuenta y entrar
  con Google siempre; cualquier otro, solo si está en la lista. El rol de la lista es el rol con el que nace la cuenta.
- **Cómo se crea una cuenta**: (a) «¿Primera vez? Creá tu cuenta» en la web: email → si puede, elige usuario (3 a 40 caracteres,
  minúsculas, números, `. _ -`) y contraseña (8+, letras y números) → fila creada y sesión iniciada; (b) «Acceder con Google»: la
  primera vez crea la fila sola (usuario = el email, salvo que exista un usuario viejo del dominio con ese nombre y sin email: se le
  asigna el email); (c) un admin la crea desde Administración, sin clave (la persona la crea desde «Primera vez» con su email) o con
  clave temporal. **Sin verificación por mail** (no hay servicio de mail): pendiente.
- **Una sola fuente (3/11)**: `auth.login_clave` mira solo la tabla `usuarios`. Se sacó el fallback a `[usuarios]` de secrets y a `USUARIOS_JSON`, y con él `importar_usuarios.py`: las 8 cuentas que había ya estaban en la tabla. Si la base no responde, el login da 503.
- **Rol**: sale de la columna `rol` de la tabla (`roles.roles_de_fila`); aprobador y admin publican sin aprobación. Para cambiar el permiso de alguien: Administración → Usuarios. La fila se relee cada 30 s (`cuentas.CACHE_SEG`):
  un cambio de rol o una desactivación tardan como mucho eso en aplicarse a una sesión abierta.
- **Protecciones**: un admin no puede quitarse el rol admin, desactivarse ni borrarse; tampoco dejar la tabla sin ningún admin activo.
  Todo cambio de un admin queda en `usuarios_cambios` (nunca con claves).
- **Clave temporal**: `GET /yo` devuelve `debe_cambiar_clave: true` y la web no deja usar nada hasta cambiarla (`/cuenta`). La API no
  bloquea los demás endpoints en ese estado (decisión simple; si hace falta, se agrega en `auth.sesion`).

## Correr en local

Desde la **raíz del repo** (no desde `api/`):

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
```

Lee `.streamlit/secrets.toml` si existe (nombre histórico del archivo local de secretos; lo carga `secretos.py` y avisa si no lo encuentra), así que con los mismos secrets anda sin configurar nada
más. Arranca en unos 10 s (carga del corpus). Probar: abrir http://127.0.0.1:8000/docs, o los ejemplos de
`ejemplos.http`. Con otro archivo de secrets: `FVA_SECRETS=/ruta/secrets.toml`.

Pruebas:

```bash
python -m pytest api/tests -q -m "not real"
```

```bash
OPENAI_API_KEY=... python -m pytest api/tests -q -m real -s
```

## Variables de entorno

La lista completa y vigente está en `api/variables_entorno.py` (de ahí salen `render.yaml` y `cola.yml`; `/salud/servicios` avisa cuáles faltan en Render, que no sincroniza las variables solo). En un servidor se cargan como variables de entorno; en local, del `secrets.toml`.

| Variable | Para qué | Obligatoria |
|---|---|---|
| `OPENAI_API_KEY`, `ASISTENTE_MODELO` | el modelo (como hoy) | sí |
| `SUPABASE_URL`, `SUPABASE_KEY` | conversaciones, clips, publicaciones, autorizados | sí (sin ellas anda el chat pero no guarda) |
| `SUPABASE_KEY_COLA` | (3/11) clave acotada SOLO para la cola de GitHub Actions (rol de Postgres `cola` con permisos sobre `publicaciones`, `frases`, `frase_envios`, `config`, `clips`; `db/_cliente.py` la prefiere a `SUPABASE_KEY` si existe). La API de Render no la usa. Cómo crearla: encabezado de `api/migraciones/manual_cola_rol.sql` y `api/generar_clave_cola.py` | no (sin ella la cola sigue con `SUPABASE_KEY`) |
| `BCRYPT_RONDAS` | costo del hash de las contraseñas (default 12; los tests usan 4) | no |
| `IDIOMAS_JSON` | `{"gratefulness": "en"}`: reemplaza `[idiomas]` (si falta, valen los defaults) | no |
| `SESION_SECRETO` | firma de la cookie de sesión; una cadena larga al azar | **sí en producción** (si falta se genera una al arrancar y las sesiones mueren al reiniciar) |
| `COOKIE_SEGURA` | `1` detrás de HTTPS (cookie `Secure`) | sí en producción |
| `COOKIE_SAMESITE` | `lax` (default) si interfaz y API comparten dominio; `none` + `COOKIE_SEGURA=1` si están en dominios distintos | no |
| `GOOGLE_CLIENT_ID` | el client id del proyecto de Google Cloud (login con Google). Sin él, `/login/google` responde 503 | no |
| `DOMINIO_FVA` | dominio de la Fundación cuyas cuentas entran solas (ej. `viviragradecidos.org`). Vacío = solo la lista `autorizados` | no |
| `BUSQUEDA_HIBRIDA`, `RERANK_*`, `CONCEPTOS_URL`, `DISTINCIONES_URL`, `EXPANSION_CONSULTA`, `CONTEXTO_CHARS`, `LIMPIEZA_EXTRA`, `DATOS_FIJOS_URL` | interruptores del buscador, como hoy | no |
| `API_CARGAR_CORPUS` | `0` para arrancar sin cargar el corpus (tests) | no |
| `VECTORES` | (22/10) `local` (default: embeddings `.npy` en memoria) o `supabase` (pgvector, tabla `fragmentos_emb`). Ver «Búsqueda en Supabase» | no |
| `LEXICO` | (22/10) `local` (default: BM25 en memoria) o `supabase` (texto de Postgres). Solo cuenta con `BUSQUEDA_HIBRIDA=1` | no |
| `VECTORES_K` | cuántos candidatos pide cada búsqueda a Postgres en modo supabase (300) | no |
| `SALUD_TOKEN` | token para consultar `/salud/servicios` desde un monitor externo sin sesión | no |
| `MEMORIA_LIMITE_MB` | límite de memoria del plan para la fila «memoria» (512) | no |
| `META_IG_TOKEN_VENCE` | `AAAA-MM-DD` en que vence el token de Instagram **solo mientras viene del entorno** (semilla); una vez que la cola lo guarda en `config.meta_ig_token` se usa el vencimiento guardado | no |
| `META_IG_TOKEN`, `META_FB_PAGE_TOKEN`, `WP_APP_PASSWORD`, `DRIVE_TOKEN_JSON`, `YOUTUBE_TOKEN_JSON`, `GITHUB_TOKEN` | si están, «Salud» verifica esos servicios (hoy los usa la cola de GitHub Actions, no la API); `GITHUB_TOKEN` solo sube el límite de la API pública de GitHub | no |
| `PORT` | puerto (lo pone el hosting) | no |

## Frase del día por mail con Perfit (26/10)

Decisión de Beto (reunión 26/10): la Frase del día vuelve por mail con el disparador personalizado de Perfit (200 por hora),
provisorio hasta la herramienta de email nueva. Módulos: `perfit.py` (API de contactos + custom trigger), `frase_mail.py`
(tandas de 50 por pasada de la cola, tabla `frase_envios`), canal `mail` en `programar_frases.py` (la pieza arranca el día
anterior a la hora `frase_mail_inicio`, o ese mismo día de madrugada si esa hora es antes que `frase_hora`: `programar_frases.inicio_mail`) y en `procesar_cola.py`; rutas `GET /frases/mail/estado` y `POST /frases/mail/prueba`.
Variables (secretas, las pega Franco en Render, en los secrets de GitHub Actions y en local): `PUBLICAR_MAIL`
(apagado | simulado | real), `PERFIT_API_KEY`, `PERFIT_CUENTA`, `PERFIT_TRIGGER_URL`, `PERFIT_LISTA_FRASE`. Paso a paso,
incluida la automation que hay que crear en Perfit: `docs/analisis/perfit-frase-del-dia-setup.md`.

## Desplegar en Render (API) + Vercel (web) — plan gratuito para probar (21/10)

Cuentas: Render (workspace «Vivir Agradecidos») y Vercel (equipo «Vivir Agradecidos»), las dos con el GitHub it-fva.

1. `python api/armar_env.py` en la máquina de Franco → genera `api.env` (secretos; ignorado por git).
2. Render → New → **Blueprint** → repo `it-FVA/ChatbotVVAA`, rama `claude/deploy-render-vercel` → lee `render.yaml`
   (servicio `fva-api`, Docker, plan free, health check `/salud`). En **Environment → Add from .env** pegar el contenido
   de `api.env`. Primer deploy: ~5 min (construye la imagen con el corpus).
3. Vercel → **Import Project** → mismo repo y rama → *Root Directory* `web`, framework Vite (build `npm run build`, salida
   `dist`) → variables `VITE_API_URL=https://fva-api.onrender.com` (la URL que dio Render) y
   → Deploy.
4. Si la URL de Vercel no es `https://fva-web.vercel.app`, corregir `CORS_ORIGENES` en Render con la real.
5. Probar: abrir la web, entrar con un usuario de `[usuarios]`, ver Mis recortes. Si Render se quedó sin memoria
   (log «Out of memory»), pasar el servicio a Standard o mover los embeddings a Supabase.

## Desplegar (notas generales: Railway o Render)

La API es un contenedor: `api/Dockerfile`, construido desde la raíz del repo (necesita `nucleo.py`, el paquete `db/`, el
corpus `fragmentos.jsonl` + `fragmentos_openai.npy` y `datos_fijos.md`). Memoria medida el 19/10: ~200 MB con el
corpus, ~400 MB con la búsqueda híbrida; el plan gratuito de Render (512 MB, se duerme) no alcanza.

- **Railway:** nuevo proyecto → Deploy from GitHub repo → en Settings, *Dockerfile path* = `api/Dockerfile` → pegar las
  variables de entorno de la tabla → genera un dominio. Railway pasa `PORT` solo.
- **Render:** New → Web Service → repo → *Runtime: Docker*, *Dockerfile path* `api/Dockerfile`, *Docker context* `.` →
  variables de entorno → plan Standard (2 GB). Render pasa `PORT` solo.
- En cualquiera: `SESION_SECRETO` y `COOKIE_SEGURA=1`. Si la interfaz web va en otro dominio (Vercel), además
  `COOKIE_SAMESITE=none` y CORS con credenciales (no está configurado: se agrega cuando se decida el dominio).

Probar el contenedor en local:

```bash
docker build -f api/Dockerfile -t fva-api .
```

```bash
docker run -p 8000:8000 --env-file api.env fva-api
```

## Resultado de la prueba en local (21/10/2026)

API levantada con `uvicorn api.main:app` sobre los secrets reales (modelo y switches de producción), usuario `franco`:

| Paso | Resultado |
|---|---|
| `GET /salud` | ok, 26.448 fragmentos, Supabase conectado |
| `GET /yo` sin sesión · login con clave mala | 401 · 401 |
| `POST /login` franco | 200, rol aprobador / admin, idioma es, cookie `fva_sesion` |
| `POST /conversaciones/nueva/mensajes` «¿qué dice Br. David sobre la gratitud?» (SSE) | 1 `inicio`, 2 `estado`, 1 `fuentes`, 291 `texto`, 1 `fin` |
| Tiempos (desde el envío) | herramienta decidida a los 7 s · fuentes a los 26 s · primer texto a los 27 s · fin a los 33 s |
| Fuentes | 6 tarjetas de Br. David (5 artículos, 1 libro con página), 2 marcadas como citadas en la respuesta |
| Conversación | guardada en Supabase con título «David Steindl Rast y gratitud»; apareció primera en `GET /conversaciones`; `GET /conversaciones/{id}` la devolvió con sus 2 mensajes (la fila de prueba se borró después) |
| `GET /recortes` · `GET /publicaciones` | 5 recortes · 6 piezas (1 publicada, 5 pruebas), las mismas listas |
| `GET /autorizados` | 503: falta correr la migración (ver abajo) |
| `POST /logout` → `GET /yo` | 200 → 401 |

Lo que tarda es el buscador (de los 7 s a los 26 s: búsqueda, reranker y traducción de la consulta), igual que en
la app vieja; el streaming no lo cambia, solo muestra el texto apenas empieza.


## Salud de los servicios (22/10)

`api/salud.py` es la base de la pantalla «Salud» y del Dashboard de Administración (web, pendiente). `GET /salud/servicios`
corre en paralelo 13 chequeos y devuelve, por cada uno, `estado` (ok / aviso / error), `detalle` (qué midió) y `que_hacer`
(el paso concreto). Nada se inventa: lo que no se puede verificar (sin credenciales, sin red) lo dice.

| Chequeo | Qué mira | Aviso / error |
|---|---|---|
| `supabase` | una consulta mínima a `config` y la latencia | error si no responde; aviso si tarda > 2 s |
| `openai` | `models.retrieve` del modelo de producción (gratis; cacheado 10 min) | error si la clave falla o el modelo no existe |
| `wordpress` | `GET /wp-json/` y, con `WP_USER` + `WP_APP_PASSWORD`, `/wp/v2/users/me` | error si el sitio o las credenciales fallan |
| `instagram` | el token de Instagram Login (`IG…`) contra `graph.instagram.com/me`; de dónde sale el token y el vencimiento (`config.meta_ig_token`, o `META_IG_TOKEN_VENCE` si viene del entorno; Meta no permite `debug_token` con estos tokens, probado 22/10) | aviso a menos de 14 días; **error** a menos de 7, si venció, si no se sabe cuándo vence o si no sirve |
| `facebook` | `debug_token` del token de la página: validez, vencimiento, permisos | ídem |
| `drive`, `youtube` | canje del `refresh_token` por un access token en Google (no consume cuota) | error si Google lo rechaza (`invalid_grant` = volver a autorizar) |
| `cola_publicacion` | última corrida de `cola.yml` (API pública de GitHub, cacheada 5 min) + piezas `pendiente` vencidas hace > 30 min | aviso si falló, si tiene > 45 min o si hay piezas sin procesar |
| `recortes` | ídem con `recortar_pendientes.yml` + clips en `pedido` hace > 1 h | ídem |
| `frase_del_dia` | interruptor, foto por defecto, frase de hoy y de mañana | aviso si está prendida y falta algo |
| `api` | versión, desde cuándo corre, corpus cargado, modo de vectores | aviso si el corpus no está cargado |
| `web` | `GET` a `VITE_WEB_URL` o al primer origen de `CORS_ORIGENES` | error si no responde 200 |
| `memoria` | RSS del proceso contra `MEMORIA_LIMITE_MB` | aviso al 80 %, error al 95 % |

Cada corrida se guarda resumida en `salud_historial` (`creado`, `estado` general, `detalle` json) y, con eso, cada chequeo
que no está ok trae `desde`: la fecha de la corrida más vieja de la racha actual con ese estado. Cada arranque de la API
deja también una fila `estado='arranque'` (sirve para contar los despertares del plan free).

**Bloque `capacidad`** (pedido de Franco, 22/10: «¿funciona? ¿por qué? ¿cuánto cuesta? ¿por qué?»). Por proveedor:
`{nombre, plan, costo_mensual_usd, metrica, uso, limite, unidad, porcentaje, umbral, estado, justificacion, fuente_limite,
referencia, desde}`. El plan y el costo salen de la tabla `servicios` (Panel admin → Servicios y costos); el umbral de
`config.umbrales_planes` (un número o `{"default": 70, "supabase": 80}`; default 70 %): al superarlo el estado pasa a
`aviso` con la justificación «conviene pasar a plan pago: métrica, cuánto, desde cuándo».

| Proveedor | Uso medido | Límite y fuente |
|---|---|---|
| Supabase | tamaño de la base (función SQL `tamano_base()`), filas por tabla; si la consulta falla, «pausada» | 500 MB (supabase.com/pricing, 22/10) |
| Render | RSS del proceso; arranques en frío en 24 h y 7 días (aviso con 5 o más por día) | 512 MB (render.com/docs/compute-plans, 22/10); 750 h/mes |
| Vercel | **no se puede leer sin `VERCEL_TOKEN`**: dato manual (`PUT /salud/capacidad/config {vercel_uso_manual_gb}`) | 100 GB/mes de Fast Data Transfer, marcado `referencia: true` (es la guía de uso típico de Hobby, no un derecho del plan; Hobby es solo para uso no comercial) |
| OpenAI | gasto estimado del mes = `uso_openai` × `config.openai_precios` (misma fórmula que el Panel admin), tokens, proyección a 30 días | `config.presupuesto_openai_usd` (lo fija la Fundación; sin él, no hay porcentaje) |

Primera corrida real (22/10, desde la máquina de Franco): todo ok salvo `api` (sin corpus, esperable en la prueba);
Instagram válido para @vivir.agradecidos, Facebook sin vencimiento, Drive y YouTube vigentes, cola y recortes corridos
hace 1-2 min, web en Vercel respondiendo. Capacidad: Supabase 203 MB de 500 (41 %; 190 MB son `fragmentos_emb`),
OpenAI US$ 0,08 en lo que va del mes (57 llamadas).

## Búsqueda en Supabase (pgvector) — medición del 22/10

Todo esto quedó medido antes de existir el interruptor en Render, con la regla del proyecto (cualquier cambio del buscador se
mide con el set dorado antes de prenderse). Informe completo: `informes/medicion-vectores-supabase-validado.md`.

**Qué hay.** Extensión `vector` (pgvector 0.8) en Supabase, tabla `fragmentos_emb` (idx = posición en `fragmentos.jsonl`,
fragmento_id, documento_id, texto, `embedding vector(512)`, `tsv` generado con `to_tsvector('spanish', unaccent(texto))`),
índice HNSW coseno + GIN, funciones SQL `match_fragmentos(query_embedding, k)`, `match_fragmentos_varios(jsonb, k)` (varias
consultas fusionadas por máximo, como hace `nucleo._buscar` con la traducción y la expansión) y `match_lexico(consulta, k)`.
`subir_embeddings.py` subió los 26.448 vectores desde `fragmentos_openai.npy` (lotes de 400, upsert por idx, verificación
de conteo y muestra al final: OK). En `nucleo.py`, `VECTORES=supabase` consulta Postgres en lugar del `.npy` (que ya no se
carga) y `LEXICO=supabase` reemplaza BM25 por el texto de Postgres; BM25 y la fusión RRF siguen iguales en modo local.
El default sigue siendo `local`.

**Medición (22/10, 51 consultas validadas, acierto@6, producción = híbrida + limpieza + reranker 50/400 fusión):**

| Modo | Sin reranker | Con reranker | Latencia media sin / con reranker | RSS del proceso |
|---|---|---|---|---|
| V0 · local (producción) | 39/51 | 41/51 | 0,39 s / 1,96 s | 399 MB |
| V1 · `VECTORES=supabase` | 39/51 (idéntico, consulta por consulta) | 41/51 | 0,76 s / 2,69 s | 347 MB |
| V2 · `VECTORES=supabase` + `LEXICO=supabase` | **33/51** | 41/51 | 0,61 s / 2,20 s | 148 MB |

Memoria por partes: jsonl 72 MB, `.npy` 52 MB, **BM25 245 MB**. `fragmentos_emb` ocupa 190 MB de los 500 MB del plan Free
de Supabase.

**Conclusión.** V1 cumple (misma calidad, +0,4 s) pero ahorra poco (52 MB). V2 ahorra 252 MB pero la recuperación empeora
(6 consultas menos sin reranker; el reranker lo tapa): por la regla del proyecto no se adopta tal como está. La decisión
de prenderlo o pagar plan es de Franco (ver HANDOFF 70).

**Cómo prenderlo en Render** (solo V1, si Franco lo decide): en `render.yaml`, dentro de `envVars`, descomentar
`VECTORES: supabase` (está comentado al lado de `BUSQUEDA_HIBRIDA`) y pushear a main; el Blueprint lo sincroniza. La imagen
sigue llevando el `.npy` (volver a `local` es cambiar la variable). `GET /salud` muestra el modo en `vectores`.

## Publicar, Mis publicaciones y Aprobación (fase 3, 22/10)

`api/publicar_rutas.py` resuelve en la web el formulario de Publicar, Mis publicaciones y el panel de Aprobación,
**sin reimplementar conectores**: la foto con la frase la arma `imagen.componer_imagen`, la sube `publicar.subir_imagen_wordpress`, publica
`publicar.publicar_*`, la cola es la misma tabla `publicaciones` que procesa `procesar_cola.py` cada 15 min. Reglas conservadas: quien no
publica en real ve todos los canales en simulado; «Enviar a aprobación» solo para WordPress/Instagram/Facebook con el canal real en real o
borrador; texto plano en redes; Instagram con fecha siempre va a la cola y Facebook fuera de real también; el borrador retomado se elimina al
enviar; en modo simulado la compuesta no se sube (aviso) y la prueba queda registrada como `prueba`. Diferencias deliberadas: el hook de
registro ya no deja filas `prueba` del canal wordpress por subidas que no pasaron; las fechas programadas se devuelven y sugieren en hora
Argentina (Supabase las guarda en UTC; la app vieja mostraba la hora UTC). Probado el 22/10 con dos cuentas temporales (creadora y aprobadora,
borradas al final): borrador → retomar → ver simulado → a aprobación (compuesta subida a WordPress y borrada después) → aprobar con fecha
futura → en cola → cancelar; entrada desde el chat y desde un recorte; nada salió a Instagram/Facebook. 15 pruebas en `tests/test_publicar.py`
(138 en total).

## Lo que falta / decisiones pendientes

- **Correr la migración** `migraciones/historicas/autorizados_login_google.sql` en Supabase (SQL Editor). Hasta entonces, el
  login con Google admite solo el dominio y `/autorizados` responde 503.
- **Proyecto de Google Cloud** (con la cuenta de la Fundación) para tener el `GOOGLE_CLIENT_ID`; y definir
  `DOMINIO_FVA` (`viviragradecidos.org` o `vivir-agradecidos.org`, pendiente en el plan). Los usuarios que entren
  con Google quedan identificados por su email: el historial de «franco» no se une al de «franco@…» (mapeo pendiente,
  está en el plan). Una cuenta nueva del dominio nace con rol «creador» (o el de la lista blanca) y un admin la cambia; `franco@dominio` se vincula a la cuenta `franco` de la tabla si todavía no tiene email.
- **Hosting**: Railway o Render (Franco prefiere Render + Vercel; el plan recomendaba el VPS). La API no depende de eso.
- **CORS y dominio** de la interfaz web (fase 2), alta/baja de autorizados desde el panel, logout de Google.
- **Variable global `nucleo.USUARIO_ACTUAL`**: sigue siendo global; la API ejecuta las herramientas de a una (candado)
  para que cada recorte quede firmado por quien lo pidió. Lo limpio es que pase a ser un parámetro de `nucleo` (plan, §2.3).
- `chat.py` replica `nucleo.responder_con_pieza` (21/10). Si esa función cambia, hay que cambiar la copia; la fase 2
  del plan prevé compararlas con el set dorado y dejar una sola versión con streaming en `nucleo`.
- (22/10) Si la persona **detiene** la respuesta desde la web, el generador queda cortado antes del evento `fin` y ese intercambio
  **no se guarda** (la web lo avisa). Las piezas desde la web guardan `resultado.origen = "web"` y no suben imagen compuesta ni
  archivos (eso es de la pantalla de Publicar, fase 3): la foto es una URL del banco o nada.
- (22/10) `POST /publicaciones/a-aprobar` acepta a cualquiera con sesión, también a quien publica en real (quien publica en real también ve «Enviar a X» en Publicar).

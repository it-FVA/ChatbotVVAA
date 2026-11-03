# Revisión de código y estructura de ChatbotVVAA (3/11/2026)

Análisis de conjunto después del 2/11 (33 commits en un día, Streamlit dado de baja, tarjeta «Mañana», solicitudes, estilo por frase, canal home, prototipo de WhatsApp, compartir piezas, avisos al equipo). Objetivo: saber si la estructura aguanta lo que viene (WhatsApp real, más canales, instructivo) y qué conviene ordenar antes.

Método: solo lectura del repo `ChatbotVVAA` en `main` (último commit `3cfad17`, 3/11 00:02), pruebas corridas en local y el HANDOFF del 2/11. No se cambió código. Cada dato lleva archivo y línea o el comando con que se midió. Lo que no se comprobó se marca como supuesto.

Resultado de las pruebas (3/11):
- API: `python -m pytest api/tests -q` → 170 pasan, 1 se saltea (`test_chat_real` necesita `OPENAI_API_KEY`). 15 archivos, 159 funciones de prueba (algunas parametrizadas).
- Web: `npx tsc --noEmit -p .` en `web/` → sin errores.

---

## 1. Mapa de la arquitectura tal como está hoy

### 1.1 Las piezas

- **Web** (`web/`, Vite + React 18 + TypeScript estricto, Vercel). Una SPA con 30 rutas en `web/src/App.tsx:51-94`: chat, recortes y editor, proyectos, compartidos, cuenta, newsletter, frase del día, diseñar (`/publicar`), mis publicaciones, aprobación (5 solapas) y administración (6 solapas). Habla con la API por cookie de sesión (`web/src/api.ts:16-33`). `vercel.json` solo reescribe todo a `index.html`.
- **API** (`api/`, FastAPI, Render con Docker). `api/main.py` carga la configuración, el corpus en memoria al arrancar (`api/main.py:24-30`) y monta 9 routers (`api/main.py:43-60`). Unas 120 rutas en total (conteo de decoradores `@router.`/`@app.`: main 9, chat_rutas 11, publicar_rutas 17, frases_rutas 26, recortes 10, cuentas 13, proyectos 13, admin_rutas 8, newsletter_rutas 8, salud 5).
- **Módulos de negocio en la raíz del repo** (los importa la API con un `sys.path.insert` en `api/__init__.py:9-11`, y también la cola):
  - `nucleo.py` (1.357 líneas): corpus, búsqueda híbrida (BM25 + vectores + reranker), expansión de consulta, herramientas del asistente (`TOOLS`, `_ejecutar_tool`), llamadas a OpenAI y registro de uso.
  - `db.py` (1.016 líneas): cliente REST de Supabase con `urllib` (`db.py:59-71`) y todas las funciones de acceso a 13 tablas (`publicaciones` ×20 usos, `frases` ×11, `clips` ×9, `usuarios` ×8, `frase_envios`, `servicios`, `frase_solicitudes`, `salud_historial`, `autorizados`, `usuarios_cambios`, `uso_openai`, `conversaciones`, `config`).
  - `publicar.py` (784 líneas): `Config` con el modo de cada canal leído del entorno (`publicar.py:82-137`) y los conectores: WordPress (entrada, media, home), Instagram (foto, historia, video), Facebook (foto, video), YouTube, WhatsApp (solo simulado). Registro de cada acción en `registro_publicaciones.jsonl` más un hook global `REGISTRAR_EXTRA` (`publicar.py:49`).
  - `imagen.py` (292): la foto con la frase, el autor y el logo encima (Pillow).
  - `programar_frases.py` (323): la Frase del día en la cola (`encolar_frase`, reparto, cierre del circuito) y el estilo por frase (`estilo_de`).
  - `frase_mail.py` (180) y `perfit.py` (160): el mail de la frase en tandas por el custom trigger de Perfit.
  - `newsletter.py` (262): plantillas y HTML del newsletter, redacción con el bot.
  - `recortar_clip.py` (634) y `procesar_clips.py` (173): recorte de video con ffmpeg desde Drive hacia WordPress.
  - `procesar_cola.py` (143): la cola de publicación.
  - `avisos.py` (148, commit `3cfad17` del 3/11): aviso por Slack o SMTP cuando llega una pieza a aprobación.
  - `documentos.py`: respuesta del chat como Word o Excel.
- **Cola** (`.github/workflows/cola.yml`): cada 15 minutos (más un disparador externo en cron-job.org) corre `procesar_cola.py`, que publica las piezas vencidas por canal (`procesar_cola.py:64-128`), después llama a `programar_frases.main` (encola la frase de mañana) y a `frase_mail.avanzar` (la siguiente tanda de mails). Otros dos workflows: `recortar_pendientes.yml` (clips pedidos desde el chat, cada 15 min) y `recortar_clip.yml` (recorte a mano).
- **Datos**: Supabase (Postgres por REST, pgvector opcional para los vectores, apagado por defecto según `render.yaml`). WordPress como biblioteca de imágenes y videos además de canal. Perfit para el mail. Meta Graph para Instagram y Facebook. YouTube Data API. Drive para los originales.
- **Deploy**: Render (`render.yaml`, plan free, Docker desde la raíz del repo, `api/Dockerfile`), Vercel (web, push a `main`), GitHub Actions (cola y recortes). Tres lugares de variables: `render.yaml` (API), secrets del repo (cola), `.streamlit/secrets.toml` (local).

### 1.2 Cómo fluye una pieza

- Chat → el asistente propone una pieza (`nucleo.responder_con_pieza`) → la web la manda a `POST /publicaciones/borrador` o `/a-aprobar` (`api/chat_rutas.py`) → tabla `publicaciones`.
- Diseñar (`web/src/paginas/Publicar.tsx`) → `POST /publicar/componer` (vista previa) → `POST /publicar/enviar` o `/a-aprobar` (`api/publicar_rutas.py:508`). Según el canal, el modo y la fecha: se llama al conector directo, o se encola.
- Aprobación → `POST /publicaciones/{id}/aprobar` deja la pieza `pendiente` con fecha → la cola la saca y publica.
- Frase del día → `programar_frases.encolar_frase` deja una pieza por canal prendido (`historia`, `instagram`, `facebook`, `mail`, `home`, `whatsapp`) con la imagen compuesta ya subida a WordPress (`programar_frases.py:118-199`). La cola las publica con el mismo despacho que las demás piezas.

### 1.3 Tamaños que importan

| Archivo | Líneas | Nota |
|---|---|---|
| `web/src/paginas/FraseDelDia.tsx` | 1.748 | 60 `useState`, 13 `useEffect`, 27 funciones. El componente principal ocupa las líneas 60 a 499 |
| `nucleo.py` | 1.357 | búsqueda + herramientas + LLM en un solo módulo |
| `web/src/paginas/Proyectos.tsx` | 1.124 | 30 `useState` |
| `db.py` | 1.016 | 13 tablas |
| `web/src/paginas/Newsletter.tsx` | 924 | |
| `api/frases_rutas.py` | 855 | 26 rutas, 11 modelos Pydantic |
| `web/src/paginas/Publicar.tsx` | 853 | |
| `api/salud.py` | 831 | 21 `except Exception` |
| `publicar.py` | 784 | |
| `api/publicar_rutas.py` | 725 | |
| `web/src/componentes/LineaTiempo.tsx` | 713 | |
| CSS (`web/src/*.css`) | 7.334 | 7 hojas globales, sin scoping |

Corrección a lo que decía el encargo: `api/frases_rutas.py` y `Publicar.tsx` no superan las 1.500 líneas. El único archivo por encima de 1.500 es `FraseDelDia.tsx` (medido con `wc -l` el 3/11).

---

## 2. Problemas de estructura y riesgos concretos

### 2.1 Los canales están definidos en siete lugares

- `api/chat_rutas.py:34` `CANALES` (4 canales, nombre que usa la API).
- `api/publicar_rutas.py:44-45` `CANAL_TXT` (8 canales, nombre visible) y `:54` `FORMATO_POR_CANAL`.
- `web/src/util/publicar.ts:6-13` `CANALES` (4), `NOMBRE_CANAL` (8) y `NOMBRE_API` (4).
- `web/src/tiposPublicar.ts:3` `type Canal` con 4 valores (no incluye `mail`, `home` ni `whatsapp`, que sí existen en la base).
- `programar_frases.py:38-41` `CANALES_POSIBLES` (6, donde `historia` es un formato de Instagram y no un canal: se traduce a `instagram` + `formato=historia` en `programar_frases.py:181-183`).
- `publicar.py:38-42` `MODOS_*` por canal y `Config.resumen` en `publicar.py:130-135`.
- El filtro por tipo de pieza en `web/src/paginas/Publicaciones.tsx` (lista en el cliente).
- Además, el **despacho por canal** (qué función llamar según canal y si hay video) está escrito dos veces: `procesar_cola.py:73-105` y `api/publicar_rutas.py:546-560`. Son 9 ramas `if/elif` cada uno y ya divergen: la cola conoce `mail`, `home` y `whatsapp`, el envío directo no.
- `procesar_cola.py:46-48`: `--simular` fuerza a simulado solo WordPress, Instagram y Facebook. YouTube, home, mail y WhatsApp quedan con el modo real del entorno.
- Qué rompe: sumar WhatsApp real (o cualquier canal) obliga a tocar 7 u 8 archivos de forma coordinada en dos lenguajes, sin nada que avise si uno queda afuera. El 2/11 pasó con `home` y `whatsapp`: la web los muestra en `NOMBRE_CANAL` pero el tipo `Canal` no los admite.

### 2.2 Acceso a Supabase desde las rutas con la función privada

- `db._req` (privada, `db.py:59`) se llama desde las rutas: `api/admin_rutas.py:489`, `api/chat_rutas.py:336`, `api/newsletter_rutas.py:77` y `:206`, `api/publicar_rutas.py:353`, `:456` y `:626`, `api/salud.py:128`. `api/proyectos.py:86-90` envuelve `db._req` en un `_req` propio y arma 30 consultas PostgREST a mano.
- Los filtros se arman con f-strings. Algunos escapan con `quote` y otros no: `api/publicar_rutas.py:626` (`?id=eq.{pid}`), `db.py:81`, `db.py:207`. Como la API ya exige sesión y los ids son UUID, el riesgo real es bajo, pero un `&` en un parámetro agrega filtros a la consulta.
- `db._req` captura solo `HTTPError` (`db.py:70-71`). Un corte de red o un timeout (`URLError`, `socket.timeout`) sube como excepción cruda y la API responde 500 sin texto. No hay reintentos y el timeout es fijo en 30 s (`db.py:67`).
- Qué rompe: cuando se cambie la forma de hablar con Supabase (cliente oficial, pool, clave con permisos acotados) hay que tocar 9 archivos además de `db.py`.

### 2.3 Estado global de proceso en una API que atiende a varias personas

- `nucleo.USUARIO_ACTUAL` (`nucleo.py:1058`) es una variable de módulo que `api/chat.py:195` setea antes de ejecutar una herramienta. Está protegida con `_CANDADO_TOOLS` (`api/chat.py:25` y `:194`), así que es correcta, pero **serializa todas las herramientas de todos los usuarios**: mientras una persona busca en el corpus, las demás esperan.
- `publicar.REGISTRAR_EXTRA` es un hook global de módulo (`publicar.py:49`) que la API instala una vez (`api/publicar_rutas.py:146`) y que lee quién envía de una `ContextVar` (`api/publicar_rutas.py:119`). Funciona, pero es un contrato implícito entre un módulo de raíz y una ruta.
- Caches en memoria del proceso: `_CACHE_COMPUESTAS` (`api/publicar_rutas.py:57`), `salud._cacheado` (`api/salud.py:87`), las caches de `nucleo.py` (distinciones, conceptos, datos fijos, traducciones, panorama). En Render free el proceso se duerme a los 15 minutos (`render.yaml:10`) y todo eso se pierde, además del minuto de arranque para recargar 52 MB de vectores.

### 2.4 Manejo de errores

- No hay `exception_handler` global en la API (`grep -rn exception_handler api/` vacío). Cualquier excepción no prevista llega a la web como 500 con `Internal Server Error`, y la web muestra ese texto (`web/src/api.ts:24-31`).
- 23 bloques `except Exception:` seguidos de `pass`, `return None` o `return []` en código vivo (medido con grep el 3/11): `api/admin_rutas.py:152`, `api/chat.py:148`, `api/chat_rutas.py:337`, `api/newsletter_rutas.py:207`, `api/proyectos.py:517` y `:604`, `api/salud.py:83`, `:421`, `:428`, `:606`, `db.py:687`, `:799`, `:826`, `imagen.py:108`, `nucleo.py:627`, `:716`, `:857`, `:972`, `:1306`, `procesar_cola.py:34`, `publicar.py:148`, `:290`. Varios son razonables (registro de uso, caches), pero `procesar_cola.py:29-35` silencia que no se pudo leer el archivo de secretos y la cola sigue como si no hubiera claves.
- La cola y los scripts informan con `print` (`procesar_cola.py`, `procesar_clips.py`), la API con `logging` al logger `api` sin `basicConfig` propio (queda el de uvicorn). No hay un formato común ni un lugar donde ver los errores de la cola fuera del log de GitHub Actions.

### 2.5 La cola puede correr dos veces sobre la misma pieza

- `cola.yml` no tiene `concurrency` (`grep concurrency .github/workflows/*.yml` vacío). El workflow se dispara por cron de GitHub, por cron-job.org y a mano (`cola.yml:9-11`). Dos corridas pueden solaparse.
- `procesar_cola.py:64-128` lee las pendientes (`db.listar_pendientes`, `db.py:192-202`), publica y recién después actualiza el estado (`procesar_cola.py:121`). No marca la pieza como «procesando» antes de llamar al conector.
- Qué rompe: con dos corridas solapadas una pieza real puede salir dos veces (Instagram, Facebook, mail a 2.200 personas). No hay registro de que haya pasado, pero nada lo impide. Supuesto: GitHub suele espaciar las corridas por cron, lo que explica que no se haya visto.

### 2.6 Secretos y configuración

- **Tres listas de variables sin fuente única**: `render.yaml` (API), `cola.yml` (cola) y `.streamlit/secrets.toml` (local). No coinciden: en `secrets.toml` hay claves que no están en `render.yaml` (`APP_PASSWORD`, `DRIVE_*`, medido listando solo nombres de claves) y en `render.yaml` hay variables que faltan en local (`PERFIT_*`, `SALUD_TOKEN`, `SLACK_WEBHOOK_URL`). `PUBLICAR_HOME` y `PUBLICAR_WHATSAPP` están fijos en `cola.yml:28-29` pero `PUBLICAR_WORDPRESS` es un secret: el mismo tipo de dato se administra de dos maneras.
- **El Blueprint de Render no sincroniza `envVars`** (HANDOFF 2/11 18:05 y `README.md`, sección Deploy). `render.yaml` quedó como documentación: cada variable nueva se carga a mano y nada verifica que se haya hecho. El 2/11 la API siguió en borrador después de pasar WordPress a real por esa causa.
- **`.streamlit/secrets.toml`** es el archivo local de secretos con nombre histórico. Lo leen con ruta fija 12 archivos (`api/config.py:35`, `api/armar_env.py:9`, `procesar_cola.py:27`, `procesar_clips.py:34`, `subir_embeddings.py:25`, `comparar_busqueda.py:32`, `importar_frases.py`, `medir_set_dorado.py`, `autorizar_drive.py:12`, `autorizar_youtube.py:17`, `api/importar_usuarios.py`). Dos cargadores distintos: `api/config.cargar` usa `tomllib` de la biblioteca estándar y `procesar_cola._cargar_config_local` importa el paquete externo `toml` (`procesar_cola.py:30`), que no está en `requirements.txt`: en local, si falta, el `except` lo silencia.
- `publicar.Config` sin argumento carga `clave.env` desde la carpeta **padre** del repo (`publicar.py:36` y `:87`) y busca `youtube_token.json` en tres rutas relativas a la máquina (`publicar.py:109-114`). Son restos del uso desde la terminal.
- **Contraseñas en claro**: la tabla `[usuarios]` de `secrets.toml` y `USUARIOS_JSON` en Render siguen vivas como fallback del login (`api/auth.py:130-132`, documentado como transición desde el 22/10 en `api/auth.py:7-9`). Ocho cuentas en ese archivo local.
- **Clave de Supabase**: la API y la cola usan la `service_role` (`db.py:3`). Las migraciones que mencionan RLS (`fragmentos_emb_pgvector.sql`, `proyectos_y_compartidos.sql`, `salud_historial.sql`, `usuarios_y_lista_blanca.sql`) no protegen nada frente a esa clave. Una fuga de los secrets de GitHub Actions da acceso total a la base.
- **Roles en dos fuentes**: la tabla `usuarios` y las listas `APROBADORES`/`ADMINS`/`PUBLICACION_DIRECTA` del entorno (`api/roles.py:36-40` y `:50-54`), con nombres de usuario fijos como valor por defecto en el código. `roles.py:3-5` dice que es «una COPIA de publicar_ui.roles», módulo que ya no existe.
- **Modelo por defecto**: `api/config.py:19` pone `gpt-4o-mini` si falta `ASISTENTE_MODELO`, `render.yaml` pide otro. Si la variable no está cargada en Render (por el punto del Blueprint), la API responde con un modelo distinto sin avisar.

### 2.7 Base de datos sin esquema versionado

- `db.py` usa 13 tablas pero el repo solo tiene DDL de 9 (`api/migraciones/*.sql` más el docstring de `db.py:9-25`): `publicaciones`, `clips`, `frases`, `frase_envios`, `servicios`, `config` y `uso_openai` no tienen `create table` en ningún archivo (grep del 3/11). Las columnas nuevas van como `alter table` sueltos (`clips_compartido.sql`, `publicaciones_compartido.sql`, `frases_estilo.sql`, `frase_solicitudes_foto.sql`).
- No hay registro de qué migración está aplicada: se anota en el HANDOFF («aplicada en Supabase»). Las migraciones no tienen orden ni fecha en el nombre.
- Qué rompe: no se puede recrear la base en un proyecto de prueba, y un entorno de staging de Supabase (que hoy no existe) no tiene de dónde salir.

### 2.8 Pruebas: qué cubren y qué no

- Cubren bien las **rutas de la API con una Supabase simulada por monkeypatch** sobre `db`: login y roles (20), cuentas y lista blanca (26), recortes (20), salud y capacidad (25), publicar y aprobación (15), admin (13), chat (10), proyectos (8), frases (6), vectores (7), newsletter (4), avisos (4). `conftest.py` apaga secrets, corpus y Supabase (`api/tests/conftest.py:10-18`).
- No cubren:
  - `procesar_cola.py`: cero referencias en `api/tests` (grep del 3/11). Es el proceso que publica de verdad.
  - `programar_frases.py`: solo `repartir` a través de la ruta y `componer` siempre mockeado (`test_frases_rutas.py:167` y `:188`). `encolar_frase` (81 líneas, la función más delicada de la Frase del día) no tiene prueba directa.
  - `frase_mail.py` y `perfit.py`: cero referencias.
  - `publicar.py`: los conectores se reemplazan siempre (`subir_imagen_wordpress` ×5, `publicar_wordpress` ×2, `publicar_instagram`, `publicar_youtube`, `media_id_por_url`, `bajar_bytes`). No hay pruebas de los conectores contra un servidor HTTP simulado.
  - `imagen.py`, `recortar_clip.py`, `procesar_clips.py`, `newsletter.py` (solo `redactar` mockeado), `avisos.py` parcialmente.
  - La búsqueda de `nucleo.py` (solo lo de vectores en Supabase).
  - **La web**: cero pruebas (`web/package.json` no tiene script `test` ni dependencia de prueba). Solo `tsc`.
- **No hay integración continua**: los tres workflows son la cola y los recortes. Nada corre `pytest` ni `tsc` en un push, y Render y Vercel despliegan `main` sin pasar por ahí.

### 2.9 Web

- **Dos clientes HTTP idénticos**: `web/src/api.ts:16-33` y `web/src/paginas/admin/adminApi.ts:5-15` (la misma función `pedir`, copiada «para no pisar a las otras pantallas que se construyen en paralelo», `adminApi.ts:1-2`). Seis archivos `api*.ts` con 694 líneas de llamadas escritas a mano.
- **Tipos duplicados a mano**: `tipos*.ts` (566 líneas) replican los 44 modelos Pydantic de la API sin generarse del OpenAPI que FastAPI ya publica en `/docs`. Un campo nuevo en la API no avisa en la web hasta que falla en producción.
- **Reglas de negocio en los dos lados a propósito**: `web/src/util/publicar.ts:1-2` declara que replica `_va_a_la_cola`, `_aviso` y `_texto_plano` de la API «que los vuelve a aplicar». Se desincronizan sin que nada lo detecte.
- Helpers de fecha repetidos: `fechaCorta` en `FraseDelDia.tsx:38`, `Proyectos.tsx:29` y `util/publicar.ts:97`. `horaArgentina` en `FraseDelDia.tsx:43` (y hay un `util/fechas.ts`).
- `STREAMLIT_URL` sigue en `web/src/api.ts:6` sin ningún uso.
- `FraseDelDia.tsx` concentra 19 componentes en un archivo (lista en `grep -n "^function"`), con el estado de todos los paneles en el componente raíz (60 `useState`).

### 2.10 Repo y empaquetado

- `fragmentos_openai.npy` (52 MB) y `fragmentos.jsonl` (27 MB) están versionados en git y se copian a la imagen Docker (`api/Dockerfile:10`). Cada cambio del corpus es un commit de 80 MB.
- `api/Dockerfile:10` copia una **lista explícita de módulos de la raíz**. Cada módulo nuevo exige editar el Dockerfile: pasó con `distribucion/` el 2/11 (HANDOFF 15:15, «Ver el mail» fallaba en producción) y con `avisos.py` el 3/11 (`3cfad17` cambia el Dockerfile).
- `.claude/worktrees/` tiene 13 copias viejas del repo (ignoradas por git, pero cualquier `grep -r` las encuentra y confunde).
- `api/README.md:1-2` tiene el título dos veces y dice que «Streamlit sigue en producción».

---

## 3. Deuda que quedó de la migración desde Streamlit

- **Comentarios y docstrings que nombran módulos que ya no existen**: unas 100 líneas en código vivo (grep de `streamlit|publicar_ui|app.py|_ui.py` sin `archivo/`, 3/11). Dónde más pesa:
  - `api/publicar_rutas.py` (25 menciones: casi cada función dice «= publicar_ui.algo»), `api/chat_rutas.py` (12), `api/recortes.py`, `api/admin_rutas.py`, `api/newsletter_rutas.py:1-4`, `api/frases_rutas.py:1`, `api/salud.py:705`.
  - `api/roles.py:3-5` («es una COPIA de publicar_ui.roles … si cambia la regla en publicar_ui.roles, cambiarla acá también»).
  - `api/auth.py:7-9`, `api/config.py:4-6`, `api/importar_usuarios.py:10-11`, `api/main.py:8` («Streamlit sigue en producción y no se toca»), `api/__init__.py:3`.
  - `nucleo.py:1058` («app.py lo setea»), `db.py:382`, `documentos.py:11`, `publicar.py:61`.
  - Web: la primera línea de `Chat.tsx`, `FraseDelDia.tsx`, `Newsletter.tsx`, `Publicaciones.tsx`, `Publicar.tsx`, `Aprobacion.tsx`, `util/publicar.ts`, y además `tiposPublicar.ts:61`, `textos.ts:1-2`, `Estilo.tsx:1`, `Fuentes.tsx:3`, `Mensaje.tsx:2`, `PiezaPropuesta.tsx:1`, `ListaConversaciones.tsx:1`, `admin/Dashboard.tsx:12`, `admin/comun.tsx:45`.
  - `api/README.md` y la cabecera de `web/README.md` describen fases «al lado de Streamlit».
- **Código de transición que sigue activo**: el fallback de usuarios de secrets (`api/auth.py:130-132`, `config.usuarios()`), `USUARIOS_JSON` en `render.yaml`, las listas de roles del entorno (`api/roles.py`), `STREAMLIT_URL` (`web/src/api.ts:6`).
- **Carpeta `.streamlit/`** solo por el nombre del archivo de secretos (decisión del 2/11 20:10 de no renombrar porque tocaba 15 archivos).
- **`archivo/`**: `admin.py`, `servidor.py`, dos prototipos, un `.txt` y un `.xlsx`. Nada lo importa (`archivo/LEEME.md`, que a su vez dice «no se importa desde app.py»). Queda en el historial de git si se borra.
- **13 worktrees** en `.claude/worktrees` con código anterior al 2/11.
- `requirements.txt` de la raíz y `api/requirements.txt` repiten la lista base (numpy, openai, rank_bm25, pillow, python-docx, openpyxl): dos archivos para mantener.

---

## 4. Propuesta de reestructuración por prioridad

Esfuerzo estimado en horas de trabajo con Claude Code, incluyendo pruebas. Supuestos: una persona, sin cambiar de proveedor de hosting.

### 4.1 Hacer ya (esta semana, mientras el equipo prueba la plataforma)

| # | Qué | Esfuerzo | Qué rompe si no se hace |
|---|---|---|---|
| 1 | `concurrency: cola` con `cancel-in-progress: false` en `cola.yml` y marcar la pieza como `procesando` (con `intentos`) antes de llamar al conector en `procesar_cola.py`, volviendo a `pendiente` si falla | 2 h | Una pieza real puede salir dos veces si se solapan dos corridas. El mail de la frase va a 2.200 personas |
| 2 | Handler global de excepciones en `api/main.py` (JSON con `detail` legible y `log.exception`) y captura de `URLError`/timeout en `db._req` como `RuntimeError` con texto | 2 h | La web muestra «Internal Server Error» sin pista y el log de Render es el único lugar donde buscar |
| 3 | Un solo cargador de secretos: que `procesar_cola.py`, `procesar_clips.py` y los scripts usen `api.config.cargar` (o una función equivalente en un módulo de raíz) con `tomllib`, sin el paquete `toml`, y que avisen por `print`/log cuando no encuentran el archivo | 2 h | En local la cola puede correr sin claves y sin decirlo. Dos cargadores con reglas distintas |
| 4 | `api/Dockerfile`: copiar los módulos de la raíz por patrón (`COPY *.py ./`) o moverlos a un paquete `fva/` y copiar la carpeta | 1 h | Cada módulo nuevo rompe producción en el siguiente deploy. Ya pasó dos veces en dos días |
| 5 | Workflow de CI: `pytest` + `tsc` + `vite build` en cada push y pull request. Opcional: que Render y Vercel esperen al check (ambos lo permiten, no verificado en este repo) | 1 h | Nada frena un push roto. Las 170 pruebas solo corren si alguien se acuerda |
| 6 | Chequeo en `/salud/servicios` de que estén cargadas las variables que `render.yaml` declara (leer el YAML y comparar con `os.environ`) | 2 h | El Blueprint no sincroniza y el modo de un canal puede quedar distinto del que dice el repo (pasó el 2/11) |
| 7 | Limpieza de la deuda de Streamlit: reescribir los docstrings que dicen «= publicar_ui.x» como descripción propia, borrar `STREAMLIT_URL`, actualizar `api/README.md` y `web/README.md`, borrar `archivo/` y los worktrees viejos | 3 h | No rompe nada. Confunde a quien lea el código (y al propio asistente en cada sesión nueva) |

### 4.2 Hacer antes de sumar canales nuevos (WhatsApp real, Telegram, lo que venga)

| # | Qué | Esfuerzo | Qué rompe si no se hace |
|---|---|---|---|
| 8 | **Registro único de canales** en un módulo de raíz `canales.py`: por canal, clave, nombre visible, formatos admitidos, modos válidos, variable `PUBLICAR_*`, si programa solo o va a la cola, y la función que lo publica (foto y video). `publicar.Config`, `programar_frases.CANALES_POSIBLES`, `CANAL_TXT`, `chat_rutas.CANALES` y el despacho de `procesar_cola.py:73-105` y `publicar_rutas.py:546-560` salen de ahí. La web lo recibe por `GET /publicaciones/modos` en vez de tener listas propias (`util/publicar.ts`, `tiposPublicar.ts`) | 2 días | WhatsApp real = tocar 8 archivos y dos despachos. Cada canal siguiente, lo mismo. La web y la API ya divergen (`type Canal` con 4 valores, base con 8) |
| 9 | Una sola función `publicar.enviar_pieza(cfg, pieza, quien)` que reciba el dict de la tabla `publicaciones` y decida con el registro de canales. La usan la cola, el envío directo y la aprobación | incluido en 8 | Tres caminos para publicar la misma pieza con reglas que se separan (hoy `--simular` no cubre 4 canales) |
| 10 | **Partir `db.py` por dominio** (`db/conversaciones.py`, `db/publicaciones.py`, `db/frases.py`, `db/usuarios.py`, `db/clips.py`…) con una sola función pública de consulta (`db.consulta(tabla, filtros, select, order)`) que escape siempre, y sacar los `db._req` de las rutas (2.2) | 1 día | Sumar WhatsApp trae tablas o columnas nuevas (grupo, estado del envío) y `db.py` ya tiene 1.016 líneas y 13 tablas |
| 11 | **Esquema completo en el repo**: un `api/migraciones/000_esquema_base.sql` con las 13 tablas tal como están en Supabase (se puede generar desde el panel), migraciones numeradas por fecha y una tabla `migraciones` con lo aplicado (o Supabase CLI) | 4 h | No se puede levantar una base de prueba ni saber qué está aplicado. Un canal nuevo necesita columnas y hoy se anota en el HANDOFF |
| 12 | Pruebas de la cola y de la Frase del día con una `db` simulada: `encolar_frase` por canal, sumar canales a una frase ya encolada, frenar y volver a encolar, el mail en tandas con un `perfit` simulado, `procesar_cola.main` con conectores simulados y una pieza que falla tres veces | 1 día | WhatsApp real sale sin red. La función más delicada del producto (la que manda a 2.200 personas) no tiene prueba directa |
| 13 | **Partir `api/frases_rutas.py`** en calendario, mañana, mail, solicitudes y previas (un router cada uno bajo `/frases`) y **`FraseDelDia.tsx`** en una carpeta `paginas/frase/` con un archivo por panel y un hook `useFraseDelDia` para el estado compartido | 1,5 días | Cada pedido nuevo (WhatsApp con confirmación, más canales en la tarjeta «Mañana») agranda un archivo de 1.750 líneas con 60 estados. El 2/11 ya costó entender qué botón disparaba qué |
| 14 | Pasar el usuario como parámetro a `nucleo._ejecutar_tool` y sacar `USUARIO_ACTUAL` y el candado global (`api/chat.py:194-199`) | 2 h | Con más gente usando el chat a la vez, las búsquedas se encolan una detrás de otra |
| 15 | Una sola lista de variables: `api/armar_env.py` como fuente (nombre, secreto o no, dónde va: Render, GitHub, local) y generar desde ahí la sección `envVars` de `render.yaml` y la lista de `cola.yml` | 4 h | Tres listas que ya no coinciden. WhatsApp agrega 2 o 3 variables más en tres lugares |
| 16 | Decidir el plan de Render (USD 7/mes sin dormirse, HANDOFF 2/11 18:30) y mover la cola a un Cron Job de Render o dejar GitHub Actions con el punto 1 hecho. Decisión del PM, no técnica | 0 | El arranque en frío (1 min) y las caches perdidas se notan más con más usuarios. Sin el punto 1 la cola puede duplicar |

### 4.3 Puede esperar

| # | Qué | Esfuerzo | Qué rompe si no se hace |
|---|---|---|---|
| 17 | Tipos TS generados del OpenAPI de FastAPI (`openapi-typescript`) y un solo cliente HTTP (`adminApi.ts` → `api.ts`) | 4 h | Desfase silencioso entre API y web hasta que falla en producción |
| 18 | Helpers de fecha en `web/src/util/fechas.ts` y borrar las copias (2.9) | 1 h | Formatos de fecha distintos entre pantallas |
| 19 | Pruebas de la web (Vitest + Testing Library) empezando por `util/publicar.ts` y el flujo de Diseñar | 1,5 días | Las reglas duplicadas en el cliente (`vaALaCola`, `aviso`) no tienen prueba |
| 20 | Sacar el fallback de usuarios de secrets, `USUARIOS_JSON` y las listas `APROBADORES`/`ADMINS` del entorno cuando todas las cuentas estén en la tabla (`api/importar_usuarios.py` ya existe) | 2 h | Contraseñas en claro en un archivo local y en Render. Dos fuentes de verdad para los roles |
| 21 | Clave de Supabase acotada para la cola (rol de Postgres con permisos solo sobre `publicaciones`, `frases`, `frase_envios`, `config`) en vez de `service_role` en los secrets de GitHub | 3 h | Una fuga de los secrets de Actions da acceso total a la base |
| 22 | Corpus fuera del repo: `VECTORES=supabase` ya está medido (22/10, misma calidad, +0,4 s, -52 MB), o los dos archivos en Supabase Storage descargados al arrancar | 2 h | Commits de 80 MB cada vez que cambia el corpus. Imagen Docker más pesada |
| 23 | CSS por módulo (CSS Modules o un archivo por pantalla importado solo ahí) | 1 día | 7.334 líneas globales donde una regla nueva puede pisar otra pantalla |
| 24 | Unificar `requirements.txt` (raíz) y `api/requirements.txt` en uno con grupos opcionales | 1 h | Dos listas de dependencias |

### 4.4 Qué no conviene hacer ahora

- Reescribir `nucleo.py` o cambiar la búsqueda: está medido, probado con el set dorado y no es lo que crece con los canales.
- Cambiar de framework en la web o en la API: la estructura por pantalla y por router es razonable, el problema es la repetición entre lados y el tamaño de tres archivos.
- Renombrar `.streamlit/secrets.toml` sin el punto 3: solo cambia el nombre en 12 archivos sin resolver que hay dos cargadores.

---

## 5. Resumen para decidir

- La estructura general (web por pantalla, API por router, negocio en módulos de raíz compartidos con la cola) es sana y la cobertura de rutas con 170 pruebas es buena para el tamaño del proyecto.
- Lo que no aguanta un canal más tal como está: los canales repartidos en siete archivos y dos despachos, la cola sin protección contra corridas solapadas, el Dockerfile con lista a mano, y la Frase del día concentrada en dos archivos de 855 y 1.748 líneas.
- Lo que no se ve pero expone: tres listas de variables que no coinciden y que Render no sincroniza, contraseñas en claro como fallback, `service_role` en GitHub Actions, el esquema de 7 tablas que vive solo en Supabase.
- Los puntos 1 a 7 son un día de trabajo y bajan el riesgo de la semana de pruebas del equipo. Los puntos 8 a 16 son una semana y son la condición para WhatsApp real.

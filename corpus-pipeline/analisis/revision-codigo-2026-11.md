# Revisión de código y estructura de ChatbotVVAA (3/11/2026)

Análisis de conjunto después del 2/11 (33 commits en un día, Streamlit dado de baja, tarjeta «Mañana», solicitudes, estilo por frase, canal home, prototipo de WhatsApp, compartir piezas, avisos al equipo). Objetivo (precisado el 3/11): que la app sea escalable en todo sentido y esté estructurada para modificarla de la forma más fácil ante cualquier cambio. Por eso la propuesta (sección 5) se ordena por lo que cuesta hoy cada tipo de cambio (sección 4) y hay una guía «Cómo agregar X» (sección 6).

Método: solo lectura del repo `ChatbotVVAA` en `main` (último commit `3cfad17`, 3/11 00:02), pruebas corridas en local y el HANDOFF del 2/11. No se cambió código. Cada dato lleva archivo y línea o el comando con que se midió. Lo que no se comprobó se marca como supuesto.

Resultado de las pruebas (3/11):
- API: `python -m pytest api/tests -q` → 170 pasan, 1 se saltea (`test_chat_real` necesita `OPENAI_API_KEY`). 15 archivos, 159 funciones de prueba (algunas parametrizadas).
- Web: `npx tsc --noEmit -p .` en `web/` → sin errores.

---

## 1. Mapa de la arquitectura tal como está hoy

### 1.1 Las piezas

- **Web** (`web/`, Vite + React 18 + TypeScript estricto, Vercel). Una SPA con 30 rutas en `web/src/App.tsx:51-94`: chat, recortes y editor, proyectos, compartidos, cuenta, newsletter, frase del día, diseñar (`/publicar`), mis publicaciones, aprobación (5 solapas) y administración (6 solapas), estas dos bajo el grupo «Gestión» del menú (`web/src/componentes/Barra.tsx`). Habla con la API por cookie de sesión (`web/src/api.ts:16-33`). `vercel.json` solo reescribe todo a `index.html`.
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
  - `avisos.py` (148, commit `3cfad17` del 3/11): aviso por Slack o SMTP cuando llega una pieza a aprobación o se resuelve. Lo llaman `api/publicar_rutas.py`, `api/chat_rutas.py` y `api/newsletter_rutas.py`.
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

## 4. Qué cuesta hoy cambiar algo

El criterio que importa (precisado el 3/11): que la app sea escalable en todo sentido y que cualquier cambio o actualización se haga de la forma más fácil. Esta tabla mide eso: cuántos archivos hay que tocar hoy para cada tipo de cambio, dónde se toca tres por un cambio de uno, y a cuánto baja con la reestructuración.

| Cambio | Hoy: qué hay que tocar | Con la propuesta |
|---|---|---|
| **Un canal de publicación nuevo** (p. ej. WhatsApp real) | 12 a 14 lugares en dos lenguajes: `publicar.py` (`MODOS_*` :38-42, `Config` :82-137, el conector), `api/chat_rutas.py:34` `CANALES`, `api/publicar_rutas.py:44-54` `CANAL_TXT` y `FORMATO_POR_CANAL`, el despacho de `api/publicar_rutas.py:546-560`, el despacho de `procesar_cola.py:73-105`, `procesar_cola.py:46-48` (`--simular`), `programar_frases.py:38-41` si la frase sale por ahí, `web/src/util/publicar.ts:6-13`, `web/src/tiposPublicar.ts:3`, el filtro de `Publicaciones.tsx`, `render.yaml` y el panel de Render a mano, `cola.yml`, `.streamlit/secrets.toml`, el chequeo en `api/salud.py` y `api/Dockerfile:10` si el conector es un módulo nuevo | 2 archivos (`canales.py` y el conector) más una variable en una sola lista. La web recibe el canal por `GET /publicaciones/modos` |
| **Un campo nuevo en una pieza** (p. ej. hashtags, o «publicar también en el grupo») | 8 a 9 archivos: `api/publicar_rutas.py` (`Envio` :64, `_datos_borrador` :291, `pieza_de_fila` :303, `decorar` :323), `api/chat_rutas.py` (`Pieza` :60 y `_datos_borrador` :123, el mismo dict armado por segunda vez), `web/src/tiposPublicar.ts` (`PiezaForm` :36 y `PiezaGuardada` :61), `web/src/util/publicar.ts:135` (`desdeGuardada`), `Publicar.tsx` (estado y control), `VistaPrevia.tsx`. La base no cambia porque `pieza` es jsonb | 3 archivos: un modelo Pydantic `Pieza` único para chat y diseñar, el control en el formulario y la vista previa. Los tipos TS se generan |
| **Una solapa nueva en Frase del día** (como «Diseño» del 2/11) | 5 a 6 archivos y tres de ellos grandes: `FraseDelDia.tsx` en cuatro lugares (`type Solapa` :622, la lista de solapas :766, el render :798 y el componente nuevo dentro del mismo archivo), `apiFrases.ts`, `api/frases_rutas.py` (modelo y ruta, :75 y :345 para «Diseño»), `db.py` si guarda algo, una migración, `frases.css` | 3 archivos nuevos (el componente de la solapa, su ruta en un router chico, la migración) y una línea en la lista de solapas |
| **Una pantalla nueva** (p. ej. una campaña) | 8 archivos, casi todos inherentes: `App.tsx:51-94`, `Barra.tsx`, `paginas/X.tsx`, `apiX.ts`, `tiposX.ts`, `X.css`, `api/x_rutas.py`, `api/main.py:43-60` | 6: sin `apiX.ts` ni `tiposX.ts` escritos a mano (cliente único y tipos generados) |
| **Una tabla nueva en Supabase** | Una migración escrita a mano, aplicarla a mano en el panel, funciones en `db.py` (1.016 líneas), `monkeypatch` de cada función en los tests, anotar en el HANDOFF que se aplicó | Migración numerada, aplicada con un comando y registrada en una tabla, un módulo `db/<tabla>.py` chico |
| **Una variable de entorno nueva** | 5 lugares: `render.yaml`, el panel de Render a mano (el Blueprint no sincroniza), `cola.yml`, `.streamlit/secrets.toml`, `api/armar_env.py`, y el chequeo en `api/salud.py` si se quiere ver | 1 lista en el repo de la que salen `render.yaml`, `cola.yml` y el chequeo de Salud |
| **Un usuario más** | Sin tocar código: Administración → Usuarios (tabla `usuarios`). Salvo publicación directa: `PUBLICACION_DIRECTA` es una lista del entorno (`api/roles.py:38`) y se toca `render.yaml` más el panel de Render | Sin tocar código en ningún caso: el permiso de publicar directo pasa a la tabla |
| **Cambiar una regla de publicación** (qué canal va a la cola, el aviso de qué va a pasar) | 2 lados: `api/publicar_rutas.py:174` `_va_a_la_cola` y `web/src/util/publicar.ts:16` `vaALaCola`, `aviso` en los dos | Solo la API: la web recibe el aviso ya armado por `GET /publicaciones/modos` |
| **Un módulo nuevo en la raíz** (como `avisos.py` el 3/11) | `api/Dockerfile:10` a mano, y si se olvida, producción falla en el siguiente deploy | Nada: `COPY` por patrón o paquete |
| **Más usuarios al mismo tiempo** | El chat ejecuta una herramienta por vez para todos (`api/chat.py:194`). Render free duerme a los 15 min y arranca en 1 min | El usuario viaja como parámetro. Plan de Render que no duerme |

Dónde se toca tres archivos por un cambio de uno, resumido: los canales (siete definiciones y dos despachos), la pieza (dos modelos Pydantic y dos tipos TS para el mismo dict), las variables de entorno (tres listas), las reglas de publicación (API y web), y la Frase del día (una ruta de 855 líneas y una pantalla de 1.748 para cualquier cosa).

---

## 5. Propuesta de reestructuración, ordenada por lo que más abarata cada cambio

Esfuerzo estimado en horas de trabajo con Claude Code, incluyendo pruebas. Supuesto: una persona, sin cambiar de proveedor de hosting. Dentro de cada nivel, primero lo que más baja el costo de cambio.

### 5.1 Hacer ya (esta semana)

Lo que hoy obliga a tocar varios archivos por un cambio de uno, más tres riesgos que no son de estructura pero no pueden esperar.

| # | Qué | Esfuerzo | Qué cambia en el costo de modificar | Qué rompe si no se hace |
|---|---|---|---|---|
| 1 | `api/Dockerfile`: copiar los módulos de la raíz por patrón (`COPY *.py ./`) o moverlos a un paquete `fva/` | 1 h | Un módulo nuevo: 0 archivos de deploy en vez de 1 | Cada módulo nuevo rompe producción en el siguiente deploy. Pasó dos veces en dos días (`distribucion/` el 2/11, `avisos.py` el 3/11) |
| 2 | Una sola lista de variables en el repo (`api/armar_env.py` como fuente: nombre, secreto o no, dónde va) y generar desde ahí `envVars` de `render.yaml` y el `env` de `cola.yml`. Chequeo en `/salud/servicios` de las que faltan en el entorno | 4 h | Una variable nueva: 1 lugar en vez de 5 | Tres listas que ya no coinciden y nada avisa cuando Render no tiene una (pasó el 2/11 con WordPress en real) |
| 3 | Un solo cargador de secretos (`api.config.cargar` o un módulo de raíz equivalente, con `tomllib`) usado por `procesar_cola.py`, `procesar_clips.py` y los scripts, que avise si no encuentra el archivo | 2 h | Cambiar de dónde salen los secretos: 1 archivo en vez de 12 | Dos cargadores con reglas distintas. En local la cola puede correr sin claves y sin decirlo (`procesar_cola.py:29-35`) |
| 4 | `concurrency: cola` en `cola.yml` y marcar la pieza `procesando` antes de llamar al conector en `procesar_cola.py`, volviendo a `pendiente` si falla | 2 h | No baja el costo de cambio. Es seguridad | Una pieza real puede salir dos veces si se solapan dos corridas. El mail de la frase va a 2.200 personas |
| 5 | Handler global de excepciones en `api/main.py` (JSON con `detail` legible y `log.exception`) y captura de `URLError`/timeout en `db._req` | 2 h | Diagnosticar un error: el mensaje llega a la pantalla | La web muestra «Internal Server Error» sin pista |
| 6 | CI: `pytest` + `tsc` + `vite build` en cada push y pull request | 1 h | Cualquier cambio: las 170 pruebas corren solas | Nada frena un push roto a Render y Vercel |
| 7 | Limpieza de la deuda de Streamlit: docstrings propios en vez de «= publicar_ui.x», borrar `STREAMLIT_URL`, actualizar `api/README.md` y `web/README.md`, borrar `archivo/` y los worktrees viejos | 3 h | Leer el código para cambiarlo: no hay referencias a módulos que no existen | No rompe nada. Confunde a quien lea (y al asistente en cada sesión nueva) |

### 5.2 Hacer antes de sumar canales nuevos (WhatsApp real, Telegram, lo que venga)

| # | Qué | Esfuerzo | Qué cambia en el costo de modificar | Qué rompe si no se hace |
|---|---|---|---|---|
| 8 | **Registro único de canales** en un módulo de raíz `canales.py`: por canal, clave, nombre visible, formatos, modos válidos, variable `PUBLICAR_*`, si programa solo o va a la cola, y la función que lo publica (foto y video). De ahí salen `publicar.Config`, `CANALES_POSIBLES`, `CANAL_TXT`, `chat_rutas.CANALES`, los dos despachos y el filtro de Mis publicaciones. La web recibe la lista y los avisos por `GET /publicaciones/modos` y deja de tener `util/publicar.ts` y `type Canal` propios | 2 días | Un canal nuevo: 2 archivos en vez de 12 a 14. Una regla de publicación: 1 lado en vez de 2 | WhatsApp real = tocar todo eso coordinado en dos lenguajes. La web y la API ya divergen (`type Canal` con 4 valores, base con 8) |
| 9 | Una sola función `publicar.enviar_pieza(cfg, pieza, quien)` que reciba el dict de la tabla `publicaciones` y despache con el registro. La usan la cola, el envío directo y la aprobación | incluido en 8 | Un canal nuevo no toca ningún despacho | Tres caminos para publicar la misma pieza con reglas que se separan (hoy `--simular` no cubre 4 canales) |
| 10 | **Un modelo `Pieza` único** (Pydantic) compartido por `chat_rutas` y `publicar_rutas`, con `a_borrador()` y `desde_fila()` como métodos, y los tipos TS generados del OpenAPI (`openapi-typescript`) | 1 día | Un campo nuevo en la pieza: 3 archivos en vez de 8 a 9 | Cada campo se agrega dos veces del lado Python y dos del lado TS, y el desfase se ve en producción |
| 11 | **Esquema completo en el repo**: `api/migraciones/000_esquema_base.sql` con las 13 tablas tal como están, migraciones numeradas por fecha, una tabla `migraciones` con lo aplicado (o Supabase CLI) | 4 h | Una tabla o columna nueva: una migración que se aplica con un comando y queda registrada | Siete tablas viven solo en Supabase. No se puede levantar una base de prueba |
| 12 | **Partir `db.py` por dominio** (`db/conversaciones.py`, `db/publicaciones.py`, `db/frases.py`, `db/usuarios.py`, `db/clips.py`…) con una sola función pública de consulta que escape siempre, y sacar los `db._req` de las rutas (2.2) | 1 día | Una tabla nueva: un módulo chico propio. Cambiar cómo se habla con Supabase: 1 archivo en vez de 10 | `db.py` con 1.016 líneas y 13 tablas, y 9 archivos que entran por la función privada |
| 13 | **Partir `api/frases_rutas.py`** en calendario, mañana, mail, solicitudes y previas (un router cada uno bajo `/frases`) y **`FraseDelDia.tsx`** en `paginas/frase/` con un archivo por panel y por solapa, una lista de solapas registrada en un solo lugar y un hook `useFraseDelDia` para el estado compartido | 1,5 días | Una solapa nueva: 3 archivos nuevos y 1 línea, sin tocar los grandes | Cada pedido de la Frase del día agranda un archivo de 1.748 líneas con 60 estados y otro de 855 con 26 rutas |
| 14 | Pruebas de la cola y de la Frase del día con una `db` simulada: `encolar_frase` por canal, sumar canales a una frase encolada, frenar y volver a encolar, el mail en tandas con `perfit` simulado, `procesar_cola.main` con conectores simulados | 1 día | Un canal nuevo se prueba sin publicar nada | WhatsApp real sale sin red. La función que manda a 2.200 personas no tiene prueba directa |
| 15 | Pasar el usuario como parámetro a `nucleo._ejecutar_tool` y sacar `USUARIO_ACTUAL` y el candado global (`api/chat.py:194-199`) | 2 h | Más usuarios a la vez sin esperar en fila | Con más gente en el chat las búsquedas se encolan una detrás de otra |
| 16 | Decidir el plan de Render (USD 7/mes sin dormirse, HANDOFF 2/11 18:30) y, con el punto 4 hecho, dejar la cola en GitHub Actions o pasarla a un Cron Job de Render. Decisión del PM | 0 | Más usuarios sin el minuto de arranque | El arranque en frío y las caches perdidas se notan más con más gente |

### 5.3 Puede esperar

| # | Qué | Esfuerzo | Qué cambia en el costo de modificar | Qué rompe si no se hace |
|---|---|---|---|---|
| 17 | Un solo cliente HTTP en la web (`adminApi.ts` → `api.ts`) y los seis `api*.ts` generados o reducidos a llamadas de una línea | 4 h | Una pantalla nueva: 6 archivos en vez de 8 | Dos clientes idénticos que se mantienen por separado |
| 18 | Helpers de fecha en `web/src/util/fechas.ts` y borrar las copias (2.9) | 1 h | Un formato de fecha: 1 lugar | Formatos distintos entre pantallas |
| 19 | Pruebas de la web (Vitest + Testing Library) empezando por el flujo de Diseñar | 1,5 días | Cambiar una pantalla con red | Solo `tsc` protege a la web |
| 20 | Sacar el fallback de usuarios de secrets, `USUARIOS_JSON` y las listas `APROBADORES`/`ADMINS`/`PUBLICACION_DIRECTA` cuando todas las cuentas estén en la tabla (`api/importar_usuarios.py` ya existe) | 2 h | Un usuario con cualquier permiso: solo la tabla | Contraseñas en claro en local y en Render. Dos fuentes de verdad para los roles |
| 21 | Clave de Supabase acotada para la cola (rol de Postgres con permisos solo sobre `publicaciones`, `frases`, `frase_envios`, `config`) en vez de `service_role` en GitHub | 3 h | No cambia el costo. Es seguridad | Una fuga de los secrets de Actions da acceso total a la base |
| 22 | Corpus fuera del repo: `VECTORES=supabase` ya medido (22/10), o los dos archivos en Supabase Storage descargados al arrancar | 2 h | Actualizar el corpus: sin commits de 80 MB | Imagen Docker pesada, historial de git pesado |
| 23 | CSS por módulo (un archivo por pantalla importado solo ahí) | 1 día | Una regla nueva no pisa otra pantalla | 7.334 líneas globales |
| 24 | Unificar `requirements.txt` (raíz) y `api/requirements.txt` | 1 h | Una dependencia: 1 lista | Dos listas |

### 5.4 Qué no conviene hacer ahora

- Reescribir `nucleo.py` o cambiar la búsqueda: está medido con el set dorado y no es lo que crece con los canales ni con los usuarios.
- Cambiar de framework en la web o en la API: la estructura por pantalla y por router es la correcta. El problema es la repetición entre lados y el tamaño de tres archivos.
- Renombrar `.streamlit/secrets.toml` sin el punto 3: cambia el nombre en 12 archivos sin resolver que hay dos cargadores.

---

## 6. Cómo agregar X: camino actual y camino propuesto

### 6.1 Un canal de publicación (ejemplo: WhatsApp real por una API de terceros)

Camino actual (lo que habría que hacer hoy, en orden):
1. `publicar.py`: agregar el modo `real` a `MODOS_WA` (:41), leer la variable nueva en `Config` (:82-137), escribir el envío real en `publicar_whatsapp` (:427).
2. `procesar_cola.py:73-105`: la rama `whatsapp` ya existe. Si el canal lleva video, agregar la rama con `video_url`. Agregar la variable a `--simular` (:46-48).
3. `api/publicar_rutas.py`: agregar `whatsapp` a `CANAL_TXT` (ya está, :44) y a `FORMATO_POR_CANAL` (:54) si aplica, y la rama en el despacho de `enviar` (:546-560) para que se pueda enviar directo desde Diseñar.
4. `api/chat_rutas.py:34`: agregar el canal a `CANALES` para que el asistente lo proponga y `modos` lo devuelva.
5. `programar_frases.py:38-41`: ya está en `CANALES_POSIBLES`. Si el canal nuevo no fuera de la frase, no se toca.
6. `web/src/tiposPublicar.ts:3`: agregar el valor a `type Canal`. `web/src/util/publicar.ts:6-13`: agregarlo a `CANALES`, `NOMBRE_CANAL` y `NOMBRE_API`, y revisar `vaALaCola` y `aviso`. `web/src/paginas/Publicar.tsx`: la tarjeta del canal y la vista previa en `VistaPrevia.tsx`. `Barra.tsx`: sacar el «pronto».
7. `render.yaml` más el panel de Render a mano, `cola.yml`, `.streamlit/secrets.toml` y `api/armar_env.py`: la variable de modo y las claves del proveedor.
8. `api/salud.py`: un chequeo del proveedor si se quiere ver en Salud.
9. `api/Dockerfile:10`: si el conector es un módulo nuevo.
10. Pruebas: `test_publicar.py` con el conector mockeado. La cola no tiene pruebas.

Camino propuesto (con los puntos 8, 9, 2 y 1 hechos):
1. `canales.py`: una entrada nueva con clave, nombre, formatos, modos válidos, variable, si va a la cola y la función de envío.
2. El conector en `publicar.py` (o un módulo `conectores/whatsapp.py`).
3. La variable en la lista única. `render.yaml` y `cola.yml` se regeneran. Salud la chequea sola.
4. Pruebas: `enviar_pieza` con el conector simulado, que ya cubre la cola y el envío directo.
La web no se toca: recibe el canal, el nombre, los formatos y el aviso por `GET /publicaciones/modos`.

### 6.2 Una solapa en el detalle del día de Frase del día (ejemplo: «Historial» de cuándo salió la frase)

Camino actual:
1. `api/frases_rutas.py`: un modelo Pydantic si recibe datos y una ruta nueva entre las 26 que hay. Si guarda algo, un campo en `PATCH /frases/{id}` (:345) como se hizo con `estilo` (:75 y :362).
2. `db.py`: la columna en `CAMPOS_FRASE` (:440) y una función si hace falta.
3. `api/migraciones/<nombre>.sql` escrita a mano, aplicada a mano en Supabase, anotada en el HANDOFF.
4. `web/src/apiFrases.ts`: el tipo `Frase` (:13) y la llamada.
5. `web/src/paginas/FraseDelDia.tsx`: agregar el valor a `type Solapa` (:622), la entrada en la lista de solapas (:766), el render condicional (:798) y el componente nuevo en el mismo archivo (las 19 que hay van de la línea 513 a la 1.631). Si la solapa necesita datos del padre, pasan por las props de `DetalleDia` (:624).
6. `web/src/frases.css`.
7. `api/tests/test_frases_rutas.py`.

Camino propuesto (con los puntos 11, 12 y 13 hechos):
1. `web/src/paginas/frase/solapas/Historial.tsx`: el componente, con los datos que necesita por el hook `useFraseDelDia`.
2. Una línea en la lista de solapas de `paginas/frase/DetalleDia.tsx`.
3. `api/frases/dia_rutas.py`: la ruta, en un router de menos de 200 líneas. `db/frases.py`: la función.
4. `api/migraciones/2026-11-xx_frases_historial.sql`, aplicada con un comando y registrada.
5. La prueba al lado de la ruta. El tipo TS sale solo del OpenAPI.

### 6.3 Una tabla nueva en Supabase (ejemplo: `whatsapp_envios`)

Camino actual:
1. Escribir `api/migraciones/whatsapp_envios.sql` a mano, mirando otra migración para copiar el formato, con RLS si se quiere (no protege nada frente a `service_role`).
2. Aplicarla a mano en el SQL Editor de Supabase (o con el MCP) y anotar en el HANDOFF que se aplicó, porque el repo no lo registra.
3. `db.py`: las funciones de la tabla (crear, listar, actualizar) al final del archivo de 1.016 líneas, con los filtros PostgREST armados a mano y el escape que cada uno recuerde poner.
4. Las rutas que la usen: con `db.<función>` o, como hoy pasa en 9 archivos, con `db._req` directo.
5. `api/tests`: `monkeypatch.setattr(db, "<función>", …)` en cada prueba que la toque. No hay forma de probar contra una base de prueba.
6. Para saber qué hay en la base hoy: entrar al panel. Siete tablas no tienen DDL en el repo.

Camino propuesto (con los puntos 11 y 12 hechos):
1. `api/migraciones/2026-11-xx_whatsapp_envios.sql`, con número y fecha.
2. Un comando que la aplica y la anota en la tabla `migraciones` (o Supabase CLI, que además genera los tipos).
3. `db/whatsapp_envios.py` con las funciones de la tabla, usando `db.consulta(tabla, filtros, select, order)` que escapa siempre.
4. Las rutas solo importan ese módulo. Los tests simulan ese módulo chico.
5. `000_esquema_base.sql` más las migraciones numeradas levantan una base de prueba desde cero.

---

## 7. Resumen para decidir

- La estructura general (web por pantalla, API por router, negocio en módulos de raíz compartidos con la cola) es sana, y 170 pruebas de rutas es una buena base para el tamaño del proyecto.
- Lo que hoy hace caro cada cambio: un canal toca 12 a 14 lugares, un campo de la pieza 8 a 9, una variable 5, una solapa de la Frase del día 5 o 6 archivos grandes, una regla de publicación 2 lados. Son cinco focos de repetición, no cincuenta.
- Lo que no se ve pero expone: la cola sin protección contra corridas solapadas, el Dockerfile con lista a mano, tres listas de variables que Render no sincroniza, contraseñas en claro como fallback, `service_role` en GitHub, siete tablas que viven solo en Supabase.
- Los puntos 1 a 7 son un día y medio de trabajo. Los puntos 8 a 16 son una semana y dejan un canal nuevo en 2 archivos, un campo en 3, una solapa en 3 y una tabla en 2 más un comando.

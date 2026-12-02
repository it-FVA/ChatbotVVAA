# Housekeeping de los dos repos (5/11/2026)

Inventario de solo lectura. No se borró, movió ni commiteó nada. `clave.env` no se abrió.
Método: tamaños con el disco, fechas con `git log -1` (casi todo el repo viejo figura 21/9 por el commit de reorganización, así que uso la fecha del README/HANDOFF cuando importa), dependencias con `git grep` en ChatbotVVAA y lectura de los `import` de cada script de fva-transcripcion.

Clases: **se usa** · **referencia** · **duplicado** · **sobra**.

## 0. Lo que más importa

- **El corpus está duplicado y hoy es idéntico.** `corpus/fragmentos.jsonl` (26,1 MB) y `corpus/fragmentos_openai.npy` (51,7 MB) tienen el mismo MD5 que los de la raíz de ChatbotVVAA. La copia buena para producción es la de ChatbotVVAA (la que va en el Dockerfile). La fuente de edición es la de fva-transcripcion (de ahí se copia).
- **ChatbotVVAA depende de fva-transcripcion en cuatro cosas concretas** (ver §1.1). Si se archiva el repo viejo sin moverlas, se rompe algo.
- **fva-transcripcion casi no depende de ChatbotVVAA.** Solo dos scripts de `conectores/` leen archivos de ChatbotVVAA. Los `import publicar` de `conectores/` importan **su propia copia vieja** (`conectores/publicar.py`, 259 líneas; la de ChatbotVVAA tiene 867), no la de la plataforma.
- **Lo único no regenerable**: `youtube/crudos/` (657 MB, fuera de git, JSON crudo de AssemblyAI). Hoy no hay otra copia que yo pueda verificar. Antes de tocar nada, confirmar que está respaldado en Drive o disco.
- **Lo más pesado y sobrante está en ChatbotVVAA**: `.claude/worktrees/` pesa unos 950 MB (9 worktrees, todos sin cambios sin commitear; 8 de 9 ramas ya están en `main`).

## 1. fva-transcripcion

Pesa en disco unos 1.120 MB (`.git` 121 MB aparte). Tamaño por carpeta: `youtube` 685, `corpus` 282, `conectores` 84, `libros` 33, `analisis` 12,6, `web` 5, resto menos de 1.

### 1.1 Qué de fva-transcripcion usa ChatbotVVAA hoy (verificado con grep)

| Referencia en ChatbotVVAA | Qué lee | Si falta |
|---|---|---|
| `secretos.py:13` | `../fva-transcripcion/clave.env` (opcional, uso desde terminal) | Solo afecta scripts locales. Producción usa variables de entorno |
| `publicar.py:101-102` | `youtube_token.json` en `fva-transcripcion/` como último recurso si no hay `YOUTUBE_TOKEN_JSON` | Solo local. En Render/Actions va el secret |
| `comparar_busqueda.py:107`, `medir_set_dorado.py:33` | `analisis/Set-dorado-BORRADOR.xlsx - Borrador.csv` | Las dos herramientas de medición dejan de andar |
| `recortar_clip.py:21` (docstring) y la cola de recortes | `conectores/exportar_palabras.py` genera los `<id>.palabras.json` para los subtítulos | Videos nuevos sin subtítulos quemados |
| README, `api/README.md`, `web/README.md`, `api/main.py`, `newsletter.py`, `nucleo.py` | Solo enlaces/comentarios a `HANDOFF.md`, `analisis/plan-interfaz-propia-2026-10.md`, `perfit-frase-del-dia-setup.md`, `newsletter-formato.md`, `medir_basura_y_duplicados.py`, `banco_de_pruebas.py` | Quedan enlaces rotos si se mueven |

Al revés (fva-transcripcion → ChatbotVVAA): `conectores/bajar_originales.py:19` lee `ChatbotVVAA/fragmentos.jsonl`; `conectores/historial_facebook.py:21` lee `ChatbotVVAA/.streamlit/secrets.toml`; `banco_de_pruebas.py` replica la lógica de `nucleo.py` (solo comentario, no importa).

### 1.2 Raíz: scripts

| Ítem | Qué es | Tamaño | Última | Clase | Nota |
|---|---|---|---|---|---|
| `transcribir_youtube.py` | Transcribe videos con AssemblyAI + yt-dlp, deja `youtube/crudos` y `transcripts` | 9 KB | 21/9 | **se usa** | Primer paso del pipeline |
| `agregar_al_corpus.py` | Suma PDF/TXT/DOCX al corpus + embeddings sin regenerar, con backup | 10 KB | 23/9 | **se usa** | El README dice «usar este» |
| `reembed_openai.py` | Rehace `fragmentos_openai.npy` desde cero (~US$0,10) | 3 KB | 21/9 | **se usa** | Plan B si el .npy se desalinea |
| `etiquetar_taxonomia_v2.py` | Etiqueta cada fragmento con tema y faceta | 13 KB | 21/9 | **referencia** | Su salida (`fragmentos_con_taxonomia.jsonl`) no la consume ChatbotVVAA (0 referencias) |
| `banco_de_pruebas.py` | recall@10/20 y MRR sobre el set dorado; histórico en `analisis/` | 21 KB | 21/9 | **referencia** | `medir_set_dorado.py` de ChatbotVVAA mide sobre el núcleo real. No verifiqué si lo reemplaza del todo |
| `medir_basura_y_duplicados.py` | Mide basura y duplicados del corpus | 9 KB | 21/9 | **referencia** | `nucleo.py:125` lo cita |
| `cobertura_catalogacion.py` | Cuenta campos de catalogación llenos | 10 KB | 21/9 | **referencia** | Análisis de septiembre |
| `inventario_libros_ingles.py` | Inventario de `libros/ingles/` | 9 KB | 21/9 | **referencia** | Ya corrió |
| `proponer_autores_inventario.py`, `aplicar_autores_inventario.py` | Cargan autores al inventario (23/9 y 7/10) | 6 y 8 KB | 23/9, 7/10 | **referencia** | Una sola vez |
| `etiquetar_temas.py` | Etiquetado v1 de temas | 5 KB | 31/8 | **sobra** | Lo reemplaza `etiquetar_taxonomia_v2.py` (11/9). Solo lo cita el HANDOFF viejo |
| `armar_corpus.py` | Armó el corpus original | 5 KB | 13/8 | **sobra** | El propio README dice que **no reproduce** el corpus (pierde `pagina`). Correrlo pisaría el corpus bueno |
| `vectorizar.py`, `buscar.py` | Motor local e5 (sentence-transformers) | 1 y 4 KB | 13/8 | **sobra** | README: «Legacy, ya no se usa». Producción usa OpenAI 512 + pgvector |

### 1.3 Raíz: documentos

| Ítem | Qué es | Tamaño | Clase |
|---|---|---|---|
| `HANDOFF.md` | Diario de trabajo (último 5/11) | 350 KB | **referencia** (ChatbotVVAA lo enlaza) |
| `ESTADO.md` | Proyecto completo, decisiones, taxonomía (24/9) | 60 KB | **referencia** |
| `FOCO.md`, `SUGERENCIAS.md`, `ARQUITECTURA-BUSCADOR.md` | Pedidos del equipo, observaciones, capas del buscador (septiembre) | 7, 9, 10 KB | **referencia** |
| `README.md` | Índice del repo | 4 KB | **referencia, desactualizado**: dice que la app es Streamlit y se corre con `streamlit run app.py` |
| `FVA-Demo-Corpus-Unico.pdf` | Demo de agosto | 5 KB | **referencia** |
| `clave.env` | Secretos locales | 1 KB | **se usa** (no abierto). Ignorado por git |
| `.gitignore`, `.gitattributes` | Config | 1 KB | **se usa** |

### 1.4 Carpetas

| Carpeta | Qué es | Tamaño | Última | Clase | Nota |
|---|---|---|---|---|---|
| `youtube/crudos/` | JSON crudo de AssemblyAI y YouTube (1.171 archivos) | 657 MB | 13/8 | **se usa** | No regenerable, fuera de git. `exportar_palabras.py` lo lee. **Respaldar aparte** |
| `youtube/transcripts/`, `videos.json` | 587 transcripciones limpias + lista | 28 MB | 21/9 | **se usa** | Fuente del corpus. En git |
| `libros/` (txt, `originales/`, `ingles/`) | Textos y PDFs de los libros | 33 MB | 25/9 | **se usa** | Fuente. En git |
| `libros/_parts_tmp/` | Vacía | 0 | 21/9 | **sobra** | |
| `web/articulos.jsonl` | 1.388 artículos del sitio | 5 MB | 21/9 | **se usa** | Fuente. Fecha de captura: 21/9, ver si hay que refrescar |
| `corpus/fragmentos.jsonl` | EL corpus | 26,1 MB | 20/10 | **se usa** / **duplicado** | Copia en ChatbotVVAA, idéntica hoy (MD5) |
| `corpus/fragmentos_openai.npy` | Embeddings OpenAI 512 | 51,7 MB | 20/10 | **se usa** / **duplicado** | Copia en ChatbotVVAA, idéntica. Fuera de git acá |
| `corpus/*.backup-2026-10-20-1137.*` | Respaldo previo a sumar material | 77,8 MB | 20/10 | **sobra** | El jsonl está en git; el .npy se regenera. `.gitignore` ya dice «git es el backup» |
| `corpus/fragmentos_vectores.npy` | Embeddings e5 locales | 70,5 MB | 13/8 | **sobra** | Del motor legacy |
| `corpus/fragmentos_con_taxonomia.jsonl`, `..._con_temas.jsonl` | Salidas de etiquetado | 30,7 + 25,0 MB | sep. | **sobra** (regenerable) | Gitignoreadas, "se regeneran con etiquetar_taxonomia_v2.py (centavos)". ChatbotVVAA no las usa. `con_temas` es de la v1 |
| `conectores/publicar.py` | Publicador de la época Streamlit | 259 líneas | 23/9 | **duplicado** | Copia buena: `ChatbotVVAA/publicar.py` (867 líneas, con canales, cola y modos) |
| `conectores/probar_*.py` (instagram, publicar, wordpress, youtube), `COMO-PROBAR.md` | Pruebas manuales de conectores | ~5 KB | 23-24/9 | **sobra** | Prueban el publicar viejo. Hoy cubren `api/tests/` (test_publicar, test_canales) y el CI |
| `conectores/subir_banco.py` | Subía imágenes al banco | 8 KB | 5/10 | **sobra** | Lo reemplaza `banco.py` + sincronización con Drive de ChatbotVVAA |
| `conectores/historial_facebook.py` | Bajó el historial de la página (15/10) | 3 KB | 15/10 | **sobra** | Una vez. Resultado: `analisis/facebook-*.csv`. Lee el `secrets.toml` de ChatbotVVAA |
| `conectores/bajar_originales.py`, `bajar_hasta_completar.sh`, `_corriendo_bajada.ps1` | Bajada de los mp4 originales a Drive (15/10) | ~4 KB | 15/10 | **referencia** | Terminó (log en `analisis/originales-bajada.log`). Se reusa si hay videos nuevos |
| `conectores/exportar_palabras.py` | Palabras con tiempos desde los crudos, a Drive | 3 KB | 15/10 | **se usa** | Lo pide la cola de recortes. Candidato a mover (§3) |
| `conectores/ACCIONES-POR-CANAL.md` | Qué acción hace cada canal | 8 KB | 25/9 | **referencia** | Anterior a `canales.py` |
| `conectores/bin/ffmpeg.exe` | ffmpeg para Windows | 83,6 MB | — | **sobra** (descargable) | Gitignoreado. Actions instala el suyo; `procesar_clips.py` usa el del PATH. Solo útil si recortás local en esta carpeta |
| `conectores/staging/`, `conectores/__pycache__/` | Vacía / caché | 0,05 MB | — | **sobra** | |
| `distribucion/` (`enviar_frase_del_dia.py`, `frases.json`, `newsletter/dia-1..7.html`, README) | Frase del día por webhook de Perfit (septiembre) | 0,04 MB | 21/9 | **sobra** | Reemplazada por `frase_mail.py`, `programar_frases.py` y `distribucion/frase_mail_plantilla.html` de ChatbotVVAA (HANDOFF §«el mail es una pieza más de la cola»). `frases.json` son 7 frases de prueba. Las 591 reales están en Supabase vía `importar_frases.py` |
| `marca/` | `marca.md` + logos | 0,2 MB | 21/9 | **duplicado** | `logo.png` está en ChatbotVVAA (lo copia el Dockerfile). `marca.md` es referencia |
| `documentos/` | Mail a Jesi sobre auditoría de YouTube (5/11) | 4 KB | 5/11 | **referencia** | Reciente |
| `analisis/` | 94 archivos: planillas, taxonomías, set dorado, planes, informes de Perfit, revisión de código | 12,6 MB | 5/11 | **referencia** | El set dorado `Set-dorado-BORRADOR.xlsx - Borrador.csv` es **dependencia viva**. `plan-interfaz-propia`, `perfit-frase-del-dia-setup`, `newsletter-formato` están enlazados desde ChatbotVVAA |
| `analisis/` subcarpetas `respaldos/` (0,2 MB, dos JSON de eventos del sitio) y `ux-2026-10-16/` (0,3 MB) | Respaldos y capturas de UX | 0,5 MB | oct. | **referencia** | |
| `analisis/facebook-historial-2026-10-15.csv` | Historial de la página | 7,9 MB | 15/10 | **referencia** | Lo más pesado de `analisis/`. Está en git |
| `Trash Can/` | Vacía | 0 | 9/9 | **sobra** | Gitignoreada |
| `__pycache__/` | Caché de Python 3.10 | 0,03 MB | 26/9 | **sobra** | Gitignoreada |

Dentro de `analisis/` hay versiones repetidas de la taxonomía y del set dorado (`Taxonomia_v02_normalizada*` ×8, `Set-dorado-*` ×9, `Copia de Taxonomia_*` ×7). Pesan poco. El README ya dice que la verdad vive en Google Sheets y que los archivos son «fotos con fecha». No toqué nada.

## 2. ChatbotVVAA (más corto)

Pesa unos 1.060 MB sin `node_modules` (`.git` 97 MB).

| Ítem | Tamaño | Clase | Verificación |
|---|---|---|---|
| `.claude/worktrees/` (9 worktrees) | ≈ 950 MB | **sobra** (la mayoría) | `git status` limpio en los 9. Ramas ya en `main`: affectionate-hawking, confident-khayyam, cool-ardinghelli, infallible-elion, pensive-mccarthy, sleepy-tu, subir-video, youthful-einstein (`frase-mail-madrugada`). **No está en `main`: `dreamy-kirch` (`claude/newsletter-colaborativo`)** → revisar antes. Están ligados a sesiones abiertas (todas «idle»). Se limpian con la herramienta de worktrees de la app, no a mano |
| `web/capturas/` | 22 MB (113 archivos, 109 PNG + 3 scripts `.mjs`) | **referencia** | **Están en git.** `web/README.md` los cita como evidencia y da los comandos `node capturas/capturas*.mjs`. Los PNG sobran para operar; los `.mjs` se usan |
| `.agents/skills/developing-with-streamlit/` y `.claude/skills/developing-with-streamlit/` | chico | **sobra** | Skill de Streamlit, versionada. 0 imports de `streamlit` en el código (`git grep`) |
| `.streamlit/secrets.toml` | 10 KB | **se usa** | **No es resto**: `secretos.py:14` lo lee por defecto, `README` y el `.gitignore` lo tratan como el archivo local de secretos. Es lo único que hay en `.streamlit/` (no hay `config.toml`, ni páginas, ni `app.py`) |
| `archivo/` | vacía | **sobra** | Carpeta sin contenido |
| `informes/` (11 .md de mediciones de oct.) | 0,14 MB | **referencia** | Salida de `medir_set_dorado.py`/`comparar_busqueda.py` |
| `comparar_busqueda.py`, `medir_set_dorado.py` | 7 + 10 KB | **se usa** (medición) | Ninguna otra pieza los importa, salvo `nucleo.py` (comentario). Dependen del CSV del set dorado en fva-transcripcion |
| `autorizar_drive.py`, `autorizar_youtube.py` | pequeños | **se usa** | Los nombra `api/salud.py` y sus pruebas (mensajes de qué correr) |
| `subir_embeddings.py` | 5 KB | **se usa** | Hace falta cada vez que cambia el corpus mientras `VECTORES=supabase` |
| `importar_frases.py` | 4 KB | **se usa** | Lo cita `api/frases/calendario.py` y `db/frases.py` |
| Resto de la raíz (`nucleo`, `publicar`, `canales`, `banco`, `newsletter`, `perfit`, `meta_token`, `procesar_cola`, `procesar_clips`, `recortar_clip`, `programar_frases`, `frase_mail`, `imagen`, `documentos`, `avisos`, `secretos`) | — | **se usa** | Todos importados por `api/`, workflows o pruebas |
| `requirements.txt` | — | **se usa** | Ninguna dependencia de Streamlit ni de pandas. `python-multipart` e `httpx` no se importan a mano pero los exigen FastAPI y su `TestClient`. `rank_bm25` solo lo toca `nucleo.py` (modo local). No encontré dependencias huérfanas |
| `fragmentos.jsonl`, `fragmentos_openai.npy` | 26,2 + 51,7 MB | **se usa** / **duplicado** | Copia de producción. El `.npy` sigue en la imagen solo como respaldo de `VECTORES=local` |
| `__pycache__/`, `.pytest_cache/` | 0,85 MB | **sobra** | Gitignoreadas, 0 `.pyc` en git |
| `.github/workflows/` (ci, cola, recortar_clip, recortar_pendientes) | — | **se usa** | |

## 3. Pipeline del corpus, de punta a punta

1. **Insumos**: videos nuevos → `transcribir_youtube.py` (AssemblyAI) deja `youtube/crudos` y `youtube/transcripts`. Libros, PDFs y DOCX nuevos → carpeta `libros/`. Artículos del sitio → `web/articulos.jsonl`.
2. **Sumar al corpus**: `agregar_al_corpus.py` corta en fragmentos de hasta 1.000 caracteres, pide los embeddings a OpenAI (512 dim) y los agrega al final de `corpus/fragmentos.jsonl` y `corpus/fragmentos_openai.npy`, con backup. Si el .npy queda desalineado: `reembed_openai.py` lo rehace entero (~US$0,10).
3. **Opcional**: `etiquetar_taxonomia_v2.py` etiqueta tema y faceta. Nada de producción lo consume hoy.
4. **Publicar el corpus**: copiar los dos archivos a la raíz de ChatbotVVAA, correr `subir_embeddings.py` (pgvector, idempotente, verifica conteo) y pushear. Render redespliega con el Dockerfile.
5. **Subtítulos**: `conectores/exportar_palabras.py` saca las palabras con tiempos de los crudos y las deja en Drive para los recortes.

**Hueco que encontré:** `armar_corpus.py` no reproduce el corpus y `agregar_al_corpus.py` lee PDF/TXT/DOCX. **No hay un script verificado que sume al corpus existente un video nuevo desde `youtube/transcripts/`.** Si el último corpus (20/10) sumó videos, se hizo a mano o con un paso que no está en el repo. A confirmar en el HANDOFF o con Franco antes de apoyarse en este pipeline.

### ¿Vive bien en fva-transcripcion o conviene `herramientas/corpus/` en ChatbotVVAA?

| | Dejarlo en fva-transcripcion | Moverlo a ChatbotVVAA |
|---|---|---|
| **A favor** | Ya funciona y está documentado en el HANDOFF. El repo ya aloja los insumos pesados (crudos, libros) que no caben en ChatbotVVAA. Producción queda liviana (`.git` de 97 MB). Separa «datos» de «plataforma» | Un solo repo, un solo `clone`. Se acaba el paso manual de copiar y la copia doble del corpus (78 MB duplicados). `subir_embeddings.py` ya está en ChatbotVVAA, hoy el paso 4 cruza repos. Se ordenan los enlaces `../fva-transcripcion/...` |
| **En contra** | Dos repos que hay que mantener sincronizados a mano. ChatbotVVAA mira rutas relativas al hermano (`clave.env`, set dorado, token). README viejo: confunde a quien llega | Los 657 MB de crudos y 33 MB de libros no deberían entrar al repo de producción. Habría que dejar los datos afuera (Drive/disco) y mover solo scripts, o repo aparte. Cada `agregar_al_corpus` sin cuidado engorda el `.git` de producción (el .npy ya está versionado: 51 MB por versión). Se pierde el historial (250 commits) o hay que migrarlo |
| **Costo** | Corregir README y enlaces | Mover ~6 scripts, ajustar rutas (`BASE`) y pruebas, y decidir dónde viven los insumos |

Variante intermedia (para evaluar): mover a `ChatbotVVAA/herramientas/corpus/` solo los scripts (`agregar_al_corpus.py`, `reembed_openai.py`, `exportar_palabras.py`, `transcribir_youtube.py`) y dejar los datos pesados en fva-transcripcion o fuera de git. No es una recomendación.

## 4. Propuesta (sin ejecutar nada)

### 4.1 Borrar sin riesgo

| Qué | Dónde | MB | Por qué estoy seguro |
|---|---|---|---|
| `corpus/fragmentos.backup-2026-10-20-1137.jsonl` | fva-transcripcion | 26,1 | El jsonl vigente está en git y en ChatbotVVAA (MD5 igual) |
| `corpus/fragmentos_openai.backup-2026-10-20-1137.npy` | fva-transcripcion | 51,6 | Idem, el vigente es idéntico al de ChatbotVVAA |
| `corpus/fragmentos_vectores.npy` | fva-transcripcion | 70,5 | Motor e5 legacy, sin referencias en ningún repo |
| `Trash Can/`, `libros/_parts_tmp/`, `conectores/staging/` (vacías) | fva-transcripcion | 0 | Vacías |
| `__pycache__/` y `conectores/__pycache__/` | fva-transcripcion | 0,1 | Caché, gitignoreada |
| `archivo/` (vacía) | ChatbotVVAA | 0 | Vacía |
| `__pycache__/`, `.pytest_cache/` | ChatbotVVAA | 0,9 | Caché, gitignoreada |
| **Subtotal** | | **≈ 149** | |

Casi sin riesgo (regenerable o descargable, a decisión de Franco): `corpus/fragmentos_con_taxonomia.jsonl` 30,7 MB y `fragmentos_con_temas.jsonl` 25,0 MB (se rehacen con `etiquetar_taxonomia_v2.py`, centavos); `conectores/bin/ffmpeg.exe` 83,6 MB (descargable). Suma ≈ 139 MB más.

Worktrees de ChatbotVVAA: ≈ 950 MB entre los 9. Las 8 ramas ya mergeadas se pueden quitar con la herramienta de worktrees de la app. `dreamy-kirch` (`claude/newsletter-colaborativo`) no está en `main`: mirarlo primero. Las sesiones asociadas siguen abiertas.

### 4.2 Archivar (a `archivo/` o a un repo aparte)

| Qué | MB | Motivo |
|---|---|---|
| `distribucion/` completa (Frase del día por Perfit, versión Streamlit) | 0,04 | La reemplazó la cola de ChatbotVVAA (`frase_mail.py`) |
| `conectores/publicar.py`, `probar_*.py`, `COMO-PROBAR.md`, `subir_banco.py`, `historial_facebook.py` | 0,05 | Publicador viejo y pruebas manuales, reemplazados por `publicar.py`, `canales.py`, `banco.py` y `api/tests/` |
| `armar_corpus.py`, `etiquetar_temas.py`, `vectorizar.py`, `buscar.py` | 0,02 | Superados o peligrosos (`armar_corpus.py` pisaría el corpus bueno) |
| Análisis de una sola vez: `cobertura_catalogacion.py`, `inventario_libros_ingles.py`, `proponer/aplicar_autores_inventario.py`, `medir_basura_y_duplicados.py` | 0,05 | Ya corrieron. `nucleo.py` cita el último en un comentario: ajustar |
| `analisis/facebook-historial-2026-10-15.csv` | 7,9 | Lo más pesado de `analisis/`, sin consumidor vivo |
| `web/capturas/*.png` de ChatbotVVAA (los `.mjs` quedan) | ≈ 22 | Evidencia visual, no hace falta en el repo de producción. Ajustar citas en `web/README.md` |
| Skills de Streamlit (`.agents/` y `.claude/skills/`) de ChatbotVVAA | chico | App dada de baja el 2/11 |
| **Subtotal** | **≈ 30** | |

Primero corregir el `README.md` de fva-transcripcion (todavía habla de `streamlit run app.py`) o archivarlo con una nota de qué quedó.

### 4.3 Mover a ChatbotVVAA

| Qué | Motivo | Ojo |
|---|---|---|
| `conectores/exportar_palabras.py` | Lo exige la cola de recortes que vive en ChatbotVVAA; hoy su docstring apunta al otro repo | Lee `youtube/crudos` (en fva-transcripcion) |
| `analisis/Set-dorado-BORRADOR.xlsx - Borrador.csv` | Lo leen `comparar_busqueda.py` y `medir_set_dorado.py` por ruta relativa al hermano | Cambiar la ruta en los dos scripts |
| Los 4 documentos que ChatbotVVAA enlaza: `plan-interfaz-propia-2026-10.md`, `perfit-frase-del-dia-setup.md`, `newsletter-formato.md`, y el `HANDOFF.md` | Evitar enlaces rotos | Son opcionales: si el HANDOFF se queda, no se mueve |
| `agregar_al_corpus.py`, `reembed_openai.py`, `transcribir_youtube.py` | Solo si Franco elige la variante «un solo repo» (ver §3) | Decisión abierta |

Cosas a ajustar si se archiva fva-transcripcion o se mueve algo: `secretos.py:13` (`clave.env`), `publicar.py:101-102` (`youtube_token.json`), `README.md` líneas 25, 104 y 107.

### 4.4 Totales

| Lista | MB liberados |
|---|---|
| Borrar sin riesgo (fva + ChatbotVVAA, sin worktrees) | ≈ 149 |
| Casi sin riesgo (etiquetados regenerables + ffmpeg) | ≈ 139 |
| Worktrees ya mergeados de ChatbotVVAA | hasta ≈ 950 (no medí cada uno) |
| Archivar | ≈ 30 (se mueven, no se liberan del todo) |
| Mover | ≈ 0 (se mueven pocos KB) |

Lo que **no** conviene tocar: `youtube/crudos/` (657 MB, no regenerable), `youtube/transcripts/`, `libros/`, `web/articulos.jsonl`, `corpus/fragmentos*.{jsonl,npy}`, `.streamlit/secrets.toml` de ChatbotVVAA y `clave.env`.

## 5. Lo que no verifiqué

- Que `youtube/crudos/` tenga respaldo fuera de esta máquina.
- Si `banco_de_pruebas.py` está completamente reemplazado por `medir_set_dorado.py`.
- Cómo se sumaron al corpus los videos nuevos (ver hueco en §3).
- El tamaño exacto de cada worktree y de las skills de Streamlit.
- Si `web/articulos.jsonl` (21/9) está al día con el sitio.
- No abrí `clave.env`, `secrets.toml` (solo vi los nombres de las claves, con valores ocultos) ni ningún token.

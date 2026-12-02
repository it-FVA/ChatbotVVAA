> **Mudanza (2/12/2026):** esto era el repo `fva-transcripcion`. Ahora vive acá, dentro de ChatbotVVAA, con todo su historial. El diario (`HANDOFF.md`) y los análisis (`analisis/`) pasaron a `../docs/`. Los crudos de YouTube (`youtube/crudos/`, 658 MB) y los embeddings siguen fuera de git, en esta carpeta y espejados en Drive.

# FVA — Corpus y archivo (Vivir Agradecidos)

Desde el 5/11/2026 este repo es el **corpus y archivo** de la plataforma. La plataforma (API, web, cola de publicación, chat)
vive en el repo hermano **ChatbotVVAA**. Acá quedan los insumos pesados, el pipeline que arma el corpus, el diario de trabajo
y los análisis. La app de Streamlit se dio de baja el 2/11 y ya no existe `app.py`.

## Si retomás el proyecto, leé en este orden

1. `HANDOFF.md`: diario de trabajo, qué está verificado y el estado al cierre de la última sesión.
2. `ESTADO.md`: objetivo, actores, decisiones, plan, taxonomía.
3. `FOCO.md`: qué pidió el equipo. `SUGERENCIAS.md`: observaciones nuestras. `ARQUITECTURA-BUSCADOR.md`: capas del buscador.

Qué sigue vive en el tablero de Trello. Por qué, en `ESTADO.md`.

## Qué hay en cada carpeta

| Carpeta | Qué es |
|---|---|
| `corpus/` | `fragmentos.jsonl` (EL corpus, en git) y `fragmentos_openai.npy` (embeddings OpenAI 512, fuera de git, regenerable). Los dos son idénticos a los de la raíz de ChatbotVVAA al 5/11 |
| `youtube/` | `transcripts/` (587 transcripciones limpias, en git) y `crudos/` (JSON de AssemblyAI, 657 MB, **fuera de git y no regenerable: respaldar aparte**) |
| `libros/` | Textos y PDFs originales de los libros, `ingles/` incluido |
| `web/` | `articulos.jsonl`, artículos del sitio (captura del 21/9) |
| `conectores/` | Solo la bajada de los mp4 originales a Drive (`bajar_originales.py`, `bajar_hasta_completar.sh`, `_corriendo_bajada.ps1`) |
| `analisis/` | Planillas, taxonomías, set dorado en versiones, planes e informes. ChatbotVVAA enlaza `plan-interfaz-propia-2026-10.md`, `perfit-frase-del-dia-setup.md` y `newsletter-formato.md` |
| `documentos/` | Textos para terceros (auditoría de YouTube) |
| `marca/` | Identidad visual |
| `archivo/` | Lo que ya no se usa y se conserva por si hace falta. Ver `archivo/README.md` |

La verdad de la taxonomía, el set dorado y la validación de facetas vive en Google Sheets. Los archivos de `analisis/` son fotos con fecha.

## Pipeline del corpus en 5 pasos

1. **Insumos.** Videos nuevos: `python agregar_video.py <id o URL> [...]` hace los pasos 1 y 2 de punta a punta (ver abajo). Si solo querés transcribir en tanda el canal, `transcribir_youtube.py` (AssemblyAI) deja `youtube/crudos` y `youtube/transcripts`. Libros, PDF y DOCX nuevos: carpeta `libros/`. Artículos: `web/articulos.jsonl`.
2. **Sumar al corpus.** Videos: `agregar_video.py` transcribe lo que falta (necesita `ASSEMBLYAI_API_KEY`), lo suma a `youtube/videos.json`, corta con la misma regla que armó el corpus (frases acumuladas hasta 45 s o 900 caracteres, con inicio y fin en ms), pide los embeddings y agrega al final de los dos archivos con backup. No duplica un video que ya está, y `--probar` muestra cuántos fragmentos saldrían y el costo estimado sin escribir nada. Libros: `agregar_al_corpus.py` corta en fragmentos de hasta 1.000 caracteres, pide los embeddings a OpenAI y los agrega al final de `corpus/fragmentos.jsonl` y `corpus/fragmentos_openai.npy`, con backup. Si el `.npy` queda desalineado, `reembed_openai.py` lo rehace entero (unos US$0,10).
3. **Opcional.** `etiquetar_taxonomia_v2.py` etiqueta tema y faceta. Nada de producción lo consume hoy.
4. **Publicar el corpus.** Copiar los dos archivos de `corpus/` a la raíz de ChatbotVVAA, correr allá `subir_embeddings.py` (pgvector, idempotente, verifica el conteo) y pushear. Render redespliega.
5. **Subtítulos.** `herramientas/exportar_palabras.py` de ChatbotVVAA saca las palabras con tiempos de `youtube/crudos` y las deja en Drive para los recortes.

> **Autor de los videos nuevos.** `agregar_video.py` lo deduce del título (lista de oradores de `autor_por_texto`) y queda en `null` si no reconoce a nadie. Se puede forzar con `--autor` y se corrige después con el Inventario (`aplicar_autores_inventario.py`). No se puede reconstruir desde el crudo.
>
> No correr `archivo/scripts/armar_corpus.py`: no reproduce el corpus actual (pierde el campo `pagina`) y lo pisaría.

## Secretos

La API key va en `clave.env` (ignorado por git): `OPENAI_API_KEY=...`. ChatbotVVAA también la lee desde ahí cuando se corre en local.

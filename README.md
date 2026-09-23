# FVA — Corpus y pipeline (Vivir Agradecidos)

Los **datos y el pipeline** del asistente de contenido de la Fundación: el corpus único
(web + videos + libros de Br. David), buscable por significado, y todo lo que lo mide y lo mejora.

> La **app** (el chatbot) vive en el repo `ChatbotVVAA`. Corre en local (`streamlit run app.py`)
> y en Streamlit Cloud. Consume `corpus/fragmentos.jsonl` y `corpus/fragmentos_openai.npy`.

## Si retomás el proyecto, leé en este orden

1. `HANDOFF.md` — qué está verificado, qué no, y el estado al cierre de la última sesión.
2. `ESTADO.md` — el proyecto completo: objetivo, actores, decisiones, plan, taxonomía, blockers.
3. `FOCO.md` — qué nos pidieron y qué sigue.
4. `ARQUITECTURA-BUSCADOR.md` — el pipeline de búsqueda como capas con interruptor.
5. `SUGERENCIAS.md` — observaciones nuestras, separadas de lo que pidió el equipo.

**Qué sigue** vive en el tablero de Trello. **Por qué** vive en `ESTADO.md`.

## Dónde vive la verdad de cada cosa

| Artefacto | Dónde | Quién edita |
|---|---|---|
| Taxonomía | Un solo Google Sheet (el de Amalia). Los `.xlsx` en `analisis/` son fotos con fecha | Pato |
| Set dorado, validación de facetas, inventario | Google Sheets | Pato / equipo |
| Corpus, scripts, análisis, documentos | Este repo | Franco |
| La app | `ChatbotVVAA` | Franco |
| Material nuevo (PDFs, conferencias) | Carpeta Drive compartida → Franco lo pasa a `libros/` | Quien lo tenga |

**Regla:** nadie descarga la taxonomía para editarla. Se edita en el Sheet.

## Estructura

    corpus/        fragmentos.jsonl        EL corpus (25.772 fragmentos al 23/9). En git.
                   fragmentos_openai.npy   embeddings OpenAI (text-embedding-3-small, 512). Fuera de git; regenerable.
                   fragmentos_con_taxonomia.jsonl   corpus etiquetado con la taxonomía v0.2. Fuera de git; regenerable.
    libros/        Textos de los 8 libros en español + PDFs originales + libros/ingles/ (18 archivos, 8 obras)
    web/           articulos.jsonl (1.388 artículos)
    youtube/       transcripts/ (587 videos limpios, en git) · crudos/ (658 MB, FUERA de git: respaldar aparte)
    analisis/      Planillas, documentos de trabajo, histórico de corridas
    distribucion/  Frase del día (emails)
    marca/         Identidad visual

## Scripts

**Pipeline del corpus**

    transcribir_youtube.py    transcribe videos nuevos (AssemblyAI)
    agregar_al_corpus.py      SUMA un documento nuevo (PDF/TXT/DOCX) al corpus + embeddings, sin regenerar nada. Usar este.
    armar_corpus.py           armó el corpus original; NO lo reproduce (ver aviso abajo)
    reembed_openai.py         genera corpus/fragmentos_openai.npy
    etiquetar_taxonomia_v2.py etiqueta cada fragmento con tema y faceta (método por faceta, default)

> ⚠ `armar_corpus.py` **no reproduce el corpus actual**: el corpus tiene el campo `pagina` en los
> libros y el script no lo genera. No correrlo sin leer `HANDOFF.md` §5.6. Para agregar material,
> sumarlo al corpus existente sin regenerarlo.

**Medición (solo miden, no tocan nada)**

    banco_de_pruebas.py            recall@10, recall@20, MRR sobre el set dorado. Histórico en analisis/
    medir_basura_y_duplicados.py   qué basura no atrapan los filtros, qué duplicados hay
    cobertura_catalogacion.py      cuántos campos de la metodología de catalogación se llenan hoy
    inventario_libros_ingles.py    qué hay en libros/ingles/: obra, idioma, versión

Legacy (motor e5 local, ya no se usa): `vectorizar.py`, `buscar.py`, `corpus/fragmentos_vectores.npy`.

## Secretos

La API key va en `clave.env` (ignorado por git):

    OPENAI_API_KEY=sk-...

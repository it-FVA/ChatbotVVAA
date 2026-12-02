# Arquitectura del buscador — capas con interruptor

*Cómo está armado el pipeline de búsqueda del chatbot, qué capa depende de qué input, y cómo se mide cada una. Escrito el 10/9/2026. La regla: **cada capa tiene un interruptor, cada interruptor se mide con el banco antes de prenderlo en producción.***

**Objetivo de corto plazo:** que el chatbot traiga las citas, clips y pasajes **correctos** para lo que pide la persona — no los parecidos.

---

## El pipeline, hoy y con las capas previstas

```
 CONSULTA
   │
   ├─ [1] expansión con vocabulario propio ·············· ⏳ necesita "Conceptos relacionados"
   │
 RECUPERACIÓN
   ├─ [2a] vectorial bilingüe (es + en, máximo) ········· ✅ en producción
   ├─ [2b] BM25 léxico ································· ✅ escrito, apagado — BUSQUEDA_HIBRIDA=1
   ├─ [2c] fusión RRF de 2a + 2b ······················· ✅ escrito, apagado — misma variable
   └─ [2d] penalización por distinciones ··············· 🟡 prototipo (mitad a); mitad b necesita panel
   │
 FILTROS
   ├─ fuente · autor · duración ························ ✅ en producción
   ├─ basura (JUNK) · páginas de índice ················ ✅ en producción
   ├─ dedup: un fragmento por documento ················ ✅ en producción
   ├─ [3a] filtro por tema / faceta ···················· 🟡 datos existen; 34 facetas débiles
   └─ [3b] ponderación por procedencia ················· ⏳ necesita autor (49% falta) + columna Procedencia
   │
 REORDENAMIENTO
   ├─ [4a] reranker LLM (gpt-4o-mini elige n de N) ····· ✅ en producción — N=18, ve 150 chars
   │        knobs: RERANK_CANDIDATOS · RERANK_CHARS ····· ✅ escritos, defaults = comportamiento actual
   └─ [4b] cross-encoder por API (Cohere / Jina) ······· ⏳ T3, sin empezar
   │
   ├─ [3c] limpieza extra: dedup por texto + solapas/catálogo ·· ✅ escrito, apagado — LIMPIEZA_EXTRA=1
   │
 SALIDA
   └─ n resultados con fuente, locator (pág. / minuto), procedencia visible

 REDACCIÓN (el que escribe la respuesta)
   └─ system message unificado (único desde el 25/9): fidelidad, quién habla,
          procedencia "—", Go=Responder, 7 distinciones, línea editorial de
          Beto, + reglas de texto pegado / publicar desde el chat / datos
          fijos ········································ ✅ en producción (el viejo y su
          interruptor SYSTEM_MSG_V2 se borraron; hasta el 25/9 producción corría el viejo)

 EVALUACIÓN (transversal)
   └─ banco_de_pruebas.py ······························ ✅ corre — set dorado sin validar
```

---

## Cada capa: qué necesita, cómo se mide, cuándo se prende

### [2b + 2c] Híbrida — LISTA PARA MEDIR

| | |
|---|---|
| Qué hace | Corre BM25 en paralelo al vectorial y fusiona los dos rankings por posición (RRF). Rescata la palabra exacta que el vectorial difumina |
| Dónde | `ChatbotVVAA/nucleo.py`, funciones `_bm25()`, `_rrf()`, dentro de `buscar()` |
| Interruptor | `BUSQUEDA_HIBRIDA=1`. Ausente → la app se comporta exactamente igual que antes |
| Depende del panel | **No** |
| Cómo se mide | `banco_de_pruebas.py --autor "Br. David"`, comparar `hibrida` vs `vectorial` **por documento** |
| Lo medido hasta ahora | recall@20 por documento: 0,856 vs 0,733. *(Set dorado sin validar: es dirección, no línea de base)* |
| Riesgo | Bajo. Si falla `rank_bm25`, cae al vectorial silenciosamente |

### [4a] Reranker actual — knobs sin cambio de comportamiento

| | |
|---|---|
| Qué hace | gpt-4o-mini recibe N candidatos y elige los n más relevantes |
| Limitación de hoy | Ve **150 caracteres** de cada candidato y recibe **18**. Para distinguir esperanza de expectativa hace falta contexto |
| Knobs | `RERANK_CANDIDATOS=50` (el plan pide 50) · `RERANK_CHARS=400` |
| Depende del panel | No |
| Cómo se mide | **No se puede con el set dorado actual**: los pasajes de referencia son la propia salida de este reranker. Medirlo contra sí mismo no dice nada. **Necesita el set validado** |
| Costo de subir los knobs | Más tokens por consulta. 50 × 400 chars ≈ 20k chars ≈ 5-6k tokens por búsqueda. Aceptable para uso interno |

### [2d] Distinciones — mitad hecha

| | |
|---|---|
| Qué hace | Baja los pasajes que hablan del concepto **opuesto** al buscado (esperanza → baja expectativa) |
| Dónde | `ChatbotVVAA/prototipo_distinciones.py`. Lee la hoja Distinciones de la taxonomía |
| Estado | Mitad (a) funciona offline con BM25. Mitad (b) —traducir la consulta al vocabulario de Br. David— espera la columna "Conceptos relacionados" |
| Depende del panel | Mitad (a): **no**, ya tiene datos (5 distinciones extraídas). Mitad (b): sí |
| Siguiente paso | Integrarla a `nucleo.py` con su propio interruptor, sobre el ranking fusionado |
| Cómo se mide | Con las consultas "difícil" del set dorado, que son las de distinciones. Y la prueba manual del plan: buscar "esperanza" no debe traer expectativa arriba |

### [3a] Filtro por tema / faceta — datos débiles

| | |
|---|---|
| Qué hace | Permite acotar la búsqueda a un tema o faceta de la taxonomía |
| Datos | `corpus/fragmentos_con_taxonomia.jsonl` — cada fragmento con tema, tema_score, faceta, faceta_score |
| Problema | 34 de 83 facetas se etiquetaron con un ancla de dos palabras. Esas asignaciones son débiles por construcción |
| Depende del panel | Para ser confiable, sí: hay que completar los temas 3-6 y re-correr `etiquetar_taxonomia_v2.py` |
| Qué se puede hacer ya | Exponer el filtro solo para los temas 1 y 2, que tienen 49 facetas con texto real |

### [3b] Ponderación por procedencia — el campo de seguridad

| | |
|---|---|
| Qué hace | Que la palabra directa de Br. David pese más que la paráfrasis de un facilitador, y que la procedencia sea visible siempre |
| Por qué importa | Es la garantía de fidelidad. Sin esto, el sistema puede difundir con la firma implícita de Br. David algo que él no dijo |
| Datos que faltan | 972 de 1.976 documentos sin autor (807 son artículos web). Columna Procedencia vacía en las 83 facetas |
| Depende del panel | Parcialmente. La atribución de autor es trabajo del equipo; la regla de ponderación es técnica |
| Qué se puede hacer ya | Medir cuántos de los 807 artículos tienen patrón de autor recuperable automáticamente. Y mostrar "autor: —" explícito en la salida cuando falta, en vez de omitirlo |

### [1] Expansión de consulta — espera al panel

| | |
|---|---|
| Qué hace | Agrega a la consulta términos del vocabulario propio de Br. David asociados al concepto pedido |
| Por qué esta y no HyDE | HyDE inventa una respuesta genérica sobre gratitud —el texto de autoayuda del que Br. David se distinguía— y busca con eso. La expansión toma los términos de la ontología, no de la imaginación del modelo. Más controlable |
| Depende del panel | **Sí**, totalmente: es la columna "Conceptos relacionados" |
| Es el caso "voluntariado" | Sí. "Día del voluntariado" no lo resuelve ni la palabra exacta ni el vector; necesita que la consulta se traduzca a *responder*, *servicio*, *pertenencia*, *sí a la vida* |

### [4b] Cross-encoder por API — T3

| | |
|---|---|
| Qué hace | Un modelo lee consulta y pasaje **juntos** y puntúa. Reemplaza o complementa al LLM que elige números |
| Candidatos | BGE-reranker-v2-m3 no entra en Streamlit gratis (sin GPU). Cohere Rerank o Jina Reranker, multilingües, por API |
| Depende del panel | No para implementarlo. **Sí para medirlo** (mismo problema que 4a) |
| Cuándo | Después de que exista el set validado, para poder decir si es mejor que el LLM actual |

---

## Cómo entra el input nuevo cuando llega

| Cuando el panel entregue… | Se activa… | Cómo |
|---|---|---|
| Set dorado validado (OK / cambiar / sacar) | La **línea de base** y la medición de 4a y 4b | `banco_de_pruebas.py` la detecta sola: filtra por Validación y deja de mostrar la advertencia |
| Temas 3-6 completos | [3a] filtro por faceta confiable | Re-correr `etiquetar_taxonomia_v2.py` |
| Columna "Conceptos relacionados" | [1] expansión y la mitad (b) de [2d] | Leerla de la hoja Facetas; el prototipo ya tiene el lugar |
| Columna "Procedencia" + autores | [3b] ponderación | Regla de peso en `buscar()` sobre el campo autor |
| Más distinciones en la hoja | [2d] más pares | El prototipo las lee de la hoja, sin tocar código |

**Nada de esto requiere rediseñar.** Cada input llena un slot que ya existe.

---

## Reglas para no romper producción

1. **Todo interruptor nace apagado.** Se prende en `.streamlit/secrets.toml` o en las variables de Streamlit Cloud, no en el código.
2. **Se mide antes de prender.** Con el banco, y se guarda en el histórico con `--nota`.
3. **Copia de seguridad de `corpus/fragmentos.jsonl`** antes de cualquier cambio en el corpus. `armar_corpus.py` no reproduce el corpus actual (pierde `pagina`).
4. **Los prototipos no se pushean como producción.** Lo que va a `nucleo.py` va detrás de interruptor.
5. **Los números que salen del banco sin set validado no se citan afuera.** El script lo advierte; la regla es de las personas.

---

## Orden sugerido, sin depender del panel

1. Correr el banco con bilingüe para confirmar que `vectorial` ahora replica la app, y que `hibrida` sigue arriba por documento.
2. Prender `BUSQUEDA_HIBRIDA=1` en un entorno local o de prueba, usar el chatbot un rato con consultas reales, y recién ahí en producción.
3. Integrar la mitad (a) de distinciones a `nucleo.py`, con su interruptor.
4. Subir `RERANK_CANDIDATOS` y `RERANK_CHARS` en local y comparar a ojo con consultas difíciles (esperanza, voluntariado). Sin número hasta el set validado, pero con criterio.
5. Mostrar "autor: —" explícito cuando falta, para que la ausencia de procedencia sea visible y no invisible.

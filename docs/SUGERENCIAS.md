# Observaciones y sugerencias

*Cosas que aparecieron durante la reconstrucción del 10/9. **No son pedidos del equipo**: son hallazgos míos. Están acá para no perderlos y para que Franco decida qué hacer con cada uno.*

Ordenadas por riesgo, no por esfuerzo.

---

## Riesgos técnicos

### 1. `armar_corpus.py` no reproduce el corpus actual

El corpus tiene el campo `pagina` en 1.696 de los 1.708 fragmentos de libro. El script de la carpeta **no lo genera**. Correrlo —que es el paso 2 del pipeline del README— borraría la paginación en silencio.

Lo bueno: los `.txt` de `libros/` conservan los números de página como líneas sueltas, así que es reconstruible sin volver a los PDF. Ojo con la dispersión: 155 marcas en *La gratitud*, 4 en *Orientación*. Verificar libro por libro antes de confiar.

**Sugerencia:** copia de seguridad de `corpus/fragmentos.jsonl` antes de tocar nada, y para los libros en inglés, agregarlos al corpus existente en vez de regenerarlo.

### 2. El default de autor inventa procedencia — y ya está pasando

`armar_corpus.py` hace `autores_libros.get(titulo, "Br. David")`. Todo libro sin entrada en `_autores.json` queda atribuido a Br. David.

**Caso concreto encontrado el 11/9:** el fragmento 15 de *Confiar plenamente en la vida* es el **prólogo de Alberto Rizzo** —*"El Hermano David tiene esa magia de expresar lo hondo… me fue otorgando regalos maravillosos"*— y en el corpus está con `"autor": "Br. David"`. El libro es una compilación con "comentarios introductorios de Alberto Rizzo al comienzo de cada capítulo" (lo dice el propio texto, pág. 16). Todos esos comentarios están hoy firmados como Br. David.

Consecuencia: el chatbot puede devolver una frase de Beto como cita textual de Br. David. Es lo que el sistema promete no hacer.

**Sugerencia, en dos niveles:** (a) inmediato, la regla del system message V2 sobre la voz ("si alguien habla SOBRE él en tercera persona, no es él") mitiga, porque el prólogo habla de Br. David en tercera persona; (b) de fondo, el autor tiene que ser **por fragmento, no por libro**, al menos en las compilaciones. Detectar los bloques de "por Alberto Rizzo" / "Comentarios introductorios" en los .txt y marcarlos es medible y automatizable; decidir qué hacer con ellos es del equipo.

### 3. Los prototipos viven en el repo equivocado

`prototipo_hibrida.py` y `prototipo_distinciones.py` están en `ChatbotVVAA`, que es el repo de despliegue. Son trabajo de investigación sobre el corpus. **Sugerencia:** moverlos o al menos referenciarlos desde acá, porque hoy no aparecen en ningún documento del proyecto.

---

## Sobre los datos

### 4. El 35% y el 49% miden cosas distintas

- **Por fragmento:** 8.397 de 24.074 sin autor → 34,9%. Es el número que se comunicó.
- **Por documento:** 972 de 1.976 → 49,2%. Es la unidad del trabajo de catalogación.

**Sugerencia:** para pedirle trabajo al equipo, usar el segundo. Nadie identifica 3.268 fragmentos; alguien identifica **807 artículos web**, que son 5 de cada 6 documentos sin atribuir.

### 5. La web concentra el problema

| Tipo | Sin identificar | Total | % |
|---|---|---|---|
| Artículos web | 807 | 1.388 | 58,1% |
| Videos | 165 | 580 | 28,4% |

**Sugerencia:** antes de pedirle 807 artículos a una persona, medir cuántos tienen en el título un patrón de autor que la regla actual se pierde. Eso separa lo automatizable de lo que necesita ojo humano. Es medición, no inferencia: contar patrones, no asignar autores.

### 6. Las 34 facetas vacías debilitan el etiquetado

`etiquetar_taxonomia_v2.py` arma el ancla como subtema + faceta + texto. Para F001–F049 da un pasaje largo; para F050–F083 da **dos palabras**. Esas 34 compitieron en desventaja estructural.

**Sugerencia:** al re-correr el etiquetado, o bien excluir las facetas sin texto, o bien reportarlas aparte, para no mezclar asignaciones fuertes con débiles en el mismo número.

### 7. La columna Procedencia está vacía en las 83 filas

El plan la define como **campo de seguridad, no de organización**: si el sistema devuelve la paráfrasis de un colaborador con el mismo peso que un párrafo del libro, la Fundación difunde con la firma implícita de Br. David algo que él no dijo. Hoy no está cargada en ninguna fila, ni siquiera en las migradas.

---

## Sobre la línea editorial

### 8. Tres de los 14 gestos no existen en la taxonomía

**la gratuidad**, la humildad y el desapego. Otros cinco están en facetas PENDIENTE. Solo cinco tienen respaldo real.

El hueco se concentra en el tercer tramo —*ir hacia el otro*— que es justo el que el documento llama *"lo que vuelve esta lista específicamente nuestra"*.

La gratuidad aparece **dentro del texto** de la faceta Sorpresa (F024), y está en la hoja de conceptos propuestos con "¿Entra?" vacío. Es decir: el concepto existe en la obra y en el criterio editorial, pero no como entidad buscable.

**Sugerencia:** llevarlo como pregunta concreta al panel. Es una decisión de contenido, no técnica.

### 9. Los 14 gestos son material listo para el conjunto dorado

El documento editorial dice que cada gesto es, en los hechos, una consulta al buscador. Faltan entre 30 y 70 consultas para llegar a las 80-120 que pide el plan. **Sugerencia:** los 14 gestos son consultas tipo "pedido de material" escritas por Beto, así que tienen poca fricción de validación.

---

## Del informe de comparación de búsqueda (10/9, `comparacion-busqueda.md`)

### 13. Basura que el filtro no atrapa

`JUNK` y `_es_indice` no detectan dos tipos de fragmento que aparecen entre los seis resultados:

- **Solapas y biografías**: *Responder* pág. 5 — *"El hermano David es co-fundador de www.gratefulness.org… más de 10.000 visitantes diarios"*. Es prosa, así que pasa el filtro de índices. Apareció en las dos columnas para "Día del Voluntariado".
- **Pies de artículo web**: "También te puede interesar:", "Artículo reproducido con permiso de…", listas de links relacionados.

Patrones candidatos, a validar con ejemplos antes de agregar: `co-fundador de www`, `visitantes diarios`, `Tambi[ée]n te puede interesar`, `reproducido con permiso`, `ISBN`. **Riesgo:** filtrar de más. Medir con el banco antes y después.

### 14. Duplicados que el dedup por documento no ve

- **Mismo artículo, dos `documento_id`**: "Detenernos, mirar, actuar" aparece dos veces en los resultados de "gratuidad". Probablemente el scrape de la web lo trajo dos veces con distinta URL o ID.
- **Artículos web que reproducen texto de libro**: "Palabras clave para una vida plena" contiene textualmente el pasaje de *La gratitud, corazón de la plegaria* pág. 110. Son dos documentos legítimos con el mismo contenido.

Cada duplicado ocupa uno de los seis lugares. **Sugerencia:** medir cuántos pares de fragmentos tienen texto casi idéntico entre documentos distintos (hash o similitud alta), y decidir con el número si conviene un dedup por contenido además del dedup por documento. Es medición, no criterio.

---

## Proceso

### 15. Dos scripts que produjeron datos y no se guardaron

- El que agregó `pagina` a los 1.696 fragmentos de libro.
- El que generó los 200 candidatos del set dorado.

Los dos se hicieron en la sesión que se perdió. Consecuencia concreta: `armar_corpus.py` no reproduce el corpus, y el banco de pruebas no puede replicar cómo se eligieron los candidatos — por eso `vectorial` da 0,733 y no ~1,0, y no hay forma de saber cuál es la diferencia.

**Sugerencia:** regla simple — todo script que genere un archivo que después se usa, se guarda en el repo antes de usar el archivo. Aunque sea de una sola corrida.

### 16. Observación menor sobre el bilingüe (anotar, no actuar)

Con la traducción al inglés prendida, `vectorial` bajó un poco por documento (MRR 0,677 → 0,650; recall@10 0,606 → 0,593). Una lectura posible: para consultas en español, la similitud con la consulta traducida trae fragmentos en inglés que desplazan a los de español. **Una corrida, diferencia chica, set sin validar.** No tocar nada; volver a mirar cuando haya línea de base.

---

## Higiene

### 10. Candidatos débiles en el set dorado

La consulta 2 ("¿qué dice Br. David sobre la gratitud como camino a la felicidad?") trae *"Próximamente el hermano David estará en Colombia para brindar la conferencia…"*. Es un anuncio, no un pasaje.

No es un defecto del set dorado: **es el problema de Beto capturado en un caso concreto.** Sirve como demostración de por qué hace falta el reranker.

### 11. Archivos sin identificar

- `analisis/Set-dorado-plantilla.xlsx` — Franco no lo reconoce. Puede ser de la sesión perdida.
- `etiquetar_temas.py` y `corpus/fragmentos_con_temas.jsonl` — probablemente superados por la v2, sin confirmar.
- Lock files huérfanos en `analisis/` (`.~lock.*#`), incluido uno de un `.xlsx` que ya no está.

### 12. Encoding

Los CSV exportados vienen en codificación no-UTF8: "práctica" sale como "pr�ctica". Para leer alcanza; para correr un script sobre ellos, no.

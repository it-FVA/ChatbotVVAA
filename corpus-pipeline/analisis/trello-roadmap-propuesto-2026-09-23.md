# Tablero Trello — estado propuesto (23/9)

*Criterio: cada card es una tarea concreta del roadmap, con dueño y "está cuando". Lo que no cumple eso va a Referencia, a Decisiones o se archiva. Marcas: ⛓ espera algo · 💡 propuesta nuestra · 🔍 exploratorio.*

Cambios respecto del tablero actual (38 cards): **1 se archiva · 2 se fusionan en 1 · 1 se parte en 2 · 3 se reasignan o achican · 2 se corrigen · 1 pasa de Propuestas a Técnica · 1 de Decisiones a Contenidos · 7 títulos de Hecho pierden el ✅ · 1 de Referencia se retoca · 11 nuevas (9 en Técnica, 2 en Propuestas).**

---

## 📌 Referencia (5) — sin cambios salvo una línea

- 📂 Dónde vive cada cosa — carpeta maestra de Drive
- 📅 Próxima reunión: lunes 28/9, 10:30
- 🎯 Los 4 objetivos y cómo se miden
- 🔁 Cómo funciona este tablero — **se agrega:** "Cada card es una tarea concreta del roadmap: tiene dueño y un 'está cuando' verificable. Si no lo tiene, no es una card: es una nota en Referencia o una decisión en Decisiones."
- 👥 Quién hace qué

## 🟢 Contenidos · Pato, Lizzie, Julián (7)

| Card | Dueño | Está cuando | Cambio |
|---|---|---|---|
| 🔎 Validar el set dorado, 50 consultas (C1) | Pato | La columna Validación tiene valor en las 200 filas | igual |
| 🔎 **Decisiones de contenido de la taxonomía** (antes "Cerrar la taxonomía" + "Conceptos relacionados") | Pato | Las 7 distinciones tienen fuente (#16 y #20 faltan), #22 sacada o justificada, los 4 puntos de Revisar decididos, y "Conceptos relacionados" con contenido en temas 1 y 3 | **fusiona C2 + parte de contenido de "Cerrar"**; lo mecánico se va a Técnica |
| 📚 Solapa "Faltantes" en el Inventario | Pato | La solapa lista conferencias no cargadas y el libro de las 100 preguntas, con dónde está cada cosa | **achicada**: los libros ya están en Inventario/Libros |
| 📣 Plantillas de piezas por canal (C5) | Julián | Documento con 4-5 formatos y sus partes | igual |
| 📣 **Frase del día: base validada y envío** | Pato valida · Julián envía | Las 87 generadas tienen OK/sacar, y hay fecha para la primera frase enviada por el canal elegido | **corregida** (578 = 491 + 87) y con dueños; link al Sheet "Frases del día — 578" cuando esté convertido |
| 📚 Libro de las 100 preguntas — pedir a Guada Meló | Pato | El PDF está en la bandeja 📥 | **se mueve de Decisiones a Contenidos**: es una tarea, no una decisión |
| 🔎 Autores sin identificar — *solo el paso final* | Pato | Los que no se resolvieron solos tienen "Br. David" o "sin autor confirmado" | **reasignada**: el grueso pasa a Técnica |

## 🔵 Técnica · Franco (19) — ordenadas: primero las que no esperan nada, después las encadenadas

**Bloque A — sin dependencias, se pueden hacer ya (orden sugerido):**

| # | Card | Está cuando | Cambio |
|---|---|---|---|
| A1 | 🔐 **Rotar la key de OpenAI y dejar los secretos en un solo lugar** | Key nueva en `secrets.toml` de la app y en el entorno local; la vieja revocada; `clave.env` eliminado o con la nueva y fuera de cualquier carpeta compartida | **nueva**. Motivo: `clave.env` estuvo 24 h en una carpeta de Drive compartida (21/9) |
| A2 | 🔎 **Borrar el `SYSTEM_MSG` viejo y su interruptor** | `nucleo.py` tiene un solo mensaje de sistema; commit pusheado; app en producción igual que antes | **nueva** (pendiente desde el 11/9, Franco dijo "va") |
| A3 | 📚 **Reconstruir el pipeline del corpus: agregar material = un comando** | `armar_corpus.py` (o su reemplazo) reproduce el corpus actual byte a byte incluyendo `pagina`, y agrega un libro/video/artículo nuevo generando solo sus fragmentos y embeddings | **nueva**. Motivo: el script que generó el corpus actual se perdió; hoy cada libro nuevo es artesanal |
| A4 | 📚 **Sumar al corpus: La música del silencio + 6 libros en inglés** ⛓ espera A3 | Los 7 en `fragmentos.jsonl` con autor e idioma, re-embebidos; "el gran silencio" y "You Are Here" devuelven pasajes en la app | fusiona "Incorporar libros" + "La música". Versiones confirmadas por Franco 23/9. La decisión de Beto sobre traducir NO bloquea |
| A5 | 📚 **Sacar los documentos duplicados enteros del corpus** | "Detenernos, mirar, actuar" y los demás pares detectados por `medir_basura_y_duplicados.py` aparecen una sola vez; `.npy` realineado; banco corrido antes y después | **nueva** (pendiente HANDOFF 11/9) |
| A6 | 📚 **Actualización periódica del corpus: videos y artículos nuevos** ⛓ espera A3 | Hay un comando que trae lo publicado desde la última foto (28/8) y lo incorpora; corrido una vez con fecha | **nueva**. El corpus está congelado al 28/8 |
| A7 | 🔎 **Autores sin identificar: 807 artículos — medir y resolver lo automático** | Medido cuántos tienen autor recuperable (URL, firma, categoría) y asignados; lista corta para Pato | reasignada desde Contenidos |
| A8 | 🔎 **Prolijidad de la taxonomía** | F067/F068 renumerados, Estado sin PENDIENTE falsos, un solo nombre por obra, #17/#23 corregidos con OK de Pato | nueva, sale de "Cerrar la taxonomía" |
| A9 | 🔌 **Conectores de publicación: probar y conectar** | Entrada de prueba en WordPress por API; Meta y YouTube: "configurar" o "trámite", y si es trámite, iniciado | pasa de Propuestas. Paso 1 arranca 23/9 |
| A10 | 🔐 **Login con Google restringido a viviragradecidos.org** | Cada usuario entra con su cuenta; la contraseña única `david` deja de existir; Supabase guarda el email real en `usuario` | **nueva**. Se puede hacer en Streamlit, antes de la UX nueva |
| A11 | 🔎 Revisar conversaciones del chatbot, continuo | Nunca; cada pocos días | igual |

**Bloque B — encadenadas (esperan C1, decisiones o el bloque A):**

| # | Card | Está cuando | Cambio |
|---|---|---|---|
| B1 | 🔎 Medir la línea de base (T1) ⛓ espera C1 | Corrida con set validado en el histórico, comunicada | igual |
| B2 | 🔎 Expansión de consulta al vocabulario de Br. David ⛓ espera C2 | "Día del voluntariado" trae pasajes de Br. David entre los primeros seis | igual |
| B3 | 🔎 Reranker por API (T3) ⛓ espera T1 | MRR sobre la línea de base | igual |
| B4 | 🔎 Contextual retrieval y re-indexado (T4) ⛓ espera T1 y A3 | recall@20 sobre la línea de base | igual (+ depende del pipeline) |
| B5 | 🔎 Procedencia: peso en el ranking (T5) ⛓ espera A7 | Una cita de Br. David no devuelve texto de Alberto Rizzo | igual |
| B6 | 🖥 **Dónde corre la herramienta (host)** ⛓ espera el documento de exploración | (a) listado de lo que tiene que correr (app Python persistente, cron de frase del día y de actualización del corpus; Supabase ya es cloud); (b) tabla de opciones con costo mensual: VPS de Hostinger (ya contratado), DigitalOcean, seguir en Streamlit Cloud mientras tanto; (c) decisión tomada y un servidor sirviendo la app en `herramienta.vivir-agradecidos.org` | **nueva** |
| B7 | 🖥 **Salir de Streamlit: nueva interfaz (UX/UI), partiendo de lo que hay** ⛓ espera C1, el documento de exploración y B6 | Documento "qué tiene que hacer la herramienta" (jobs reales de las 45 conversaciones + modo composición en 3-4 pantallas); una interfaz nueva que reutiliza `nucleo.py` tal cual (la lógica de búsqueda no se reescribe, solo la capa visual); desplegada fuera de Streamlit con login Google | **nueva**. Aclarado 23/9: no hay prototipo previo; es a desarrollar, arrancando de la app actual |
| B8 | 📣 Modo composición (T6) ⛓ espera C5 y B7 | Una pieza producida más rápido y reconocida como fiel | igual |


## 🚧 Decisiones pendientes (3)

| Card | Decide | Cambio |
|---|---|---|
| Alcance del corpus: ¿autores que lo inspiraron? ¿se traduce el inglés? | Beto | igual |
| 💡 ¿Qué querés mostrarle a Br. David a fin de mes? | Beto | igual; **si no hay respuesta antes del 28/9 se archiva** (viaja ese día) |
| 👥 Guada Urriticoechea, ¿se suma? | Beto / ella | igual |

*(La del libro de las 100 preguntas pasa a Contenidos.)*

## 💡 Propuestas · nadie las pidió (5)

- 💡 ¿Br. David como autor por defecto? — decide Pato — igual
- 💡 Distinciones desde la planilla, no fijas en el código — haría Franco — igual
- 🔍 Frase del día por el newsletter de WordPress.com — igual; se enlaza con la card de Frase del día y con Conectores
- 💡 **Banco de pruebas automático** ⛓ espera C1 — cada cambio en `nucleo.py` corre el banco y compara contra la línea de base solo. Está cuando: un push a `ChatbotVVAA` deja una corrida nueva en el histórico sin intervención — **nueva**
- 💡 **Monitoreo de costo y uso de OpenAI** — cuánto gasta el chatbot por mes y por usuario. Está cuando: hay un número mensual visible (tablero o card) y Beto lo puede pedir sin que haya que calcularlo — **nueva**

*(Conectores pasa a Técnica.)*

## ✅ Hecho (8)

**Regla nueva (Franco, 23/9): el emoji del título es el del área de la tarea y no cambia cuando la card se mueve de columna.** La columna ya dice que está hecha; el tilde ✅ en el título sobra. Se renombran:

| Antes | Después |
|---|---|
| ✅ Corpus único: 24.074 fragmentos, 1.976 documentos | 📚 Archivo · Corpus único: 24.074 fragmentos, 1.976 documentos |
| ✅ Taxonomía v0.2: 111 facetas con cita, obra y procedencia | 🔎 Buscador · Taxonomía v0.2: 111 facetas con cita, obra y procedencia |
| ✅ T2 · Búsqueda híbrida en producción | 🔎 Buscador · Búsqueda híbrida en producción (T2) |
| ✅ System message unificado en producción | 🔎 Buscador · System message unificado en producción |
| ✅ Banco de pruebas + comparador por contenido | 🔎 Buscador · Banco de pruebas + comparador por contenido (T1, herramienta) |
| ✅ Investigación de distribución (frase del día, clips, redes) | 📣 Publicar · Investigación de distribución (frase del día, clips, redes) |
| ✅ 591 frases del día recuperadas (Amalia) | 📣 Publicar · 578 frases del día recuperadas (491 + 87 generadas) — Amalia |
| 🗂 Orden · Un solo lugar para cada cosa (21/9) | 🗂 Orden · Un solo lugar para cada cosa (21/9) — igual |

- **Se archiva** (no va a Hecho): "👥 Actualización a Beto en Slack (action item del 8/9)".

---

## Decidido el 23/9 (Franco)

1. **Versiones de los 6 libros en inglés — confirmadas:** 99 Names (`01 Steindl-Rast-99 Names of God Text rev..pdf`), Credo (`CREDO -- clean version of text.pdf`), i am through you so i (`FINAL… 2017-04-23`), May Cause Happiness (`EDITED`), Common Sense (`Manuscript as of 11 12 07.doc`), You Are Here (`You Are Here_SteindlRast.pdf`). Afuera hasta verificar: I Am Because of You, Prayers for Waking Up. La card del corpus ya no espera nada de contenido.
2. **Conectores arranca ya**, como tarea exploratoria: paso 1 = reunir cuentas, accesos y permisos (Meta for Developers: permisos de la app del chatbot de WhatsApp; admin de WordPress.com; admin del canal de YouTube).
3. **Nuevas en Técnica** (23/9): rotar key, borrar SYSTEM_MSG viejo, pipeline del corpus, duplicados enteros, actualización periódica, login Google, host, salir de Streamlit / UX. **Nuevas en Propuestas:** banco automático, monitoreo de costo.
4. **Emoji por área, no por estado**; ✅ desaparece de los títulos.

Con esto el tablero queda: Referencia 5 · Contenidos 7 · Técnica 19 · Decisiones 3 · Propuestas 5 · Hecho 8 = **47 cards**. Técnica se ordena por posición: bloque A arriba (sin dependencias), bloque B abajo (encadenadas).

**Pendiente antes de aplicar:** el OK de Franco a esta versión.

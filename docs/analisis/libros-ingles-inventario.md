# Libros en inglés — inventario con evidencia (21/9)

*Medido con `inventario_libros_ingles.py`. Cada obra se identificó por las **primeras líneas del texto extraído**, no por el nombre del archivo. "Entra" es propuesta; Franco confirma.*

Regla vigente (Franco, 10/9): **solo inglés, una versión por obra.** Alemán e italiano quedan archivados sin vectorizar.

## Las obras que hay, y qué versión entraría

| Obra | Archivos | Entra | Por qué |
|---|---|---|---|
| **99 Names of God** | 3 | `01 Steindl-Rast-99 Names of God Text rev..pdf` (en, 165 pág, 30k palabras) | Es el libro. `99 Names ENGLISH.pdf` son 680 palabras: una carta de erratas. El tercero es alemán |
| **Credo** (publicado como *Deeper Than Words*) | 4 | `CREDO -- clean version of text.pdf` (en, 194 pág, 51k) | Versión "clean", Doubleday. `AWAKENING THE CREED` y `The Apostles Creed` son **idénticos entre sí** (Jaccard 1,00) y más cortos (42k). El cuarto es italiano |
| **i am through you so i** (Reflections at Age 90) | 1 | `FINAL -Brother David - Formatted text with edits 2017-04-23-1845.pdf` (en, 151 pág, 69k) | El propio archivo dice *"USE EXCLUSIVELY THIS VERSION"* |
| **I Am Because of You** | 1 | ⚠ **verificar** `I Am Because OHNE BILDER.pdf` (en, 198 pág, 64k) | Paulist Press, traducción de Peter Dahm Robertson — misma editorial y traductor que *i am through you so i*. Puede ser un título anterior del mismo libro. Pero los textos **no** salieron similares. Comparar a mano |
| **May Cause Happiness** (gratitude journal) | 2 | `May Cause Happiness EDITED.pdf` (en, 70 pág, 4k) | Las dos versiones son 0,86 similares; entra la editada |
| **Common Sense Spirituality** | 2 | `Common Sense - Manuscript as of 11 12 07.doc` (en, 50k) | Manuscrito completo. `WORDS OF COMMON SENSE.pdf` es un ensayo de 11k sobre el mismo tema |
| **You Are Here: Keywords for Life Explorers** | 2 | `You Are Here_SteindlRast.pdf` (en, 162 pág, 44k, Orbis) | **Es el original en inglés de *Orientación para una vida plena***, que ya está en el corpus en español. `ORIENTATION Final First part.pdf` es un borrador de la primera parte |
| **Prayers for Waking Up** (*Mit Worten beten*) | 2 | ⚠ **a decidir** ` ENGLISH TRANSLATION by Dd..pdf` (7k) | Traducción al inglés pero en borrador **bilingüe** (alemán y inglés mezclados). Corto |
| Bendiciones 1-99 | 1 | no | Alemán |

**Resumen:** 8 obras en inglés. 6 con versión clara, 2 a verificar. 18 archivos → 6-8 entran.

## Lo que esto cambia

**You Are Here es el original de Orientación.** Beto lo pidió el 8/9 por dos razones: el diccionario del final ("ahí tenés la parte de definiciones perfecta para completar la taxonomía") y estandarizar Go → Responder. Ya lo tenemos. Con el español ya en el corpus, se puede alinear término a término.

**El PDF de Pato "I am through you so I" ya está** (`FINAL -Brother David…`). Vale que compare si el suyo es el mismo o la edición publicada. **"La música del silencio" no está** y es nuevo.

**No hay ningún archivo escaneado**: los 18 tienen capa de texto. No hace falta OCR.

## Lo que falta decidir (Franco)

1. Confirmar las 6 versiones claras.
2. `I Am Because OHNE BILDER` vs `FINAL i am through you so i`: ¿mismo libro? Abrir los dos y comparar un capítulo.
3. `ENGLISH TRANSLATION by Dd.`: ¿entra un borrador bilingüe corto, o se espera una versión limpia?

Detalle completo por archivo (páginas, palabras, idioma, similitud, primeras líneas): `libros/ingles/_inventario.json`. Texto extraído: `libros/ingles/txt/`.

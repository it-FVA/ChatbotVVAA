# Correcciones al sitio viviragradecidos.org, parte C: alt escritos a mano y encabezados (9/12/2026, cerrado a las 00:00 del 10/12)

Origen: auditoría `notfair-seo-geo-sitio-2026-12-09.md` (secciones 2.4 y 2.6) y pendientes 2.2, 2.3 y 4 de `correcciones-sitio-2026-12-09.md`. Autorizó Franco el 9/12/2026.
Alcance: solo las páginas 46, 374 (biografía), 43852, 132, 700 y 64. No se tocó la portada (64008) ni Quiénes somos (224). Otro agente cargaba descripciones en otras páginas en paralelo; no hubo cruce (acá solo se escribió `_elementor_data`).
Método: el que funcionó en Quiénes somos (1.5 del archivo anterior). Se leyó el meta `_elementor_data` de cada página con `wpcom-mcp-pages-get` (contexto `edit`), se guardó una copia, se modificó solo lo necesario con reemplazos de cadena verificados (uno y solo uno por reemplazo, JSON válido después, mismo árbol de nodos, solo cambia la clave `editor` de los widgets previstos) y se volvió a escribir con `wpcom-mcp-pages-update`. Después, limpieza de caché de Elementor y verificación con `curl -A "Mozilla/5.0" -b "comment_author_t=1"` sobre la página publicada, comparando el cuerpo Elementor (`data-elementor-type="wp-page"`) antes y después.

## 0. Backup previo

Jetpack Backup (`rewind_status`): estado `active`, última copia **2026-12-09 15:05:22**, último intento `finished` sin fallo, 867 copias. Ninguna copia se restauró.

## 1. Criterio para los encabezados (verificado en el CSS publicado)

`reset.css` de Hello Elementor 3.5.2: `h1,h2,h3,h4,h5,h6 {font-weight:500; line-height:1.2; margin-block-start:.5rem; margin-block-end:1rem}`, `h1 {font-size:2.5rem}`, `h2 {font-size:2rem}`, `p {margin-block-end:.9rem; margin-block-start:0}` (p hereda del body: 1rem, peso 400). El kit de Elementor (`post-55459.css`) y las hojas por página no redefinen h1, h2 ni p.

- H1 → H2 con `font-size` inline: mismo peso, mismos márgenes, mismo tamaño. Se hizo (página 46).
- H2 → p: cambia de 2rem/500 a 1rem/400. **No se hizo** en ninguna página, como pedía la consigna. Queda como pendiente de diseño (igual que en Quiénes somos, 2.2 del archivo anterior).

## 2. Por página

| Página | ID | Qué cambió | Qué no y por qué | Verificado (curl, cuerpo antes vs después) |
|---|---|---|---|---|
| `/hno-david-steindl-rast/` | 46 | 5 alt de los mosaicos: `Biografía`, `Artículos`, `Videos`, `Libros`, `Visitas a Sudamérica` (widgets `7c45a42`, `cf08071`, `03b346d`, `17a2168`, `07eb2ce`). El H1 que envolvía el mosaico (`<h1 style="text-align: center;font-size: 20px">` abierto en el widget `fc95e20` y cerrado en `e1cdf2a`) pasó a `<h2 …>`. | Nada pendiente de lo pedido. | H1: 2 → 1 («Hermano David Steindl-Rast», widget Encabezado `9749b64`). H2: 0 → 1. `alt=""`: 5 → 0. Secciones 11 = 11, widgets 8 = 8, texto visible idéntico (308 caracteres). Único diff: los 5 alt y h1→h2. |
| `/hno-david-steindl-rast/biografia/` | 374 | 4 alt en el widget `86be6e0`: `Retrato del Hermano David Steindl-Rast` (00-david.jpg), `El Hermano David Steindl-Rast con la Madre Teresa de Calcuta en las Naciones Unidas` (02-madre-teresa-1.jpg), `El Hermano David Steindl-Rast en una marcha por la paz junto al monje budista Thich Nhat Hanh` (03-thich-nhat-hanh.jpg), `El Hermano David Steindl-Rast como orador de cierre de la conferencia TED Global 2013 en Edimburgo` (05-ted.jpg). Mismos textos que ya tienen esas imágenes en la biblioteca (1.4 del archivo anterior). | Los 4 párrafos marcados `<h2>` siguen como H2 (criterio del punto 1). H1 ya era uno solo. | H1 1 = 1, H2 4 = 4, `alt=""`: 4 → 0, 17 espacios duros conservados, texto visible idéntico (2999 caracteres). Cuerpo idéntico salvo los 4 alt. |
| `/libros-del-hermano-david-steindl-rast/` | 43852 | 11 alt de las tapas, con el título que figura al lado de cada una: `Tapa del libro Orientación para una vida plena, de Br. David Steindl-Rast`; ídem para `Detenernos`, `Mirar`, `Responder`, `Confiar plenamente en la vida`, `Celebration`, `La gratitud, corazón de la plegaria`, `Plegarias para el despertar`, `Más allá de las palabras`, `La música del silencio`; y `Tapa del libro Lo que creemos, de Anselm Grün y Br. David Steindl-Rast` (coautoría, igual que en la biblioteca). | Los 3 H2 (dos de la introducción y el de «Podés adquirirlos también…») siguen como H2 (criterio del punto 1). H1 ya era uno solo. | H1 1 = 1, H2 3 = 3, imágenes 11 = 11, `alt=""`: 11 → 0, secciones 16 = 16, widgets 14 = 14. Cuerpo idéntico salvo los 11 alt (ver 3.1). |
| `/contacto/` | 132 | Nada. | La introducción `<h2 style="text-align: center;">Queremos formar una comunidad…</h2>` (widget `77b1a2b`) no pasó a párrafo (criterio del punto 1). H1 único: widget Encabezado `41ac77d` «Contacto». Sin imágenes en editores de texto. | No se escribió. Estado publicado: 1 H1, 1 H2. |
| `/frase-del-dia/` | 700 | Nada. | **Ya no tiene ningún H2**: la introducción está como `<h6>` («¡Suscríbete a la Frase del día!»), `<p>` y `<h5>` («Completa este formulario…») en el widget `41ed3ee`. La auditoría la contó como H2; el dato actual no lo muestra. H1 único: widget Encabezado `d8b580d`. | No se escribió. Estado publicado: 1 H1, 0 H2. |
| `/hno-david-steindl-rast/articulos-hermano-david/` | 64 | Nada. | La introducción `<h2 style="text-align: center;">En esta sección encontrarás…</h2>` (widget `f48029d`) no pasó a párrafo (criterio del punto 1). H1 único en el mismo widget. Las 24 imágenes sin alt que vio la auditoría son las miniaturas del widget Posts (`0021da1`), que toman el alt de la imagen destacada de cada artículo en la biblioteca: no están en esta página. | No se escribió. Estado publicado: 1 H1, 1 H2, 27 `<img>` con 24 `alt=""` (miniaturas de artículos). |

## 3. Notas de ejecución

### 3.1 Escrituras y caché

- Las tres escrituras (46, 374, 43852) fueron aceptadas a la primera. No se repitió el fallo de la portada.
- 43852 se escribió dos veces: en la primera copia se perdió un espacio duro (U+00A0) en «disponibles en español» (el dato original lo tenía y la transcripción lo convirtió en espacio normal). La segunda escritura lo restauró; el cuerpo publicado quedó idéntico al original salvo los alt.
- **Elementor cachea el HTML renderizado de cada widget y una escritura directa de `_elementor_data` no lo invalida.** Después de la segunda escritura de 43852 la página siguió mostrando la versión anterior hasta que se limpió la caché de nuevo. Por eso `elementor-clear-cache` se llamó dos veces (una tras el primer lote de tres páginas y otra tras la corrección). Regla para la próxima: una limpieza después de cada escritura de `_elementor_data`.
- El servidor reserializa el JSON al guardar: en 374 los escapes `\u00ed` del dato original volvieron como caracteres UTF-8 (`í`), con `\/` intacto. El contenido es el mismo (se comprobó sobre la página publicada: 17 espacios duros antes y después, texto visible idéntico).
- El edge cache de WordPress.com respondió `X-ac: BYPASS` a todas las verificaciones hechas con `?nc=…`; sin cache-buster puede mostrar la versión vieja unos minutos.

### 3.2 Copias de seguridad (carpeta temporal de la sesión, se puede borrar en una limpieza)

Originales (`_elementor_data` tal como estaba antes de tocar nada; para volver, escribir ese contenido en el mismo meta y limpiar la caché de Elementor):
- `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p46_original.json`
- `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p374_original.json`
- `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p43852_original.json`
- `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p132_original.json` (no se modificó)
- `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p700_original.json` (no se modificó)
- `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p64_original.json` (no se modificó)

Versiones escritas: `p46_nuevo.json`, `p374_nuevo.json`, `p43852_nuevo2.json` en la misma carpeta (`p43852_nuevo.json` es la primera, sin el espacio duro).
HTML publicado antes y después de cada página, para comparar: `antes_<slug>.html`, `despues_<slug>.html` y `despues3_libros-del-hermano-david-steindl-rast.html` en la misma carpeta.

Para volver atrás sin las copias: en el mismo `_elementor_data`, reemplazar cada `alt="…"` nuevo por `alt=""` y, en 46, `<h2 style="text-align: center;font-size: 20px">` por `<h1 …>` y el widget `e1cdf2a` de `</h2></div>` a `</h1></div>`.

## 4. Pendientes que quedan

- Párrafos marcados como H2 en 374 (4), 43852 (3), 132 (1) y 64 (1), además de Quiénes somos: pasarlos a `<p>` cambia el tamaño y el peso del texto con el CSS actual. Opciones: cambiar la etiqueta y compensar con estilo inline o del widget, o aceptar el cambio visual. Decisión de diseño.
- Alt de las miniaturas en `/articulos-hermano-david/` (y en `/blog-2/`, `/cien-anios-de-br-david/`): son imágenes destacadas de artículos; el alt se carga en la biblioteca, artículo por artículo.
- La auditoría contaba también el logo del pie sin alt; ya tiene alt en la biblioteca (1.4 del archivo anterior) y lo toma la plantilla del pie.

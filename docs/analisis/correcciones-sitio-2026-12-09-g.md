# Correcciones al sitio viviragradecidos.org, parte G: alt de las imágenes de «Cien años de Br. David» (10/12/2026, 00:30 a 00:50)

Origen: pendiente de `correcciones-sitio-2026-12-09-c.md` (punto 4) y auditoría `notfair-seo-geo-sitio-2026-12-09.md`. Autorizó Franco el 9/12/2026.
Alcance: solo la página `/cien-anios-de-br-david/` (ID **63631**, publicada, última modificación 2026-11-13 10:25). No se tocó ninguna otra página (otro agente editaba 224, 374, 43852, 132 y 64 en paralelo).

## 1. Qué había

27 `<img>` en la página publicada, 19 con `alt=""`. Las 19 salen de widgets de Elementor que toman el alt de la biblioteca de medios (ninguna está escrita a mano en un widget de texto o HTML):

- 1 widget Imagen (`c9bf718`): `Blanco.png` (medio 63842).
- 1 widget Carrusel de imágenes (`ba662e3`): `mosaico1-1.jpg`, `mosaico3.jpg`, `mosaico4.jpg` (65257, 65261, 65262). La cuarta foto del carrusel, `mosaico2.jpg` (65258), no contaba entre las 19 porque mostraba `alt="mosaico2"`: el carrusel usa el título del medio cuando el alt está vacío, y el título era el nombre del archivo.
- 4 widgets Imagen dentro del carrusel de la biografía (`03623d2`, `317748a`, `d48bc0b`, `848935c`): `bio1.jpg` a `bio4.jpg` (63859 a 63862).
- 11 widgets Caja de imagen del carrusel «Sus libros»: las tapas (63924, 63920, 63935, 63925, 63926, 63927, 63928, 63929, 63930, 63936, 63937).

Por eso **no hizo falta escribir `_elementor_data`**: todo se cargó en la biblioteca con `wpcom-mcp-media-update` (alt_text), una llamada por imagen, y después una limpieza de caché de Elementor (`elementor-clear-cache`, una sola vez) porque Elementor cachea el HTML renderizado de cada widget.

## 2. Alt cargados

Cada imagen se bajó al scratchpad y se miró antes de escribir el texto. Las tapas de libros siguen la fórmula usada el 9/12 en `/libros-del-hermano-david-steindl-rast/` («Tapa del libro …, de …»), con los autores tal como figuran en la tapa.

| # | Archivo (`src`) | Medio | Alt nuevo | Cómo se cargó |
|---|---|---|---|---|
| 1 | `2026/04/Blanco.png` | 63842 | *(se deja `alt=""`)* | Decorativa: imagen completamente blanca de 262×125 usada como espaciador sobre el título «¡Felicidades, Br. David!». No se tocó. |
| 2 | `2026/07/mosaico1-1.jpg` | 65257 | Mosaico con el retrato de Br. David Steindl-Rast armado con fotos enviadas desde todo el mundo, regalo por sus cien años | biblioteca (media-update) |
| 3 | `2026/07/mosaico3.jpg` | 65261 | Dos monjes muestran el mosaico de Br. David Steindl-Rast a los invitados al festejo de sus cien años en Sankt Gilgen | biblioteca |
| 4 | `2026/07/mosaico4.jpg` | 65262 | Br. David Steindl-Rast sonríe con la mano en el pecho durante el festejo de sus cien años | biblioteca |
| 5 | `2026/04/bio1.jpg` | 63859 | Br. David Steindl-Rast de espaldas, caminando por un sendero de escalones en el bosque | biblioteca |
| 6 | `2026/04/bio2.jpg` | 63860 | Br. David Steindl-Rast con capucha y bastón a orillas de un lago, en blanco y negro | biblioteca |
| 7 | `2026/04/bio3.jpg` | 63861 | Auditorio colmado de público durante una conferencia de Br. David Steindl-Rast | biblioteca. **Supuesto**: la foto muestra un auditorio lleno y un escenario con pantalla; que sea una conferencia de Br. David se infiere del contexto (carrusel de su biografía), no se ve en la imagen. |
| 8 | `2026/04/bio4.jpg` | 63862 | Br. David Steindl-Rast con capucha escribiendo en una computadora portátil | biblioteca |
| 9 | `2026/04/confiar-600x900-1.jpg` | 63924 | Tapa del libro Confiar plenamente en la vida, de Br. David Steindl-Rast | biblioteca |
| 10 | `2026/04/600x900-04-gratitud-corazon-plegaria.jpg` | 63920 | Tapa del libro La gratitud, corazón de la plegaria, de Br. David Steindl-Rast | biblioteca |
| 11 | `2026/04/plegarias-despertar-600x900-1.jpg` | 63935 | Tapa del libro Plegarias para el despertar, de Br. David Steindl-Rast | biblioteca |
| 12 | `2026/04/mas-alla-de-las-palabras-600x900-1.jpg` | 63925 | Tapa del libro Más allá de las palabras, de Br. David Steindl-Rast | biblioteca |
| 13 | `2026/04/orientacion-900x600-1.jpg` | 63926 | Tapa del libro Orientación para una vida plena, de Br. David Steindl-Rast y Mario E. Quintana | biblioteca (coautor según la tapa) |
| 14 | `2026/04/detenernos-nuevo-600x900-1.jpg` | 63927 | Tapa del libro Detenernos, el primer paso a la gratitud, de Br. David Steindl-Rast | biblioteca |
| 15 | `2026/04/mirar-600x900-sin-banner.jpg` | 63928 | Tapa del libro Mirar, el segundo paso a la gratitud, de Br. David Steindl-Rast | biblioteca |
| 16 | `2026/04/responder-600x900-1.jpg` | 63929 | Tapa del libro Responder, el tercer paso a la gratitud, de Br. David Steindl-Rast | biblioteca |
| 17 | `2026/04/600x900-06-musica-silencio.jpg` | 63930 | Tapa del libro La música del silencio, de Br. David Steindl-Rast con Sharon Lebell | biblioteca (coautora según la tapa) |
| 18 | `2026/04/600x900-03-celebration.jpg` | 63936 | Tapa del libro Celebration, Brother David in Patagonia, con fotos de Diego Ortiz Mugica | biblioteca |
| 19 | `2026/04/600x900-08-lo-que-creemos.jpg` | 63937 | Tapa del libro Lo que creemos, de Anselm Grün y Br. David Steindl-Rast | biblioteca |
| extra | `2026/07/mosaico2.jpg` | 65258 | Detalle del mosaico de Br. David Steindl-Rast, cientos de fotos pequeñas forman su retrato | biblioteca. No estaba entre las 19 (mostraba `alt="mosaico2"`, el nombre del archivo); se cargó porque es parte del mismo carrusel. |

Resultado: 18 de las 19 con alt descriptivo, 1 decorativa (`Blanco.png`) que queda con `alt=""`, más 1 extra (`mosaico2.jpg`). Las 19 escrituras en la biblioteca fueron aceptadas a la primera.

Las tapas 63924 a 63937 son medios distintos de los que usa `/libros-del-hermano-david-steindl-rast/` (ahí el alt está escrito a mano en el editor de texto); el alt de biblioteca que se cargó ahora vale para cualquier página que inserte estos medios por widget.

## 3. Verificación (curl `-A "Mozilla/5.0" -b "comment_author_t=1"`, `?nc=…`, `X-ac: BYPASS`)

Antes y después, sobre el HTML completo y sobre el cuerpo Elementor (`data-elementor-type="wp-page"`):

- `<img>`: 27 = 27 (24 = 24 en el cuerpo). `alt=""`: 19 → 1 (solo `Blanco.png`).
- Texto visible del cuerpo: 8.973 = 8.973 caracteres, idéntico. H1 1 = 1, H2 15 = 15, contenedores 49 = 49, widgets 73 = 73.
- Los 19 alt nuevos (más el de `mosaico2`) aparecen en la página publicada.
- `_elementor_data` no se escribió: la fecha de modificación de la página sigue siendo 2026-11-13 10:25.
- Diff del cuerpo ignorando los `alt`: **una sola diferencia, que no viene de este trabajo**. El `<img>` de `Blanco.png` (widget `c9bf718`, `image_size: medium`) antes se servía como `?fit=262,125`, `width="262" height="125"`; tras regenerar la caché se sirve como `?fit=125,125`, `width="125" height="125"` con srcset 70/100/250. El medio no tiene tamaño «medium» en su `media_details` (solo thumbnail, borntogive-*, woocommerce_gallery_thumbnail y full), así que el fallback cambió entre un render y otro. Efecto: el espaciador blanco pasa de 125 px de alto a unos 60 px (Photon respeta la proporción; el `height` lo corrige el CSS `height:auto`), o sea unos 65 px menos de aire entre el borde superior y «¡Felicidades, Br. David!». No se corrigió porque excede la consigna (habría que escribir `_elementor_data`: poner `image_size: "full"` en `c9bf718` o reemplazar la imagen por un widget Espaciador). Conviene mirarlo en el navegador y decidir.

## 4. Copias (carpeta temporal de la sesión, se puede borrar en una limpieza)

- `_elementor_data` original de 63631 (no se modificó, queda como referencia): `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\p63631_original.json`
- HTML publicado antes y después: `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\antes_cien-anios-de-br-david.html` y `...\scratchpad\despues_cien-anios-de-br-david.html`
- Imágenes bajadas para mirarlas: `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\img63631\`

Para volver atrás: en la biblioteca, vaciar `alt_text` de los 19 medios listados (`wpcom-mcp-media-update` con `alt_text: ""`) y limpiar la caché de Elementor. Antes de este trabajo los 19 tenían alt vacío en la biblioteca (verificado por REST antes de escribir).

## 5. Pendientes

- ~~Espaciador `Blanco.png` (punto 3)~~: corregido a las 00:58 (sección 6).
- Alt de las miniaturas del widget Posts en `/articulos-hermano-david/` y `/blog-2/` (son imágenes destacadas de artículos, se cargan en la biblioteca una por una; en esta página las 3 miniaturas ya tenían alt).

## 6. Separador corregido (10/12/2026, 00:45 a 01:00)

Autorizó Franco. Único cambio en `_elementor_data` de 63631: en el widget Imagen `c9bf718` (`Blanco.png`, medio 63842), `"image_size":"medium"` → `"image_size":"full"`. Nada más se tocó.

**Antes del día (HTML `antes_cien-anios-de-br-david.html`, 00:29):** `<img … class="attachment-medium size-medium wp-image-63842" width="262" height="125" src="…/Blanco.png?fit=262%2C125&ssl=1" srcset="…?w=262 262w, …?resize=158%2C75 158w" sizes="(max-width: 262px) 100vw, 262px">`.

**Después de regenerar la caché por los alt (00:35, y seguía así a las 00:45):** `class="attachment-medium size-medium" width="125" height="125" src="…?fit=125%2C125" srcset="…?resize=70%2C70 70w, …?resize=100%2C100 100w, …?zoom=2&resize=125%2C125 250w" sizes="(max-width: 125px) 100vw, 125px"`. El espaciador pasó de 262×125 a 125×125 (en pantalla unos 60 px de alto, el `height` lo corrige el CSS), unos 65 px menos de aire sobre «¡Felicidades, Br. David!».

**Ahora (01:00, `despues_sep2_cien-anios-de-br-david.html`):** `class="attachment-full size-full wp-image-63842" width="262" height="125" src="…?fit=262%2C125&ssl=1"`, con el mismo `srcset` (262w, 158w) y el mismo `sizes` que antes del día. El único atributo distinto respecto del HTML de antes es la clase (`size-medium` → `size-full`). Quedó igual que antes, y ya no depende del fallback: el medio tiene tamaño `full` (262×125) en `media_details`, así que no puede volver a cambiar entre un render y otro.

Cómo se hizo:
- Comprobaciones previas: el `_elementor_data` actual era idéntico byte a byte a la copia `p63631_original.json` (70.928 caracteres); no contiene `<script`; `"image_size":"medium"` aparece una sola vez en toda la página (justamente en `c9bf718`); el reemplazo deja 125 nodos iguales, mismo árbol.
- Escritura con `wpcom-mcp-pages-update` (meta `_elementor_data`). Hicieron falta **dos**: en la primera se perdieron dos espacios duros (U+00A0) del original al transcribir, en «un mundo mejor.&nbsp;</p>» (widget `83a9e54`, biografía 4) y en «feliz».</em>&nbsp;En este video» (widget `3d3fb0b`), el mismo tropiezo del 9/12 con 43852. La segunda escritura (00:58:22) los restauró; el meta releído del servidor es idéntico byte a byte al archivo previsto (70.926 caracteres), que a su vez difiere del original solo en `medium` → `full`.
- `elementor-clear-cache` una vez después de cada escritura (dos en total).
- Verificación con `curl -A "Mozilla/5.0" -b "comment_author_t=1"` y `?nc=…` (`X-ac: BYPASS`), antes del día vs ahora: `<img>` 27 = 27 (24 = 24 en el cuerpo), H1 1 = 1, H2 15 = 15, widgets 73 = 73, contenedores 49 = 49, espacios duros en el cuerpo 2 = 2, texto visible idéntico (8.943 caracteres contando los espacios duros). El cuerpo Elementor es idéntico salvo el `<img>` de `Blanco.png` (la clase) y los `alt` cargados en la sección 2.

Copias en la carpeta temporal de la sesión (`C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\`): `p63631_nuevo.json` (lo escrito), `p63631_servidor_despues.json` (lo que quedó tras la primera escritura, con los dos espacios duros perdidos), `p63631_servidor_final.json` (estado final, igual a `p63631_nuevo.json`), `hoy_cien-anios-de-br-david.html` (la página con el espaciador a 125×125, antes de corregir) y `despues_sep2_cien-anios-de-br-david.html` (final). Para volver atrás: escribir `p63631_original.json` en el mismo meta y limpiar la caché de Elementor (volvería el fallback a 125×125).

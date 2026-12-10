# Correcciones al sitio viviragradecidos.org, parte F: párrafos marcados como H2 pasan a `<p>` sin cambio visual, y enlaces viejos `/libros/` (10/12/2026, 00:10 a 00:40)

Origen: pendiente 4 de `correcciones-sitio-2026-12-09-c.md` (párrafos enteros marcados `<h2>` en Quiénes somos, biografía, libros, contacto y artículos) y pedido adicional del coordinador sobre los href viejos `https://viviragradecidos.org/libros/<slug>/` que redirigen. Autorizó Franco el 9/12/2026 («hagamos toda la lista de lo que está de nuestro lado»).
Alcance: páginas 224, 374, 43852, 132 y 64. No se tocó la portada (64008). Se escribió solo el meta `_elementor_data` de cada página.

## 0. Método

Igual que en la parte C, con tres agregados:

1. **Medición previa.** En la página publicada, con el navegador integrado y `getComputedStyle`, se midió cada `h2` del cuerpo (`[data-elementor-type="wp-page"]`): `font-size`, `font-weight`, `line-height`, `margin-top`, `margin-bottom`, `color`, `font-family`, `text-align`, más la posición vertical y el alto de cada bloque.
2. **Copia previa y reemplazo verificado.** Copia de cada `_elementor_data` antes de tocar nada; reemplazos de cadena con conteo exacto (uno por elemento previsto); JSON válido después; mismo árbol de nodos (ids, orden, tipos y todas las claves salvo `editor`); solo cambia `editor` en los widgets previstos.
3. **Verificación doble después de escribir.** (a) `curl -A "Mozilla/5.0" -b "comment_author_t=1"` con cache-buster, comparando el cuerpo Elementor antes y después: texto visible idéntico letra por letra, mismo número de espacios duros (U+00A0), diff de líneas limitado a las etiquetas y los href previstos. (b) Capturas de escritorio (1366 px) y de móvil (390 px) con Edge sin cabeza antes y después, comparadas píxel a píxel con PIL.

Backup: Jetpack Backup activo (parte C, 0). No se restauró nada.

## 1. Lo que se midió (igual en las cinco páginas, escritorio, raíz 16 px)

| Elemento | font-size | font-weight | line-height | margin-top | margin-bottom | color | font-family | text-align |
|---|---|---|---|---|---|---|---|---|
| `h2` párrafo (sin estilo inline) | 32px (2rem) | 500 | 38.4px (1.2) | 8px (.5rem) | 16px (1rem) | rgb(26,26,26), heredado del widget | Raleway, heredada del widget | start, heredado |
| `h2` párrafo con `style="text-align: center;"` (132, 64, 43852) | ídem | ídem | ídem | ídem | ídem | ídem | ídem | center (inline) |
| `h2` título real con `style="font-size: 25px"` (224) | 25px | 500 | 30px | 8px | 16px | ídem | ídem | start |
| `p` del mismo widget (referencia de lo que heredaría un `<p>` sin estilo) | 14px | 400 | 21px | 0 | 14.4px | ídem | ídem | start |

Coincide con `reset.css` de Hello Elementor (parte C, 1). El color, la fuente y la alineación los hereda del widget, así que no hacía falta fijarlos.

Estilo inline aplicado a cada párrafo que pasó de `<h2>` a `<p>`:

`font-size:2rem;font-weight:500;line-height:1.2;margin:.5rem 0 1rem;`

Se usaron las unidades del CSS del tema (rem y line-height sin unidad), que en el navegador dan exactamente los píxeles medidos (32 / 38.4 / 8 / 16) y siguen a la raíz en cualquier pantalla. Donde el `h2` ya tenía `style="text-align: center;"`, se conservó delante: `style="text-align: center;font-size:2rem;…"`. Los títulos cortos reales (`<h2 style="font-size: 25px">` de Quiénes somos) quedaron como H2.

## 2. Por página

| Página | ID | Widget | H2 → p | Qué quedó como H2 | Medición después (navegador, mismos selectores) | Captura antes vs después |
|---|---|---|---|---|---|---|
| `/quienes-somos/` | 224 | `4fdb4c7` | 10: las dos intro, «Vivir agradecidos es cultivar…», los dos de Misión, el de Visión, «Creemos que el vivir agradecidos…», la lista de Valores, la lista de Líneas de acción y «Te invitamos a ponerte en contacto…» | 6 títulos: ¿Qué significa vivir agradecidos?, Misión, Visión, Valores, Líneas de acción, Contacto (todos `font-size: 25px`) | Cada bloque en la misma posición y con el mismo alto (p. ej. 357/230, 603/346, 1011/653, 3084/537, 4013/77); 32px/500/38.4px/8px/16px; alto total de página 5668 = 5668 | Idénticas (0 píxeles distintos) en escritorio y móvil |
| `/hno-david-steindl-rast/biografia/` | 374 | `86be6e0` | 4 (los cuatro párrafos biográficos; el primero conserva la letra capital `<span style="font-size: 50px; …">E</span>`) | Ninguno; H1 único sigue | 593/384, 1488/422, 2422/461, 3394/422, iguales que antes; alto total 4584 = 4584; 17 espacios duros conservados | Idénticas |
| `/libros-del-hermano-david-steindl-rast/` | 43852 | `1cc24b7` (2) y `f447ca1` (1) | 3 (las dos frases de introducción, incluida la del botón «tienda online», y el bloque final «Podés adquirirlos también…») | Ninguno; H1 único sigue | 192/115, 323/46, 8860/346, iguales; alto total 9984 = 9984; 1 espacio duro conservado | Idénticas |
| `/contacto/` | 132 | `77b1a2b` | 1 (la introducción «Queremos formar una comunidad…») | Ninguno; H1 es el widget Encabezado | 357/115 igual; alto total 2040 | Idénticas |
| `/hno-david-steindl-rast/articulos-hermano-david/` | 64 | `f48029d` | 1 (la introducción «En esta sección encontrarás…») | Ninguno; H1 único sigue en el mismo widget | 192/154 igual; alto total 11165 | Idénticas |

Resumen de encabezados publicados (curl, cuerpo entero): 224 H1 1 = 1, H2 16 → 6; 374 H1 1 = 1, H2 4 → 0; 43852 H1 1 = 1, H2 3 → 0; 132 H1 1 = 1, H2 1 → 0; 64 H1 1 = 1, H2 1 → 0.

## 3. Enlaces viejos `/libros/` corregidos (pedido adicional)

Verificación previa con `curl -s -o /dev/null -w "%{http_code} %{redirect_url}"`: los 7 slugs responden `301` a `https://viviragradecidos.org/libros-del-hermano-david-steindl-rast/<slug>/`, y ese destino responde `200`. Se reemplazó el href por el destino final. En 43852 cada slug aparece dos veces (el enlace de la tapa y el del título), 14 href en total; en 374 dos href en el párrafo «Ha colaborado…».

| Página | Antes (`https://viviragradecidos.org/libros/…`) | Después (`https://viviragradecidos.org/libros-del-hermano-david-steindl-rast/…`) | Redirección vista | Destino |
|---|---|---|---|---|
| 43852 (`b0f464e`, ×2) | `mirar-segundo-paso-gratitud/` | `mirar-segundo-paso-gratitud/` | 301 | 200 |
| 43852 (`0b8c992`, ×2) | `responder-tercer-paso-gratitud/` | `responder-tercer-paso-gratitud/` | 301 | 200 |
| 43852 (`44663fd`, ×2) | `confiar-plenamente-en-la-vida/` | `confiar-plenamente-en-la-vida/` | 301 | 200 |
| 43852 (`aad86e8`, ×2) | `celebration-brother-david-in-patagonia/` | `celebration-brother-david-in-patagonia/` | 301 | 200 |
| 43852 (`322c41a`, ×2) | `la-gratitud-corazon-de-la-plegaria/` | `la-gratitud-corazon-de-la-plegaria/` | 301 | 200 |
| 43852 (`23fd1a0`, ×2) | `mas-alla-de-las-palabras/` | `mas-alla-de-las-palabras/` | 301 | 200 |
| 43852 (`04faed0`, ×2) | `la-musica-del-silencio/` | `la-musica-del-silencio/` | 301 | 200 |
| 374 (`86be6e0`) | `la-gratitud-corazon-de-la-plegaria/` | `la-gratitud-corazon-de-la-plegaria/` | 301 | 200 |
| 374 (`86be6e0`) | `mas-alla-de-las-palabras/` | `mas-alla-de-las-palabras/` | 301 | 200 |

Después de escribir, en el cuerpo de las cinco páginas no queda ningún href `viviragradecidos.org/libros/`. Los dos que siguen apareciendo en el HTML de todas las páginas son `https://tienda.viviragradecidos.org/libros/fisicos/editorial-fva/` («Nuestra Editorial», menú de la cabecera, otro host): no son de estas páginas y no se tocaron. Tampoco se tocó `mes-de-la-gratitud` sin barra (cabecera o pie).

## 4. Notas de ejecución

- Las cinco escrituras con `wpcom-mcp-pages-update` se aceptaron a la primera (132 y 64 a las 00:25, 224 a las 00:26, 43852 y 374 a las 00:28). Una sola limpieza de caché de Elementor después de las cinco; curl con `?nc=` devolvió `X-ac: BYPASS` y ya mostraba la versión nueva.
- **Transcripción, dos incidentes atajados antes de escribir.** (1) La copia de 224 pasada a mano decía «Misión» donde el dato dice «Contacto» (el título antes del formulario); lo detectó la comparación letra por letra con el HTML publicado y se corrigió. (2) Los espacios duros no se distinguen en la salida de la herramienta: la copia a mano de 374 y 43852 los perdía (17 y 1). Se usaron como base las versiones escritas ayer (`p374_nuevo.json`, `p43852_nuevo2.json`), que son el estado actual del servidor (igualdad comprobada contra el HTML publicado: texto y cantidad de U+00A0), y al enviar se escribieron como `\u00a0`. Regla para la próxima: antes de escribir, comparar siempre el texto visible y los U+00A0 de la copia contra la página publicada (`verify_f.py`).
- **Navegador integrado y móvil.** Al emular móvil (cambia el user agent) el sitio mostró el desafío «Confirm you are human» (403). No se resolvió ni se esquivó; las capturas de móvil y de escritorio se hicieron con Edge sin cabeza a 390 y 1366 px de ancho (misma hoja de estilos, mismos puntos de corte), antes y después, y se compararon píxel a píxel. La medición de estilos con `getComputedStyle` se hizo en escritorio (el tema no redefine `h2` ni `p` por punto de corte; parte C, 1).
- En el diff de `/articulos-hermano-david/` aparecen además 13 miniaturas del widget Posts que entre la captura de antes y la de después pasaron de `alt=""` a tener texto: es el alt cargado en la biblioteca por otro trabajo en paralelo, no es de esta escritura.
- `/libros-del-hermano-david-steindl-rast/`: el bloque final (`f447ca1`) tiene líneas en blanco dentro del elemento; Elementor no aplica `wpautop` al widget de texto, así que antes y después se ve como un solo bloque (sin `<p>` internos). Comprobado en el DOM (hijos: solo `<strong>`).

## 5. Copias y capturas (carpeta temporal de la sesión; se puede borrar en una limpieza)

Carpeta: `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\`

- Originales (`_elementor_data` tal como estaba al empezar; para volver, escribir ese contenido en el mismo meta y limpiar la caché de Elementor): `p224_f_base.json`, `p374_f_base.json`, `p43852_f_base.json`, `p132_f_base.json`, `p64_f_base.json` (verificados contra el HTML publicado antes de tocar; `p<id>_f_original.json` y `raw_<id>.json` son las copias crudas de la respuesta de la API, con los dos defectos de transcripción descritos arriba).
- Escritos: `p<id>_f_nuevo.json` (y `p<id>_f_param.txt`, lo mismo con `\u00a0` visible).
- HTML publicado: `antes_f_<id>.html` y `despues_f_<id>.html`.
- Capturas: `shots\antes_<id>_escritorio.png`, `shots\antes_<id>_movil.png`, `shots\despues_<id>_escritorio.png`, `shots\despues_<id>_movil.png`; comparación lado a lado (antes | después | diferencias en rojo, sin ninguna): `shots\comparacion_<id>_<dispositivo>.png`.
- Scripts: `verify_f.py` (texto y espacios duros contra la página publicada), `build_f.py` (reemplazos con conteo y comparación de árbol), `shot.sh` (capturas), `compare_f.py` (diff de píxeles).

Para volver atrás sin las copias: en cada `_elementor_data`, reemplazar `<p style="font-size:2rem;font-weight:500;line-height:1.2;margin:.5rem 0 1rem;">` por `<h2>` (y `<p style="text-align: center;font-size:2rem;…">` por `<h2 style="text-align: center;">`) con su `</p>` por `</h2>`, y en 43852 y 374 los href `/libros-del-hermano-david-steindl-rast/<slug>/` por `/libros/<slug>/`.

## 6. Pendientes que quedan

- Nada de esta tanda. Las cinco páginas quedan con un H1 y sin párrafos marcados como H2; Quiénes somos conserva sus seis títulos de sección como H2.
- Sigue pendiente de otras tandas: alt de las miniaturas en `/blog-2/` y `/cien-anios-de-br-david/` (se cargan en la biblioteca, artículo por artículo).

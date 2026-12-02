# Sitio viviragradecidos.org: evidencia de uso de los plugins activos que el clon no tiene

Relevamiento del 12/11/2026 con el conector de WordPress.com (solo lectura; no se desactivó, desinstaló ni editó nada). Producción: blog 235490878 (52 plugins activos tras borrar los 13 inactivos). Clon: blog 237827906 (29 activos).

## Resumen para decidir

- **Los que el clon no tiene son 23, no 22:** los 22 de la lista del pedido más **Slide Anything** (no estaba en la lista; solo lo usa una página de vista previa).
- **Con uso comprobado en contenido o widgets: 3** (Custom Sidebars, Super Post, Display Posts). Los dos primeros van juntos y son el riesgo grande: 54 barras laterales a medida (`cs-1`…`cs-54`) con 34 widgets de Super Post activos, además de 3 páginas con el shortcode `[super-post]`. Display Posts alimenta una sola página (`/blog-2/`).
- **Uso probable pero que el contenido no puede comprobar: 5** (Perfit WooCommerce, SSL Insecure Content Fixer, WP Popups Lite, WPUpper Share Buttons, Enable jQuery Migrate Helper). Actúan sin dejar shortcode: hay que mirarlos en el sitio, no en el contenido.
- **No aparecen en ningún contenido: 15** (14 sin rastro alguno y Slide Anything, que solo está en una página de vista previa). Diez son herramientas de administración o desarrollo (Antispam Bee, Better Search Replace, Easy Theme and Plugin Upgrades, LightStart, Loco Translate, Search & Replace Everything, Stream, Theme Check, WordPress Importer, Taxonomy List Widget); cinco son de contenido o diseño sin ningún uso hallado (Ultimate Addons for Elementor, VR-frases, WP Go Maps, Youtube Live Stream Auto Embed, Slide Anything). Con salvedad para VR-frases (ver abajo).
- **Los 3 de mayor riesgo:** (1) Custom Sidebars, (2) Super Post, (3) VR-frases (por una duda abierta: ver «Pendiente que bloquea»), seguidos de cerca por Perfit WooCommerce.

### Pendiente que bloquea antes de sacar VR-frases
El tipo de contenido `frase` ("Frases del día", el que usa la home 2026) **existe en producción y no existe en el clon**. No pude averiguar quién lo registra (los tipos de contenido no dicen el plugin). VR-frases usa tablas propias (`wp_vr_fr_*`), así que probablemente no es él, pero los plugins que el clon no tiene son los únicos candidatos fuera de Code Snippets. **Antes de desactivar nada, confirmar en el escritorio de WordPress (Snippets o el código del plugin) quién registra `frase`.** Sin confirmar.

## Qué se rompió hoy sin que se notara (borrados del 12/11)
Al desinstalar los 13 inactivos quedaron shortcodes huérfanos. Se ven como texto crudo en la página:

| Shortcode | Plugin borrado hoy | Dónde está |
|---|---|---|
| `[cw_daily_quotes cw_ds_id="4"]` | Cleverwise Daily Quotes | páginas 14683 (home-new), 53354, 700, 46557 y el widget `custom_html-62` de la barra «Frase del día + Tienda online» (`cs-27`) |
| `[youtuber …]` | Youtuber | páginas 6345, 34108, 30179, 54123 |
| `[MEC …]` / `[MEC_search_bar]` | Modern Events Calendar (borrado el 29/10 por la cuenta admin) | páginas 38208, 34230, 46437, 32520, 32981, 46557, 38123 |

Nota: en varias de esas páginas el shortcode ya estaba roto desde antes por comillas tipográficas (ver `sitio-ortografia-2026-11.md`). También hay shortcodes de plugins que ya no están instalados y vienen de antes: `do_widget(quotescollection-2)` (30680), `CRF_Submissions` (15157), `my_calendar` (53176). Todo esto es para limpiar, aparte de la lista de plugins.

## Tabla de los 23 plugins

Convención: «páginas» = las 203 publicadas (las clasificó el 12/11 un barrido página por página del contenido crudo). Las 1388 entradas del blog **no** se leyeron una por una; se buscó por texto con `wpcom-mcp-content-search`, que sí encontró los shortcodes de Super Post y Display Posts, así que la ausencia en esas búsquedas es indicio razonable, no prueba.

| # | Plugin | Qué hace | Dónde se usa en producción (evidencia) | Duplica a | Riesgo | Propuesta |
|---|---|---|---|---|---|---|
| 1 | **Custom Sidebars** | Crea barras laterales alternativas y las asigna a páginas/entradas concretas | `wpcom-sidebars-list`: 54 barras `cs-1`…`cs-54` (columnistas Fondevila/Mujica/Chamorro/Gawel, 14 «Temas – …», «Hermano David – …», «Productos», «En vivo», «Suscripción Perfit», PVC 1-7, etc.). Los widgets llevan `csb_visibility`/`csb_clone`. Hay además 24 widgets en «Widgets inactivos». **Qué página usa cuál barra no se puede ver con el conector** (la asignación va en metadatos que la API no expone): sin confirmar. | Elementor Pro (Theme Builder + condiciones de visualización) | **Alto**: sin él esas páginas vuelven a la barra lateral por defecto o se quedan sin ella | **Sacar después de reemplazar** por plantillas de Elementor Pro (una por columnista/tema) |
| 2 | **Super Post** | Lista entradas por categoría/taxonomía (widget y shortcode) | **34 widgets activos** `super-post-*` repartidos en 34 de las 54 barras (más 3 en «Widgets inactivos»; ej. `super-post-49` en `cs-29` «En vivo»: 5 entradas de la categoría 213 con miniatura y «Ver todos los videos»). Shortcode `[super-post query="category" taxonomy=…]` en **7018** `/columnistas/ana-maria-diaz/` (tax. 53), **5942** `/columnistas/sergio-bergman/` (tax. 46), **2375** `/oracion/` (tax. 40). | The Post Grid / Posts de Elementor Pro (quedan) | **Alto**: se vacían las barras laterales con listados | **Sacar después de reemplazar** (junto con Custom Sidebars, misma tanda) |
| 3 | **Display Posts** | Shortcode `[display-posts]` para listar entradas | Página **1086** `/blog-2/` («Blog»): el contenido es solo `[display-posts include_excerpt posts_per_page=-1]` | Posts de Elementor Pro / The Post Grid | **Medio**: la página Blog quedaría en blanco (lista todas las entradas; verificar si se usa) | **Sacar después de reemplazar** el listado de 1086 |
| 4 | **Perfit WooCommerce** (vulnerable) | Sincroniza productos, compras y clientes de la tienda con Perfit | Los formularios de suscripción de Perfit en el sitio son HTML pegado (`optin.myperfit.com/…js`) en widgets `custom_html` (pie `custom_html-99`, `cs-27`, `cs-36`) y en 11 páginas (incl. home 2026, 64008): **no dependen de este plugin**. El plugin solo sirve a la tienda. `analisis/perfit-auditoria.md` dice que 96 de 168 automatizaciones de Perfit son de WooCommerce «sin integración» (huérfanas), 13 activas, 7 envían: **si alguna de esas depende de las compras, se corta el flujo** (sin confirmar cuáles). | Ninguno | **Medio** (seguridad vs. continuidad de automatizaciones) | **Dejar hasta confirmar con Perfit**; si no hay automatización por compra, desactivar ahora por la vulnerabilidad |
| 5 | **Enable jQuery Migrate Helper** (vulnerable) | Reactiva APIs viejas de jQuery para plugins/temas antiguos | No deja rastro en contenido. Plugins viejos que podrían depender: Born To Give (tema), borntogive vc elements, Smart Slider 3, `lgc_column`. El clon no lo tiene y «anda bárbaro» (dato de Franco; sin verificar en el front). | — | **Medio**: si algo usa jQuery viejo, se rompe un slider/menú en silencio | **Sacar ahora (tanda 1)**; mirar la consola del navegador en home, columnista y tienda |
| 6 | **SSL Insecure Content Fixer** | Corrige contenido `http://` en páginas `https://` | Sin rastro en contenido. El sitio tiene 1388 entradas y páginas desde 2013: puede haber imágenes `http://`. Sin confirmar. | Ninguno (WP.com ya fuerza HTTPS) | **Medio** | **Sacar en tanda 2** y mirar la consola por «mixed content» en 3 páginas viejas |
| 7 | **WP Popups Lite** | Ventanas emergentes con reglas de aparición | Sin shortcode en ninguna página. El tipo `wppopups` no figura entre los tipos accesibles (solo `wppopups-templates`): no puedo listar popups activos. Las páginas ya usan popups de **Elementor Pro** (55970 abre el popup 61561). **Sin confirmar si hay popups de WP Popups publicados.** | Popups de Elementor Pro | **Medio-bajo** | **Sacar en tanda 2**, tras mirar la lista de popups en el escritorio |
| 8 | **WPUpper Share Buttons** | Botones de compartir que se inyectan solos en entradas | No deja shortcode; se agrega por filtro. Efecto visible en entradas. Sin confirmar su configuración. | Compartir de Jetpack (Jetpack activo) | **Medio-bajo**: desaparecen los botones de compartir | **Sacar después de reemplazar** por Compartir de Jetpack o un botón de Elementor |
| 9 | **Antispam Bee** | Antispam de comentarios | Sin rastro. | **Akismet** (queda; no se puede desactivar) | **Bajo** | **Sacar ahora (tanda 1)**; dos antispam a la vez no suman |
| 10 | **Stream** | Registro de actividad | Sin rastro; guarda su historial en su tabla. | **WP Activity Log** (queda) y Jetpack Activity Log | **Bajo**: se pierde el historial de Stream | **Sacar ahora (tanda 1)** |
| 11 | **Better Search Replace** | Buscar y reemplazar en la base de datos | Herramienta de admin; sin rastro. | **Search & Replace Everything** | **Bajo** | **Sacar ahora (tanda 1)** |
| 12 | **Search & Replace Everything** | Ídem | Herramienta de admin; sin rastro. | Better Search Replace | **Bajo** | **Sacar ahora (tanda 1)**; si hace falta, reinstalar temporalmente |
| 13 | **Easy Theme and Plugin Upgrades** | Actualiza subiendo un zip sin borrar antes | Herramienta de admin. | — | **Bajo** | **Sacar ahora (tanda 1)** |
| 14 | **Theme Check** | Revisa el tema contra los estándares de WP | Herramienta de desarrollo. | — | **Bajo** | **Sacar ahora (tanda 1)** |
| 15 | **WordPress Importer** | Importa archivos de exportación | Herramienta de admin. | — | **Bajo** | **Sacar ahora (tanda 1)** |
| 16 | **LightStart** (modo mantenimiento) | Pantalla de «sitio en mantenimiento» | El sitio está en línea (responde 200). Si el modo está activado o no es un ajuste que la API no expone: sin confirmar. | — | **Bajo** | **Sacar ahora (tanda 1)** tras confirmar que está apagado |
| 17 | **Loco Translate** | Editor de traducciones (.po/.mo) | Es solo el editor; las traducciones ya guardadas quedan como archivos. Si el tema tiene un `es` propio en `languages/loco`, queda. Sin confirmar. | — | **Bajo** | **Sacar ahora (tanda 1)** |
| 18 | **Ultimate Addons for Elementor** (header-footer-elementor) | Encabezados/pies con Elementor | El tipo `elementor-hf` (sus plantillas) **no existe**; el pie y el menú ya están hechos con **Elementor Pro** (`elementor_library`: «Elementor Pie de página #64907», «menu-gral», «menu-inicio»). La plantilla de página `elementor_header_footer` que usan al menos 16 páginas es la de Elementor (no de UAE). De las 78 páginas de Elementor, 21 no se leyeron a fondo inspeccionar a fondo: sin confirmar que ninguna use un widget de UAE. | **Theme Builder de Elementor Pro** | **Bajo-medio** | **Sacar en tanda 2** tras una revisión puntual de esas 21 |
| 19 | **VR-frases** | Lista de frases y autores (widget/shortcode) | Ningún `[vr_frases]`/`[vr-frases]` en páginas ni búsqueda. Ningún widget de VR-frases en la lista. La home usa el tipo `frase` con el widget Posts de Elementor Pro, no este plugin. **Salvedad:** el clon (sin VR-frases) no tiene el tipo `frase`, y no sé quién lo registra. | Tipo `frase` + Citatly (queda) | **Medio hasta confirmar** | **Dejar hasta confirmar** quién registra `frase`; después, sacar |
| 20 | **WP Go Maps** | Mapas de Google | Ningún `[wpgmza]` en páginas ni entradas. Los mapas que hay son iframes de Google Maps (47937, 57845, 59627, 60644) o el widget Google Maps de Elementor (63980). El clon conserva tablas `wp_wpgmza_*` (2 mapas) del clon original. | Widget de mapas de Elementor | **Bajo** | **Sacar en tanda 2** |
| 21 | **Youtube Live Stream Auto Embed** | Inserta solo la transmisión en vivo de YouTube | Ningún `[youtube_live_stream]` en contenido. La barra «En vivo» (`cs-29`) es un listado de videos pasados (Super Post, categoría 213), no un embebido en vivo. | Video/Playlist de Elementor Pro | **Bajo** | **Sacar en tanda 2** |
| 22 | **Taxonomy List Widget** | Widget con lista de etiquetas/taxonomías | Ningún widget de este tipo en la lista de widgets; sin rastro en contenido. Podría invocarse por código del tema: sin confirmar. | Nube de etiquetas de WordPress | **Bajo** | **Sacar en tanda 2** |
| 23 | **Slide Anything** (no estaba en la lista) | Carruseles con contenido libre | Solo la página **31205** «Slide Anything Popup Preview» (`[slide-anything id=31204]`), que es una vista previa. | Smart Slider 3 / carruseles de Elementor Pro (quedan) | **Bajo** | **Sacar en tanda 2** (y borrar la página 31205 aparte) |

## Constructores visuales

Barrido página por página del contenido crudo de las **203 páginas publicadas** (lectura de `pages-get` en modo edición; subagentes). Cuenta por constructor:

| Constructor | Páginas | Notas |
|---|---|---|
| **Elementor** | **78** (38 %) | 57 confirmadas leyendo el contenido o los metadatos; **21 clasificadas «por plantilla o por parecido» sin leer el contenido** (sin confirmar): 60791, 63013, 62400, 63429, 61173, 63404, 63414, 63424, 55357, 58876, 63357, 63362, 35724, 62733, 61813, 60257, 65661, 65666, 65632, 65730, 65813. Además 40301 se contó como clásica sin haberla leído |
| **Editor clásico** (HTML + shortcodes) | **123** (61 %) | Mucho `[lgc_column]` (57 páginas) y `[smartslider3]` (42), `[the-post-grid]` (35) |
| **Bloques de Gutenberg** | 1 | 53176 (`my_calendar`, plugin que ya no está) |
| **Mezcla** | 1 | 769: marcada como Elementor pero sin datos, contenido de shortcodes crudos |
| **Visual Composer / Born To Give (`[vc_*]`, `btg_*`, `imic_*`)** | **0** | Ninguna página los usa. El plugin «borntogive vc elements» queda entonces sin función visible en páginas (sin mirar entradas ni plantillas del tema) |

Detalles que importan para dimensionar el pase a Elementor Pro:

- **Las 123 páginas «clásicas» necesitan rehacerse** si se quiere todo en Elementor: la mayoría arma la maqueta con `[lgc_column]` (plugin **Lightweight Grid Columns**, que queda), 42 llevan un slider de Smart Slider 3 y 35 una grilla de The Post Grid. 4 páginas figuran con `_elementor_edit_mode=builder` pero datos vacíos (1086, 52960, 58736, 769).
- De las 78 de Elementor, **15 usan The Post Grid (widget `tpg-grid-layout`)** entre las que se pudieron leer y 8 llevan metadatos de Happy Elementor Addons (plugin ya borrado; solo quedan ajustes en contenedores y el efecto «floating» de títulos en las 6 páginas «Br. David habla de» y la 63631: **puede verse distinto sin él**; sin verificar en pantalla).
- Casi toda la parte de formularios/popups/loop/carrusel de las páginas Elementor usa **widgets de Elementor Pro** (form, loop-grid, loop-carousel, video-playlist, countdown, testimonial-carousel, call-to-action): sin Elementor Pro activo se rompen.
- Páginas con **scripts incrustados** que conviene mover (MercadoPago `render.js` en 45787 y 27344, PayPal en 27344 y 41225, Google Analytics UA obsoleto en 5942 y 2375, PHP suelto que no se ejecuta en 30803).
- Barras laterales: el tema tiene `footer-sidebar` y 54 barras `cs-*` (Custom Sidebars). El encabezado no se revisó.

## Clon vs producción

**Plugins.** El clon tiene 29, todos también en producción: **no hay ningún plugin que el clon tenga y producción no**. Producción tiene los mismos 29 más 23 (los de la tabla).

**Contenido.**
- El clon **no es de 2024**: su registro tiene entradas desde el 4/12/2025 y contiene páginas modificadas hasta el **5/11/2026** (30829 «Términos y condiciones» y 65912 «Política de privacidad: uso de la API de YouTube») y «home 2026» (64008) modificada el 18/9/2026. La fecha 8/10/2024 de la cuenta no coincide con lo que contiene: el clon se rehizo o se sincronizó después, sin confirmar cuándo ni cómo (el registro del clon no tiene eventos de tipo `clone`).
- Entradas: 1388 publicadas en ambos. Páginas: **208 en el clon, 203 en producción**. Solo en el clon: 305, 574, 613, 868, 963 (todas viejas, 2013-2023) y 65912; solo en producción: 66014 (misma «Política de privacidad: uso de la API de YouTube», recreada con otro id). Las cinco viejas no existen hoy en producción, publicadas ni de otro estado.
- **Cambió en producción después del clon:** «home 2026» (64008), editada hoy 12/11 a las 11:19 (el clon tiene la del 18/9); «Ana María Díaz» (7018), sin el spam desde las 13:56; «Política de Privacidad» (27883) y «Términos y condiciones» (30829) del 5/11 en producción, que no coinciden con las horas del clon. El resto de las páginas de producción no se comparó contenido contra contenido.
- **El clon carece de** el tipo de contenido `frase` ni de las barras de Custom Sidebars y los widgets de Super Post: ahí las páginas de columnistas se ven con la barra por defecto. Esto es una **prueba gratis**: mirar en el clon una página de columnista (5613 `/columnistas/hugo-mujica/`) y una con `[super-post]` (7018) muestra qué se pierde sin Custom Sidebars y Super Post.
- Tablas sueltas en el clon de plugins ya sin usar (MEC, RevSlider, LayerSlider, MasterSlider, Ninja Forms, My Calendar, Toolset, WP Go Maps, VR-frases, Stream, Mailster, Yoast, Rank Math): vienen del clon original; no afectan nada.

## Orden sugerido de tandas (no se ejecutó nada)

Antes de cada tanda: avisar a Julián y no tocar mientras edita; verificar copia de Jetpack Backup reciente (la última automática fue el 11/11); desactivar (no desinstalar) primero, borrar después de 48 h sin problemas.

**Tanda 1: administración y desarrollo (sin efecto visible esperado).** Antispam Bee, Stream, Better Search Replace, Search & Replace Everything, Easy Theme and Plugin Upgrades, Theme Check, WordPress Importer, Loco Translate, LightStart (tras confirmar que está apagado), Enable jQuery Migrate Helper. Perfit WooCommerce en esta tanda **solo si** Perfit confirma que ninguna automatización depende de la tienda.
*Chequear después:* home 2026 (menú, carruseles y sliders se mueven; consola sin errores de jQuery); tienda (`/tienda`, agregar al carrito y llegar a pagar); contacto (enviar un mensaje de prueba); una página de columnista (5613); el buscador; comentarios de una entrada (que el spam siga filtrado por Akismet).

**Tanda 2: sin shortcode en contenido, pero con efecto posible.** Ultimate Addons for Elementor, WP Popups Lite, SSL Insecure Content Fixer, WP Go Maps, Youtube Live Stream Auto Embed, Taxonomy List Widget, Slide Anything. Antes: revisar a mano las 21 páginas de Elementor sin inspeccionar, la lista de popups de WP Popups y la consola por «mixed content» en 3 páginas viejas.
*Chequear después:* home, encabezado y pie en escritorio y celular; una página de retiro (57845), una con mapa (47937) y una con countdown (59627); botón de popup de 55970; buscador; tienda y contacto.

**Tanda 3: lo que hay que reemplazar primero.** Custom Sidebars + Super Post + Display Posts (+ WPUpper Share Buttons y VR-frases si se confirma lo del tipo `frase`). Orden: (a) armar las plantillas de Elementor Pro para las 54 barras (empezando por columnistas y «En vivo»); (b) reemplazar el listado de `/blog-2/` y los 3 `[super-post]` (7018, 5942, 2375); (c) probar en el clon, que no tiene estos plugins; (d) desactivar en producción fuera de horario.
*Chequear después:* las 4 páginas de columnistas (Fondevila, Mujica, Chamorro, Gawel) y sus listados; «Hermano David – Videos/Artículos/Audios»; los 14 «Temas – …»; `/oracion/`; `/blog-2/`; buscador; botones de compartir en una entrada.

## Pendientes y límites de este relevamiento
- Las entradas del blog (1388) no se leyeron una por una; solo se buscó por texto.
- Qué barra `cs-*` usa cada página no se puede ver con el conector.
- 21 páginas de Elementor quedaron clasificadas sin leer su contenido.
- Plantillas del tema y el encabezado de Born To Give no se revisaron (`wpcom-templates-list` vino vacía: es un tema clásico).
- Archivos de trabajo (listas por tanda, `todas.tsv`) en la carpeta de notas compartidas, `sitio-plugins-2026-11/`.

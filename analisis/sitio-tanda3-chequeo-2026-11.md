# Chequeo previo a la tanda 3 de plugins (viviragradecidos.org, 12/11/2026)

Solo lectura. Sitio de producción, blog 235490878. No se desactivó ni editó nada.

Método: conector de WordPress.com (tipos de contenido, búsqueda, widgets, contenido crudo con `context=edit`) y el HTML público de cada página leído desde el navegador integrado. Se barrieron las 203 páginas publicadas del sitemap (`wp-sitemap-posts-page-1.xml`, incluye las 21 sin leer y 40301) y una de cada seis entradas (232 de 1.388).

## Resumen

| Plugin | Veredicto |
|---|---|
| Ultimate Addons for Elementor (header-footer-elementor) | Se puede desactivar |
| WP Popups Lite | Se puede desactivar (con una salvedad: los popups guardados no se pudieron listar) |
| SSL Insecure Content Fixer | Se puede desactivar (la comprobación del HTML crudo es parcial) |
| WP Go Maps | Se puede desactivar |
| Youtube Live Stream Auto Embed | Se puede desactivar |
| Taxonomy List Widget | Se puede desactivar |
| Slide Anything | No todavía: la página 31205 lo usa (ver abajo) |

## 1. Ultimate Addons for Elementor — se puede desactivar

- Tipos de contenido (`wpcom-content-types-list`): no existe `elementor-hf`. Existen `elementor_library` (51 plantillas), `elementor_snippet` y `e-floating-buttons`. El pie de página es la plantilla `Elementor Pie de página #64907` (de `elementor_library`, no de UAE). Intentar listar `elementor-hf` devuelve «no está disponible».
- Barrido del HTML público de las 203 páginas: ninguna tiene clases `elementor-widget-hfe*`, `elementor-widget-uael*` ni elementos con clase `hfe-`/`uael-`. Ningún HTML carga archivos desde `/plugins/header-footer-elementor` ni `/plugins/ultimate-elementor`. Las 21 páginas sin leer más 40301 están dentro de ese barrido. Además se listaron los widgets de Elementor de 20 de ellas (club de lectura, retiros, temas, programa-contenido, etc.): solo aparecen widgets de Elementor Pro/núcleo (`animated-headline`, `n-accordion`, `gallery`, `image-gallery`, `theme-site-logo`) y `tpg-grid-layout` (The Post Grid). Ninguno es de UAE.
- Lo único que aparece con `hfe-` son dos scripts en línea, dentro de `jquery-js-after`, en 200 de 201 páginas: `.hfe-scroll-to-top-wrap` y `.hfe-reading-progress-bar`. Son la función «volver arriba» y la barra de lectura de HFE. En el DOM hay 0 elementos con esas clases, o sea que no se ven en pantalla. Al desactivar el plugin, esos scripts desaparecen.
- No comprobado: las 51 plantillas de `elementor_library` no se abrieron una por una. Las que se usan en pantalla (menú, pie) están dentro del HTML barrido. Una plantilla que hoy no se muestra en ninguna página podría tener un widget de UAE, sin efecto visible hoy.

## 2. WP Popups Lite — se puede desactivar

- `wpcom-content-items-list` con `wppopups`: el tipo no está disponible vía REST. Sí existe `wppopups-templates` (0 elementos, en cualquier estado).
- HTML público de las 203 páginas y 232 entradas: el plugin carga su JS (`wppopups-js`, `wppopups_vars`, `pid:"132"`) y un contenedor `<div class="wppopups-whole" style="display:none"></div>` vacío. Hay 0 apariciones de `spu-`, `wppopups-outer`, `wppopups-wrapper` ni `wppopups-popup`. No hay marcado de ningún popup en ninguna página barrida.
- Consola del navegador en `/oracion/`: sin mensajes.
- No comprobado: los popups propios (tipo `wppopups`) no se pueden listar por el conector. Que no salgan en pantalla en el HTML es la evidencia. Un popup con disparador por clic o por salida (exit-intent) no deja marcado hasta que se activa, aunque en este plugin el marcado de un popup activo sí se imprime en la página. Con 0 popups impresos en 435 páginas, el riesgo es bajo.

## 3. SSL Insecure Content Fixer — se puede desactivar

- Contenido crudo (`context=edit`) de las páginas 2375 (/oracion/), 5942 (/columnistas/sergio-bergman/), 7018 (/columnistas/ana-maria-diaz/) y de las entradas 807 (diciembre 2013) y 1414 (diciembre 2013): 0 recursos `http://`. Las imágenes y los iframes usan `https://viviragradecidos.org/...` y `https://www.youtube.com/...`. El Google Analytics de 2375 y 5942 usa `//www.google-analytics.com` (sin protocolo, no es contenido mixto).
- Búsqueda de texto completo de `http://viviragradecidos.org/wp-content/uploads`: 0 resultados.
- HTML renderizado de 203 páginas y 232 entradas: 0 `src="http://`. Hay 7 páginas con `href="http://..."` de este dominio (enlaces, no recursos): /terminos-y-condiciones/ (1), /actividades-semanales/ (3), /actividades-semanales-3-ok/ (1), /actividades-semanales-4-ok/ (1), /historia-noche-de-la-gratitud/ (3), /registrate-aqui/ (3) y /retiro-de-la-raiz-al-corazon/ (1). Son hacia `www.viviragradecidos.org` o `tienda.viviragradecidos.org`. Un `href` no genera aviso de contenido mixto.
- Consola del navegador en `/oracion/`: sin avisos «Mixed Content». Solo se miró en esa página.
- No comprobado: el HTML renderizado ya pasó por el plugin, así que el barrido no prueba por sí solo que no haya `http://` crudo. Por eso se miró el contenido crudo de 5 piezas, pero no de todas. El contenido crudo de las 232 entradas y de las páginas de Elementor no se revisó. La consola solo se miró en una página.

## 4. WP Go Maps — se puede desactivar

- `wpcom-mcp-content-search` con `wpgmza`: 0 resultados (páginas y entradas).
- HTML de las 203 páginas y 232 entradas: 0 apariciones de `wpgmza` ni `wp-google-maps`. Los widgets de Elementor listados en 20 páginas no incluyen ninguno de mapas.
- Limitación: la búsqueda de texto completo de WordPress puede no indexar corchetes de shortcode. Por eso el HTML renderizado es la prueba principal. Un shortcode sin registrar saldría escrito como texto en la página, y no apareció.
- No comprobado: las 1.156 entradas que no se barrieron.

## 5. Youtube Live Stream Auto Embed — se puede desactivar

- Búsquedas `youtube_live_stream` y `live-stream`: 0 resultados.
- `wpcom-widgets-list`: no hay widget suyo. Los tipos que aparecen son `custom_html`, `super-post`, `text`, `nav_menu`, `search`, `woocommerce_products`, `woocommerce_widget_cart`.
- El plugin solo agrega su hoja de estilos `youtube-live-style.css` (en 162 de las primeras 288 piezas revisadas). Con los patrones del contenedor del plugin el barrido de las 203 páginas dio 0, o sea que no hay marcado suyo en el HTML.
- No comprobado: las 1.156 entradas que no se barrieron.

## 6. Taxonomy List Widget — se puede desactivar

- `wpcom-widgets-list` completo (sidebar activas e `wp_inactive_widgets`): 0 widgets `taxonomy_list_widget`, `tlw` ni parecidos.
- HTML de páginas y entradas barridas: 0 apariciones de `taxonomy-list-widget` ni `taxonomy_list_widget`.

## 7. Slide Anything — NO se puede desactivar sin antes revisar la 31205

- `wpcom-mcp-content-search` con `slide-anything`: devuelve una sola página, la 31205, «Slide Anything Popup Preview» (`/slide-anything-popup-preview/`, publicada). Ninguna entrada.
- El contenido crudo de la 31205 es exactamente `[slide-anything id='31204']`. Ese shortcode necesita el plugin. El HTML público de esa página tiene 9 referencias a `slide-anything`/`sa_owl`.
- Es una página de vista previa que el propio plugin crea para probar un carrusel. No está en el menú ni la enlazan las páginas barridas. Eso no es una prueba de que nadie la use: los enlaces a ella no se buscaron.
- Qué falta decidir: si se desactiva el plugin, esa página mostrará el texto `[slide-anything id='31204']`. Se puede (a) pasarla a borrador o borrarla antes, o (b) aceptar el texto suelto. El post 31204 (el carrusel en sí) no se abrió.
- No comprobado: las 1.156 entradas que no se barrieron (la búsqueda de texto completo no las encontró, pero puede no indexar shortcodes).

## Qué no se pudo comprobar (resumen)

- Los popups propios de WP Popups (tipo `wppopups`, no expuesto por el conector).
- Las 51 plantillas de `elementor_library` no usadas hoy en pantalla.
- 1.156 de 1.388 entradas (se barrió 1 de cada 6) y el contenido crudo de casi todas las piezas.
- Mixed Content en consola: una sola página.
- Los barridos del HTML son del sitio en el momento del chequeo (12/11/2026, ya sin los 24 plugins borrados hoy).

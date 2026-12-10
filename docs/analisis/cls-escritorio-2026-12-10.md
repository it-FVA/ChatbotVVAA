# CLS de escritorio en viviragradecidos.org: diagnóstico (10/12/2026)

Encargo: entender por qué Search Console marca 704 URL «malas» en escritorio por CLS (0,38 a 0,52) cuando PageSpeed en laboratorio da 0,05. **No se tocó el sitio.** Solo lecturas (páginas públicas, sitemap, lista de plugins). Nada de esto está commiteado. Decide Franco.

## 1. Hoy

Search Console, informe Core Web Vitals del 10/12: 704 URL malas en escritorio, 0 en móvil.

| Grupo | URL | CLS de campo |
|---|---|---|
| `/morir-para-ser-yo/` (entradas del blog) | 671 | 0,44 |
| `/hno-david-steindl-rast/biografia/` | 27 | 0,38 |
| `/temas/gratitud/` | 6 | 0,52 |

PageSpeed en laboratorio da 0,05 en `/morir-para-ser-yo/`.

## 2. Pregunta

Qué elemento se mueve en una primera visita real y que el laboratorio (y el navegador de un editor, con todo en caché) no ve.

## 3. Respuesta corta

**No es Perfit, ni el banner de cookies, ni la barra de admin.** Hay dos causas, independientes entre sí, que se suman:

1. **CSS crítico de Jetpack Boost armado a mano para la portada y aplicado a todo el sitio.** Boost deja las hojas de estilo reales en carga diferida (`media="not all"` que se activa al terminar de bajar). Hasta entonces el navegador pinta la página con 27 KB de CSS que solo cubren la portada, el encabezado y el pie. Cuando llega el CSS completo, el contenido de cada página se reacomoda. Es lo que mueve la biografía (0,27), la página de gratitud (0,22 a 0,56) y «La Pausa de los Viernes» (1,0).
2. **Cambio de fuente con `font-display: swap`.** El texto se pinta en Arial y 0,5 a 1,2 s después se cambia a Open Sans (y Raleway). Open Sans es 4 % más ancha que Arial, así que cambian los cortes de línea de los bloques largos y todo lo de abajo se corre. En entradas con mucho texto en la pantalla inicial (por ejemplo `/fidelidad/`) aporta 0,20 por sí sola.

Lo que **no** pude reproducir en laboratorio: el 0,44 del grupo de 671 entradas. En una muestra de 86 entradas medidas en frío el p75 da 0,04 y el máximo 0,20 (sin contar una página que no es entrada). Ver «Lo que queda sin confirmar».

## 4. Cómo se midió

- **Herramienta:** Chrome estable de la PC de Franco, controlado por CDP con `puppeteer-core` (scripts en `docs/analisis/cls-escritorio-2026-12-10-scripts/`). Un contexto nuevo por corrida (sin caché, sin cookies, sin sesión de WordPress, sin barra de admin), `PerformanceObserver` de `layout-shift` inyectado antes de cargar la página, 15 s de espera y después scroll con la rueda del mouse.
- **Red simulada:** 4 Mbps y 60 ms (la llamo «casa»). Para comparar, 1,6 Mbps y 150 ms («4G lento») y 500 kbps y 400 ms («3G»). El CLS que se informa es la **ventana de sesión máxima** (la definición de Core Web Vitals).
- **Pantallas:** 1366×768 y 1920×1080 (también 1024, 1100, 1280, 1536 y 2560 de ancho en una entrada).
- **Navegador integrado de Claude, sin sesión de WordPress:** a 1366 y 1920, con caché caliente, dio CLS 0,0003 y 0 en `/morir-para-ser-yo/`, con y sin scroll, 20 s. Por eso no sirve para reproducir esto: el salto necesita un primer pintado antes de que llegue el CSS.
- **Dato clave de la prueba:** el salto depende de una carrera. Si Chrome pinta antes de que llegue el CSS completo (primer pintado a 250-600 ms) hay salto. Si el primer pintado espera (1,5-2,5 s) no lo hay. Por eso el CLS cambia de corrida en corrida (ej.: biografía 1920: 0,11 en una corrida y 0,38 en las otras cuatro). En el campo, cada visita cae de un lado o del otro.

## 5. Hipótesis descartadas, con evidencia

| Hipótesis | Resultado |
|---|---|
| Popup de Perfit | El HTML de las entradas y de la biografía **no tiene** ninguna referencia a Perfit (`optin.myperfit.com` no se pide). El script de Perfit está solo en un widget HTML de la portada (ya documentado el 9/12). |
| Banner de cookies | No existe en el DOM ni en el HTML. Los terceros que cargan son GTM (`GTM-5Q66WVW`), Google Analytics/Ads, Facebook, WordPress.com stats. Ninguno inserta elementos visibles. |
| Barra de admin | Probado sin sesión: sin `#wpadminbar`. |
| Imágenes sin alto | Las imágenes del contenido tienen `width` y `height`. Sin dimensiones solo están el logo del encabezado y el isotipo móvil: al ocultarlos y mostrarlos mueven 0,0035. |
| Logo del encabezado | 0,0035 en el peor caso. |
| Apagado del CSS crítico al terminar la carga | Boost lo apaga en el evento `load` (a los 3,7 s en laboratorio). Alternar prendido/apagado con el CSS completo ya cargado mueve 0. |
| Cambio de fuente en `/morir-para-ser-yo/` | Simulado con Arial y con Times: 0,0006 a 0,002. Esa entrada tiene poco texto en la pantalla inicial. |

## 6. Culpable 1: CSS crítico de Boost que no cubre el contenido

**Qué hay.** `<style id="jetpack-boost-critical-css">` de 27.814 caracteres, idéntico en las 40 entradas que se bajaron para compararlo (mismo hash). Todas las hojas (`hello-elementor`, `elementor-frontend`, `post-*.css`, widgets, `raleway.css`, fuente Open Sans) salen con `media="not all"` y un `onload` que las activa. En `docs/HANDOFF.md` (13/11, 10:40) consta que ese CSS crítico se generó **a mano, 5 archivos, para la página de inicio**, con la advertencia de regenerarlo al cambiar el CSS. Cubre los estilos de encabezado (`elementor-65119`), plantilla de entradas (`elementor-64907`) y el kit global. **No cubre** `elementor-post-374` (la biografía) ni los de las otras páginas.

**Qué se mueve y cuánto** (Chrome frío, red «casa», 5 corridas):

| Página | Pantalla | CLS (ventana máx.) | Elemento que salta |
|---|---|---|---|
| `/hno-david-steindl-rast/biografia/` | 1920×1080 | 0,27 (4 de 5 corridas) + 0,11 por fuente más tarde = 0,38 acumulado | `DIV.elementor-element-86be6e0` (el bloque de contenido): de 1920 px de ancho y y=127 a 1141 px de ancho y=146, porque el contenedor «boxed» aún no tiene su CSS |
| `/hno-david-steindl-rast/biografia/` | 1366×768 | 0,19 (1 de 2 corridas) | mismo bloque |
| `/temas/gratitud/` | 1366×768 | 0,22 a 0,61 | `elementor-element-7f84c22` (0,22) y la grilla de artículos `ARTICLE.elementor-post` (0,33 y 0,07): aparecen en y=427 con la grilla sin CSS |
| `/la-pausa-de-los-viernes/` (página) | 1920×1080 | 1,00 en 3 de 5 corridas | un `svg` de 1920×1080 (ícono de un widget sin su CSS) que desaparece al llegar el CSS |
| `/morir-para-ser-yo/` | 1366×768 y 1920×1080 | 0,03 a 0,05 | `DIV.page-content`, 3 px abajo |

Los 0,38 de la biografía y los 0,22 a 0,56 de gratitud coinciden con lo que muestra Search Console (0,38 y 0,52).

## 7. Culpable 2: cambio de fuente

Línea de tiempo medida en `/fidelidad/` (red «casa», una corrida, ms desde el pedido):

- 306 a 670: llegan las hojas de estilo (`display=swap` en la de Open Sans).
- 988: empieza la carga de fuentes.
- 1347: baja `raleway-….woff2`. 1410: baja `memvYaGs…-muw.woff2` (Open Sans latino, 400 y 600 comparten archivo).
- 1506: `fontsdone` (Open Sans 400/600, Raleway 300/400/600).
- **1578: salto de 0,1977.** Los bloques `H4` de 13 líneas (el sitio usa `H2`/`H4` como párrafo) cambian de corte de línea, y lo de abajo se mueve 24 px.

Midiendo con el texto real de la entrada, Open Sans 400 es 4,08 % más ancha que Arial. Las corridas de `/fidelidad/` dan 0,198 a 0,217 siempre, sin importar la red. Efecto de la fuente en otras páginas (misma lógica, mismo orden de magnitud): +0,11 en la biografía a 1920.

**Dónde está el `display=swap`:**
- Open Sans: snippet de Code Snippets «Hello Elementor: tipografía…» (`wp_enqueue_style('fva-open-sans', 'https://fonts.googleapis.com/css?family=Open+Sans:400,600&subset=latin&display=swap')`, texto del snippet en `docs/analisis/sitio-hello-elementor-2026-11.md`). WordPress.com lo reescribe a `fonts-api.wp.com`.
- Raleway: `uploads/elementor/google-fonts/css/raleway.css` (archivos locales de Elementor, 68 `@font-face` con `font-display: swap`).

## 8. Qué dio cada arreglo (probado en laboratorio, sin tocar el sitio)

Las variantes se probaron **reescribiendo la respuesta HTML/CSS dentro de Chrome** (intercepción de red), es decir, lo que pasaría con el cambio aplicado. Misma red «casa», 5 corridas por celda, páginas en frío.

| Variante | `/fidelidad/` 1366 | Biografía 1920 | Gratitud 1366 | Pausa 1920 | Morir 1366 |
|---|---|---|---|---|---|
| Hoy | 0,198 a 0,217 | 0,27 a 0,28 | 0,22 a 0,61 | 1,00 | 0,046 |
| **F**: Open Sans y Raleway en `display=optional` | 0,0003 (Open Sans solo); 0 a 0,01 (con Raleway) | 0 a 0,27 (el salto del CSS sigue; 1 de 5 corridas cayó del lado bueno) | no medida | no medida | no medida |
| **I**: CSS de Boost bloqueante (sin diferido) | no medida | 0,109 (queda el de fuente) | no medida | no medida | no medida |
| **H**: I + F | 0 | 0 a 0,007 | 0 | 0 | 0 |
| Fuente: precarga del archivo de Open Sans (sin `optional`) | 0,198 a 0,217 (no cambia nada: llega igual después del primer pintado) | | | | |
| Fuente: fallback Arial con `size-adjust: 104,1 %` | 0,232 (**peor**: los cortes de línea igual no coinciden) | | | | |
| Fuente: `optional` + precarga | 0 a 0,198 (a veces llega justo y cambia) | | | | |

**Muestra de 86 entradas** (cada 16.ª del sitemap, 1366×768, red «casa», scroll completo), CLS por URL:

| | p50 | p75 | p90 | máx. | URL > 0,1 |
|---|---|---|---|---|---|
| Hoy | 0,018 | 0,038 | 0,058 | 1,007 (`/la-pausa-de-los-viernes/`, que es una página) | 4 |
| F (fuentes `optional`) | 0,014 | 0,038 | 0,052 | 1,018 | 3 |
| H (CSS bloqueante + fuentes `optional`) | 0 | 0 | 0 | 0,007 | 0 |

**Costo de H:** el primer pintado se atrasa porque deja de pintar con el CSS crítico. FCP mediano (laboratorio, red «casa», frío), hoy → con H: gratitud 0,48 → 1,16 s; morir 0,54 → 1,11 s; pausa 0,53 → 1,20 s; fidelidad 0,29 → 0,91 s; biografía 0,24 → 1,00 s. Es una aproximación sin servidor de WordPress.com real detrás del cuello de botella (el TTFB del sitio en MISS es 2,7 a 3,4 s según `HANDOFF.md`, así que el atraso relativo en producción puede ser menor).

## 9. Arreglo mínimo propuesto (sin aplicar)

### A. Fuentes: `font-display: optional` (cambia dos textos)

1. En el snippet de Code Snippets de la tipografía de Open Sans, cambiar `display=swap` por `display=optional` en la URL de la fuente.
2. Raleway: poner la carga de fuentes de Google de Elementor en «Opcional» (ajuste de Elementor para `font-display`, **supuesto**: no verifiqué dónde queda en la versión 4.4.3, se verifica en el panel antes de tocar) y limpiar caché de Elementor para que regenere `raleway.css`.

- **Efecto esperado:** quita el aporte del cambio de fuente (0,11 a 0,20 en las páginas de mucho texto). Medido sobre `/fidelidad/`: de 0,198 a 0,0003.
- **Riesgo:** en la **primera** visita (fuente sin caché) el texto queda en Arial. Las visitas siguientes ya usan Open Sans. Cambio visible, sutil: Arial es 4 % más angosta. No rompe nada.
- **Rollback:** volver a `swap` en el snippet (un clic de desactivar/editar) y regenerar CSS de Elementor.
- **No resuelve** el salto del CSS (biografía, gratitud, pausa).

### B. CSS de Boost: tres alternativas, con lo medido

| Alternativa | Qué hace | A favor | En contra |
|---|---|---|---|
| B1. Apagar el módulo CSS crítico de Jetpack Boost (Jetpack → Boost) | Las hojas pasan a ser bloqueantes, no hay pintado intermedio | Medido: CLS 0 en las cinco páginas probadas y 0 a 0,007 en las 86 entradas (junto con A). Un solo interruptor | FCP más lento: 0,3 a 0,5 s pasan a 0,9 a 1,2 s en laboratorio (red «casa»). Afecta también a la portada, que hoy se midió con 86/100 en móvil (13/11) con ese módulo |
| B2. Regenerar el CSS crítico desde Jetpack → Boost | Boost genera uno por tipo de contenido si el generador automático corre | Mantiene el pintado temprano | **No medido.** El CSS crítico actual se armó a mano; hay que ver si el generador automático lo tolera y si cubre `elementor-post-N.css` de cada página. Si no cubre el contenido de cada página, el salto sigue |
| B3. Dejar como está | | Cero riesgo para la portada y su puntaje | Las páginas mantienen CLS 0,2 a 1,0 en frío |

- **Rollback de B1:** volver a encender el módulo (la copia del CSS crítico actual queda en Boost, hay que confirmarlo antes de apagar; si Boost lo borra, se regenera desde el panel o se reconstruye con el mismo estilo del HANDOFF del 13/11).
- Después de cualquiera de las dos: limpiar caché (Elementor y la de WordPress.com) y medir de nuevo con los mismos scripts.

### C. Qué no hace falta tocar

Perfit, cookies, imágenes, logo, popups, barra de admin: sin aporte medible.

## 10. Lo que queda sin confirmar

1. **El 0,44 del grupo de 671 entradas no se reproduce.** En laboratorio las entradas dan 0,02 a 0,20 en 1024 a 2560 de ancho y de 500 kbps a 4 Mbps; el máximo es `/fidelidad/` con 0,20. PageSpeed (0,05) coincide con lo que mido en `/morir-para-ser-yo/`. Hipótesis posibles, **ninguna probada**: (a) el grupo mezcla entradas con páginas de Elementor que sí saltan como la biografía; (b) condiciones de campo que no reproduzco (extensiones, tipografías del sistema, resolución o zoom, caché a medias de visitas repetidas, red con más latencia); (c) el agrupamiento de CrUX junta más de lo que parece.
2. Para cerrarlo hace falta la lista de **URL de ejemplo** que da Search Console dentro del grupo `/morir-para-ser-yo/` (Core Web Vitals → Escritorio → Problema de CLS → Ejemplos). Con esa lista se miden las 5 peores con los mismos scripts.
3. Medición de campo posterior: CrUX tarda 28 días en reflejar un arreglo. La validación en Search Console («Validar corrección») se hace después de aplicar.

## 11. Evidencia

- Scripts (reproducibles): `docs/analisis/cls-escritorio-2026-12-10-scripts/` (`cls.mjs` una URL con N corridas; `cls-variantes.mjs` con las variantes A a I; `cls-muestra-entradas.mjs` la muestra de 86 entradas). Los JSON crudos quedaron en el scratchpad de la sesión (borrables).
- Lo que se leyó del sitio: HTML de 40 entradas y 3 páginas, sitemap, `wpcom-plugin-list` (Jetpack Boost 4.10.0 activo entre 16 plugins), CSS crítico en línea.
- Cambios hechos en el sitio: **ninguno**.

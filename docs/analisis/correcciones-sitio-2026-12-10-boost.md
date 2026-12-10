# Correcciones al sitio viviragradecidos.org: CSS crítico de Jetpack Boost, B2 «regenerar» (10/12/2026)

Origen: diagnóstico `cls-escritorio-2026-12-10.md` (arreglo B). Franco pidió probar primero B2 (regenerar). **Lo único que cambió en el sitio por esta parte fue el clic en «Regenerar» en Jetpack → Boost** (lo dio la sesión coordinadora desde el Chrome de Franco). Ningún módulo de Boost se apagó ni se prendió. B1 (apagar el módulo) **no se aplicó**: queda para decisión de Franco.

## 1. Estado antes

Ver `correcciones-sitio-2026-12-10-boost/estado-antes.md` (módulos, puntajes del panel, y las tres copias tal cual del CSS crítico).

## 2. Qué cambió al regenerar

Boost sigue sirviendo **tres** CSS críticos (portada, entradas, páginas). Copias nuevas en `correcciones-sitio-2026-12-10-boost/critical-css-despues*.css`.

| Tipo | Antes | Después | Qué cambió |
|---|---|---|---|
| Entradas (`/fidelidad/`, `/morir-para-ser-yo/`) | 27.814 car. · md5 484b171b… | 27.818 · c8479490… | Una sola declaración reordenada (`word-wrap` → `overflow-wrap`). Es el mismo CSS |
| Páginas (gratitud, biografía, La Pausa) | 61.656 · 46be77bc… | 61.660 · c4736558… | Lo mismo: una declaración reordenada. Es el mismo CSS |
| Portada | 33.305 · 21d09ded… | 43.968 · 125842ab… | +10 KB. Cambia el orden y se agregan reglas |

Conclusión sobre lo generado: regenerar **no cambió** el CSS de entradas ni de páginas (4 caracteres de diferencia por un reordenamiento). Solo cambió el de la portada. El panel lo llama «5 archivos» (así dijo antes y después).

Se vació la caché de Elementor (MCP) y la de borde de WordPress.com (purga por MCP, `blog_id` 235490878) antes de medir, y se confirmó con curl sin caché que el HTML ya traía el CSS nuevo.

## 3. Medición después (Chrome en frío, red 4 Mbps/60 ms, 5 corridas por URL)

Las fuentes ya estaban en `optional` (parte A). CLS por corrida:

| Página | 1366×768 | 1920×1080 |
|---|---|---|
| `/temas/gratitud/` | 0,242 · 0,556 · 0,223 · 0,223 · 0,223 | 0,002 · 0,615 · 0,622 · 0,768 · 0,622 |
| `/hno-david-steindl-rast/biografia/` | 0,072 · 0,231 · 0,210 · 0,191 · 0,210 | 0 · 0,271 · 0,271 · 0,271 · 0,271 |
| `/la-pausa-de-los-viernes/` | 1,0 · 1,018 · 1,0 · 1,0 · 1,0 | 0 · 1,355 · 1,348 · 1,348 · 1,355 |
| `/fidelidad/` | 0,019 · 0 · 0 · 0,019 · 0 | 0 · 0,002 · 0,002 · 0 · 0 |
| `/morir-para-ser-yo/` | 0,046 en las 5 | 0 · 0,025 · 0,025 · 0,025 · 0,025 |

Para comparar con lo medido antes de tocar nada (misma red): gratitud 1366 daba 0,22 a 0,61; biografía 1920 daba 0,27 (+0,109 de fuente) en 4 de 5 corridas; La Pausa 1920 daba 1,0 en 3 de 5; `/fidelidad/` daba 0,198 a 0,217 (lo arregló la parte A); `/morir-para-ser-yo/` 1366 daba 0,046.

Lectura:
- **B2 no corrige gratitud, biografía ni La Pausa.** Siguen con saltos de 0,2 a 1,35, igual que antes (no mejora, tampoco empeora).
- Lo que se ve en `/fidelidad/` (de 0,2 a casi 0) es de la parte A (fuentes), no de B2.
- La primera corrida de cada tanda a 1920 da 0 o casi 0 en todas las páginas. No lo investigué: puede ser que la primera carga del tanda pinte más tarde (el mismo efecto de carrera de la sección 6 del diagnóstico). Se cuentan igual las otras cuatro.
- Se midieron 5 URL. No se midieron las dos entradas extra que pedía la orden más allá de `/fidelidad/` y `/morir-para-ser-yo/`.

## 4. PageSpeed de la portada en móvil

**No se pudo medir.** La API pública de PageSpeed contestó 429 (cuota diaria sin clave agotada) tres veces. El panel de Boost marca móvil 66 (escritorio 93) antes de regenerar; ese número es el de base. Para comparar hace falta una clave de la API de PageSpeed o apretar «Ejecutar prueba de velocidad» en el panel de Boost después de cada cambio.

Referencia de laboratorio ya medida (sección 8 del diagnóstico): apagar el CSS crítico y dejar el CSS bloqueante lleva el primer pintado de unos 0,3-0,5 s a unos 1 s, en laboratorio. No se midió la puntuación de PageSpeed de la portada en móvil con eso.

## 5. Qué quedó aplicado al final

- Regeneración de Boost: aplicada (solo cambió el CSS de la portada).
- Módulo de CSS crítico: **sigue activo**. B1 sin aplicar.

## 6. Rollback

- **Volver al CSS crítico de antes:** no hay forma segura de pegar a mano un CSS crítico en Boost: Boost lo guarda en su propia opción/archivos y lo vuelve a servir desde ahí. La vía de vuelta es regenerar otra vez (da el mismo resultado que el actual para entradas y páginas, y el de la portada puede variar un poco). Las copias de `critical-css-antes*.css` sirven de referencia para comparar, y para el caso de que Boost los borre, como material para reconstruirlo (por ejemplo, un snippet con `<style>` en `wp_head`, con OK de Franco, **no probado**).
- La portada: el cambio de +10 KB solo afecta a la portada. Si se nota algo en la portada, regenerar de nuevo, o apagar el módulo (que también quita el CSS de las demás).

## 7. Decisión que queda

El módulo de CSS crítico es el que causa el salto en gratitud, biografía y La Pausa. B2 no lo corrige porque Boost genera el mismo CSS para todas las páginas (y las páginas de Elementor llevan estilos propios que quedan afuera). Queda **B1: apagar el módulo**. Con el CSS bloqueante y las fuentes en `optional`, el CLS dio 0 a 0,007 en 5 páginas y en las 86 entradas de la muestra, a cambio de un primer pintado más lento. Antes de dejarlo hay que medir la portada en móvil (hoy 66 en el panel; la regla de la orden era no dejarlo si cae por debajo de 70, y ya está por debajo). **No lo apagué.**

---

# B1: módulo «Optimizar la carga de CSS crítico» apagado (10/12/2026, ~13:05)

## 8. Qué se hizo

- La sesión coordinadora apagó el módulo en Jetpack → Boost desde el Chrome de Franco (~13:05), con su aprobación. Se vaciaron la caché de Elementor y la de borde de WordPress.com. Los otros módulos de Boost quedaron como estaban.
- Verificado con curl sin caché: portada, `/temas/gratitud/`, la biografía, La Pausa de los Viernes y `/fidelidad/` dan 200 y **ya no traen** el `<style id="jetpack-boost-critical-css">`. (Yo lo comprobé de nuevo antes de medir en portada, `/fidelidad/` y gratitud: 200 y 0 apariciones.)
- No se borró contenido ni apareció ningún 404.

## 9. Medición con B1 (Chrome en frío, red 4 Mbps/60 ms, 5 corridas por URL, fuentes ya en `optional`)

CLS por corrida y FCP (primer contenido pintado, en ms). Comparación con B2 (módulo prendido, CSS regenerado, sección 3) medida con el mismo script el mismo día. «Mediana FCP» incluye la primera corrida de cada tanda, que siempre es la más lenta (1 a 2,6 s: arranque en frío del servidor, igual en B2 y en B1).

| Página | Pantalla | CLS B2 (máx.) | CLS B1 | FCP B2 (mediana) | FCP B1 (mediana) |
|---|---|---|---|---|---|
| `/temas/gratitud/` | 1366 | 0,556 | **0** (5 corridas) | 460 | 940 |
| | 1920 | 0,768 | **0,002** | 360 | 892 |
| Biografía | 1366 | 0,231 | **0** | 328 | 724 |
| | 1920 | 0,271 | **0** | 372 | 816 |
| La Pausa de los Viernes | 1366 | 1,018 | **0** | 316 | 872 |
| | 1920 | 1,355 | **0** | 288 | 868 |
| `/fidelidad/` | 1366 | 0,019 | **0** | 336 | 1128 |
| | 1920 | 0,002 | **0** | 328 | 1048 |
| `/morir-para-ser-yo/` | 1366 | 0,046 | **0** | 344 | 948 |
| | 1920 | 0,025 | **0** | 504 | 1024 |
| Portada | 1366 | no medida | **0** | no medida | 1052 |
| | 1920 | no medida | **0** | no medida | 828 |
| | 390 (celular) | no medida | **0** | no medida | 828 |

Lectura:
- **El CLS de escritorio pasa de 0,2 a 1,35 a 0** (0,002 en un caso) en las cinco páginas, y la portada da 0 en escritorio y celular. Era el CSS crítico: confirmado.
- **Costo:** el primer contenido tarda en mediana entre 0,5 y 0,8 s más (de unos 0,3-0,5 s a unos 0,7-1,1 s, en laboratorio con red simulada). La carga completa no se midió acá.
- El `390×844` de la portada es el tamaño de pantalla de un celular, sin limitación de CPU: no equivale a la prueba móvil de PageSpeed.

## 10. Puntajes del panel de Boost (pasados por la sesión coordinadora)

| Momento | Ordenador | Móvil |
|---|---|---|
| Módulo prendido, esta mañana (antes de regenerar) | 93 | 66 |
| Módulo prendido, justo antes de apagar (después de regenerar) | 79 | 68 |
| Módulo apagado, primera corrida (en frío, cachés recién purgadas) | 74 | 60 |
| Módulo apagado, segunda corrida (portada calentada con curl) | 93 | 65 |

Boost estima +14 puntos en móvil si se vuelve a prender el CSS crítico. La regla de Franco era no dejar B1 si la portada en móvil bajaba de 70 en la prueba de Boost. Dio 65 con el módulo apagado, pero ya estaba en 66 a 68 antes de tocar nada.

## 11. Decisión

**Franco decidió dejar el módulo apagado** (10/12 ~13:20), aunque móvil dio 65 y la regla decía 70: la portada ya estaba en 66/68 antes y la diferencia es ruido de Boost.

## 12. Search Console

La sesión coordinadora apretó **«Validar corrección»** en Search Console → Core Web Vitals → Ordenador → «Problema con CLS: más de 0,25»: fecha de inicio **10/12/2026**, tarda hasta 28 días.

## 13. Vuelta atrás de B1

Prender el módulo «Optimizar la carga de CSS crítico» en Jetpack → Boost y apretar **Regenerar** (unos 5 minutos). Después vaciar la caché de Elementor y purgar la de borde de WordPress.com. Con eso vuelven los tres CSS críticos (portada, entradas, páginas) y el salto de CLS de gratitud, biografía y La Pausa. Las copias `critical-css-antes*.css` y `critical-css-despues*.css` son referencia, no se pegan a mano.

## 14. Qué queda

- Esperar el resultado de la validación (hasta 28 días, hasta el 7/1/2027).
- Mirar el puntaje móvil de la portada en la prueba de Boost durante unos días (65 a 68, con ruido).
- El grupo de las 671 entradas con 0,44 de campo sigue sin reproducirse en laboratorio (sección 10 del diagnóstico). Con CSS bloqueante el CLS de laboratorio da 0 en las páginas probadas; si Search Console sigue marcando ese grupo tras los 28 días, hace falta la lista de URL de ejemplo.

---

# C: CLS bajando por la página, para buscar saltos tardíos en `/morir-para-ser-yo/` (10/12/2026, tarde)

Pedido de Franco (por la sesión coordinadora): el grupo de 671 entradas de Search Console no tiene datos propios y hereda el 0,44 de campo de `/morir-para-ser-yo/`, que en laboratorio daba 0,05 antes y 0 ahora. Hipótesis: saltos tardíos al bajar (entradas relacionadas, comentarios, aviso de Perfit, videos incrustados, imágenes perezosas sin alto). **No se cambió nada en el sitio.**

## 15. Método

Script nuevo `docs/analisis/cls-escritorio-2026-12-10-scripts/cls-scroll.mjs`: Chrome en frío (contexto limpio, sin caché), red 4 Mbps/60 ms, carga, 5 s de asiento, y después baja de a 0,85 pantallas con pausas de 1 a 1,8 s hasta el pie (varias pasadas hasta que el alto de la página deja de cambiar), más 3 s de pausa al pie. Registra cada `layout-shift` con valor, momento, posición del scroll, alto del documento y los elementos (`sources`: nodo, rectángulo anterior y actual), separando «carga» de «scroll». Modo `mouse`: además, en cada pantalla mueve el cursor por vínculos, imágenes y botones visibles (hovers).

Páginas: `/morir-para-ser-yo/`, `/fidelidad/` (control) y `/una-revolucion-de-autoridad/` (otra entrada de las 86 de la muestra). 1366×768 y 1920×1080, 5 corridas cada una, más 2 corridas con el cursor por tamaño. Total 36 corridas. Estado del sitio al medir: módulo de CSS crítico apagado y fuentes en `optional` (B1 y A aplicados).

## 16. Resultado

**Cero saltos de diseño en las 36 corridas**, ni en la carga ni al bajar ni con el cursor:

| Página | 1366 (5 corridas) | 1920 (5 corridas) | Con cursor 1366 / 1920 (2 + 2) | Alto de la página en todas las corridas |
|---|---|---|---|---|
| `/morir-para-ser-yo/` | CLS 0 en las 5 | CLS 0 en las 5 | 0 / 0 | 3.973 px, sin cambio |
| `/fidelidad/` | 0 | 0 | 0 / 0 | 3.762 px, sin cambio |
| `/una-revolucion-de-autoridad/` | 0 | 0 | 0 / 0 | 3.466 px, sin cambio |

Como no hubo ningún salto, no hay elementos que nombrar. El alto del documento no cambió en ningún momento de la bajada: no se agrega contenido tarde (ni entradas relacionadas, ni comentarios, ni videos, ni imágenes que crezcan). En el HTML de `/morir-para-ser-yo/` hay solo dos `loading="lazy"`, un bloque de comentarios y ningún `<iframe>` visible (solo el de Google Tag Manager, oculto, de 0×0).

## 17. Lo que ya se sabía del estado anterior (módulo prendido)

La medición del B2 (sección 3), hecha con el script `cls.mjs` que también baja hasta el pie (pasos de 250 px cada 200 ms), mostró para `/morir-para-ser-yo/` un único salto de 0,046 (1366) o 0,025 (1920) en la **carga** (a los 0,36 a 0,77 s, elemento `DIV.page-content`), y ninguno después. Con esa prueba no apareció tampoco ningún salto tardío en el estado anterior.

## 18. Conclusión

- **La hipótesis de saltos tardíos por la bajada no se sostiene** en el laboratorio: ni antes ni ahora aparece ninguno en esta entrada ni en las dos de control.
- El 0,44 de campo de esa entrada **sigue sin explicación**. Lo que el laboratorio no reproduce y que podría explicarlo (sin probar): dispositivos más lentos y redes peores que las simuladas; anchos de ventana distintos de 1366 y 1920 (con el módulo prendido, `/morir-para-ser-yo/` daba 0,09 a 1024 y 0,05 a 1100 en la medición del diagnóstico); lo que inyecta Google Tag Manager o los anuncios en usuarios reales (en el laboratorio solo se vio la carga de GTM, GA, Ads y Facebook, sin elementos visibles); cachés parcialmente vacías.
- Otra posibilidad es que el dato de campo sea de antes de que se arreglaran las dos causas ya medidas (fuentes y CSS crítico de Boost, que sí dan saltos de 0,2 a 1,35 en otras páginas) y se vaya a ver recién cuando se renueve la ventana de 28 días de Search Console.
- Para cerrarlo hace falta un dato de campo por URL: la API de CrUX (necesita clave) o, en Search Console, la lista de URL de ejemplo del grupo. Con las URL con datos propios se mide con los mismos scripts.

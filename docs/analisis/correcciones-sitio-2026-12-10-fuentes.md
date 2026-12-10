# Correcciones al sitio viviragradecidos.org: fuentes en `font-display: optional` (10/12/2026, ~11:59)

Origen: diagnóstico `cls-escritorio-2026-12-10.md` (arreglo A, sección 9). Autorizó Franco el 10/12/2026 («aplicá las fuentes en optional»). El CSS crítico de Jetpack Boost (arreglo B) **no se tocó**: sigue pendiente de decisión.

## 1. Qué se cambió (2 ajustes, nada más)

1. **Snippet 9 de Code Snippets** («Hello Elementor: tipografía y ancho como Born To Give», activo, global): en la URL de la fuente de Open Sans, `display=swap` pasó a `display=optional`. Es el único cambio: el código pasó de 2365 a 2369 caracteres, sin otra diferencia. Hecho por REST (`PUT /wp-json/code-snippets/v1/snippets/9`) desde la sesión de wp-admin de Franco, modificado 2026-12-10 14:59:56 UTC.
2. **Elementor → Ajustes → Avanzado → «Visualización de la fuente»** (`elementor_font_display`): de «Intercambio» (`swap`) a «Opcional» (`optional`). Guardado con el botón «Guardar cambios». Esto alcanza a Raleway y a toda fuente de Google que cargue Elementor.
3. Se vació la caché de Elementor (MCP `elementor-clear-cache`, «todo»).

## 2. Verificación en el sitio publicado

- Las cuatro hojas de fuentes de `/fidelidad/` (dos de Open Sans con 20 `@font-face` y dos de Raleway con 90) salen ahora de `fonts-api.wp.com` con `display=optional`.
- Chrome en frío, 1366×768, red 4 Mbps/60 ms, 4 corridas por URL, después del cambio:

| URL | CLS antes | CLS después |
|---|---|---|
| `/fidelidad/` | 0,198 a 0,217 (siempre) | 0; 0; 0,019; 0 |
| `/temas/gratitud/` | 0,22 a 0,61 | 0; 0,223; 0,223; 0,242 (sin cambio: es el CSS crítico de Boost) |
| `/hno-david-steindl-rast/biografia/` | 0,19 a 0,21 a 1366 | 0; 0,191; 0,212; 0,191 (sin cambio: es el CSS crítico de Boost) |

Lo que arreglan las fuentes es lo de `/fidelidad/` (y la parte de fuente de las demás). Lo que queda en gratitud y biografía es el otro culpable.

## 3. Efecto visible

En la **primera** visita (fuentes sin caché), el texto se queda en Arial en esa página; en las siguientes ya sale Open Sans. Arial es 4 % más angosta. No se pierde contenido.

## 4. Para volver atrás

- Snippet 9: Fragmentos de código → editar el 9 → cambiar `display=optional` por `display=swap` en la línea de `wp_enqueue_style( 'fva-open-sans', …)`. Copia del código anterior en el almacenamiento local del Chrome de Franco, clave `bk_snippet9_20261210`, y en el historial de revisiones del snippet.
- Elementor: Ajustes → Avanzado → «Visualización de la fuente» → «Intercambio», guardar, y vaciar archivos y datos.

## 5. Falta

- Medir de nuevo en Search Console dentro de 28 días (informe de Core Web Vitals, escritorio).
- Decisión sobre Jetpack Boost (B1, B2 o B3 del diagnóstico) para lo de biografía, gratitud y La Pausa de los Viernes.
- Si la caché del servidor de WordPress.com guarda copias de las páginas, la primera visita a cada URL puede mostrar todavía el CSS anterior un rato.

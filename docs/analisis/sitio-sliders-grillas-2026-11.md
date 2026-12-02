# Sliders y grillas del sitio: lo que no se pudo ver (12/11/2026)

Datos en `sitio-sliders-grillas-2026-11.json`, leídos del HTML público de viviragradecidos.org. No se editó nada.

## Resumen
- Sliders: 21 ids. 20 relevados, todos de una sola slide (banner con fondo y título, sin links). Los dos con más elementos son el 184 y el 193 (logo o imagen superpuesta y tres textos). El 132 (página 38852) no se renderiza.
- Grillas por shortcode: 19 layouts. 16 relevados con categoría y estilo. Sin resultados hoy: 30001 y 30047 («No post found»). Sin render: 40296 (página 38852).
- Widgets de Elementor: 14 de /temas/ y 7 con entradas fijas. 63206 (Gratitud) ya es un widget Posts de Elementor, 4 columnas, 12 por página, «Cargar más». 3 de /temas/ muestran 12 entradas con tpg-grid-layout. 10 de /temas/ muestran «No se han encontrado entradas.».

## Lo que no pude ver
- **Configuración real de los layouts de The Post Grid.** El tipo no aparece en `wpcom-content-types-list` y la REST pública no lo expone. Columnas, cantidad y campos salen del HTML. Las categorías se dedujeron de las entradas mostradas (intersección de categorías vía API), no de la configuración.
- **Categoría ambigua en 30044 y 29997.** Todas las entradas mostradas tienen además la categoría 385 Inspiración. Se asumió 31 y 89 por el título de la página. Para 30044 puede ser 31 y 385 juntas.
- **Páginas /temas-1/…** hoy responden bajo `/temas-1__trashed/…` (la página padre está en la papelera). Se leyeron por `?page_id=`. La URL `/temas-1/vida-en-plenitud` sin barra final devuelve una imagen.
- **Páginas 38852.** No muestra slider 132, ni grilla 40296, ni shortcodes en texto. Revisar en el editor si hay algo oculto.
- **10 páginas de /temas/** (naturaleza, detenernos, pertenencia, paz, misterio, felicidad, atención plena, cuerpo-mente, compasión, cuidado): el widget sale vacío, la categoría no se ve. Las categorías 120, 412, 439, 441, 433, 431, 435, 436, 437 y 440 que da el informe de decisión no se pudieron confirmar desde la web.
- **Las 7 páginas de entradas fijas:** el HTML no devolvió las tarjetas en la lectura final, así que están solo los títulos de las dos primeras entradas de cada grilla (de una lectura anterior), sin links. Los ids de las entradas están en el informe de decisión.
- **Paginación de las grillas layout2:** el HTML muestra la numeración ajax truncada (`1 2 3 4 5 › »`), no el total real. En 29980, 29992, 29997, 30028, 30055, 30170, 30173, 30189 y 53368 se ve el total completo.
- **Ejemplos:** solo 3 por grilla, no las 12 de cada página.
- **Estilo de la tarjeta tpg-grid-layout:** 3 columnas en escritorio (`rt-col-md-4`), no 4 como dice el informe de decisión. El widget Posts ya armado en 63206 sí tiene 4.

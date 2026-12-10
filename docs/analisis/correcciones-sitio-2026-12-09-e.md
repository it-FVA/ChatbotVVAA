# Correcciones del sitio, 9/12/2026 (e): URLs del menú con redirección 301

Fuente: auditoría SEO/GEO del 9/12, sección 2.7. Ítems de menú revisados: 54 en 8 menús (los con URL propia se probaron con curl). Corregidos: 3.

| Menú | Ítem (ID) | URL antes | URL después | Código antes | Código después |
|---|---|---|---|---|---|
| Menu Footer | Política de Privacidad (61842) | https://viviragradecidos.org/politica-de-privacidad | https://viviragradecidos.org/politica-de-privacidad/ | 301 | 200 |
| Main Menu | Club de Lectura (63797) | https://viviragradecidos.org/club-de-lectura | https://viviragradecidos.org/club-de-lectura/ | 301 | 200 |
| Main Menu | Retiros (63802) | https://viviragradecidos.org/retiros | https://viviragradecidos.org/retiros/ | 301 | 200 |

## No tocado
- Los 7 enlaces `/libros/<slug>/` y `/mes-de-la-gratitud` de la auditoría no están en ningún menú clásico (ya están corregidos o vienen de otro lugar: contenido de páginas, menú de bloques o caché del rastreo). Ni la portada publicada los muestra.
- Ítems tipo «page» (apuntan por ID): no se tocaron, todos dan 200.
- `#contacto` (ancla, menú Mes de la gratitud) y enlaces a tienda.viviragradecidos.org: sin cambio, 200.
- No se borró ni reordenó ningún ítem.

## Pie de página (plantilla Elementor 64907), hecho el 9/12 a la noche por la API

Los enlaces que la auditoría atribuía al «menú» estaban en el contenido: el de `mes-de-la-gratitud` sin barra en el pie (widget `6daa161`) y los 7 de `/libros/<slug>/` en el cuerpo de la página de libros (43852) y 2 en la biografía (374), que corrige el agente de esas páginas.

| Elemento | Antes | Después |
|---|---|---|
| `6daa161` texto «Mes de la Gratitud» | `https://viviragradecidos.org/mes-de-la-gratitud` (301) | `.../mes-de-la-gratitud/` (200) |
| `baf954f` ícono de YouTube | apuntaba a Instagram (`instagram.com/vivir.agradecidos/`) | `https://www.youtube.com/@viviragradecidos` |
| `4d85b32` ícono de Spotify | apunta a Instagram | **sin cambio**: no hay URL de Spotify conocida en el sitio; falta el link del podcast Ecos |

Escrito con `wpcom-content-items-update` (post_type `elementor_library`, meta `_elementor_data`), caché de Elementor limpiada, verificado en /quienes-somos/ publicada. Pendiente de contenido: el encabezado «julio 2026» del bloque «Menú Mes» del pie está vencido.

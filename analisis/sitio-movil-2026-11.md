# Auditoría móvil de viviragradecidos.org (16/11/2026)

Método: iframe de 390 px de ancho en Chrome, 42 páginas, medición por script (404, desborde, menú, h1, texto chico, botones, imágenes, elementos fijos). Las capturas de pantalla fallaron por tiempo de espera del navegador (salvo dos de la primera tanda, en las que solo se veía la home y su zócalo), así que el chequeo visual del hero y del contraste NO se hizo. Lo visual queda como pendiente.

Nota sobre el texto chico: en todas las páginas aparece 1 elemento falso positivo, el ítem «Cien años de Br. David» del menú desplegable cerrado (13 px, alto 0). Está descontado de los números de abajo.

## Tabla

| Ruta | Veredicto | Motivo |
|---|---|---|
| / | revisar | Menú abre. 6 textos de 12 px en secciones (eventos y encuentro por Zoom). Sin desborde |
| /quienes-somos/ | OK | Sin hallazgos |
| /hno-david-steindl-rast/ | OK | Sin hallazgos |
| /cien-anios-de-br-david/ | OK | Imágenes «fuera» son slides de un carrusel Swiper (esperable) |
| /hno-david-steindl-rast/biografia/ | OK | Sin hallazgos |
| /hno-david-steindl-rast/articulos-hermano-david/ | OK | Sin hallazgos |
| /hno-david-steindl-rast/videos/ | OK | Sin hallazgos |
| /libros-del-hermano-david-steindl-rast/ | OK | Sin hallazgos |
| /hno-david-steindl-rast/visitas-a-sudamerica/ | OK | Sin hallazgos |
| /comunidad-de-practica/ | OK | Sin hallazgos |
| /la-pausa-de-los-viernes/ | OK | Sin hallazgos |
| /circulo-de-gratitud/ | OK | Sin hallazgos |
| /club-de-lectura/ | OK | Sin hallazgos |
| /practicandolagratitud/ | revisar | 28 botones de 24 px de alto (acordeón de meditaciones) |
| /respiracion-y-movimiento-yoga/ | OK | Sin hallazgos |
| /retiros/ | revisar | El h1 «Nuestros retiros del 2026» está en un contenedor oculto en móvil (sin título visible arriba). Títulos de testimonios de 11 px |
| /noche-de-la-gratitud/ | OK | Sin hallazgos |
| /mes-de-la-gratitud/ | revisar | 4 textos de 12 px (rótulos «ESPIRITU DEL MES…», fechas, «movimiento internacional») |
| /programa-de-gratitud-2026/ | OK | Sin hallazgos |
| /actividades-semanales/ | revisar | Zócalo fijo de 78 px que ocupa parte de la pantalla (no se pudo confirmar si tapa contenido). Links del pie de 13 px (solo pie) |
| /temas/ | OK | Sin hallazgos |
| /temas-espiritualidad/ | OK | Sin hallazgos |
| /temas-bienestar/ | OK | Sin hallazgos |
| /temas-vinculos/ | OK | Sin hallazgos |
| /ecos-podcast/ | OK | Imágenes «fuera» son slides de carrusel |
| /donaciones/ | OK | Sin hallazgos |
| /contacto/ | OK | Sin hallazgos |
| /terminos-y-condiciones/ | revisar | No tiene ningún h1 |
| /politica-de-privacidad/ | OK | Sin hallazgos |
| /data-fiscal/ | OK | Sin hallazgos |
| /temas-1/ampliar-la-mirada/ | OK | Sin hallazgos |
| /temas-1/crisis-y-oportunidad/ | OK | Sin hallazgos |
| /temas-1/cuidado-de-la-tierra/ | OK | Sin hallazgos |
| /temas-1/gratitud/ | OK | Sin hallazgos |
| /temas-1/detenernos-mirar-responder/ | OK | Sin hallazgos |
| /temas-1/dialogo-interreligioso/ | OK | Sin hallazgos |
| /temas-1/comunidad/ | OK | Sin hallazgos |
| /temas-1/espiritualidad/ | OK | Sin hallazgos |
| /temas-1/revincularnos-con-la-naturaleza/ | OK | Sin hallazgos |
| /temas-1/vida-en-plenitud/ | OK | Sin hallazgos |
| /temas-1/vivir-el-presente/ | OK | Sin hallazgos |
| /dia-de-accion-de-gracias/ | falla | Desborde horizontal: un iframe (video) de 750 px en pantalla de 390. Además botón «Hacé clic aquí» de 35 px y comentarios de 12,6 px |

## Detalle de las que no están OK

- /dia-de-accion-de-gracias/ (falla): el iframe incrustado mide 750 px y empuja el ancho del documento por encima del viewport. Hay que darle ancho 100 % y proporción 16:9 en móvil. Es una entrada del blog, así que probablemente pasa en otras entradas con video incrustado (no auditadas).
- /retiros/: el contenedor del h1 tiene display none en móvil, por lo que la página no muestra su título principal. Los títulos de los testimonios («Participante RETIRO 2024») son de 11 px. Sin captura no pude ver qué hay entre el zócalo y la primera cita (a unos 650 px).
- /practicandolagratitud/: 28 botones de 206 x 24 px (lista de audios o meditaciones). Por debajo de 36 px de alto, difíciles de tocar.
- /actividades-semanales/: hay un bloque fijo de 78 px con el menú «Nosotros» que se queda arriba al hacer scroll. Probablemente es el zócalo pegajoso, no un tapado real, pero conviene mirarlo con captura. Los links del pie («¿Querés hacer una donación?», «Política de Privacidad») tienen 13 px.
- /mes-de-la-gratitud/ y / (home): textos de 12 px en rótulos y párrafos de apoyo. Parece decisión de diseño, pero está bajo el umbral de 14 px.
- /terminos-y-condiciones/: sin h1, lo que afecta jerarquía y accesibilidad (lectores de pantalla y SEO).

## Arreglos aplicados (17/11) — DESHECHOS el mismo día

El CSS se cargó en el kit del sitio por el MCP y pisó los demás ajustes del kit (colores, tipografías); se revirtió. El CSS queda pendiente de cargar en otro lugar (ver HANDOFF 17/11 16:10). Lo que sigue describe lo que se había medido con el CSS puesto: : videos del blog a 100 % y 16:9, botón del menú 44 px, textos chicos a 14 px (13 en testimonios), botones del acordeón a 44 px. Medido después de publicar: las 7 páginas no OK pasan a OK salvo el h1 oculto en /retiros/ y el h1 faltante en /terminos-y-condiciones/, que requieren editar la página.

## Resumen

1. 42 páginas medidas. 35 OK, 6 revisar, 1 falla. Ninguna da 404.
2. El menú hamburguesa abre en las 42 (alto del panel entre 236 y 264 px).
3. Falla: /dia-de-accion-de-gracias/ por un iframe de 750 px que genera scroll horizontal.
4. Patrón 1: el botón del menú mide 33 x 33 px en todo el sitio, por debajo de 36 px (no entra en el conteo de botones porque no es un button).
5. Patrón 2: texto de 12 px en rótulos y bajadas (home, mes de la gratitud, retiros, comentarios del blog).
6. Patrón 3: elementos interactivos chicos (28 botones de 24 px en /practicandolagratitud/, botón de 35 px en la entrada).
7. Patrón 4: títulos ausentes u ocultos en móvil (h1 oculto en /retiros/, sin h1 en /terminos-y-condiciones/).
8. Las imágenes fuera de pantalla en /cien-anios-de-br-david/ y /ecos-podcast/ son slides de carrusel, no un defecto.
9. Limitación: las capturas fallaron por tiempo de espera, así que hero, contraste y roturas visuales no se verificaron en ninguna página.
10. Sugerencia de próximo paso: arreglar el iframe de las entradas del blog y repetir la prueba con capturas en las 7 páginas que no son OK.

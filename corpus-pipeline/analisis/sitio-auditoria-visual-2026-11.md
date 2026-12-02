# Auditoría visual de viviragradecidos.org (13/11/2026)

Solo lectura. Método: cada página (con `?audit=1`) se cargó en un iframe oculto del mismo origen a 1280 px y a 375 px, y se midió el DOM renderizado. Los links internos se verificaron con `fetch` (250 destinos distintos, sin contar los de compartir en redes) y las imágenes con HEAD sobre los 310 `src` distintos.

Limitaciones a tener en cuenta:
- El panel del navegador estaba oculto, así que no hay capturas. El desborde en móvil se midió con un iframe de 375 px (el ancho útil queda en 360 por la barra de scroll, o sea que 360 = sin desborde).
- Las «imágenes rotas» que marcó el iframe son falsos positivos de lazy loading. Con HEAD sobre todos los `src` del HTML no hay ninguna imagen con error (la única con ERR es un bloqueo CORS al CDN `i0.wp.com` de `Web_Circulo.jpg` en la home, no un 404).
- «Contenedores vacíos» detecta contenedores sin texto ni imagen inline. En carruseles, loops y fondos puestos por CSS puede dar falsos positivos, por eso se indican como «a revisar».
- El patrón `lgc_column|smartslider` apareció en casi todas las páginas del iframe pero no está en el HTML crudo (se comprobó en `/quienes-somos/`). Se descarta como falso positivo de scripts inyectados.
- Consola: los errores del sitio incluyen 404 de recursos, CORS de `tienda.viviragradecidos.org/ar/carrito/` (ignorado según consigna) y CSP de google.com (ignorado). No se pudo atribuir un error de consola a una página en particular porque la medición fue por iframe.

Resultados comunes a todas las páginas:
- Ninguna da 404 y ninguna tiene `error404`. Las 40 respondieron bien.
- Encabezado 65119 y pie 64907 en casi todas. Excepciones indicadas página por página.
- Ningún `shortcode` ni `&nbsp;` literal a la vista.
- Ninguna comilla recta «"..."» alrededor de frases y ningún «haz clic».
- Imágenes sin `width` o `height`: entre 1 y 8 por página (detalle en cada una cuando son más de 2).

## Páginas

### / (home)
- Header 64841 (el de las landings) y footer 64907. Es Elementor.
- 0 `h1`.
- 6 imágenes sin medidas.
- Texto vencido: «El taller del 4 de julio es gratuito…» y «12 de julio · Día de la Gratitud · Centenario Br. David» siguen como vigentes. Hoy es 13 de noviembre.
- Link a `/club-de-lectura` y `/retiros` sin barra final (redirigen bien).
- Hay dos links a `/mes-de-la-gratitud` (con y sin barra final).

### /quienes-somos/
- 7 `h1` (Quiénes somos, ¿Qué significa vivir agradecidos?, Misión, Visión, Valores, Líneas de acción, Contacto). Deberían ser `h2` salvo el primero.
- En móvil `scrollWidth` 386 contra 360: lo provoca el badge de reCAPTCHA (`grecaptcha-badge`). Es un elemento fijo, así que probablemente no se vea como desborde real, pero conviene mirarlo en un teléfono.

### /hno-david-steindl-rast/
- 2 `h1`, uno vacío.
- Contenedor vacío a revisar: `fc95e20` (en escritorio y en móvil). Es una página muy corta (749 caracteres).

### /cien-anios-de-br-david/
- 0 `h1`.
- 8 imágenes sin medidas.
- En móvil `scrollWidth` 369 contra 360: la causa es una imagen del carrusel (`swiper-slide-image`). Desborde horizontal leve en móvil.
- Es la página más larga (13.442 caracteres) y enlaza 42 destinos. Todos dan 200.
- Texto: «llevado a cabo en 2023 en Buenos Aires» es un hecho histórico, no una convocatoria.

### /hno-david-steindl-rast/biografia/
- NO está hecha en Elementor (página clásica).
- 2 `h1` con el mismo texto («Biografía del Hermano David Steindl-Rast»), título duplicado.
- Links rotos: `/tienda` (404).
- Tiene paginación de comentarios (`comment-page-2`, `comment-page-3`, `replytocom`): hay comentarios abiertos en una página institucional. A revisar si es lo que se quiere.
- Links `/libros/la-gratitud-corazon-de-la-plegaria` y `/libros/mas-alla-de-las-palabras` funcionan pero redirigen a `/libros-del-hermano-david-steindl-rast/…`.

### /hno-david-steindl-rast/articulos-hermano-david/
- Sin problemas visibles. Los 46 artículos enlazados dan 200.

### /hno-david-steindl-rast/videos/
- Sin problemas visibles. Todos los links dan 200.

### /libros-del-hermano-david-steindl-rast/
- Los links a libros tienen formatos mezclados (`/libros/…` redirige a `/libros-del-hermano-david-steindl-rast/…`). Funcionan, pero conviene dejar la URL final.

### /hno-david-steindl-rast/visitas-a-sudamerica/
- Links rotos (404): `/visita-sudamerica-2013`, `/visita-a-sudamerica-2014` y `/visita-a-sudamerica-2016`, todos bajo `/hno-david-steindl-rast/visitas-a-sudamerica/`.
- `/educando-a-nuestro-futuro` redirige a `/educando-a-nuestro-futuro-alberto-rizzo/` (funciona).

### /comunidad-de-practica/
- Desborde horizontal en escritorio: `scrollWidth` 1315 contra 1265 (50 px de más). El elemento que lo causa está dentro del contenedor `35ce392c` (widget `58eb8150`).
- 0 `h1`.
- Contenedor vacío a revisar: `b9682c7`.
- «Brother David Steindl-Rast» aparece 2 veces. Debería ser «Br. David» según criterio de estilo.
- La Noche de la Gratitud «nació en 2024»: correcto, es historia.

### /la-pausa-de-los-viernes/
- 0 `h1`.
- 21 contenedores vacíos (ids de ejemplo `d56717a`, `d2feff3`, `a113153`, `ee1392a`, `eb816f4`, `d31cc36`). Probablemente son las tarjetas del carrusel con imagen de fondo por CSS. A revisar.
- 14 elementos con texto cortado (overflow no visible con scrollWidth mayor que clientWidth). Probablemente el carrusel de presentadores.
- Los links a `/wp-content/uploads/2025/04/Portada_PAUSA_*.jpg` dan 200.

### /circulo-de-gratitud/
- 0 `h1`.
- Contenedor vacío a revisar: `006d4d4`.
- «Brother David» 1 vez.

### /club-de-lectura/
- 0 `h1`.
- 4 imágenes sin medidas.
- Contenedor vacío a revisar: `405bb1a`.
- Contenido por año: «Propuestas 2025» y ediciones con «Inscripción finalizada» (abril y otras). Está bien marcado como cerrado, pero hay un bloque «Propuestas 2025» que parece viejo. Confirmar con quien lo mantiene si hay propuestas 2026.
- «Brother David» 1 vez.

### /practicandolagratitud/
- 0 `h1`.
- Contenedores vacíos a revisar: `3d13ed43`, `5c28c997`.
- 4 elementos con texto cortado.

### /respiracion-y-movimiento-yoga/
- Desborde horizontal en escritorio, el más grande: `scrollWidth` 1492 contra 1265 (227 px de más). Lo causa el widget `5585a29` dentro del contenedor `0dd88e1`.
- 0 `h1`.
- Contenedores vacíos a revisar: `e1f778d`, `892170f`.

### /retiros/
- Desborde en escritorio: `scrollWidth` 1285 contra 1265 (20 px). Lo provoca el carrusel de testimonios (`swiper-slide`), dentro del contenedor `7471e78`.
- 0 `h1`.
- 5 contenedores vacíos a revisar (`d2399da`, `7d5ffa3`, `4af554a`, `78ba526`, `34ca407`).
- Texto vencido: figuran retiros pasados (Retiro Compasión 16, 17 y 18 de mayo, Ternura y Gentileza 7, 8 y 9 de noviembre de 2025, Atención Plena, Compasión y Yoga 29, 30 y 31 de mayo). Están marcados como «Finalizado». Falta una próxima fecha o un «avisame» claro.
- Testimonios con «Participante 2023», «Participante 2024», «RETIRO 2023», «RETIRO 2024»: son testimonios, no convocatorias. Está bien.
- Link `/retiro-de-la-raiz-al-corazon` da 200.

### /noche-de-la-gratitud/
- Header 64841 (landing).
- Texto de prueba a la vista: «Lorem ipsum dolor sit amet, consectetur…» en los cuatro pasos del recorrido («01 apertura», «02 introspección», «03 el puente», «04 cierre colectivo»). Es lo más urgente de toda la auditoría.
- 9 `h1` (título, «La gratitud como fuerza de cambio», «Esto fue lo que pasó», «Un recorrido breve…», «El puente», «Br. David…», «Quienes guiaron…», «Museo Xul Solar», «Una tradición que crece»). Deberían ser `h2`.
- Contenido vencido y contradictorio: el encabezado dice «17 de julio – Online», «Reservá tu lugar» y «Viernes, 19:00 h» como si fuera futuro, y a la vez hay una sección «Esto fue lo que pasó». Hoy es 13 de noviembre de 2026.
- 5 contenedores vacíos a revisar (`04e154c`, `bfb8d3e`, `d8bd765`, `4d263af`, `d7c1077`).
- «Brother David» 4 veces.
- El link a `/wp-content/uploads/2025/07/Guia-de-la-Noche-de-la-Gratitud.pdf` da 200. Es la guía 2025.
- `/historia-noche-de-la-gratitud` da 200.

### /mes-de-la-gratitud/
- Header 64841 (landing). 0 `h1`.
- Contenido vencido, todo escrito como futuro: «El 11 de julio se realizará un nuevo encuentro mensual», «12 de julio como celebración compartida», «Guiado por Amalia Insua – Inscripción cerrada», «Taller con Joaquín… La puerta de entrada».
- «Brother David» 2 veces.
- Hay dos links a esta URL desde la home (con y sin barra).

### /programa-de-gratitud-2026/
- Header 64841 (landing).
- 16 `h1` (todas las secciones). Deberían ser `h2`.
- Texto vencido: «Inscripciones abiertas hasta el 18 de julio – Inicia el 2…» y «Los lunes 6, 13, 20 y 27 de julio…». Todo ya pasó y el botón «Inscribirme para ser parte del programa» sigue activo.
- Typos: «Incorporar la gratitud cómo hábito» (debería ser «como»), «Bono 1: Lbro digital» (falta la «i»), «Se parte del Poder de la Gratitud» (debería ser «Sé parte»).
- «Brother David» 3 veces.
- 8 contenedores vacíos a revisar (`7f624d8`, `437233c`, `a2f8d49`, `a3befb4`, `7f9da1c`, `fca1d4e`).

### /actividades-semanales/
- Header 56078 y footer 56094: son distintos del resto del sitio (65119 y 64907). Esta página usa el encabezado y el pie viejos. Además el texto «Nuestra Editorial» y «Tienda Online» aparece duplicado en el menú (mobile y desktop).
- Links http (sin SSL): `http://www.viviragradecidos.org`, `http://tienda.viviragradecidos.org` (2 veces).
- Links rotos (404): `/actividades-semanales-2-OK/`, `/actividades-semanales-3-OK/`, `/actividades-semanales-4-OK/` (los botones SEMANA 2, 3 y 4) y `/politica-de-privacidad-2/`.
- Es una página de borrador que se ve vigente: «esta semana encontrarás una variedad de propuestas». Los nombres con «-OK» indican que se arrastraron del armado.
- Sí funcionan `/siempre-tu`, `/gratitud-sin-condiciones` y `/sorpresa-y-gratitud`.

### /temas/
- 14 `h1` (uno por tema). Deberían ser `h2`.
- Los 14 links a `/temas/<tema>` dan 200.

### /temas-espiritualidad/, /temas-bienestar/, /temas-vinculos/
- 0 `h1` en las tres. No hay otros problemas.

### /ecos-podcast/
- 32 `h1` (el primero vacío, el resto títulos de episodios). Deberían ser `h2` o `h3`.
- Contenidos repetidos en el DOM: los mismos 8 episodios aparecen varias veces (carrusel y grilla). Verificar que no sea un duplicado visible.
- 17 contenedores vacíos a revisar (`d590679`, `e197508`, `13d7eea`, `94bcb5d`, `424703f`, `d06d0b7`, …) y 8 elementos con texto cortado.
- Link roto (404): `/danzar-la-vida`.
- Paginación del loop por `?e-page-f85643e=2` a `5`.

### /donaciones/
- 0 `h1`.
- 3 contenedores vacíos a revisar (`fbb2095`, `5d610ba`, `44aaa04`).
- `/donaciones-argentina` y `/donaciones-resto-del-mundo` dan 200.

### /contacto/
- Sin problemas.

### /terminos-y-condiciones/
- NO está hecha en Elementor (página clásica).
- Link `http://www.viviragradecidos.org/` sin SSL.
- 18.240 caracteres de texto legal. Sin otros problemas.

### /politica-de-privacidad/
- Desborde en escritorio: `scrollWidth` 1285 contra 1265 (20 px), causado por el contenedor `51cad5d`.
- Hay una subpágina `/politica-de-privacidad/politica-de-privacidad-youtube` (200) y un link de la página de actividades a `/politica-de-privacidad-2/` (404).

### /data-fiscal/
- NO está hecha en Elementor (página clásica).
- `scrollWidth` 1280 en escritorio, 15 px más que las demás clásicas (podría ser solo la barra de scroll). Verificar.

### /temas-1/ampliar-la-mirada/
- Paginación `/2` (200). Sin problemas visibles. Hay también un link `/ampliar-la-mirada` (200) que parece un post con el mismo nombre que la categoría.

### /temas-1/crisis-y-oportunidad/
- Sin problemas. Paginación `/2` a `/5` (200).

### /temas-1/cuidado-de-la-tierra/
- Sin problemas. Paginación `/2` y `/3` (200).

### /temas-1/gratitud/
- Sin problemas. Paginación `/2` a `/5` (200).

### /temas-1/detenernos-mirar-responder/
- Sin problemas. Paginación `/2` a `/5` (200).

### /temas-1/dialogo-interreligioso/
- Sin problemas. Paginación `/2` a `/5` (200).

### /temas-1/comunidad/
- Sin problemas. Paginación `/2` a `/5` (200).

### /temas-1/espiritualidad/
- En móvil hay 18 elementos con texto cortado y los títulos de los posts (`elementor-post__title`) se salen del ancho (ancho excedido, aunque el documento no desborda). Revisar a mano en un teléfono.
- Paginación `/2` a `/5` (200).

### /temas-1/revincularnos-con-la-naturaleza/
- Sin problemas. Paginación `/2` y `/3` (200).

### /temas-1/vida-en-plenitud/
- Sin problemas. Paginación `/2` a `/5` (200).

### /temas-1/vivir-el-presente/
- Sin problemas. Paginación `/2` (200).

## Resumen final

Páginas con 404 o inaccesibles: ninguna de las 40 auditadas.

Links rotos (origen → destino, todos 404):
- `/hno-david-steindl-rast/biografia/` → `/tienda`
- `/hno-david-steindl-rast/visitas-a-sudamerica/` → `/hno-david-steindl-rast/visitas-a-sudamerica/visita-sudamerica-2013`
- `/hno-david-steindl-rast/visitas-a-sudamerica/` → `/hno-david-steindl-rast/visitas-a-sudamerica/visita-a-sudamerica-2014`
- `/hno-david-steindl-rast/visitas-a-sudamerica/` → `/hno-david-steindl-rast/visitas-a-sudamerica/visita-a-sudamerica-2016`
- `/actividades-semanales/` → `/actividades-semanales-2-OK`, `/actividades-semanales-3-OK`, `/actividades-semanales-4-OK`
- `/actividades-semanales/` → `/politica-de-privacidad-2`
- `/ecos-podcast/` → `/danzar-la-vida`
- Los otros 241 destinos distintos dan 200 (algunos con redirección, como `/libros/…` y `/educando-a-nuestro-futuro`).

Páginas no hechas en Elementor: `/hno-david-steindl-rast/biografia/`, `/terminos-y-condiciones/`, `/data-fiscal/`. Además `/actividades-semanales/` usa un header y footer distintos (56078 y 56094) y las landings `/`, `/noche-de-la-gratitud/`, `/mes-de-la-gratitud/` y `/programa-de-gratitud-2026/` usan el header 64841.

Páginas con desborde horizontal:
- Móvil: `/cien-anios-de-br-david/` (369 contra 360, carrusel) y `/quienes-somos/` (386 contra 360, badge de reCAPTCHA, probablemente inocuo). `/temas-1/espiritualidad/` tiene títulos que se salen del contenedor sin desbordar el documento.
- Escritorio: `/respiracion-y-movimiento-yoga/` (+227 px), `/comunidad-de-practica/` (+50 px), `/retiros/` (+20 px), `/politica-de-privacidad/` (+20 px), `/data-fiscal/` (a verificar).

Textos raros:
- Lorem ipsum en `/noche-de-la-gratitud/` (cuatro pasos del recorrido).
- «Brother David» en lugar de «Br. David»: `/comunidad-de-practica/` (2), `/circulo-de-gratitud/` (1), `/club-de-lectura/` (1), `/noche-de-la-gratitud/` (4), `/mes-de-la-gratitud/` (2), `/programa-de-gratitud-2026/` (3), `/ecos-podcast/` (varias en descripciones de episodios).
- Typos en `/programa-de-gratitud-2026/`: «cómo hábito», «Lbro», «Se parte».
- Convocatorias vencidas que se leen como vigentes: home (taller del 4 de julio, Día de la Gratitud), `/noche-de-la-gratitud/` (17 de julio, «Reservá tu lugar»), `/mes-de-la-gratitud/` (encuentro del 11 de julio, inscripción), `/programa-de-gratitud-2026/` (inscripciones hasta el 18 de julio, clases en julio), `/actividades-semanales/` (borrador de «esta semana»), `/club-de-lectura/` («Propuestas 2025»).
- `h1` mal usados: 0 `h1` en 14 páginas (home, cien-anios, comunidad, pausa, círculo, club, practicando, yoga, retiros, mes, actividades, tres temas-*, donaciones), exceso de `h1` en quienes-somos (7), temas (14), noche (9), programa (16) y ecos (32), y duplicado en biografía (2 iguales) y hno-david (2, uno vacío).
- Links `http://` sin SSL: `/actividades-semanales/` (3) y `/terminos-y-condiciones/` (1).
- Imágenes: ninguna rota. Entre 1 y 8 `<img>` por página sin `width` o `height` (más en `/cien-anios-de-br-david/` con 8 y la home con 6).

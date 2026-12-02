# Sitio viviragradecidos.org · correcciones de ortografía listas para aplicar (38 páginas del menú)

*Preparado el 12/11/2026 en solo lectura. Fuente: el contenido crudo de cada página leído con el conector WordPress.com (`wpcom-mcp-pages-get`, `context=edit`, sitio 235490878), cruzado con `analisis/sitio-ortografia-2026-11.md` y con la sección «4. Se quedan» de `analisis/sitio-huerfanas-2026-11.md`. No se cambió nada en el sitio. Los reemplazos están en `analisis/sitio-ortografia-reemplazos-2026-11.json`.*

## Hoy

- **38 páginas**, **347 reemplazos**. Páginas sin reemplazos: 46 Hermano David Steindl-Rast, 27883 Política de Privacidad, 30847 Data fiscal.
- Campo: 22 páginas se corrigen sobre `content` y 16 (Elementor) sobre `_elementor_data`.
- Páginas con título nuevo (campo `titulo_nuevo`, se cambia aparte con `title`): 64 «Artículos del hermano David Steindl-Rast» → «Artículos del Hermano David Steindl-Rast», 66 «Videos del hermano David Steindl-Rast» → «Videos del Hermano David Steindl-Rast», 224 «Quiénes Somos» → «Quiénes somos», 374 «Biografía del hermano David Steindl-Rast» → «Biografía del Hermano David Steindl-Rast», 22195 «Revincularnos con la Naturaleza» → «Revincularnos con la naturaleza», 27317 «¿Quieres hacer una donación?» → «¿Querés hacer una donación?».

## Cómo leer el JSON y cómo aplicarlo

- Cada objeto: `id`, `titulo`, `campo`, `reemplazos` (`antes`, `despues`, `motivo`, `todas`) y `modified` (fecha de la página al leerla). Antes de aplicar conviene comparar `modified` con la actual: si cambió, releer.
- Cada `antes` aparece **una sola vez** en el campo, salvo los marcados `"todas": true` (se reemplazan todas las ocurrencias). Los cambios se aplican en el orden de la lista.
- Para `content`, `antes` y `despues` son el HTML crudo tal cual. Para `_elementor_data`, son el texto **dentro del JSON de Elementor**, con sus escapes: `\u00e1`, `\u00f3`, `\u00bf`, `\u00ab`/`\u00bb`, `\/`, `\\"` y `\u00a0` (espacio duro). Hay que aplicar el reemplazo sobre la cadena cruda (sin decodificar) y guardarla de nuevo en el meta.
- Motivos: voseo, acento, mayuscula, tipeo, puntuacion, forma (comillas latinas, «clic», «h», «YouTube»), link.

## Qué no se pudo verificar

- **Unicidad por script:** 45042, 56114, 58959, 63530, 63631, 61194, 63980 y 64008 (cada `antes` contado contra el crudo). El resto (incluidas las 22 páginas clásicas y 27317) se verificó **leyendo** el contenido devuelto; conviene que la sesión que aplica confirme que cada `antes` existe antes de reemplazar.
- **Contenido dinámico:** listados de entradas (the-post-grid, loop-grid, loop-carousel), sliders y formularios (Contact Form 7, Perfit) no están en el contenido de la página: sus textos no se pueden corregir desde acá. Las filas de la tabla del relevamiento que vienen de ahí (títulos de entradas, etiquetas de categoría) se corrigen en cada entrada.
- **Comillas latinas sobre citas de Br. David:** se aplicó la regla de formas (comillas «»), pero los textos de Br. David citados solo admitían acentos y tipeo. Si Franco prefiere dejar esas comillas como están, se quitan los reemplazos con motivo `forma`.
- **Link nuevo de TED** (374): la charla existe en `ted.com/talks/david_steindl_rast_want_to_be_happy_be_grateful` (título «Want to be happy? Be grateful»), pero no se confirmó que sea la de TEDGlobal 2013 Edimburgo.

## Por página

| id | Título | Campo | Reemplazos | Por motivo | Verificación |
|---|---|---|---|---|---|
| 46 | Hermano David Steindl-Rast | content | 0 |  | por lectura del contenido devuelto |
| 64 | Artículos del hermano David Steindl-Rast | content | 4 | acento 1, mayuscula 2, voseo 1 | por lectura del contenido devuelto |
| 66 | Videos del hermano David Steindl-Rast | content | 4 | mayuscula 2, voseo 2 | por lectura del contenido devuelto |
| 224 | Quiénes Somos | content | 5 | forma 4, voseo 1 | por lectura del contenido devuelto |
| 374 | Biografía del hermano David Steindl-Rast | content | 14 | acento 1, link 1, mayuscula 10, tipeo 2 | por lectura del contenido devuelto |
| 642 | Vida en plenitud | content | 6 | forma 6 | por lectura del contenido devuelto |
| 769 | Diálogo interreligioso | content | 6 | forma 6 | por lectura del contenido devuelto |
| 1675 | Vivir el presente | content | 7 | forma 7 | por lectura del contenido devuelto |
| 6648 | Cuidado de la Tierra | content | 4 | forma 3, tipeo 1 | por lectura del contenido devuelto |
| 21647 | Visitas a Sudamérica | content | 3 | mayuscula 2, tipeo 1 | por lectura del contenido devuelto |
| 22179 | Ampliar la mirada | content | 6 | forma 5, tipeo 1 | por lectura del contenido devuelto |
| 22181 | Crisis y oportunidad | content | 6 | forma 6 | por lectura del contenido devuelto |
| 22182 | Gratitud | content | 1 | forma 1 | por lectura del contenido devuelto |
| 22186 | Detenernos, mirar, responder | content | 3 | forma 3 | por lectura del contenido devuelto |
| 22188 | Comunidad | content | 6 | forma 6 | por lectura del contenido devuelto |
| 22193 | Espiritualidad | content | 9 | forma 8, tipeo 1 | por lectura del contenido devuelto |
| 22195 | Revincularnos con la Naturaleza | content | 5 | acento 1, forma 4 | por lectura del contenido devuelto |
| 27317 | ¿Quieres hacer una donación? | _elementor_data | 3 | mayuscula 2, voseo 1 | por lectura del contenido devuelto |
| 27883 | Política de Privacidad | content | 0 |  | por lectura del contenido devuelto |
| 30829 | Términos y condiciones | content | 9 | mayuscula 3, puntuacion 2, tipeo 4 | por lectura del contenido devuelto |
| 30847 | Data fiscal | content | 0 |  | por lectura del contenido devuelto |
| 38852 | Practicando la gratitud | content | 9 | forma 2, mayuscula 3, voseo 4 | por lectura del contenido devuelto |
| 43852 | Libros del Hermano David Steindl-Rast | content | 6 | mayuscula 2, voseo 4 | por lectura del contenido devuelto |
| 45042 | La Pausa de los Viernes | _elementor_data | 16 | forma 5, mayuscula 3, puntuacion 4, tipeo 3, voseo 1 | por script contra el crudo |
| 56114 | Actividades semanales | _elementor_data | 18 | forma 7, mayuscula 4, tipeo 4, voseo 3 | por script contra el crudo |
| 58959 | ECOS &#8211; Podcast de Fundación Vivir Agradecidos | _elementor_data | 48 | acento 3, mayuscula 33, puntuacion 1, tipeo 10, voseo 1 | por script contra el crudo |
| 60257 | Retiros | _elementor_data | 15 | acento 2, forma 4, mayuscula 2, puntuacion 4, tipeo 2, voseo 1 | por lectura del contenido devuelto |
| 61173 | Comunidad de Práctica | _elementor_data | 11 | forma 1, mayuscula 6, puntuacion 2, voseo 2 | por lectura del contenido devuelto |
| 61189 | Círculo de Gratitud | _elementor_data | 14 | acento 2, forma 4, puntuacion 3, tipeo 1, voseo 4 | por lectura del contenido devuelto |
| 61194 | Club de Lectura | _elementor_data | 13 | forma 1, mayuscula 8, puntuacion 1, tipeo 2, voseo 1 | por script contra el crudo |
| 62602 | Respiración y movimiento yoga | _elementor_data | 7 | acento 1, forma 3, mayuscula 3 | por lectura del contenido devuelto |
| 63530 | Temas | _elementor_data | 4 | mayuscula 2, voseo 2 | por script contra el crudo |
| 63631 | Cien años de Br. David | _elementor_data | 28 | acento 1, forma 12, mayuscula 4, puntuacion 2, tipeo 4, voseo 5 | por script contra el crudo |
| 63656 | Espiritualidad | _elementor_data | 9 | forma 5, mayuscula 2, voseo 2 | por lectura del contenido devuelto |
| 63692 | Bienestar | _elementor_data | 8 | mayuscula 2, puntuacion 4, voseo 2 | por lectura del contenido devuelto |
| 63696 | Vínculos | _elementor_data | 10 | mayuscula 2, puntuacion 6, voseo 2 | por lectura del contenido devuelto |
| 63980 | Noche de la Gratitud | _elementor_data | 17 | forma 3, mayuscula 5, puntuacion 5, tipeo 4 | por script contra el crudo |
| 64008 | home 2026 | _elementor_data | 13 | acento 2, forma 1, mayuscula 5, puntuacion 2, tipeo 2, voseo 1 | por script contra el crudo |

## Dudas y lo que no se tocó (por página)

### 46 · Hermano David Steindl-Rast

- (página completa) | sin cambios: no tiene texto con errores; solo enlaza imágenes (Biografía, Artículos, Videos, Libros, Visitas a Sudamérica)

### 64 · Artículos del hermano David Steindl-Rast

- listado de entradas (shortcode the-post-grid 29972) | los errores de las filas de la tabla (Seindl-Rast, arcoiris, Papa Francisco, etc.) están en las entradas del blog, no en la página: se corrigen en cada entrada

### 66 · Videos del hermano David Steindl-Rast

- selecciona Spanish | quizá corresponda «Español» según el idioma de la interfaz de YouTube; no se tocó
- listado de entradas (the-post-grid 29976) | las filas de la tabla (hemano, gratiud, Papa Francisco, Un Buen Día) son de entradas del blog, no de la página

### 224 · Quiénes Somos

- «SÍ» en mayúsculas y mayúsculas de «Vida», «Ser», «Tierra», «Todo» | decisión de estilo, no se tocó
- «Este sitio de internet desea…» y demás párrafos marcados como H2 | no es ortografía
- opción «Administracion» del formulario | está en el formulario Contact Form 7 (id 30016), no en la página: se corrige en el plugin

### 374 · Biografía del hermano David Steindl-Rast

- https://www.univie.ac.at/en/ | el link no se pudo comprobar (certificado inválido); probarlo a mano
- link TED nuevo | el reemplazo apunta a ted.com/talks/david_steindl_rast_want_to_be_happy_be_grateful; la página responde (título «Want to be happy? Be grateful»), pero conviene que Julián confirme que es la charla de 2013
- «más de 10.000 visitantes diarios de más de 200 países», «Hoy continúa…», «Una Red para Vivir Agradecidos» | dato a verificar o estilo; no se tocó
- «Fue uno de los primeros católicos que recibió» | concordancia (ambas se usan); no se tocó

### 642 · Vida en plenitud

- «personas que pasan por la vida como autómatas, dominados por la rutina» | «dominadas» sería lo más fino, pero ambas son válidas; no se tocó
- «La medida en que estemos despiertos a esta verdad, será…» | coma entre sujeto y verbo dentro de una cita de Br. David; no se tocó

### 769 · Diálogo interreligioso

- «trasmiten», «en base a» | válidas aunque menos recomendadas; «en base a» está en una entrada del blog; no se tocó

### 1675 · Vivir el presente

- «Ser», «Vida divina», «Ahora» con mayúscula | estilo; no se tocó

### 6648 · Cuidado de la Tierra

- «¿Qué tan grande es nuestra familia?» tras dos puntos | cita de Br. David; no se tocó

### 22179 · Ampliar la mirada

- «solo es posible» con sujeto múltiple | concordancia, no se tocó

### 22181 · Crisis y oportunidad

- «Si no fracasas, no aprendes…» y «Si aprendes de tu fracaso» | tuteo dentro de citas de Paulo Coelho y Zig Ziglar; no se cambió el registro de una cita

### 22182 · Gratitud

- «Si cada día logramos… ello sería suficiente» | tiempos verbales que no concuerdan; decisión de contenido, no se tocó

### 22186 · Detenernos, mirar, responder

- title="Detenernos, mirar, actuar" del shortcode | difiere del título de la página («responder»); probablemente es solo una etiqueta interna

### 22188 · Comunidad

- «Tu verdadero ser incluye a tu prójimo… Si entiendes» | tuteo dentro de una cita de Br. David; no se cambió el registro
- «de acuerdo a ello» | «de acuerdo con ello» sería lo recomendado, pero está dentro de la cita; no se tocó

### 22193 · Espiritualidad

- «Muchos que no se identifican con ninguna religión organizada, están…» | coma entre sujeto y verbo dentro de una cita; no se tocó

### 22195 · Revincularnos con la Naturaleza

- «Detente… mira… Respecto de la naturaleza» | sin cambios de registro (cita)

### 27317 · ¿Quieres hacer una donación?

- «GRATITUD» en mayúsculas | énfasis de diseño; no se tocó
- «ecos - podcast», «pausa de los viernes», «meditaciones» (botones) | botones en mayúsculas por CSS; «La Pausa de los Viernes» no está en la lista de marcas, no se tocó
- «no dudes en comunicarte con nosotros a:» | régimen («comunicarte con nosotros en»): estilo, no se tocó

### 27883 · Política de Privacidad

- Política de Privacidad (título y H1) | La tabla propone «Política de privacidad»; es texto legal (regla 5: solo acentos y tipeo), no se tocó. Decisión de Franco.
- En cumplimiento con la Ley N° 25.326 / a través del mismo | Texto legal: «n.º» y «a través de él» son de estilo, no se tocaron.
- Al usar esa plataforma aceptás los Términos del servicio de YouTube | Voseo en texto legal en usted («sus datos», «Usted tiene derecho»). Por la regla 1 (voseo) se dejó «aceptás»; si se unifica a usted sería «acepta». Sin reemplazos en esta página.

### 30829 · Términos y condiciones

- «sólo podrán ser realizados», «haciendo público», «harán pasible», «regidos… sometidas», «textos gráficos», «Usted», mayúsculas en subtítulos y «INVITADO O CLIENTE REGISTRADO» | texto legal: solo acentos y tipeo; el resto va a revisión de legales
- domicilio «Ciudad de la Paz 1234» y garantía de un (1) mes | parece relleno y plazo posiblemente inferior al legal; es contenido, no ortografía: verificar con legales
- el reemplazo que borra la oración repetida | quita una oración duplicada (tipeo); es la única edición de más de una palabra de este archivo

### 38852 · Practicando la gratitud

- «Médico Máster en Psiconeuroendocrinoinmunología», «Medicina del Estrés y Estilo de Vida» | mayúsculas de títulos y especialidades: estilo, no se tocó
- «Espacio de Meditación», títulos de las meditaciones | no están en el contenido de la página (slider y listado dinámico)
- title="Publicaciones Practicando la Gratitud" del shortcode | etiqueta interna, no se tocó
- «-Joaquín Grehan» | el guion pegado a la firma podría ir como raya con espacio; estilo, no se tocó

### 43852 · Libros del Hermano David Steindl-Rast

- enlaces a /libros/… vs /libros-del-hermano-david-steindl-rast/… | verificar que redirijan; los links internos no se pudieron comprobar
- «Celebration» | título en inglés de una ficha; no se tocó

### 45042 · La Pausa de los Viernes

- Los invitamos a dejar sus comentarios y compartir con quienes puedan resonar con el espacio (sin punto final) | Registro de ustedes en página con voseo; cambiarlo sería de contenido («Te invitamos a dejar tus comentarios…»). Falta además el punto final.
- …Buenas Noches Cómo acompañar al mundo de los sueños | El texto de la bio de Andrea Saporiti está cortado (termina sin cerrar). En el reemplazo se agregó «: » tras «Buenas noches» y la comilla de cierre » según la tabla; verificar el título completo del libro.
- Escucha Activa / Desarrollo Personal / Neurociencias Aplicadas / Orientadora Familiar / Coach Ontológica Certificada / Counselor | Mayúsculas en disciplinas y títulos profesionales: decisión de estilo, no se tocó.
- ESPACIO GRATUITO - No requiere inscripción | Contradice el botón «Inscribite…» y el guion corto podría ser raya. Contenido, no se tocó.
- a las 19:30 (AR) | Hora sin «h» («19:30 h (AR)»); no se cambió por ser formato con zona horaria. Verificar vigencia de la Pausa en noviembre de 2026.
- @Vivir.Agradecidos (link a instagram.com/viviragradecidos/) vs @vivir.agradecidos del botón | Cuenta distinta (con y sin punto); verificar cuál es la correcta.
- ¿Qué temáticas te gustaría que se aborden en la pausa? | Placeholder del formulario: «aborden» vs «abordaran»; dudoso, no se tocó.
- postgrado / posgrado | Aparecen «postgrado» (Saporiti, Tocchini) y «posgrado» (Gawel); ambas válidas, no se tocó.
- Carrusel de videos «Reviví las pausas…» | Son enlaces a YouTube; títulos de los videos no están en la página.

### 56114 · Actividades semanales

- Si no llegas a comprender esto a un nivel profundo | Cita de Joaquín Grehan entre comillas: tuteo «llegas»; regla 5 (citas), no se tocó.
- La medida en que estemos despiertos a la sorpresa, será la medida de nuestra gratitud | La coma sobra, pero es cita; solo se cambiaron las comillas. Decidir si se saca la coma.
- Recibí el Newsletter del Mes de la Gratitud | Anglicismo con mayúscula; ¿«boletín» o «newsletter»? (canal = newsletter por convención de FVA). No se tocó.
- ¿Cómo descubriste el mes de la gratitud? | Inconsistente con «Mes de la Gratitud» del resto; «Mes de la Gratitud» no figura entre las marcas de Franco. No se tocó.
- Los invitamos a ser parte de este camino de transformación. | Registro de ustedes en página con voseo; contenido.
- Hacemos este ejercicio la primera semana del mes... / Mes de la Gratitud (julio 2024) | Contenido de campaña pasada presentado como vigente.
- Siempre Tú (título de tarjeta) | Mayúscula en «Tú» puede ser el título de la entrada enlazada; no se tocó.
- [ALT: laudato si] y otros alt de imágenes | Los textos alternativos de las imágenes de logos viven en meta de imagen; «Laudato si'» no se tocó.
- Pestañas SEMANA 3/4 | La tabla menciona que en las pestañas la 4 aparece antes que la 3; no se encontró texto de semanas ordenadas en el crudo (los títulos son «SEMANA» sueltos). No verificado.
- Texto de las semanas 2, 3 y 4 | Las subpáginas «Actividades semanales 2/3/4» son otras páginas (no están en esta). Las filas de la tabla sobre ellas (p. ej. «Podes», «dirijido», «exploraomos») no aparecen aquí y quedan fuera.
- Descartado de la tabla: «tómate»/«Mirala acá» | «Mirala acá» ya está en voseo; «tomate» ya correcto. Nada que cambiar.

### 58959 · ECOS &#8211; Podcast de Fundación Vivir Agradecidos

- Brother David (Steindl-Rast) en títulos y textos de episodios | Regla 2 dice «Brother David» solo en inglés; en español sería «Br. David» o «Hermano David». Decisión de contenido (puede ser nombre tal cual figura en el episodio), no se tocó.
- Gustavo Rodio la posibilidad de abrirse a la inmensidad del ser | Falta el verbo («exploran»). Es agregar contenido: no se incluyó en reemplazos; confirmar.
- Claudia Dipaq Manani (título ep. 12) vs Clau Dipaq Mamani (texto) | Apellido distinto en título y cuerpo; verificar cuál es.
- Es co-autora ... creadora del Podcast Back to Being | Se corrigió «coautora»; «Podcast» → «pódcast» no se aplicó porque el resto del sitio y esta página usan «podcast» (inconsistencia si se cambia solo uno).
- Suscribite al Newsletter de Ecos | Anglicismo con mayúscula; ¿«boletín»? No se tocó.
- Comunicación No Violenta (cuerpo ep. 18) | Nombre de método con mayúsculas; decisión de estilo.
- Títulos sin coma antes de «con» (Mariana Attwell, Diego Ortiz Mugica, Juan Catalano, Lucre Wicht, Carl Honoré, Joan Garriga, etc.) | La tabla agrega coma solo en algunos; unificar es de estilo, no se tocó.
- It seems we can’t find what you’re looking for. | Mensaje por defecto en inglés del loop-grid cuando no hay resultados; traducir es contenido.
- ¿Cómo reconciliar mente, cuerpo y corazón para volver a sentir la vida? con Christian Plebst; «Episodio #52 – 12 de Mayo, 2026» (variantes); tarjetas de Episodios destacados / Últimos / Todos | Están en loop-carousel / loop-grid (widgets dinámicos que leen entradas de ECOS). No están en el contenido de la página: se corrigen en las entradas, no aquí. Solo se corrigieron las del bloque fijo (#1 a #24 y #52 del hero).
- Ep. 8: «Cristian Plebst» | Se cambió a «Christian Plebst» según la tabla y el resto de la página; verificar ortografía del nombre.
- Arcano IX del Tarot, Focusing | «focusing» en minúscula en el título (tabla); en el cuerpo del ep. 24 queda «Focusing» (método). Revisar consistencia.
- Wide: <strong>n</strong> separada en «introspecció n» | Letra final de «introspección» en negrita aparte; funciona visualmente, no se tocó.

### 60257 · Retiros

- Retiro Atención Plena, Compasión y Yoga (encabezado): título con mayúsculas, no se tocó (¿nombre propio del retiro?). El botón INSCRIBITE AHORA sigue activo para un retiro de mayo de 2026 ya pasado (desactualizado, decisión de contenido).
- Casa de Loyola vs Centro Loyola en otras páginas; entorno/naturaleza (barra); concordancia con «que habita»; «descubriremos» en futuro para retiro Finalizado; «Retiro Compasión» (¿Retiro de Compasión?); botones Finalizado con enlace «#»: decisiones de contenido.
- Testimonio de Pablo en femenino («Agradecida infinitamente»); rótulos «Participante RETIRO 2023/2024» con RETIRO en mayúsculas vs «Participante 2024»; «¿Preguntas? » con espacio final: no se tocaron.
- Página sin widgets dinámicos (la galería y el carrusel son estáticos, están en el meta).

### 61173 · Comunidad de Práctica

- Brother David Steindl-Rast (2 veces, en español): la regla dice «Brother David solo en inglés»; no se reemplazó porque hay que elegir entre «Br. David» y «Hermano David».
- «Comunidad de Práctica de la Gratitud» (encabezado) y título de página «Comunidad de Práctica»: la regla de marca dice «Comunidad de Prácticas» (plural); no se tocó porque afecta título y slug.
- «Pausa de los Viernes» → «Pausa de los viernes» aplicado por regla de días, pero puede ser nombre propio del espacio (URL la-pausa-de-los-viernes). «Yoga - Respiración y Movimiento» → «Yoga: respiración y movimiento» (guion por dos puntos, propuesto por el análisis). «hno. David» → «Hermano David» aplicado por regla de marca.
- «Nuestra Tienda Online» tenía un carácter invisible U+200B al final (el reemplazo lo elimina). «Bienvenido a la Comunidad» masculino genérico (estilo, no se tocó).

### 61189 · Círculo de Gratitud

- Brother David Steindl-Rast («Hace más de veinticinco años…»): no se reemplazó (elegir Br. David / Hermano David). «Hno David» → «Hno. David» según el análisis.
- «Estoy muy agradecida de Fernanda y Amalia»: lo más frecuente es «agradecida a»; es testimonio de tercero, no se tocó. «notarás» y «encontrarás» coinciden en vos y tú: se dejan. Las comillas internas de los testimonios pasan a « ».
- Los testimonios no tienen name ni title (vacíos): sin cambios. «Encuentros mensuales» vs «Segundo sábado de cada mes»: sin cambios.

### 61194 · Club de Lectura

- «Brother David se propone reinterpretar el Credo» (Más allá de las palabras): no se reemplazó (elegir Br. David / Hermano David).
- El texto actual empieza « los 98 años» sin la «A»; el reemplazo agrega «A». La cita «Me gustaría saber…» es de Br. David: solo se cambiaron comillas y posición del punto. El reemplazo de La Música del Silencio afecta 2 encabezados (Abril 2026 y Marzo 2025).
- Encabezados «JULIO» y «SEPTIEMBRE» pasan a «Julio»/«Septiembre» (regla de meses en minúscula; Franco puede preferir minúscula total). «Participar de este Club» (C mayúscula) no se tocó. No hay widgets dinámicos en la página.

### 62602 · Respiración y movimiento yoga

- impulsado por Vivir Agradecidos | marca de la casa: ¿«Fundación Vivir Agradecidos»? decisión de contenido
- Yoga Sensible al Trauma (Yoga Informado) / Yoga Oncológico / «El Yoga conecta» (dentro de la cita) | mayúsculas en nombres de disciplinas, decisión de estilo; la cita es textual de Br. David
- Respiración y movimiento yoga (título de la página) | falta preposición: «Respiración y movimiento: yoga» o «de yoga»; el slug depende del título
- practicamos cada quien desde su propio ritmo | concordancia forzada, ¿«cada quien practica a su propio ritmo»?
- entenderemos realmente dado que nuestro hacer / nos conduce a entendimiento | posibles comas y «al entendimiento» en cita textual, verificar con el libro
- Ropa cómoda que te permita moverte libremente. | única viñeta con punto final
- - Fragmento extraído del libro (guion inicial) | ¿raya «—»? decisión de estilo
- ¿A quién está dirigido? (con salto de línea final) y bloque duplicado oculto en escritorio | dos widgets repiten el texto, el segundo sin cursiva ni cita; no se tocó
- link del formulario optin.myperfit.com | no verificado que siga vigente; no hay fechas visibles de encuentros
- comillas de la cita de Br. David | se pasaron a latinas por la regla 4, aunque es cita (regla 5): confirmar

### 63530 · Temas

- Cuerpo-mente-emociones | guiones como separador, ¿«Cuerpo, mente y emociones»? además es título de enlace a /temas/cuerpo-mente-emociones/
- descripciones de las cajas de imagen | el meta _elementor_data las devuelve vacías: si el contenido renderizado las muestra, vienen de otro origen; no verificado

### 63631 · Cien años de Br. David

- Esta frase de E.E. Cummings | normativo «E. E. Cummings» (el autor firmaba «e. e. cummings»)
- Monasterio de Mount Saviour, en New York | «Nueva York» en castellano
- Br. David propone a la gratitud como clave | mejor «propone la gratitud»
- una carta por el Día de Gracias | en el mismo texto «Día de Acción de Gracias»: unificar
- Buen Día / Educando a Nuestro Futuro | mayúsculas, juego con el título del video y nombre del evento
- Charla TED: «¿Quieres ser feliz?» | se pasó a voseo («¿Querés ser feliz?») aunque es traducción del título de la charla: confirmar
- comillas de los seis mensajes de Br. David | se pasaron a latinas por la regla 4, aunque son citas (regla 5): confirmar; las internas 'nosotros' pasan a “ ”
- Años ‘60 / ‘70 | se eligió «años 60» y «años 70»; la tabla admite también «sesenta»
- Títulos de pestañas «1-», «2-», «3-», «4-» | guion tras el número, estilo
- Artículos destacados (tpg-grid-layout) | widget dinámico de entradas, su texto no está en el contenido de la página: sin revisar
- carruseles de mosaico y de mensajes | imágenes y slides sin texto propio

### 63656 · Espiritualidad

- Nuestra relación con el Ser / Realidad Última / Él | mayúsculas de estilo
- Misma regla de voseo | se aplicó («Descubrí», «deseás», «podés», «Visitá»)
- página duplicada /temas-1/espiritualidad/ | ver tabla del análisis: parece duplicada; no se tocó

### 63692 · Bienestar

- Cuerpo-mente-emociones (título del ítem y del enlace) | guiones como separador; ¿«Cuerpo, mente y emociones»? Decisión de contenido
- Nuestra Tienda Online (carácter de ancho cero \u200b) | se elimina junto con la mayúscula en el reemplazo; confirmar que no es intencional
- Si deseas / puedes: «deseas» no es forma de vos; propuesto «deseás» (la forma «querés» también serviría)
- Br. David (cita de Compasión) | se tocaron solo las comillas del texto citado (« » y “ ” internas), no el contenido
- Nuestra relación con el propio ser / Compasión etc. | los ítems enlazan a /temas/... (atencion-plena, cuerpo-mente-emociones, compasion): no se verificó que los enlaces respondan (solo lectura del conector)

### 63696 · Vínculos

- Br. David define al amor como el sí a esta pertenencia mutua. | régimen: «define el amor como»; "define al amor" es admisible, no se cambia
- Descubrir nuestro verdadero Ser es sabernos una parte viva del Universo. | ¿«universo» minúscula, «Ser» mayúscula? Decisión de estilo
- de nuestro planeta” (Br. David) | falta punto final (las otras descripciones lo llevan); no agregado por tratarse de cita de Br. David
- Visita la Tienda / Nuestra Tienda Online | si «Tienda» fuera nombre propio (la tienda de la Fundación) se dejaría con mayúscula; se aplicó minúscula según el análisis

### 63980 · Noche de la Gratitud

- Brother David Steindl-Rast / «Brother David ha dedicado décadas» / «100 años de Brother David» | Brother David solo en inglés; en español correspondería «Hermano David» o «Br. David»: decidir cuál (incluye el título del bloque y el pie de la cita)
- 19:00 hs vs 19:30 hs | las horas no coinciden entre bloques; se cambió «hs» por «h» pero no la hora. Además: ¿formato «19.30 h» (como el ejemplo 9.30 h) en lugar de «19:30 h»?
- Museo Xul Solar, Buenos Aires / Viernes 17 de julio (bloque oculto) | dice presencial en museo mientras el encabezado dice «Online»; verificar el dato
- Evento del 17 de julio (2026) ya pasado, página modificada el 24/07 | contenido probablemente desactualizado: revisar «Reservá tu lugar»/«Esto fue lo que pasó»
- Lorem ipsum (x4 bajo «apertura», «introspección», «el puente», «cierre colectivo») | texto de relleno en bloque oculto; completar o borrar
- Son los agradecidos los que son felices.» | el punto está dentro de la comilla (cita completa); el análisis pide ponerlo después. Cita de Br. David: no se movió
- Es autora de Donde vive el asombro. Prácticas... / Ana despierta | títulos de libros sin cursiva ni comillas; decisión de formato
- Realizó un postgrado | «postgrado» se acepta; se prefiere «posgrado». No cambiado
- fundación vivir agradecidos (todo en minúscula) | si no hay text-transform CSS, sería «Fundación Vivir Agradecidos»; verificar en pantalla
- Recorrés el camino de estas noches y te sumás / Esta noche los invitamos | registro mezclado vos/ustedes y frase rara; propuesta «Recorré el camino... y sumate»; decisión de contenido
- Escritora ... Mujeres en Acción, Global Compassion Coalition, Ed. Bergerac | no tocados
- Textos en bloque oculto o con text-transform | varios textos (p. ej. «la experiencia», «fecha») pueden verse en mayúsculas por CSS
- Menciones a widgets dinámicos | no hay loop-grid ni shortcodes en esta página

### 64008 · home 2026

- La PAUSA de los VIERNES | el nombre de la actividad es «La Pausa de los Viernes»; no se cambió por posible text-transform/decisión de diseño (el título «La ESPIRAL de la VIDA» sí, por el texto alternativo del banner)
- quiero sumarme → / Quiero ser parte → / conocer más / RECIBIR ACCESO → / Quiero sumarme (botón) | mayúsculas inconsistentes en botones/enlaces
- Agradecer lo recibido: Honrar... / Celebrar lo que es: Salir... / Confiar en lo que viene: Soltar... | mayúscula tras dos puntos (norma: minúscula); decisión de estilo
- Fernanda Duran (x2) | ¿«Durán»? confirmar la grafía
- Maite Moreno Ugartemendia | en /la-pausa-de-los-viernes/ figura «Ugartemendía»; confirmar
- Bloque 12 de julio / contador «Faltan... para el Día de la Gratitud» / Br. David cumplió 100 años (oculto) | cuenta regresiva vencida (12/07/2026); conviene borrar o actualizar
- El taller del 4 de julio es gratuito y no requiere ningún compromiso previo | taller de julio de 2026 ya pasado: quitar o actualizar (bloque visible)
- Frase del Día | cambiado a «Frase del día» (concuerda con otras páginas); dos títulos internos _title no se tocan
- home 2026 (título) | título interno de la página, no visible; no cambiado
- Entrada de blog en loop-grid / cards («Leer más »», «Cargar más»), formulario Perfit (html) y emojis | contenido de widgets dinámicos y script externo: no revisado ni corregido
- «—William Sloane Coffin» | falta espacio tras la raya; no cambiado (cita)
- Br. David dentro de cita/hermano David | «hermano David» pasa a «Hermano David» por marca


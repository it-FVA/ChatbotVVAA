# Correcciones chicas al sitio viviragradecidos.org (9/12/2026)

Origen: auditoría `notfair-seo-geo-sitio-2026-12-09.md`, secciones 2.3, 2.4, 2.6 y 5.1. Autorizó Franco el 9/12/2026 («hacé las correcciones chicas»).
Herramientas: MCP de WordPress.com (sitio 235490878) y MCP de Elementor. Verificación de cada cambio con `curl -A "Mozilla/5.0"` sobre la página publicada.
Regla: nada se borró; todo cambio tiene su valor anterior en este archivo para poder volver.

## 0. Backup previo

Jetpack Backup (`wpcom-jetpack-backup rewind_status`): estado `active`, última copia **2026-12-08 15:18:36**, último intento `finished` sin fallo, 866 copias desde 2024-07-27. Ninguna copia se restauró.

## 1. Cambios hechos

### 1.1 Ajustes del sitio

| Campo | Antes | Después | Verificado |
|---|---|---|---|
| Lema (`blogdescription`) | `viviragradecidos.org` | `Gratitud y enseñanzas de Br. David Steindl-Rast en español` | `<title>` de portada: «Vivir Agradecidos – Gratitud y enseñanzas de Br. David Steindl-Rast en español»; `og:description` igual |
| Description de portada en Jetpack SEO (`advanced_seo_front_page_description`) | vacío | `Fundación Vivir Agradecidos: gratitud y enseñanzas de Br. David Steindl-Rast en español. Encuentros, prácticas, libros y la Frase del día.` (138 caracteres) | meta description de `/` |

### 1.2 Meta description por página (meta `advanced_seo_description`, campo SEO de Jetpack)

Todas estaban vacías (por eso Jetpack mostraba el extracto automático con shortcodes). Textos redactados a partir del contenido real de cada página, leído con curl antes de escribir.

| Página | ID | Antes (lo que se mostraba) | Después | Largo |
|---|---|---|---|---|
| `/` | 64008 | «Encuentros, prácticas y experiencias… Este julio celebramos el Mes de la Gratitud y los 100 años de Br. David.» | `Fundación Vivir Agradecidos: gratitud y enseñanzas de Br. David Steindl-Rast en español. Encuentros, prácticas, libros y la Frase del día.` | 138 |
| `/hno-david-steindl-rast/` | 46 | `[smartslider3 slider="131"] [lgc_column…` | `Hermano David Steindl-Rast, monje benedictino y maestro de la gratitud: biografía, artículos, videos, libros en español y sus visitas a Sudamérica.` | 147 |
| `/quienes-somos/` | 224 | `[smartslider3 slider="126"] Este sitio…` | `Vivir Agradecidos es una comunidad de habla hispana inspirada en el Hermano David Steindl-Rast que promueve la práctica de la gratitud para una vida más plena.` | 159 |
| `/contacto/` | 132 | `[smartslider3 slider="125"] Queremos…` | `Escríbenos tus preguntas, comentarios o pedidos de información a la Fundación Vivir Agradecidos: tienda, envíos, donaciones, voluntariado y acompañamiento.` | 155 |
| `/frase-del-dia/` | 700 | `[smartslider3 slider="134"] ¡Suscríbete…` | `Suscríbete gratis a la Frase del día de Vivir Agradecidos y recibe cada mañana en tu correo una frase breve que inspire tu camino de gratitud.` | 142 |
| `/libros-del-hermano-david-steindl-rast/` | 43852 | `Libros del Hermano David… [lgc_column…` | `Libros del Hermano David Steindl-Rast en español: Orientación para una vida plena, Detenernos, Mirar, Responder y Celebration, en papel, digital y audiolibro.` | 158 |
| `…/la-gratitud-corazon-de-la-plegaria/` | 352 | `La gratitud, corazón de la plegaria [lgc_column…` | `La gratitud, corazón de la plegaria, de Br. David Steindl-Rast: un libro que propone la gratitud como actitud de vida y la plegaria como respuesta del corazón.` | 159 |
| `…/articulos-hermano-david/` | 64 | texto real + `[the-post-grid id="29972"…]` | `Artículos del Hermano David Steindl-Rast en español: textos breves sobre gratitud, paz, confianza y vida espiritual para alimentar el camino de cada día.` | 153 |

Verificado con curl en las 8 URLs: `<meta name="description">` y `og:description` muestran el texto nuevo.

**Extracto de la portada** (página 64008, campo `excerpt`): la portada imprimía dos `<meta name="description">`, una de Jetpack y otra del tema Hello Elementor, que usa el extracto de la página cuando existe. Para que las dos coincidan se cambió el extracto.
- Antes: `Encuentros, prácticas y experiencias para transformar la vida cotidiana a través de la gratitud. Una pausa para detenernos, mirar y responder. Este julio celebramos el Mes de la Gratitud y los 100 años de Br. David.`
- Después: el mismo texto de la description nueva.
- Las otras 7 páginas tienen el extracto crudo vacío (se comprobó con `context=edit`), así que ahí solo imprime Jetpack y no hizo falta tocarlo.

### 1.3 Noindex en páginas utilitarias (meta `jetpack_seo_noindex`, de `false` a `true`)

Jetpack lo expone por página y además las saca del sitemap. No se cambió el estado de publicación de ninguna (siguen sirviendo como destino de formularios).

| Página | ID | Verificado (`<meta name="robots" content="noindex">`) |
|---|---|---|
| `/gracias-por-registrarte/` | 15160 | sí |
| `/donacion-exitosa/` | 27415 | sí |
| `/suscripcion-exitosa/` | 27421 | sí |
| `/donacion-no-realizada/` | 27423 | sí |
| `/contacto-gracias/` | 32888 | sí |
| `/bienvenido-al-club/` | 62345 | sí |
| `/actividades-semanales-2-ok/` | 56654 | sí (con cache-buster; la copia del edge cache de WordPress.com todavía mostraba la versión vieja) |
| `/actividades-semanales-3-ok/` | 56924 | ídem |
| `/actividades-semanales-4-ok/` | 57266 | ídem |
| `/programa-contenido/semana-1-poder-de-la-gratitud/` | 65666 | sí |
| `/programa-contenido/semana-2/` | 65632 | sí |
| `/programa-contenido/semana-3-el-poder-de-la-gratitud/` | 65730 | sí |

Valor anterior: el meta no se leyó antes de escribir; la evidencia de que no tenían noindex es la auditoría (2.1 y 2.2: utilitarias indexables y en el sitemap). Para volver: mismo meta en `false`.

### 1.4 Texto alternativo en la biblioteca de medios (campo `alt_text`, antes vacío en las 23)

| ID | Archivo | Alt nuevo |
|---|---|---|
| 59069 | orientacion-900x600-1.jpg | Tapa del libro Orientación para una vida plena, de Br. David Steindl-Rast |
| 43871 | detenernos-nuevo-600x900-1.jpg | Tapa del libro Detenernos, de Br. David Steindl-Rast |
| 43872 | mirar-600x900-sin-banner.jpg | Tapa del libro Mirar, de Br. David Steindl-Rast |
| 43873 | responder-600x900-1.jpg | Tapa del libro Responder, de Br. David Steindl-Rast |
| 43874 | confiar-600x900-1.jpg | Tapa del libro Confiar plenamente en la vida, de Br. David Steindl-Rast |
| 43875 | 600x900-03-celebration.jpg | Tapa del libro Celebration, de Br. David Steindl-Rast |
| 43876 | 600x900-04-gratitud-corazon-plegaria.jpg | Tapa del libro La gratitud, corazón de la plegaria, de Br. David Steindl-Rast |
| 43877 | plegarias-despertar-600x900-1.jpg | Tapa del libro Plegarias para el despertar, de Br. David Steindl-Rast |
| 43878 | mas-alla-de-las-palabras-600x900-1.jpg | Tapa del libro Más allá de las palabras, de Br. David Steindl-Rast |
| 43879 | 600x900-08-lo-que-creemos.jpg | Tapa del libro Lo que creemos, de Anselm Grün y Br. David Steindl-Rast |
| 43880 | 600x900-06-musica-silencio.jpg | Tapa del libro La música del silencio, de Br. David Steindl-Rast |
| 63814 | br-david-steindl-rast-1367x911-1.jpg (portada) | Retrato del Hermano David Steindl-Rast |
| 30206 | 00-david.jpg (biografía) | Retrato del Hermano David Steindl-Rast |
| 30264 | 02-madre-teresa-1.jpg (biografía) | El Hermano David Steindl-Rast con la Madre Teresa de Calcuta en las Naciones Unidas |
| 30265 | 03-thich-nhat-hanh.jpg (biografía) | El Hermano David Steindl-Rast en una marcha por la paz junto al monje budista Thich Nhat Hanh |
| 30266 | 05-ted.jpg (biografía) | El Hermano David Steindl-Rast como orador de cierre de la conferencia TED Global 2013 en Edimburgo |
| 30084 | 01-biografia.jpg (mosaico del hub) | Biografía del Hermano David Steindl-Rast |
| 30085 | 02-articulos.jpg | Artículos del Hermano David Steindl-Rast |
| 30086 | 03-videos.jpg | Videos del Hermano David Steindl-Rast |
| 30087 | 04-libros.jpg | Libros del Hermano David Steindl-Rast |
| 30088 | 05-visitas-sudamerica.jpg | Visitas del Hermano David Steindl-Rast a Sudamérica |
| 64909 | Logo_color-1.png (2024, el del pie) | Vivir Agradecidos |
| 64819 | Logo_color-1.png (2026, duplicado) | Vivir Agradecidos |

Qué se ve en el HTML publicado:
- Toman el alt de la biblioteca: la foto de Br. David de la portada (widget Imagen de Elementor) y el logo del pie (plantilla del pie). Verificado con curl.
- **No lo toman** las 11 tapas de `/libros-…/`, los 5 mosaicos de `/hno-david-steindl-rast/` y las 4 fotos de la biografía: son `<img … alt="">` escritos a mano dentro de widgets «Editor de texto» de Elementor, y ese HTML guarda su propio alt. Para que se vea hay que editar el atributo en el editor de texto o reemplazar por widgets Imagen (ver pendientes).
- La página de libros muestra 11 tapas, no 14 como decía la auditoría (contó también logos). Las fichas individuales de cada libro tienen sus propias imágenes y no se tocaron.

### 1.5 Quiénes somos (página 224): etiquetas de encabezado

Elementor MCP no permite editar widgets V3 (exige el Atomic Editor, que está desactivado en el sitio). Se escribió el meta `_elementor_data` por la API de WordPress.com con un único cambio: los seis `<h1 style="font-size: 25px">` del widget Editor de texto `4fdb4c7` pasaron a `<h2 style="font-size: 25px">` («¿Qué significa vivir agradecidos?», «Misión», «Visión», «Valores», «Líneas de acción», «Contacto»). El resto del JSON quedó idéntico (texto, estilos, imágenes, formulario). El H1 «Quiénes somos» del widget Encabezado `30ce9b6` se mantuvo.

- Antes: 7 H1, 10 H2. Después: 1 H1, 16 H2. Verificado con curl tras limpiar la caché de Elementor.
- Tamaño visual: idéntico. El tamaño lo fija el `font-size: 25px` inline y `reset.css` de Hello Elementor da a h1 y h2 el mismo peso (500) y los mismos márgenes.
- Para volver: en el mismo `_elementor_data`, reemplazar esos seis `<h2 style="font-size: 25px">…</h2>` por `<h1 style="font-size: 25px">…</h1>`.
- Los párrafos marcados como `<h2>` **no se pasaron a `<p>`**: en `reset.css` h2 es 2rem/peso 500 y p es 1rem/peso 400, así que el cambio de etiqueta cambiaría el tamaño y el peso del texto (la consigna era revertir si eso pasaba, se verificó en el CSS antes de aplicarlo). Queda como pendiente de diseño.

### 1.6 Caché

Se limpió la caché de Elementor (`elementor-clear-cache`) una vez, al final, porque la página pública seguía sirviendo el HTML viejo de Quiénes somos aunque el dato ya estaba guardado. El edge cache de WordPress.com (`X-ac: HIT`) puede seguir mostrando copias viejas unos minutos; con `?nc=…` todas las páginas muestran el estado nuevo.

## 2. No se pudo desde acá

### 2.1 Portada (página 64008): H1 «La ESPIRAL de la VIDA» y bloque del 15 de noviembre

Lo que se quería: (a) widget Encabezado `422b448` («La ESPIRAL de la VIDA») de H1 a H2; (b) ocultar el contenedor `9e13026` («hero»: texto «Este 15 de noviembre viviremos un encuentro…» y botón «NO TE QUEDES SIN TU ENTRADA») con la opción de Elementor de ocultar en escritorio, tablet y móvil.

Por qué no:
- Elementor MCP (`manage-elements`, `get-widget-schemas`) devuelve «Este sitio necesita tener activado el Atomic Editor»: los widgets V3 no se editan por esa vía.
- La vía alternativa que funcionó en Quiénes somos (escribir `_elementor_data` por la API de WordPress.com) falló dos veces en la portada con «No se ha podido actualizar en la base de datos el valor meta de _elementor_data». Primer intento con los emojis del texto como caracteres literales de 4 bytes; segundo con los emojis escapados como en el original (`\ud83d\udcbb`). El documento de la portada tiene 48 KB (el de Quiénes somos, 5 KB) e incluye un widget HTML con `<script>` de Perfit; la causa exacta (tamaño, saneado del script u otra) no se pudo confirmar. La portada quedó **sin cambios** en Elementor (se verificó que el dato guardado es idéntico al original).

Cómo hacerlo a mano (dos minutos en el editor de Elementor de la portada, página «Home 2026»):
1. Clic en el encabezado «La ESPIRAL de la VIDA» (tarjeta del evento del 15 de noviembre) → pestaña Contenido → Etiqueta HTML → H2.
2. En el panel Estructura, contenedor «hero» → Avanzado → Responsive → activar «Ocultar en escritorio», «Ocultar en tablet» y «Ocultar en móvil».
3. Actualizar.

Notas:
- El contador «Faltan … para el Día de la Gratitud» (contenedor `fe3d5b4`, «countdown», fecha 12/7/2026) **ya estaba oculto** en escritorio, tablet y móvil. La auditoría lo vio porque Elementor deja el HTML en la página aunque lo oculte; por eso sus H2 siguen en el DOM.
- La tarjeta `e0316d0` («15 DE NOVIEMBRE: EL EVENTO PRESENCIAL DEL AÑO», con el encabezado «La ESPIRAL de la VIDA» y el botón a la tienda) sigue visible y es un evento pasado. No se tocó porque la consigna pedía cambiar su etiqueta, no ocultarla. Decisión de Franco.
- Para el H1 de la portada: ningún encabezado existente describe el sitio («Sumate a nuestras actividades», «¡Br. David cumplió 100 años!», «¿No sabés por dónde empezar?», «Frase del día», «Recibí todas las novedades»). No se inventó contenido. Con el cambio manual del punto 1 la portada quedaría sin H1; si se quiere uno, hay que escribirlo (por ejemplo sobre «Sumate a nuestras actividades» o en el hero).
- Copia del `_elementor_data` original de la portada: `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\home_elementor_data.json` (carpeta temporal; el servidor nunca cambió).

### 2.2 Quiénes somos: párrafos marcados como H2

No se pasaron a `<p>` por el cambio visual (ver 1.5). Opciones: en el editor de texto cambiar `<h2>` por `<p>` y compensar el tamaño con el estilo del widget, o aceptar el cambio de tamaño. Mismo caso en la biografía (`/hno-david-steindl-rast/biografia/`), que no estaba en la lista.

### 2.3 Alt de imágenes dentro de editores de texto

Las 20 imágenes listadas en 1.4 como «no lo toman» siguen con `alt=""` en el HTML. El alt de la biblioteca ya está cargado, así que al reinsertarlas como widget Imagen (o al editar el atributo en el editor de texto) queda resuelto.

## 3. Páginas con «[» en la description o el extracto (sin tocar)

Fuente: listado de las 130 páginas publicadas (`wpcom-mcp-pages-list`, campo `excerpt`, que es el extracto automático que Jetpack y el tema usan cuando no hay description). Las 7 marcadas con ✅ ya tienen description propia (1.2), pero su extracto automático sigue con shortcode.

| ID | URL |
|---|---|
| 46 ✅ | /hno-david-steindl-rast/ |
| 224 ✅ | /quienes-somos/ |
| 132 ✅ | /contacto/ |
| 700 ✅ | /frase-del-dia/ |
| 352 ✅ | /libros-del-hermano-david-steindl-rast/la-gratitud-corazon-de-la-plegaria/ |
| 66014 | /politica-de-privacidad/politica-de-privacidad-youtube/ (es un `[&hellip;]` de corte, no un shortcode) |
| 65516 | /club-de-lectura-el-padrenuestro/ |
| 64882 | /mes-de-la-gratitud/ |
| 64047 | /br-david-nos-habla-de-la-naturaleza/ |
| 64043 | /br-david-nos-habla-de-la-paz/ |
| 64045 | /br-david-nos-habla-de-la-pertenencia/ |
| 64041 | /br-david-nos-habla-del-misterio/ |
| 64039 | /br-david-nos-habla-de-la-confianza/ |
| 64466 | /br-david-nos-habla-de-la-gratitud/ |
| 64250 | /un-regalo-para-br-david-al-cumplir-100-anos/ |
| 63980 | /noche-de-la-gratitud/ |
| 63169 | /la-pausa-de-los-viernes/tu-voz/ |
| 62602 | /respiracion-y-movimiento-yoga/ |
| 62345 | /bienvenido-al-club/ (ahora noindex) |
| 61258 | /donaciones-impacto/ |
| 61189 | /circulo-de-gratitud/ |
| 61173 | /comunidad-de-practica/ |
| 61194 | /club-de-lectura/ |
| 58959 | /ecos-podcast/ |
| 59056 | /libros-del-hermano-david-steindl-rast/orientacion-para-una-vida-plena/ |
| 58736 | /regala-libros-de-gratitud-de-brother-david/ |
| 57266 | /actividades-semanales-4-ok/ (ahora noindex) |
| 56114 | /actividades-semanales/ |
| 56102 | /registrate-aqui/ |
| 55970 | /historia-noche-de-la-gratitud/ |
| 54206 | /nuestra-alma-y-el-mundo/ |
| 53364 | /inspiracion-para-acompanar-tu-camino/ |
| 45042 | /la-pausa-de-los-viernes/ |
| 44108 | /libros-del-hermano-david-steindl-rast/confiar-plenamente-en-la-vida/ |
| 44047 | /libros-del-hermano-david-steindl-rast/responder-tercer-paso-gratitud/ |
| 42096 | /nuestros-columnistas/ |
| 38852 | /practicandolagratitud/ |
| 38042 | /libros-del-hermano-david-steindl-rast/plegarias-para-el-despertar/ |
| 35723 | /donaciones-argentina/ |
| 34645 | /libros-del-hermano-david-steindl-rast/mirar-segundo-paso-gratitud/ |
| 30886 | /bienvenido-a-vivir-agradecidos/ |
| 30829 | /terminos-y-condiciones/ |
| 30183 | /columnistas/hugo-mujica/hugo-mujica-reflexiones-sobre-el-evangelio-dominical/ |
| 30179 | /columnistas/hugo-mujica/hugo-mujica-conversaciones-con-br-david/ |
| 28177 | /libros-del-hermano-david-steindl-rast/lo-que-creemos-grun-steindl-rast/ |
| 28166 | /libros-del-hermano-david-steindl-rast/detenernos-primer-paso-gratitud/ |
| 27344 | /donacion-unica/ |
| 27317 | /donaciones/ |
| 22195 | /temas-1/revincularnos-con-la-naturaleza/ |
| 22193 | /temas-1/espiritualidad/ |
| 22188 | /temas-1/comunidad/ |
| 22186 | /temas-1/detenernos-mirar-responder/ |
| 22182 | /temas-1/gratitud/ |
| 22181 | /temas-1/crisis-y-oportunidad/ |
| 22179 | /temas-1/ampliar-la-mirada/ |
| 21647 | /hno-david-steindl-rast/visitas-a-sudamerica/ |
| 21803 | /hno-david-steindl-rast/visitas-a-sudamerica/visita-a-sudamerica-2016/ |
| 13716 | /columnistas/jose-chamorro/ |
| 7446 | /libros-del-hermano-david-steindl-rast/celebration-brother-david-in-patagonia/ |
| 6648 | /temas-1/cuidado-de-la-tierra/ |
| 5509 | /columnistas/ |
| 2273 | /libros-del-hermano-david-steindl-rast/la-musica-del-silencio/ |
| 1675 | /temas-1/vivir-el-presente/ |
| 769 | /temas-1/dialogo-interreligioso/ |
| 749 | /libros-del-hermano-david-steindl-rast/mas-alla-de-las-palabras/ |
| 642 | /temas-1/vida-en-plenitud/ |

Aclaración: muchas de estas tienen `[&hellip;]`, que es el corte normal del extracto de WordPress y no un shortcode; las que muestran código son las de `[smartslider3 …]`, `[lgc_column …]` y `[the-post-grid …]`. Se listan todas porque el criterio pedido fue el corchete. Las dos páginas de Artículos (64) y Libros (43852) no aparecen porque su extracto automático corta antes del shortcode.

## 4. Otros pendientes detectados

- `/semana-4-el-poder-de-la-gratitud/` (65813) está en la raíz, no bajo `/programa-contenido/`, y `/programa-contenido/recorrido/` (65661) y `/programa-contenido/` (65232) son de la misma serie: candidatas a noindex, no se tocaron por estar fuera de lo pedido.
- `/noche-de-la-gratitud/gracias-streaming/` (65185) es otra página de «gracias» indexable.
- Elementor: si se activa el Atomic Editor (WP Admin → Elementor → Ajustes → Atomic Editor), `manage-elements` podría editar encabezados por API; es un cambio de configuración del sitio y no se hizo.
- `/hno-david-steindl-rast/` tiene un segundo H1 que envuelve todo el mosaico (`<h1 style="text-align: center;font-size: 20px">` abierto en un editor de texto y cerrado en otro). No estaba en la lista; mismo tratamiento que Quiénes somos si se quiere corregir.

## Portada, hecho el 9/12 a la noche desde el editor de Elementor (Chrome de Franco)

La escritura por API no era viable (el filtro del servidor le sacaría el script de Perfit a la página). Se hizo en el editor, con la API interna del editor para los ajustes y el botón Publicar:

| Elemento | Qué | Antes | Después |
|---|---|---|---|
| `9e13026` (hero: imagen, «Este 15 de noviembre…», botón «NO TE QUEDES SIN TU ENTRADA») | Adaptabilidad → ocultar | visible | oculto en escritorio, tableta y móvil (no se borró: Estructura → hero → Avanzado → Adaptabilidad para volver) |
| `e0316d0` (tarjeta «15 DE NOVIEMBRE: EL EVENTO PRESENCIAL DEL AÑO · La ESPIRAL de la VIDA») | Adaptabilidad → ocultar | visible | oculto en los tres |
| `422b448` (encabezado «La ESPIRAL de la VIDA») | etiqueta HTML | H1 | H2 (sigue oculto con su tarjeta; así el HTML tiene un solo H1) |
| `5f07634` (encabezado «Sumate a nuestras actividades») | etiqueta HTML | H2 | H1 provisorio hasta que contenido escriba un título que diga qué es el sitio |

Verificado en la página publicada: un solo H1 («Sumate a nuestras actividades»), la portada arranca en la grilla de actividades, el script de Perfit sigue (2 referencias a myperfit), HTTP 200, description nueva. El contador `fe3d5b4` ya estaba oculto.

# Los 31 plugins que quedan en el staging — qué hace cada uno, dónde se usa, y cuáles siguen en duda

*24/9/2026 (madrugada). Staging en 31 activos después de borrar los 25 inactivos. Evidencia: rastreo de las 205 páginas del sitemap clasificando cada una (hecha con Elementor o no, qué plugin renderiza, si está en el menú), búsqueda de shortcodes en el contenido, y el panel de WordPress.*

## El hallazgo que ordena todo: el sitio tiene dos capas

**198 de las 205 páginas están hechas con Elementor.** Pero **solo 24 están en el menú** del sitio. Las otras **181 son páginas huérfanas**: nadie llega a ellas salvo por un link viejo o por Google. Son la estructura anterior del sitio: `/temas-1/…`, `/columnistas/hugo-mujica/`, `/secciones/`, `/videos-destacados/`, `/nuestras-actividades/`, `/home-new/`, `/frase-del-dia/`, las visitas a Sudamérica de 2013 y 2014, fichas de libros, y decenas de páginas de eventos y retiros pasados.

Eso cambia la pregunta sobre varios plugins. **Smart Slider está en 39 páginas, pero solo 2 del menú. Lightweight Grid Columns en 57, solo 3 del menú. The Post Grid en 52, solo 2 del menú.** No es que "se usan mucho": están atrapados en páginas que ya no forman parte del sitio. Si las 181 huérfanas se archivan (o se redirigen), tres plugins pasan de "se usan en 150 lugares" a "se usan en 7 páginas", y esas 7 se pueden rehacer con lo que Elementor Pro ya trae.

**Recomendación de fondo:** antes de seguir con plugins, hacer una **auditoría de páginas**: exportar las 181 huérfanas con su fecha y sus visitas del último año (Jetpack Stats las tiene), y decidir con Julián cuáles se archivan. Es la limpieza que de verdad deja el sitio óptimo: menos páginas, menos plugins, menos superficie, y Google deja de indexar cosas de 2013.

## Los 31, uno por uno

Veredictos: **Base** (imprescindible o lo gestiona WordPress.com) · **Se queda** (uso real y sin reemplazo razonable) · **En duda** (uso real pero solo en páginas viejas, o reemplazable por algo que ya está pagado) · **Julián** (depende de una respuesta suya).

### Base del sitio (9)

| Plugin | Qué hace | Cómo se conecta | Veredicto |
|---|---|---|---|
| **Elementor** | El constructor visual con el que están hechas 198 páginas. | Cada página es una plantilla de Elementor. Sin él, el sitio no existe. | **Base** |
| **Elementor Pro** | La versión paga: cabecera y pie del sitio (Theme Builder), widget de formularios, sliders, galerías, grillas de entradas, popups. | Cabecera y pie del sitio son plantillas de Elementor Pro (verificado). **Ya incluye lo que hacen Smart Slider, Envira, The Post Grid, Contact Form 7 y Lightweight Grid Columns.** | **Base**, y la clave para reemplazar a otros |
| **Jetpack** | Conexión con WordPress.com: backups, escáner de seguridad, estadísticas, newsletter, CDN de imágenes. | Lo gestiona WordPress.com; no se puede ni conviene sacar. El newsletter que queremos usar es de acá. | **Base** |
| **Akismet** | Filtro de spam en comentarios (hay 55 en moderación). | Gestionado por WordPress.com. | **Base** |
| **Gutenberg** | El editor de bloques de desarrollo. | Lo instala WordPress.com con el plan. No se toca. | **Base** |
| **Page Optimize** | Combina y minimiza CSS/JS para cargar más rápido. | De WordPress.com. Cuanto menos plugins, mejor trabaja. | **Base** |
| **Agente de WordPress** | El asistente de IA del panel de WordPress.com. | De WordPress.com. No afecta al sitio público. | **Base** |
| **Born To Give Core** | Registra los tipos de contenido del tema (Events, Team, Testimonials, Gallery) y sus opciones. | El tema activo **es Born To Give**; si se saca, el tema pierde funciones y esos contenidos desaparecen del panel. | **Base** mientras el tema sea este (ver "el tema" abajo) |
| **borntogive vc elements** | Los elementos del tema para Visual Composer, el constructor anterior a Elementor. | Se carga con el tema. **Visual Composer ya no está instalado**, así que estos elementos no renderizan nada; queda por compatibilidad con el tema. | **En duda**: probar desactivarlo en staging; si el tema no se queja, se va |

### Publicación y contenido (8)

| Plugin | Qué hace | Dónde se usa | Veredicto |
|---|---|---|---|
| **Editor clásico** | Devuelve el editor de texto tradicional (TinyMCE) en lugar de bloques. | Preferencia del equipo para escribir entradas. Julián decide. | **Julián** |
| **Widgets clásicos** | Devuelve la pantalla clásica de widgets en el panel. | Solo afecta al panel. Con Elementor, las barras laterales no se usan (0 widgets renderizados en 205 páginas). | **En duda**: casi seguro sobra |
| **Citatly – Daily Quote** | Frase del día: tipo de contenido "Quotes" con campo Autor y rotación diaria. | 6 frases cargadas en julio, programadas a las 06:00. **La frase de la portada no es de acá** (es un tipo muerto). Candidato para las 365. | **Se queda** (o entradas comunes si la frase va por newsletter; decide Julián) |
| **Missed Schedule Post Publisher** | Publica las entradas programadas que WordPress se saltea (pasa cuando no hay visitas a la hora exacta). | Necesario para las 365 frases programadas. | **Se queda** |
| **The Post Grid** | Grillas de entradas por shortcode. | 52 páginas; en el menú solo **Videos** y **Artículos de Br. David**. | **En duda**: Elementor Pro tiene el widget "Posts" que hace lo mismo. Rehacer esas 2 páginas y archivar las otras 50 → se va |
| **Smart Slider 3** | Sliders/carruseles con imágenes. | 39 páginas; en el menú solo **Sobre Br. David** y **Quiénes somos** (el hero de cada una). | **En duda**: Elementor Pro tiene Slides. Rehacer 2 heros → se va |
| **Lightweight Grid Columns** | Columnas por shortcode `[lgc_column]`, de antes de Elementor. | 57 páginas; en el menú solo **Sobre Br. David**, **Quiénes somos** y **Libros**. | **En duda**: en una página de Elementor las columnas son nativas. Rehacer 3 → se va |
| **Envira Gallery** | Galerías de fotos. | 20 galerías creadas, pero **solo una página la muestra** (Fotos Sudamérica 2013, huérfana). | **En duda**: Elementor Pro tiene galerías. Si se archiva esa página → se va |

### Formularios y contacto (4)

| Plugin | Qué hace | Dónde se usa | Veredicto |
|---|---|---|---|
| **Contact Form 7** | Formularios de contacto. | 7 formularios; renderiza en **Contacto**, **Quiénes somos**, y las páginas de "suscripción exitosa" y "bienvenido". | **En duda**: Elementor Pro tiene formularios con los mismos campos y envío por mail. Rehacer 2-4 formularios → se van CF7 y su Redirection |
| **Redirección a Contact Form 7** | Después de enviar un formulario de CF7, redirige a una página (por eso existen "suscripción exitosa" y "bienvenido"). | Depende de CF7. | **Va con CF7** |
| **WPForms Lite** | Otro plugin de formularios. | 4 formularios creados; **ninguno renderiza en ninguna de las 205 páginas**. "Inscripción Mes de la gratitud" se editó hace poco: puede estar en una página nueva no publicada o en un popup. | **Julián**: ¿lo usa para algo? Si no, se va |
| **WP Mail SMTP** | Hace que los mails del sitio (formularios, avisos) salgan por un servidor de correo real y no se vayan a spam. | Todos los formularios dependen de esto. | **Se queda** |

### Eventos, tienda y campos (5)

| Plugin | Qué hace | Dónde se usa | Veredicto |
|---|---|---|---|
| **Modern Events Calendar Lite** | Calendario de eventos: tipo de contenido "Eventos" con fecha, lugar, inscripción. | **145 eventos cargados**, pero las páginas de actividades del menú están hechas a mano en Elementor, sin calendario. Tiene una vulnerabilidad alta abierta desde julio de 2025 (hay actualización). | **Julián**: ¿siguen cargando eventos? Si no, los 145 se exportan como archivo y el plugin se va. Mientras tanto, **actualizarlo ya** |
| **MEC Fluent-view Layouts** | Diseños extra para el calendario. | Depende de MEC. | **Va con MEC** |
| **WooCommerce** | Tienda: productos, carrito, pedidos, pagos. | 68 productos y 1.403 pedidos históricos. **La tienda actual vive en tienda.viviragradecidos.org (otro sitio)**; acá solo renderiza `/mi-cuenta/`. Es el plugin más pesado del sitio (carga CSS/JS en las 205 páginas). | **Julián**: si ya no se vende nada acá, se exportan pedidos y productos como respaldo y se va. Gran ganancia de velocidad |
| **Advanced Custom Fields** | Campos personalizados para tipos de contenido. | No hay grupos de campos visibles en el rastreo público. Hay que ver en ACF → Grupos de campos si existe alguno. | **En duda**: si no hay grupos, se va |
| **Meta Box** | Lo mismo que ACF, otro framework. | Ídem. Dos frameworks para lo mismo: queda uno o ninguno. | **En duda** |

### Infraestructura y mantenimiento (5)

| Plugin | Qué hace | Dónde se usa | Veredicto |
|---|---|---|---|
| **Code Snippets** | Ejecuta fragmentos de PHP/CSS/JS sin tocar el tema. | 7 snippets: 5 son ejemplos de fábrica, 1 de WooCommerce ("Quitar intervalo en productos variables") y 1 reciente ("Formulario de acceso – El Poder de la Gratitud"). Carga en todas las páginas. | **Se queda**, pero borrar los 5 ejemplos y revisar los 2 reales. Va a servir para el snippet de Citatly |
| **301 Redirects** | Redirecciones de URLs viejas a nuevas, y registro de 404. | Es lo que va a hacer falta al archivar las 181 páginas huérfanas. | **Se queda** |
| **Smart Custom 404** | Página de error 404 personalizada. | Liviano. | **Se queda** |
| **GTM4WP** | Inserta Google Tag Manager (mediciones, píxeles). | En todas las páginas. Es la analítica del sitio. | **Se queda** |
| **WP Activity Log** | Registro de quién hizo qué en el panel. | Único registro de actividad que quedó (Stream se fue). | **Se queda** |

## El tema

**Born To Give** es un tema de 2018 hecho para Visual Composer, y hoy el sitio no usa nada de él salvo el login y la compatibilidad: cabecera, pie y todas las páginas son Elementor. El tema recomendado para un sitio 100% Elementor es **Hello Elementor** (el oficial, gratuito, mínimo). Cambiar el tema no es urgente y no se hace en esta pasada, pero es el paso que permite sacar Born To Give Core y vc elements, y aliviar el CSS que el tema carga en cada página. Se prueba en staging cuando las páginas huérfanas ya no estén.

## Resumen: a dónde se puede llegar

Con las respuestas de Julián y la auditoría de páginas, el sitio puede quedar en **unos 16 plugins**: los 9 de base (con Hello Elementor, 7), Citatly, Missed Schedule, WP Mail SMTP, Code Snippets, 301 Redirects, 404, GTM4WP, WP Activity Log, y el Editor clásico si el equipo lo quiere. Todo lo demás lo hace Elementor Pro, que ya está pagado.

## Dos datos más (24/9, madrugada)

**El calendario MEC no tiene parche.** El botón "Corregir amenaza" del escáner de WordPress.com **no actualiza el plugin: lo borra** (el cuadro lo dice: "Jetpack Scan eliminará el archivo o el directorio afectados"). La 6.2.5 es la última versión Lite y la vulnerabilidad alta está abierta desde mayo de 2025. Opciones: sacarlo (los 145 eventos quedan en la base, sin mostrarse; hoy tampoco se muestran en ninguna página del menú) o pagar MEC Pro. **La respuesta de Julián decide; hasta entonces no se toca.** Si es "ya no cargamos eventos", el "Corregir" en producción hace exactamente lo que queremos.

**Línea de base de rendimiento de producción (portada, 24/9 00:30, prueba del panel de WordPress.com, móvil):** **73/100 · "Necesita mejorar"**. First Contentful Paint 3,16 s (pobre; bueno es < 1,8), Largest Contentful Paint 3,27 s, Time to First Byte 1,86 s, Total Blocking Time 0,26 s, Cumulative Layout Shift 0. Página de **4 MB**. Recomendaciones que apuntan directo a los plugins: CSS sin usar 341 KiB, JavaScript sin usar 931 KiB, recursos que bloquean el renderizado 3,3 s, trabajo del hilo principal 2,5 s. Es el "antes"; se vuelve a medir después de cada paso.

## Orden propuesto

1. **Mañana, producción, dos clics de seguridad:** desactivar Cleverwise y amr shortcode (riesgo alto, cero uso), actualizar MEC.
2. **Reunión con Julián:** las 6 preguntas (WPForms, eventos, tienda, campos, editor/widgets clásicos) + la idea de archivar las páginas huérfanas.
3. **Auditoría de páginas:** lista de las 181 huérfanas con visitas del último año; decidir con Julián; archivar + redirigir con 301 Redirects.
4. **Rehacer con Elementor Pro** las 7 páginas del menú que dependen de Smart Slider, Post Grid, LGC y CF7 (Sobre Br. David, Quiénes somos, Libros, Videos, Artículos, Contacto, y los formularios). Después, desactivar esos 5 plugins.
5. **Tema:** probar Hello Elementor en staging.
6. **Pasar a producción** en el mismo orden, y borrar los inactivos.

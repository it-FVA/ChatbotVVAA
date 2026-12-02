# Plugins de viviragradecidos.org — análisis de impacto

*23/9/2026. 66 plugins instalados (56 activos, 10 inactivos). Evidencia: siete páginas públicas cargadas en el navegador (portada, un artículo, Círculo de Gratitud, Donaciones, Ecos, Videos de Br. David, Temas), mirando qué plugins cargan CSS/JS y qué elementos dejan en el HTML; más los tipos de contenido que el sitio expone por API (`/wp-json/wp/v2/types`).*

**Regla:** nada se desactiva en producción. Todo se prueba primero en el **sitio de staging de WordPress.com** (plan Business: Hosting → Sitio de staging), de a tandas, mirando portada, un artículo, Círculo de Gratitud, Donaciones y la Frase del día entre tanda y tanda.

## Qué dice la evidencia

Cargan archivos en **todas** las páginas públicas: Elementor, Elementor Pro, Jetpack, WooCommerce, Contact Form 7, WPForms Lite, WP Popups Lite, Code Snippets, GTM4WP, Enable jQuery Migrate Helper, Gutenberg, Lightweight Grid Columns, Super Post, The Post Grid (y Akismet en los artículos). Que carguen no prueba que se usen, prueba que **cuestan** (cada uno es CSS y JS en cada visita).

Dejan elementos reales en la página: **The Post Grid** (la grilla de la página Videos de Br. David); **Elementor** (todo el sitio está hecho con él: la portada son widgets de Elementor, incluida la Frase del día, que es un widget "Posts" que muestra el tipo de contenido `frase`). El formulario "Recibí todas las novedades" de la portada **no es de ningún plugin de formularios**: es el HTML de MyPerfit pegado a mano. En las siete páginas no apareció ningún formulario de Contact Form 7 ni de WPForms, ningún calendario de MEC, ninguna galería de Envira, ningún slider, ningún mapa, ningún popup visible.

Tipos de contenido registrados por plugins: `frase` (Frase del día; sin API, probablemente de **Citatly**), `mec-events` (Modern Events Calendar), `envira` (galerías), `product` (WooCommerce, con archivo en `tienda-vieja`: la tienda actual está en `tienda.viviragradecidos.org`, otro sitio), `wppopups-templates`.

## Columna A — Borrar directo (ya están inactivos, 9)

Flexible Posts Widget · Happy Elementor Addons · HTTP/HTTPS Removal · Metricool · Rank Math SEO · The Post Grid Pro · Toolset Types · WordPress Quotes · Youtuber.

Están desactivados y el sitio funciona sin ellos desde hace tiempo. Cero riesgo. Borrarlos saca código viejo del servidor.

## Columna B — Desactivar en staging, riesgo bajo (14)

Herramientas de una vez o de desarrollo que no deberían vivir activas en producción, y duplicados donde queda uno:

- **Theme Check**, **Easy Theme and Plugin Upgrades**, **Importador de WordPress**, **Better Search Replace**, **Search & Replace Everything**, **Loco Translate** — se activan el día que se necesitan y se vuelven a desactivar.
- **LightStart (modo mantenimiento)** — el sitio está público, así que no está en uso.
- **Anti-Malware (GOTMLS)** — ya desactivado el 23/9; se borra.
- **Stream** — hay dos registros de actividad; queda **WP Activity Log** (más completo) y Stream se va.
- **Antispam Bee** — hay dos antispam; queda **Akismet** (lo gestiona WordPress.com) y Antispam Bee se va.
- **Cleverwise Daily Quotes**, **VR-Frases** — dos de los cuatro plugins de frases. La Frase del día de la portada usa el tipo `frase`, que no es de ninguno de estos dos. Prueba en staging: desactivar y ver que la Frase del día siga.
- **Perfit WooCommerce** — sincroniza la tienda de WooCommerce con Perfit; la tienda ya no está en este sitio (ver WooCommerce en C) y Perfit se está reemplazando.
- **Enable jQuery Migrate Helper** — es un parche transitorio de 2020. Prueba: desactivar y mirar la consola del navegador en portada y artículo; si no hay errores, se va.

## Columna C — Probablemente sobra, confirmar con Julián (24)

Cada uno tiene una pregunta concreta que responde Julián o una prueba en staging:

- **Contact Form 7 + Redirección a CF7** y **WPForms Lite** — dos plugins de formularios y en las páginas visitadas no hay formularios de ninguno (el de novedades es Perfit). *Pregunta:* en el panel, ¿Contact → Formularios y WPForms → Todos los formularios tienen algo en uso? Elementor Pro ya trae formularios. Lo probable: se van los dos.
- **WooCommerce** — la tienda vive en `tienda.viviragradecidos.org` (otro sitio); acá quedó el archivo `tienda-vieja`. *Pregunta:* ¿queda algún producto o pago en este sitio (donaciones)? Si no, se va, y con él Perfit WooCommerce. Es el plugin más pesado del sitio.
- **Modern Events Calendar Lite + MEC Fluent-view Layouts** — el tipo `mec-events` existe, pero las páginas de actividades están hechas en Elementor, sin calendario. *Pregunta:* ¿alguien carga eventos en MEC todavía? Si no, se van los dos.
- **Envira Gallery** — hay galerías creadas. *Pregunta:* ¿alguna página las muestra? Prueba: desactivar en staging y recorrer Nosotros, Cien años, Biografía.
- **Smart Slider 3** y **Slide Anything** — dos sliders, ninguno aparece en las páginas visitadas. Smart Slider además se peleaba con Anti-Malware por el buffer de salida. Prueba en staging.
- **WP Go Maps** — ningún mapa en las páginas visitadas. *Pregunta:* ¿hay un mapa en alguna página de retiro o evento?
- **WP Popups Lite** — carga en todas las páginas, no se vio ningún popup. *Pregunta:* ¿hay algún popup activo (Popups → lista)?
- **Youtube Live Stream Auto Embed** — *pregunta:* ¿se transmite en vivo todavía?
- **WPUpper Share Buttons** — no carga en ninguna página; los botones de compartir que se ven son de Elementor o Jetpack. Prueba en staging.
- **Super Post**, **Lightweight Grid Columns**, **Display Posts**, **Taxonomy List Widget**, **amr shortcode any widget**, **Custom Sidebars**, **Widgets clásicos** — siete plugins de la época en que el sitio se armaba con widgets y shortcodes. Con Elementor, las barras laterales probablemente no existen. Prueba en staging: desactivar los siete juntos y recorrer el sitio; si algo se rompe, se reactivan de a uno.
- **Born To Give Core** y **borntogive vc elements** — restos del tema anterior (Visual Composer). Aparece la cadena `vc_row` en el HTML, que puede ser CSS residual. *Pregunta:* ¿el tema activo sigue siendo Born To Give? Si el tema activo es otro (Hello Elementor o similar), se van. Si es Born To Give, se quedan hasta cambiar de tema.
- **Meta Box** y **Advanced Custom Fields** — dos frameworks de campos personalizados. *Pregunta:* ¿algún tipo de contenido (frase, eventos, productos) usa campos de uno de los dos? Prueba: abrir una frase y un producto en el editor y ver qué cajas aparecen. Queda uno.
- **Ultimate Addons for Elementor** — no carga en ninguna página visitada, lo que sugiere que ninguna usa sus widgets. Prueba en staging: desactivar y recorrer el sitio; Elementor avisa si falta un widget.
- **SSL Insecure Content Fixer** — parche de la migración a HTTPS. Prueba: desactivar y mirar que el candado siga verde en portada y artículo.

## Columna D — Se quedan (19)

**Elementor** y **Elementor Pro** (el sitio entero) · **Jetpack**, **Akismet**, **Page Optimize**, **Gutenberg**, **Agente de WordPress** (los gestiona WordPress.com; no se tocan) · **The Post Grid** (grilla de Videos) · **Citatly** (Frase del día, a confirmar en staging que es el que registra `frase`) · **Code Snippets** (carga en todo el sitio; revisar qué snippets hay, uno de ellos puede ser el que rompía la API) · **Editor clásico** (el equipo edita así) · **GTM4WP** (Google Tag Manager, mediciones) · **WP Mail SMTP** (los mails del sitio) · **301 Redirects** · **Smart Custom 404** · **Missed Schedule Post Publisher** (hace falta para las 365 frases programadas) · **WP Activity Log** (queda como único registro) · **Stream** → no (ver B).

## Hecho el 23/9 a la noche

- **Staging:** ya existía (`staging-3803-viviragradecidosdotorg.wpcomstaging.com`). Se le hizo **pull desde producción** (archivos + base) para que sea copia exacta del sitio de hoy. Producción no se tocó.
- **Tanda A aplicada en staging:** borrados los 12 inactivos (los 9 de la columna A + Anti-Malware + dos que no estaban en la lista original: ActiveCampaign y Advanced Order Export For WooCommerce). 68 → 56.
- **Tanda B aplicada en staging:** desactivados los 13 de la columna B. 56 activos → 43 activos. Portada, artículo, Círculo de Gratitud y Donaciones del staging: intactos, Frase del día igual, **cero errores en la consola del navegador** (jQuery Migrate Helper no hace falta).
- **Corrección a la columna C:** el tema activo **es Born To Give** (se ve en la pantalla de login). Born To Give Core y borntogive vc elements **se quedan** hasta que se cambie de tema.
- **Los 5 riesgos del escáner de WordPress.com (producción):** todos "plugin vulnerable, versión vieja": Enable jQuery Migrate Helper 1.4.1 (medio), Perfit WooCommerce 1.0.1 (medio), **Modern Events Calendar Lite 6.2.5 (alto, abierto desde 29/7/2025)**, **Cleverwise Daily Quotes 3.2 (alto, desde 19/5/2025)**, amr shortcode any widget 4.0 (medio). Tres son de la tanda B (ya desactivados en staging); MEC y amr son de la columna C. **Recomendación para producción, mañana:** desactivar Cleverwise (sin uso, riesgo alto) y actualizar MEC (hay actualización disponible); el resto cae con la limpieza.

### Tanda C-técnica, también hecha el 23/9 (más tarde)

**Evidencia nueva, dos pasadas sobre el staging:** (1) búsqueda de shortcodes en el contenido de páginas y artículos; (2) rastreo de las **207 páginas del sitemap** buscando las clases CSS que cada plugin deja en la página renderizada; más el panel (formularios, popups, eventos, galerías).

**Cambian de columna, se quedan (se usan de verdad):** **Smart Slider 3** (shortcode en 49 páginas + 18 artículos; el hero de "Quiénes somos" es un slider) · **Lightweight Grid Columns** (`[lgc_column]` en 68 páginas + 75 artículos) · **Envira Gallery** (20 galerías, shortcode en 14 contenidos) · **Contact Form 7 + Redirection** (7 formularios: Contacto, Donaciones, Quiero ofrecer actividades, Quiero ser escuchado, Quiero ser voluntario, Suscripción boletín…; en la página Contacto) · **The Post Grid** (shortcode en 37 páginas) · **Modern Events Calendar** (145 eventos cargados; sigue en C solo para preguntar a Julián si siguen cargando).

**Desactivados en staging (12), cero evidencia de uso en 207 páginas ni en el panel:** Ultimate Addons for Elementor (cabecera y pie los hace Elementor Pro, verificado después de desactivar) · WP Go Maps · WPUpper Share Buttons · Taxonomy List Widget · Custom Sidebars · Youtube Live Stream Auto Embed · SSL Insecure Content Fixer · Super Post · amr shortcode any widget (solo en una página "test") · Display Posts (solo en "Blog", que no renderiza nada) · Slide Anything (solo en su página de preview) · WP Popups Lite (2 popups creados, ningún disparador en ninguna página).

**Verificación después de la tanda:** portada, artículo, Círculo, Donaciones, Contacto, Quiénes somos, Videos, Fotos Sudamérica 2013, Pausa de los viernes: todas 200, cabecera y pie en todas, CF7 en Contacto, slider en Quiénes somos, galería en Fotos, grilla en Videos, cero errores de consola. Único cartel: reCAPTCHA "dominio inválido", normal en staging (la clave es de viviragradecidos.org).

**Staging al cierre del 23/9: 31 activos / 25 inactivos** (de 68). **Quedan para Julián (columna C, 6):** WPForms Lite (4 formularios; "Inscripción Mes de la gratitud" modificado hace poco: ¿se usa?) · Modern Events Calendar + Fluent (145 eventos: ¿siguen cargando eventos?) · WooCommerce (68 productos, 1.403 pedidos históricos, tienda actual en tienda.viviragradecidos.org: ¿queda algo acá?) · Meta Box y ACF (¿campos en uso? se ve en el editor) · Widgets clásicos (solo afecta el panel; preferencia).

## Orden de trabajo en staging

1. Crear el sitio de staging desde el panel de WordPress.com. Anotar la fecha.
2. Tanda 1: borrar la columna A (9). Recorrer las cinco páginas de control.
3. Tanda 2: desactivar la columna B (14). Recorrer. Consola del navegador para jQuery Migrate.
4. Reunión con Julián: las preguntas de la columna C (diez minutos con la lista en la mano).
5. Tandas 3 a 5: la columna C en grupos (formularios; tienda; eventos, galerías, sliders, mapas, popups; widgets; campos personalizados). Recorrer después de cada grupo.
6. Lo que sobrevivió dos semanas en staging sin que nadie extrañe nada, se aplica a producción con el mismo orden, y se borra.

**Resultado esperado:** de 66 a unos 20 plugins. Menos superficie de ataque, menos conflictos como el del 23/9, y el sitio más rápido (hoy carga en cada visita el CSS y JS de al menos 15 plugins, varios sin uso).

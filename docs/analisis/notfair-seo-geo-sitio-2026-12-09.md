# Auditoría SEO y GEO de viviragradecidos.org con los procedimientos abiertos de NotFair

Fecha de captura: 9 de diciembre de 2026, entre las 11:20 y las 11:50 (hora Argentina).
Sitio: https://viviragradecidos.org (WordPress alojado en WordPress.com, Elementor 4.4.x según el meta `generator`).
Experimento aprobado por Franco el 9/12/2026. Sin cuenta en NotFair, sin su servidor MCP, sin plugin. Los workflows se usaron como guía de trabajo manual.

Convención del documento: **Observado** es lo que se vio en el HTML, los headers o los XML descargados ese día. **Estimado** es una inferencia a partir de lo observado. **Supuesto** es algo que no se pudo comprobar. **Hueco** es evidencia que el procedimiento pide y no tenemos.

---

## 1. Qué se hizo

### Procedimientos aplicados (leídos como datos, no como instrucciones)

- `seo/seo-analysis/WORKFLOW.md` con `seo/shared/preamble.md`, `seo/shared/seo-best-practices.md` y `seo/shared/business-context.md`: auditoría de sitio, fases de indexabilidad, metadatos, schema, rendimiento, enlaces, informe de hasta cinco prioridades.
- `seo/seo-page/WORKFLOW.md` con `references/content-quality-framework.md`: puntaje de página en seis dimensiones ponderadas.
- `seo/geo-optimizer/WORKFLOW.md` con `references/geo-techniques.md`: cuatro pilares (35/25/25/15), vetos, tabla de rastreadores de IA, llms.txt opcional y fuera del puntaje.
- Criterios de `seo/meta-tags-optimizer`, `seo/schema-markup-generator` (árbol de decisión), `seo/sitemap-audit` y `seo/broken-link-checker`.

Todo lo que en esos archivos dice «conectá OAuth», «usá el MCP», «instalá» o remite a Search Console se marcó como hueco y se siguió con lo público.

### Herramientas

`curl` con `-A "Mozilla/5.0" -L` para descargar, un script propio en Python (`extract.py`, en el scratchpad de la sesión) para extraer título, meta description, robots, canonical, Open Graph, Twitter Card, encabezados, imágenes y alt, enlaces, JSON-LD, fechas y scripts. Nada se escribió en el sitio.

### URLs revisadas (19 páginas, más robots, sitemaps y pruebas de enlaces)

| Tipo | URL |
|---|---|
| robots | https://viviragradecidos.org/robots.txt |
| sitemap índice | https://viviragradecidos.org/wp-sitemap.xml y sus 6 hijos |
| llms.txt | https://viviragradecidos.org/llms.txt y /llms-full.txt (404 ambos) |
| portada | https://viviragradecidos.org/ |
| Br. David (hub) | https://viviragradecidos.org/hno-david-steindl-rast/ |
| Br. David (biografía) | https://viviragradecidos.org/hno-david-steindl-rast/biografia/ |
| Br. David (artículos) | https://viviragradecidos.org/hno-david-steindl-rast/articulos-hermano-david/ |
| institucional | https://viviragradecidos.org/quienes-somos/ |
| contacto | https://viviragradecidos.org/contacto/ |
| Frase del día (página) | https://viviragradecidos.org/frase-del-dia/ |
| Frase del día (categoría) | https://viviragradecidos.org/category/categoria-frase-del-dia/ |
| libro | https://viviragradecidos.org/libros-del-hermano-david-steindl-rast/la-gratitud-corazon-de-la-plegaria/ |
| libros (índice) | https://viviragradecidos.org/libros-del-hermano-david-steindl-rast/ |
| categoría | https://viviragradecidos.org/category/articulos/ |
| blog | https://viviragradecidos.org/blog-2/ |
| donaciones | https://viviragradecidos.org/donaciones/ |
| landing 2026 | https://viviragradecidos.org/cien-anios-de-br-david/ |
| tema | https://viviragradecidos.org/temas/gratitud/ |
| artículo de Br. David | https://viviragradecidos.org/una-revolucion-de-autoridad/ |
| artículo de Br. David | https://viviragradecidos.org/la-gratitud-y-el-ahora/ |
| artículo (otro autor) | https://viviragradecidos.org/un-palido-punto-azul/ |
| archivo de autor | https://viviragradecidos.org/author/adminviviragradecidos/ |

Además: HEAD a 38 enlaces internos únicos tomados de portada, hub de Br. David, libros y quiénes somos, y GET a 11 páginas de agradecimiento o utilitarias listadas en el sitemap. Una muestra de 19 páginas no es un rastreo completo del sitio (el procedimiento lo pide explícitamente).

---

## 2. Hallazgos con evidencia

### 2.1 Indexabilidad y rastreo (Observado)

- **robots.txt** (121 bytes): solo `User-agent: *`, `Disallow: /wp-admin/`, `Allow: /wp-admin/admin-ajax.php`, `Sitemap: https://viviragradecidos.org/wp-sitemap.xml`. No hay reglas para GPTBot, ClaudeBot, PerplexityBot, Google-Extended ni ningún otro bot de IA. Por defecto todos están permitidos.
- **Sin `noindex`** en ninguna de las 19 páginas ni en las 11 utilitarias. El meta robots en todas es `max-image-preview:large`. No hay header `X-Robots-Tag` en ninguna respuesta.
- **Canonical** autorreferente en todas las páginas y entradas. **Falta canonical** en archivos de categoría (`/category/articulos/`, `/category/categoria-frase-del-dia/`) y en el archivo de autor.
- **Redirecciones correctas**: `http://` → 301 a https, `www.` → 301 al dominio sin www, URL sin barra final → 301 con barra. 404 real (código 404) para `/llms.txt` y `/sitemap_index.xml`.
- **`/feed/`** responde 200 con RSS. **REST API pública** (`/wp-json/wp/v2/posts`) responde 200 y confirma 1388 entradas y 130 páginas publicadas.
- **Idioma declarado** `lang="es"` en todas las páginas, `og:locale` es `es_ES` (el sitio es argentino; es un detalle, no un error).
- **No hay hreflang** (correcto: el sitio es monolingüe).

### 2.2 Sitemap (criterios de `sitemap-audit`) (Observado)

Árbol: `wp-sitemap.xml` (índice del core de WordPress, no de un plugin SEO) → 6 hijos.

| Hijo | URLs | lastmod |
|---|---|---|
| wp-sitemap-posts-post-1.xml | 1388 | sí |
| wp-sitemap-posts-page-1.xml | 130 | sí |
| wp-sitemap-taxonomies-category-1.xml | 82 | no |
| wp-sitemap-taxonomies-post_tag-1.xml | 70 | no |
| wp-sitemap-taxonomies-post_format-1.xml | 1 (`/type/video/`) | no |
| wp-sitemap-users-1.xml | 1 (`/author/adminviviragradecidos/`) | no |
| **Total** | **1672** | |

Problemas encontrados:

- **lastmod no refleja cambios de contenido.** 1333 de las 1388 entradas tienen lastmod del 13/11/2026 con segundos de diferencia entre sí (por ejemplo `/un-palido-punto-azul/` 11:39:10, `/mano-a-mano-con-pedro-aznar/` 11:39:08, `/aprender-de-la-adversidad/` 11:39:06). Las fechas de publicación de esas entradas van de 2013 a 2026. Estimado: un re-guardado masivo (migración, cambio de plantilla o script) tocó todas las entradas ese día. Google usa lastmod solo si es consistente, así que hoy el campo no aporta.
- **URLs utilitarias indexables y en el sitemap**: `/gracias-por-registrarte/`, `/donacion-exitosa/`, `/suscripcion-exitosa/`, `/donacion-no-realizada/`, `/contacto-gracias/`, `/bienvenido-al-club/`, `/actividades-semanales-2-ok/`, `/actividades-semanales-3-ok/`, `/actividades-semanales-4-ok/`, `/programa-contenido/semana-2/` y similares. Ninguna tiene `noindex`.
- **Archivo de autor único** `adminviviragradecidos` en el sitemap y sin canonical. Es una cuenta administrativa, no una persona; aparece como autor en el JSON-LD de todos los artículos (ver 2.5).
- **Taxonomías finas**: 82 categorías, muchas con slug `categoria-<nombre>` y por lo visto en `/category/categoria-frase-del-dia/` (1 entrada) con muy poco contenido. 70 etiquetas. Supuesto: la mayoría de estos archivos son páginas delgadas y duplican los listados de `/temas/`.
- **Duplicación de secciones**: conviven `/temas-1/gratitud/`, `/temas/gratitud/`, `/temas-gratitud/`-tipo (`/temas-espiritualidad/`, `/temas-bienestar/`, `/temas-vinculos/`) y `/category/temas-gratitud/`. No se verificó cuál es la versión vigente ni si las viejas tienen tráfico (hueco GSC).
- Lo que está bien: XML válido, un solo host, todo HTTPS, tamaños muy por debajo de los límites, referenciado desde robots.txt.

### 2.3 Metadatos (criterios de `seo-analysis` fase 5 y `meta-tags-optimizer`) (Observado)

| URL | Título (chars) | Meta description (chars) | Problema | OG |
|---|---|---|---|---|
| / | «Vivir Agradecidos – viviragradecidos.org» (40) | 215, termina con «Este julio celebramos el Mes de la Gratitud y los 100 años de Br. David.» | El tagline del sitio es el dominio; la description está vencida (es diciembre); `og:description` = «viviragradecidos.org» | sí, imagen = logo |
| /hno-david-steindl-rast/ | «Hermano David Steindl-Rast – Vivir Agradecidos» (46) | 657, empieza «[smartslider3 slider="131"] [lgc_column grid="33"…» | **Shortcodes crudos** en description y og:description | sí |
| /hno-david-steindl-rast/biografia/ | «Biografía del Hermano David Steindl-Rast – Vivir Agradecidos» (60) | 366, texto real truncado | Larga pero útil | sí |
| /quienes-somos/ | «Quiénes somos – Vivir Agradecidos» (33) | 332, empieza «[smartslider3 slider="126"]» | Shortcode crudo | sí |
| /contacto/ | «Contacto – Vivir Agradecidos» (28) | 440, con «[smartslider3 slider="125"]» y seis `[lgc_column…]` | Shortcodes crudos | sí |
| /frase-del-dia/ | «Frase del día – Vivir Agradecidos» (33) | 515, con `[smartslider3]` y `[lgc_column]` | Shortcodes crudos | sí |
| /libros-del-hermano-david-steindl-rast/ | «Libros del Hermano David Steindl-Rast – Vivir Agradecidos» (57) | 543, con `[lgc_column]` | Shortcodes crudos | sí |
| …/la-gratitud-corazon-de-la-plegaria/ | «La gratitud, corazón de la plegaria – Vivir Agradecidos» (55) | 400, con `[lgc_column]` | Shortcodes crudos | sí |
| …/articulos-hermano-david/ | «Artículos del Hermano David Steindl-Rast – Vivir Agradecidos» (60) | 284, termina con `[the-post-grid id="29972"…]` | Shortcode crudo | sí |
| /category/articulos/ | «Artículos – Vivir Agradecidos» (29) | «Entradas sobre Artículos escritas por adminviviragradecidos» (59) | Auto-generada, expone el usuario admin | og:description vacío |
| /blog-2/ | «Blog – Vivir Agradecidos» (24) | **ninguna** | og:description = «Visita la entrada para saber más.» (texto de relleno de Jetpack) | imagen = logo generado |
| /donaciones/ | «¿Querés hacer una donación? – Vivir Agradecidos» (47) | 342, texto real | Palabras pegadas: «GRATITUDcomo», «ofrecerloimplica» | sí |
| /cien-anios-de-br-david/ | «Cien años de Br. David – Vivir Agradecidos» (42) | 185, escrita a mano | Correcta | sí |
| /temas/gratitud/ | «Gratitud – Vivir Agradecidos» (28) | 858, cita completa de Br. David con saltos de línea | Demasiado larga, pero con atribución | sí |
| /una-revolucion-de-autoridad/ | «Una revolución de autoridad – Vivir Agradecidos» (47) | 321, texto real | El título no nombra a Steindl-Rast | sí |
| /la-gratitud-y-el-ahora/ | «La gratitud y el Ahora – Vivir Agradecidos» (42) | 326, texto real | Idem | sí |
| /un-palido-punto-azul/ | «Un pálido punto azul – Vivir Agradecidos» (40) | 362, incluye una URL de YouTube cruda | Menor | sí |
| /author/adminviviragradecidos/ | «adminviviragradecidos – Vivir Agradecidos» (41) | «Leer todas las entradas de adminviviragradecidos…» | Página de autor de una cuenta técnica | og:type profile |

Estimado: las descriptions con shortcodes salen del extracto automático de Jetpack sobre contenido antiguo (Smart Slider 3 y «Lightweight Grid Columns») que ya no se renderiza porque la página se rehizo en Elementor. Siete de las páginas más importantes del sitio muestran eso en Google y en cualquier vista previa de WhatsApp, Instagram o mail. Es el hallazgo más visible de toda la auditoría.

`twitter:card` está presente en páginas y entradas pero falta en archivos de categoría y autor. `twitter:title` y `twitter:description` no existen en ninguna página (Twitter/X cae a los OG, así que el impacto es bajo).

Las 19 páginas usan el mismo patrón «Nombre – Vivir Agradecidos». No se detectaron títulos duplicados dentro de la muestra, salvo `/frase-del-dia/` y `/category/categoria-frase-del-dia/` que comparten exactamente «Frase del día – Vivir Agradecidos».

### 2.4 Encabezados (Observado)

- **Portada**: un H1 «La ESPIRAL de la VIDA». Doce H2, entre ellos «Faltan» y «para el Día de la Gratitud» (fragmentos del contador) y «Frase del día». El primer texto del cuerpo es «Este 15 de noviembre viviremos un encuentro… NO TE QUEDES SIN TU ENTRADA» (evento pasado hace tres semanas).
- **/quienes-somos/**: **siete H1** («Quiénes somos», «¿Qué significa vivir agradecidos?», «Misión», «Visión», «Valores», «Líneas de acción», «Contacto»). Los párrafos del cuerpo están marcados como **H2** (uno de ellos tiene 70 palabras).
- **/hno-david-steindl-rast/biografia/**: párrafos completos de la biografía marcados como H2.
- **/hno-david-steindl-rast/** (hub): dos H1, el segundo es «Biografía Artículos Videos Libros Visitas a Sudamérica», y 52 palabras de cuerpo. Es una página puente casi vacía.
- **/libros-…/**, **/contacto/**, **/frase-del-dia/**: la introducción es un H2.
- **/blog-2/**: sin H1 ni H2.
- **/temas/gratitud/**: sin H1 (el título «Gratitud» es H2).
- **Artículos**: H1 correcto. El copete es un H2 (`/una-revolucion-de-autoridad/`, `/la-gratitud-y-el-ahora/`). No hay subtítulos internos en textos de 700 a 1000 palabras. «Deja una respuesta» y «3 respuestas» son H2.

Estimado: en Elementor el widget de encabezado quedó con etiqueta H1/H2 para dar tamaño visual al texto. Es un error de plantilla, se corrige cambiando la etiqueta HTML del widget sin tocar el diseño.

### 2.5 Datos estructurados (criterios de `schema-markup-generator`) (Observado)

Un bloque JSON-LD por página, generado por Jetpack. Sin errores de parseo.

| Página | Tipos encontrados | Oportunidad aplicable | Problemas en lo existente |
|---|---|---|---|
| / | `Organization`, `WebSite` (+`SearchAction`) | — | `Organization.description` y `WebSite.description` = «viviragradecidos.org». Sin `sameAs`, sin `contactPoint`, sin `address`, sin `legalName`. El logo apunta a `i0.wp.com` |
| Páginas (biografía, libros, contacto, etc.) | solo `BreadcrumbList` | `Person` para Br. David en /biografia/, `Book` en las fichas de libros (semántico, no es feature de Google) | — |
| Artículos | `Person`, `Article`, `WebPage`, `BreadcrumbList` | — | `Article.author` = Person «adminviviragradecidos» con avatar genérico de Gravatar. `Article.description` de `/una-revolucion-de-autoridad/` empieza con `[caption id="attachment_25872"…]`. `dateModified` 2026-11-13 en artículos de 2013 (re-guardado masivo) |
| /author/adminviviragradecidos/ | `Person`, `ProfilePage` | — | Perfil de una cuenta técnica, no de una persona |
| Categorías | `BreadcrumbList` | — | — |

El árbol de decisión de NotFair aclara que FAQ, HowTo y sitelinks search box ya no dan rich results en Google, así que su ausencia no es un hueco. `Article` con autor real y `Organization` completa son las dos piezas que sí aplican.

### 2.6 Imágenes y alt (Observado)

| Página | Imágenes | Sin alt |
|---|---|---|
| / | 13 | 7 (todas las fotos de secciones y la de Br. David) |
| /hno-david-steindl-rast/ | 8 | 6 (los cinco mosaicos de navegación y el logo) |
| /hno-david-steindl-rast/biografia/ | 7 | 5 |
| /libros-del-hermano-david-steindl-rast/ | 14 | 12 (todas las tapas) |
| /cien-anios-de-br-david/ | 27 | 24 |
| …/articulos-hermano-david/ | 27 | 25 |
| /blog-2/ | 33 | 31 |
| /una-revolucion-de-autoridad/ | 5 | 3 (incluida la foto de Br. David) |

El logo del pie (`Logo_color-1.png`) no tiene alt en ninguna página. Formatos: JPG y PNG servidos por Photon (`i0.wp.com`), que convierte a WebP según el navegador (estimado, no se verificó el `content-type` de cada imagen). `loading="lazy"` solo en 2 a 6 imágenes por página.

### 2.7 Enlaces (criterios de `broken-link-checker`) (Observado)

- 38 enlaces internos únicos de cuatro páginas clave: **28 responden 200, 10 responden 301, ninguno 404**.
- Los 10 redirigidos: 7 van de `/libros/<slug>/` a `/libros-del-hermano-david-steindl-rast/<slug>/` (menú viejo) y 3 son URLs sin barra final (`/club-de-lectura`, `/mes-de-la-gratitud`, `/retiros`). No rompen nada, suman un salto.
- Enlaces externos: en casi todas las páginas solo Instagram (3) y la tienda. La biografía es la excepción: 10 externos (es.wikipedia.org, thecenter.mit.edu, grateful.org, msaviour.org, ted.com, univie.ac.at).
- Anclas genéricas «Leer más»: 9 en /cien-anios-…/, 12 en /temas/gratitud/, 24 en …/articulos-hermano-david/.
- Enlaces internos en el cuerpo de los artículos: prácticamente ninguno (74 enlaces totales en el artículo contra 71 del template vacío, estimado por diferencia). Los artículos no se enlazan entre sí ni hacia los libros o temas.

### 2.8 Peso y rendimiento (Observado como proxy, sin medición de laboratorio)

- HTML de la portada: 169 KB. Otras páginas entre 98 KB y 247 KB (`/cien-anios-de-br-david/`).
- Portada: 36 archivos CSS/JS únicos (24 CSS, 12 JS) que suman **244 KB comprimidos**, 49 etiquetas `<link rel="stylesheet">`, 28 `<script>`, 11 `<style>` inline.
- Portada: 9 imágenes únicas que suman **600 KB**, una de ellas pedida a 1367×911 (`br-david-steindl-rast-1367x911-1.jpg`).
- Terceros: Google Tag Manager (GTM-5Q66WVW, iframe noscript incluido), Perfit (`optin.myperfit.com`), WordPress.com (`stats.wp.com`, `s0.wp.com`, `fonts-api.wp.com`). Cuatro dominios de terceros, poco para un sitio WordPress.
- Viewport presente en todas.

**Hueco**: el procedimiento pide Lighthouse/PageSpeed o CrUX y dice textualmente que no se invente un puntaje. No se midió LCP, INP ni CLS. Lo anterior es solo peso de recursos.

### 2.9 Rastreabilidad por bots de IA (procedimiento `geo-optimizer`, sección AI Crawlability)

| Chequeo | Resultado | Estado |
|---|---|---|
| robots.txt para OAI-SearchBot, GPTBot, Claude-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, Googlebot, bingbot | Sin reglas. Todos permitidos por defecto | Observado |
| Entrega con User-Agent de navegador | 200, contenido en HTML servido desde el servidor (no es shell de JavaScript) | Observado |
| Entrega con User-Agent de rastreador desde nuestra IP (Googlebot, GPTBot, ClaudeBot, Claude-SearchBot, OAI-SearchBot, PerplexityBot, bingbot) | **403** con una página «Checking search engine crawler… Javascript required» (`HASHCASH_CONFIG`, un desafío de JavaScript del borde de WordPress.com) | Observado, **diagnóstico solamente** |
| Acceso real de cada bot desde sus IPs verificadas | No se puede comprobar desde acá | **Hueco** |
| llms.txt y llms-full.txt | 404 | Observado. El procedimiento lo deja fuera del puntaje |
| Canonical, noindex, snippet controls | Canonical correcto, sin noindex, sin `nosnippet` | Observado |

Lectura: el 403 a los UA de rastreador es el mecanismo anti-suplantación de WordPress.com (incluso Googlebot «falso» lo recibe), no una política del sitio. El procedimiento de NotFair dice que una prueba por User-Agent es diagnóstica aunque devuelva 200 o 403, y que sin logs o eventos del CDN el acceso real queda sin verificar. Queda así: **sin verificar**, no bloqueado. Supuesto razonable: WordPress.com deja pasar a Googlebot y bingbot verificados por IP; qué hace con GPTBot o ClaudeBot verificados no se sabe desde afuera. Franco puede ver en el panel de WordPress.com si está activa la opción que bloquea rastreadores de IA (en «Ajustes → Generales → Privacidad» o equivalente, el nombre exacto no se verificó).

### 2.10 Estado del sitio en Google (Hueco)

No hay Search Console ni GA4. El buscador web disponible en esta sesión no respetó el operador `site:` y en una búsqueda de marca («"vivir agradecidos" fundación Steindl-Rast») devolvió La Nación, grateful.org y Wikipedia pero no el sitio propio. Eso describe esa herramienta, no a Google, así que no se concluye nada sobre indexación ni posiciones. Las fases 4 y 5.5 del procedimiento (tendencia, consultas, CTR, canibalización, Core Web Vitals) quedan sin hacer.

---

## 3. Página a fondo (`seo-page`)

Puntajes 0 a 10 por dimensión con los pesos del framework. Sin GSC, la «intención» se infiere del contenido y de la búsqueda de marca, lo que el propio framework advierte como razonamiento circular. Tomarlos como ordenamiento relativo, no como medida.

### 3.1 Portada — https://viviragradecidos.org/

| Dimensión | Puntaje | Peso | Ponderado | Evidencia |
|---|---|---|---|---|
| Alineación con la intención | 6 | 20% | 1.2 | Intención navegacional de marca. La página no dice en el primer pantallazo qué es Vivir Agradecidos; arranca con un evento del 15 de noviembre ya pasado |
| E-E-A-T | 5 | 20% | 1.0 | Experiencia 6 (actividades propias), Pericia 5, Autoridad 4 (sin sameAs, sin menciones a La Nación, TED, grateful.org), Confianza 6 (HTTPS, contacto, privacidad, data fiscal, pie «Fundación dedicada a…») |
| Calidad y profundidad | 4 | 20% | 0.8 | 586 palabras, casi todas promoción de actividades. Frase del día sin autor. Texto vencido |
| On-page | 4 | 15% | 0.6 | Título con el dominio como tagline, description vencida de 215 chars, H1 «La ESPIRAL de la VIDA», og:description = dominio, 7 de 13 imágenes sin alt |
| Estructura y UX | 6 | 15% | 0.9 | Secciones claras, botones visibles, pero H2 fragmentados del contador |
| Técnico | 6 | 10% | 0.6 | HTTPS, canonical, Organization + WebSite, 244 KB CSS/JS y 600 KB de imágenes (sin medición de laboratorio) |
| **Total** | | | **5.1 / 10** | |

Arreglos prioritarios de la página: (1) tagline del sitio, que alimenta `<title>`, `og:description` y `Organization.description`; (2) description y hero sin fecha vencida, o con un bloque que se actualice solo; (3) H1 que diga qué es el sitio («Vivir Agradecidos: gratitud y enseñanzas de Br. David Steindl-Rast en español» o lo que Julián decida); (4) alt en las 7 imágenes; (5) atribución en la Frase del día.

### 3.2 Artículo — https://viviragradecidos.org/una-revolucion-de-autoridad/

Texto de Br. David, 978 palabras, traducido de la revista *What Is Enlightenment?* (primavera/verano 1996, vol. 5, nº 1, págs. 26-27, citado al pie sin enlace). Publicado el 1/12/2013.

| Dimensión | Puntaje | Peso | Ponderado | Evidencia |
|---|---|---|---|---|
| Alineación con la intención | 6 | 20% | 1.2 | Informacional. El título no nombra a Steindl-Rast ni «autoridad espiritual», que es lo que alguien buscaría |
| E-E-A-T | 6 | 20% | 1.2 | Experiencia 7 y Pericia 8 (texto de primera mano del propio Br. David), Autoridad 4 (autor en schema = «adminviviragradecidos», sin byline visible, sin crédito de traducción), Confianza 6 (fuente citada, sin enlace) |
| Calidad y profundidad | 7 | 20% | 1.4 | Pieza completa, con tesis, ejemplos y cierre. Pasa el test de «último clic» para quien busca ese texto |
| On-page | 4 | 15% | 0.6 | Sin subtítulos, copete como H2, 3 de 5 imágenes sin alt (incluida la foto de Br. David), sin enlaces internos a otros textos, libros o al tema «Autoridad» |
| Estructura y UX | 5 | 15% | 0.75 | Párrafos largos, sin negritas ni listas, sin tabla de contenidos (no hace falta a 1000 palabras) |
| Técnico | 6 | 10% | 0.6 | Article JSON-LD con fechas e imagen, canonical, HTTPS. `Article.description` con `[caption…]` crudo |
| **Total** | | | **5.8 / 10** | |

El mismo patrón se repite en `/la-gratitud-y-el-ahora/` (241 palabras, 3 comentarios de 2014 visibles, sin fuente) y `/un-palido-punto-azul/` (texto de Carl Sagan, 667 palabras, sin fuente ni enlace al libro). Supuesto: lo que vale para estos tres vale para buena parte de las 1388 entradas, porque comparten plantilla y flujo de carga.

---

## 4. GEO (`geo-optimizer`, modo auditoría)

Rubrica: cada ítem vale pass (1), partial (0.5), fail (0); «sin verificar» queda fuera de la cobertura; el pilar es el promedio por su peso. El propio procedimiento aclara que el puntaje describe preparación y **no tiene relación calibrada con la probabilidad de cita**.

Cobertura común a las tres páginas en el pilar 4: 3 de 4 chequeos (la entrega real a bots de IA quedó sin verificar, ver 2.9).

### 4.1 Portada — 48 / 100

| Pilar | Puntaje | Detalle |
|---|---|---|
| Densidad de evidencia (35) | 17.5 | Cifras: fail. Fuentes: partial (una cita atribuida a William Sloane Coffin, sin enlace). Citas: partial (Frase del día sin autor). Entidades nombradas: pass (Br. David Steindl-Rast, la Fundación). Datos propios: partial |
| Estructura y posición (25) | 10 | Respuesta directa en las primeras 150 palabras: fail (arranca con un evento vencido). Resumen arriba: fail. Jerarquía: partial (H1 poco descriptivo, H2 fragmentados). Párrafos cortos: pass. JSON-LD: partial (Organization sin sameAs ni descripción) |
| Autoridad (25) | 5 | Identidad del editor: partial (pie «Fundación dedicada a…», sin razón social, domicilio ni perfiles). sameAs: fail. Frescura: fail (copy de julio y noviembre). Marcadores de primera mano: partial. Validadores externos: fail |
| Rastreabilidad (15) | 15 | robots permite todo, HTML servido completo, canonical correcto. Entrega a bots: sin verificar |
| **Vetos** | ninguno | |

### 4.2 Página de Br. David — biografía — 66 / 100

Se puntuó `/hno-david-steindl-rast/biografia/` porque el hub `/hno-david-steindl-rast/` tiene 52 palabras y no es evaluable como contenido (eso en sí es un hallazgo: la página que lleva el nombre de Br. David en la URL está casi vacía y con shortcodes en la description).

| Pilar | Puntaje | Detalle |
|---|---|---|
| Densidad de evidencia (35) | 30.6 | Cifras con fecha y lugar: pass (Viena 1926, monje desde 1953, Mount Saviour, doctorado en Viena). Fuentes: pass (enlaces a Wikipedia, MIT, grateful.org, Mount Saviour, TED, Universidad de Viena). Entidades: pass. Datos propios: partial (visitas a Sudamérica). Citas: sin verificar |
| Estructura y posición (25) | 7.5 | Respuesta directa: pass (primer párrafo resume la vida). Resumen: fail. Jerarquía: fail (los párrafos son H2). Párrafos: partial (largos). JSON-LD: fail (solo BreadcrumbList, sin `Person` para Br. David) |
| Autoridad (25) | 12.5 | Identidad: partial (editor sí, autor no). sameAs: fail. Frescura: partial (modificada 13/11/2026 por el re-guardado masivo; no se verificó si menciona los 100 años). Marcadores propios: partial. Validadores externos: pass (TED, MIT, grateful.org) |
| Rastreabilidad (15) | 15 | Igual que la portada |
| **Vetos** | ninguno | |

### 4.3 Artículo `/una-revolucion-de-autoridad/` — 62 → **60 / 100 por veto**

| Pilar | Puntaje | Detalle |
|---|---|---|
| Densidad de evidencia (35) | 29.2 | Fuente: partial (revista, año, volumen y páginas, sin URL; el procedimiento no cuenta citas sin enlace). Citas: pass (todo el texto es de Br. David, con cita destacada). Entidades: pass. Cifras y datos propios: no aplica |
| Estructura y posición (25) | 15 | Respuesta directa: pass (el copete resume la tesis). Resumen: partial. Jerarquía: partial (sin H2 de sección, copete como H2). Párrafos: partial. JSON-LD: partial (Article completo pero autor admin y description con shortcode) |
| Autoridad (25) | 3.1 | Autor identificable: partial (se dice «Br. David ofrece…» en el texto, pero no hay byline ni autor en schema; aparece «adminviviragradecidos»). sameAs: fail. Frescura: fail (dateModified 13/11/2026 sin cambio de fondo). Validadores: fail |
| Rastreabilidad (15) | 15 | Igual |
| **Vetos** | **Veto 3: sin autor identificable en byline ni en datos estructurados.** Tope 60 | |

### 4.4 Lo que atraviesa a las tres

- La atribución existe en el texto pero no en la estructura: ni byline, ni `Person` para Br. David, ni `sameAs` a es.wikipedia.org/wiki/David_Steindl-Rast o grateful.org. Para un motor de IA, el «autor» de 1388 textos es `adminviviragradecidos`.
- Las fechas no son confiables: 1333 entradas «modificadas» el mismo día.
- Las fuentes de los textos traducidos se citan a veces (revista, libro) y nunca con enlace. En «Frase del día» no hay autor en la portada.
- Lo que sí está bien para GEO: HTML servido del lado del servidor, sin bloqueos a bots en robots.txt, canonical limpio, un solo idioma, Organization y Article ya generados por Jetpack (solo falta completarlos).

---

## 5. Prioridades

Esfuerzo: chico = horas, mediano = días, grande = semanas o requiere decidir algo antes. Quién: Franco en el sitio (Elementor, WordPress.com, Jetpack), Julián en contenido.

### 5.1 Cinco prioridades SEO

| # | Qué | Evidencia | Cambio propuesto | Mecanismo | Esfuerzo | Quién |
|---|---|---|---|---|---|---|
| 1 | **Descriptions con shortcodes crudos** en 7 páginas principales (Br. David, Quiénes somos, Contacto, Frase del día, Libros, ficha de libro, Artículos de Br. David) | 2.3 | Escribir una description de 120 a 160 caracteres por página y cargarla en el campo de Jetpack SEO o en el extracto de la página. Repasar el resto de las 130 páginas buscando `[` en la description | Lo que Google y WhatsApp muestran debajo del título deja de ser código | chico (7 páginas), mediano (las 130) | Julián escribe, Franco carga |
| 2 | **Portada**: tagline = dominio, H1 «La ESPIRAL de la VIDA», description y hero vencidos, og:description = dominio | 2.3, 2.4, 3.1 | Cambiar el tagline en Ajustes → Generales (alimenta título, OG y Organization). H1 que diga qué es el sitio. Description sin fecha. Quitar o reemplazar el bloque del 15/11 | Primer resultado de marca legible y vigente | chico | Franco con texto de Julián |
| 3 | **Sitemap e indexación**: 1672 URLs con utilitarias indexables, archivo de autor técnico, 82 categorías y 70 etiquetas, lastmod uniforme | 2.2 | `noindex` a las páginas de gracias y de prueba (Jetpack SEO o «ocultar de buscadores» por página). Quitar del sitemap autor, post_format y etiquetas (en WordPress.com se hace con un plugin SEO o con filtros `wp_sitemaps_*`; verificar qué permite el plan). Decidir qué pasa con las categorías `categoria-*` de una sola entrada | Google rastrea lo que vale y deja de ver 11 páginas de «gracias» | mediano | Franco |
| 4 | **Alt en imágenes**: tapas de libros (12 de 14), fotos de Br. David, mosaicos de navegación, logo del pie | 2.6 | Cargar alt en la biblioteca de medios; en Elementor, usar «alt de la biblioteca». Prioridad: tapas, fotos de Br. David, imágenes de navegación | Google Imágenes y lectores de pantalla entienden las imágenes; es parte de la calidad de página | chico por página, mediano para el sitio | Julián redacta alt, Franco carga (o Julián directo en Medios) |
| 5 | **Jerarquía de encabezados en Elementor**: siete H1 en Quiénes somos, párrafos como H2 en biografía y libros, dos H1 en el hub de Br. David, copete como H2 en artículos | 2.4 | Cambiar la etiqueta HTML del widget (H1 → H2, H2 → p o div) sin tocar el estilo. Un solo H1 por página | Los motores leen la estructura real de la página | mediano (plantillas y páginas clave), grande si se toca el template de entradas | Franco |

Segundo nivel (no entra en las cinco): corregir los 10 enlaces del menú que redirigen (`/libros/*` y sin barra), enlazar artículos entre sí y hacia libros y temas, revisar el peso de la portada con una medición real (PageSpeed Insights es gratis) antes de tocar nada, decidir qué hacer con `/temas-1/`, `/temas/` y `/temas-*` que coexisten.

### 5.2 Cinco prioridades GEO

| # | Qué | Evidencia | Cambio propuesto | Esfuerzo | Quién |
|---|---|---|---|---|---|
| 1 | **Autor real en artículos**: byline visible y `Article.author` = Person «David Steindl-Rast» (o el columnista), con `sameAs` a Wikipedia y grateful.org; crédito de traducción | 2.5, 4.3 | Opción A: crear usuarios «Br. David Steindl-Rast», «Hugo Mujica», etc. y reasignar entradas (Jetpack genera el Person solo). Opción B: campo «autor original» en la plantilla de entrada y JSON-LD manual. En ambos casos, dejar de publicar como `adminviviragradecidos`. Levanta el veto que hoy tapa el puntaje a 60 | mediano (A es más mecánico, B requiere plantilla) | Franco decide y configura, Julián completa bios |
| 2 | **Identidad de la organización**: `Organization` con descripción real, `legalName`, `sameAs` (Instagram, YouTube, grateful.org), `contactPoint`, domicilio si corresponde; `Person` de Br. David en /biografia/ | 2.5, 4.1, 4.2 | Primero el tagline (gratis, ya cubre description). Luego un bloque JSON-LD en la plantilla de portada y de biografía (Elementor permite HTML; verificar si Jetpack duplica el Organization). Texto de «Quiénes somos» con datos verificables: año de fundación, países, vínculo con grateful.org | mediano | Julián datos, Franco markup |
| 3 | **Citabilidad del contenido**: cada texto traducido con fuente y enlace (libro, revista, charla), fecha original, traductor; citas en `<blockquote cite>`; Frase del día siempre con autor y obra | 3.2, 4.3 | Guía de carga de 5 líneas para quien publica. Aplicarla a lo nuevo y, de a poco, a los 50 artículos más leídos (que no sabemos cuáles son sin GSC: hueco) | chico por pieza, grande como proyecto | Julián |
| 4 | **Fechas honestas**: no re-guardar en masa, mantener `dateModified` solo con cambios de fondo; sacar textos con fecha vencida de portada o automatizarlos | 2.2, 4.1 | Si vuelve a hacer falta un re-guardado masivo, hacerlo con un script que no toque `post_modified`. Revisar la portada después de cada evento | chico | Franco |
| 5 | **Política explícita de bots de IA y verificación**: hoy robots.txt permite todo pero el borde de WordPress.com desafía a los UA de rastreador y no sabemos qué pasa con GPTBot, ClaudeBot o PerplexityBot reales | 2.9 | Decidir qué se quiere (dejar pasar a OAI-SearchBot, Claude-SearchBot y PerplexityBot es lo que da visibilidad en respuestas; GPTBot y ClaudeBot son entrenamiento, es una decisión aparte). Revisar la opción de WordPress.com sobre rastreadores de IA. Si se quiere evidencia, pedir a Automattic los logs o mirar Jetpack Stats por UA. llms.txt es opcional y no suma al puntaje | chico | Franco |

---

## 6. Huecos

- **Search Console**: sin consultas, impresiones, CTR, posiciones, cobertura de indexación ni canonical elegido por Google. Las fases 4 (análisis) y la tabla «título vs. consulta» de la fase 5 no se hicieron. No se puede decir qué páginas traen tráfico ni si las descriptions con shortcodes afectaron el CTR.
- **GA4**: sin sesiones, conversiones (suscripción a Frase del día, donaciones) ni dispositivo.
- **Core Web Vitals**: sin CrUX ni Lighthouse. Solo peso de recursos.
- **Acceso real de bots**: 403 a UA de rastreador es anti-suplantación del hosting, no política del sitio; el acceso de bots verificados queda sin verificar.
- **SERP real**: el buscador disponible no respeta `site:` ni representa a Google; no se hizo la comparación con 3 a 5 resultados que pide `seo-page`.
- **Cobertura**: 19 páginas de 1672 URLs, 38 enlaces de los miles del sitio, sin rastreo completo.
- **Qué permite el plan de WordPress.com**: plugins, filtros de sitemap, edición de robots.txt. Supuesto: plan con plugins (hay Elementor, GTM4WP, Perfit), pero no se verificó.

---

## 7. Qué aportó el procedimiento de NotFair frente a una auditoría a mano

**Lo que sumó**

- **Un orden y una lista de verificación completa.** La secuencia robots → sitemap → metadatos → encabezados → schema → imágenes → enlaces → peso → bots de IA → informe de cinco prioridades evita olvidos. Sin la guía, probablemente no se hubiera revisado el sitemap de usuarios ni las páginas de «gracias» en el sitemap, que resultaron un hallazgo concreto.
- **La disciplina de separar observado, estimado y hueco.** El workflow lo repite en cada fase («una muestra no es un rastreo», «no inventes un puntaje de rendimiento», «una prueba por UA es diagnóstica aunque dé 200 o 403»). Eso cambió la lectura del 403 a bots: a mano se habría escrito «el sitio bloquea a GPTBot», que es falso.
- **La tabla de rastreadores de IA** (OAI-SearchBot vs. GPTBot, Claude-SearchBot vs. ClaudeBot, Google-Extended no gobierna AI Overviews) es información precisa y actualizada que a mano hay que ir a buscar a tres documentaciones distintas.
- **El árbol de decisión de schema** con las features retiradas (FAQ, HowTo, sitelinks search box) evita recomendar markup que ya no da nada.
- **La rúbrica GEO con pesos y vetos** da un número comparable entre páginas y en el tiempo. El veto por «sin autor identificable» puso en el centro el problema de `adminviviragradecidos`, que a mano se habría anotado como detalle menor.
- **Tiempo**: estimado, un 25 a 30 % menos que armar la misma auditoría desde cero, sobre todo por no tener que diseñar la estructura del informe ni el criterio de las tablas.

**Lo que no sumó o estorbó**

- **Cero herramientas.** Las skills son solo texto. Todo lo que mide (descargar, parsear, contar alt, verificar enlaces) se hizo con curl y un script propio. La promesa de automatización está en su MCP pago, que no se usó.
- **Más de la mitad del procedimiento depende de Search Console** (tendencias, CTR, canibalización, consultas por página). Sin GSC, `seo-analysis` queda reducido a una auditoría técnica genérica que cualquier checklist público cubre igual.
- **La rúbrica GEO está pensada para contenido comercial o SaaS** («estadísticas con unidades», «preguntas de comprador», «comparativas en tablas», «cita cada 500 palabras»). Para textos espirituales y traducciones de Br. David, los ítems de densidad de evidencia aplican poco y hubo que marcarlos «no aplica»; el puntaje queda sostenido por autoría, fechas y estructura. El propio documento admite que el puntaje no tiene relación calibrada con la probabilidad de cita.
- **El marco de citación de la rúbrica** se apoya en un paper de 2023 (Princeton GEO) con cifras de PAWC que el mismo texto califica de «representativas del setup del paper». No se verificó nada de eso para este informe y no conviene repetirlas como promesa de resultado.
- **Las skills empujan hacia el producto**: casi cada fase termina en «run /meta-tags-optimizer», «use the WordPress workflow», «connect the universal MCP». Hay que leerlas con filtro.
- **El puntaje de `seo-page`** sin GSC y sin SERP real es, por admisión del propio framework, razonamiento circular en la dimensión «intención». Sirve para ordenar arreglos dentro de la página, no para comparar con la competencia.

**Balance honesto**: el aporte real fue de método (orden, criterio de evidencia, vocabulario de bots de IA, vetos), no de capacidad. Los hallazgos que importan (shortcodes en descriptions, autor técnico, fechas masivas, páginas de gracias indexables, siete H1) se habrían encontrado a mano con la misma extracción; la guía hizo más probable encontrarlos todos en una pasada y escribirlos con el grado de certeza correcto. Para repetir la auditoría en tres meses, alcanza con este documento y el script; no hace falta volver a leer las skills.

---

## Anexo: archivos de trabajo de la sesión

Capturas HTML, headers y XML en `C:\Users\Franco\AppData\Local\Temp\claude\0b81028f39f5513e\216d3a4f-f420-4cc8-accc-d31eb8258e3c\scratchpad\va-fetch\` y el extractor en `...\scratchpad\va-tools\extract.py`. Son temporales: si se quiere repetir la medición, conviene copiar `extract.py` al repo.

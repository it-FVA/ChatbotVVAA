# Registro de bajas de plugins — viviragradecidos.org

*Hecho en el sitio de staging el 23/9/2026 (noche). Producción no fue tocada. Este documento es el acta: qué se sacó, por qué, con qué evidencia, y cómo repetirlo en producción. Autor de las decisiones: Franco (webmaster) con análisis de Claude. Documentos de respaldo: `plugins-impacto-2026-09-23.md` (análisis previo) y `plugins-los-31-que-quedan.md` (lo que queda).*

## Resumen

| | Antes | Después |
|---|---|---|
| Plugins instalados | 68 | 31 |
| Plugins activos | 56 | 31 |
| Bajas | — | **37** (12 borrados por estar inactivos + 25 desactivados por evidencia de no uso, y después borrados) |

**Verificación después de cada tanda**, en el staging: portada, un artículo (*Del «yo» al «nosotros»*), Círculo de Gratitud, Donaciones, Contacto, Quiénes somos, Videos de Br. David, Fotos Sudamérica 2013 y Pausa de los viernes. En todas: respuesta 200, cabecera y pie presentes, formulario de contacto, slider, galería y grilla funcionando, Frase del día igual, **cero errores en la consola del navegador**. Único aviso: reCAPTCHA "dominio inválido", propio del staging (la clave es de viviragradecidos.org).

**Cómo se obtuvo la evidencia:** (a) qué archivos CSS/JS carga cada plugin en siete páginas públicas; (b) búsqueda de los shortcodes de cada plugin en el contenido de las 162 páginas y 1.309 entradas; (c) rastreo de las 207 páginas del sitemap buscando los elementos HTML que cada plugin deja en la página renderizada; (d) el panel de WordPress (formularios, popups, eventos, galerías, snippets creados); (e) escáner de seguridad de WordPress.com.

## Tanda A — Borrados: ya estaban inactivos (12)

El sitio funcionaba sin ellos desde hacía tiempo. Riesgo cero. Borrarlos saca código viejo del servidor (varios con vulnerabilidades históricas en el escáner: Happy Elementor Addons, Rank Math).

| Plugin | Motivo |
|---|---|
| ActiveCampaign | Inactivo. Integración con un servicio de email que no se usa. |
| Advanced Order Export For WooCommerce | Inactivo. Exportador de pedidos; la tienda ya no vive en este sitio. |
| Anti-Malware Security and Brute-Force Firewall | Desactivado el 23/9 porque rompía las contraseñas de aplicación de WordPress (bloqueaba la API) y se peleaba con Smart Slider por el buffer de salida. Sin registrar, sin definiciones actualizadas. La seguridad la dan WordPress.com y Jetpack. |
| Flexible Posts Widget | Inactivo. Widget de entradas; el sitio no usa widgets. |
| Happy Elementor Addons | Inactivo. Addon de Elementor con vulnerabilidades registradas en dic-2025. |
| HTTP / HTTPS Removal | Inactivo. Parche de la migración a HTTPS, ya resuelta. |
| Metricool | Inactivo. Analítica de redes; se evaluó y no se adoptó. |
| Rank Math SEO | Inactivo. SEO; el sitio no lo usa (no hay sitemap ni metadatos de Rank Math). |
| The Post Grid Pro | Inactivo. Versión paga de The Post Grid, sin licencia en uso. |
| Toolset Types | Inactivo. Campos personalizados de otra época. |
| WordPress Quotes | Inactivo. Plugin de frases; probablemente el que creó el tipo `frase` que hoy está huérfano en la portada. |
| Youtuber | Inactivo. Embeber YouTube; WordPress lo hace nativo. |

## Tanda B — Desactivados y luego borrados: riesgo bajo (13)

| Plugin | Motivo | Evidencia |
|---|---|---|
| Theme Check | Herramienta de desarrollador para validar temas. No va en producción. | Sin efecto en el sitio público. |
| Easy Theme and Plugin Upgrades | Herramienta de una vez (subir un zip para actualizar). | Ídem. |
| Importador de WordPress | Herramienta de una vez (importar un XML). | Ídem. |
| Better Search Replace | Herramienta de una vez (buscar/reemplazar en la base). | Ídem. Había dos plugins para lo mismo. |
| Search & Replace Everything | Ídem. | Ídem. |
| Loco Translate | Traducir plugins/temas. Se activa el día que se necesita. | Sin efecto en el sitio público. |
| LightStart (modo mantenimiento) | Pone el sitio en mantenimiento. El sitio está público. | Sin uso. |
| Stream – Activity Log | Segundo registro de actividad. | Queda WP Activity Log, más completo. |
| Antispam Bee | Segundo antispam. | Queda Akismet, gestionado por WordPress.com. |
| Cleverwise Daily Quotes | Plugin de frases. **Vulnerabilidad alta abierta desde mayo de 2025** (escáner de WordPress.com). | 0 shortcodes en el contenido; la Frase del día de la portada no es de acá. |
| VR-Frases | Plugin de frases, tablas propias. | Panel: sin frases. 0 shortcodes. |
| Perfit WooCommerce | Sincroniza la tienda con Perfit. Vulnerabilidad media (ene-2026). | La tienda vive en tienda.viviragradecidos.org; Perfit se está reemplazando. |
| Enable jQuery Migrate Helper | Parche transitorio de 2020 para jQuery viejo. Vulnerabilidad media (may-2026). | El propio plugin avisaba "hace tiempo que no se registran avisos, puede que ya no lo necesites". Consola sin errores después de desactivarlo. |

## Tanda C-técnica — Desactivados y luego borrados: cero evidencia de uso (12)

| Plugin | Motivo | Evidencia |
|---|---|---|
| Ultimate Addons for Elementor (UAE / "EAU") | Cabeceras, pies y widgets extra para Elementor. | Cabecera y pie del sitio son plantillas de **Elementor Pro** (`elementor-location-header/footer`), verificado antes y después. 0 elementos `uael-`/`hfe-` renderizados en 207 páginas. |
| WP Go Maps | Mapas de Google. | 0 mapas en 207 páginas, 0 shortcodes. |
| WPUpper Share Buttons | Botones de compartir. | 0 elementos en 207 páginas; no cargaba archivos en ninguna. |
| Taxonomy List Widget | Widget de lista de etiquetas. | 0 en 207 páginas; el sitio no usa widgets. |
| Custom Sidebars | Barras laterales personalizadas. | 0 en 207 páginas; Elementor no usa barras laterales. |
| Youtube Live Stream Auto Embed | Embeber transmisiones en vivo. | 0 en 207 páginas, 0 shortcodes. |
| SSL Insecure Content Fixer | Parche de la migración a HTTPS. | Candado verde en todas las páginas de control después de desactivarlo. |
| Super Post | Listas de entradas por shortcode. | 0 shortcodes en contenido, 0 elementos renderizados. |
| amr shortcode any widget | Insertar widgets por shortcode. **Vulnerabilidad media (may-2025).** | 1 shortcode, en una página llamada "test", que no renderiza nada. |
| Display Posts | Listas de entradas por shortcode. | 1 shortcode, en "Blog", que no renderiza nada. |
| Slide Anything | Sliders. | 1 shortcode, en su propia página de preview. Smart Slider es el slider en uso. |
| WP Popups Lite | Popups. | 2 popups creados (2020 y 2024) con disparador por clase; 0 páginas contienen el disparador. |

## Lo que NO se sacó, aunque estaba en la lista inicial de "probablemente sobra"

La evidencia lo impidió; queda registrado para no repetir la discusión:

| Plugin | Por qué se queda (por ahora) |
|---|---|
| Smart Slider 3 | Shortcode en 39 páginas (2 del menú: Sobre Br. David y Quiénes somos, el hero de cada una). |
| Lightweight Grid Columns | `[lgc_column]` en 57 páginas (3 del menú) y 75 entradas. |
| Envira Gallery | 20 galerías creadas; una página la muestra. |
| Contact Form 7 + Redirection | 7 formularios; renderiza en Contacto, Quiénes somos, suscripción exitosa, bienvenido. |
| The Post Grid | Shortcode en 52 páginas (2 del menú: Videos y Artículos de Br. David). |
| Modern Events Calendar Lite + Fluent | 145 eventos cargados. **Vulnerabilidad alta sin parche** (el "Corregir" del escáner lo borra). Espera a Julián. |
| Born To Give Core + vc elements | El tema activo es Born To Give. |
| WPForms, WooCommerce, ACF, Meta Box, Editor y Widgets clásicos | Preguntas a Julián. |

La mayoría de estos están atrapados en páginas huérfanas (181 de las 205 no están en el menú) y se reemplazan con Elementor Pro en la etapa de optimización. Ver `plugins-los-31-que-quedan.md`.

## Procedimiento para producción

1. **Confirmación:** el staging pasa dos semanas con esta lista sin que nadie del equipo extrañe nada (Julián avisa si algo falta).
2. **Backup:** WordPress.com hace uno diario; anotar la hora del último antes de empezar (Hosting → Copias de seguridad).
3. **Tanda A en producción:** Plugins → Inactivos → borrar los 12. Sin riesgo.
4. **Tanda B en producción:** seleccionar los 13 → Acciones en lote → **Desactivar** (no borrar). Recorrer las 9 páginas de control. Consola sin errores.
5. **Tanda C-técnica en producción:** seleccionar los 12 → Desactivar. Recorrer las 9 páginas de control, con especial atención a cabecera y pie.
6. **Una semana después**, si nadie reportó nada: borrar los 25 desactivados.
7. **Volver a medir** rendimiento en Hosting → Rendimiento (línea de base del 24/9: 73/100, FCP 3,16 s, 4 MB) y volver a correr el escáner (línea de base: 5 riesgos; deben quedar solo MEC, o ninguno).
8. Anotar fecha y resultado al pie de este documento.

**Reversión:** cualquier plugin desactivado se reactiva con un clic. Los borrados se reinstalan desde el repositorio de WordPress en un minuto (ninguno tenía configuración que valga la pena conservar; las excepciones, WP Popups y sus 2 popups, quedan en la base aunque el plugin se borre).

## Registro de aplicación en producción

| Fecha | Tanda | Quién | Resultado |
|---|---|---|---|
| 23/9/2026 23:50 | Adelanto de seguridad: **Cleverwise Daily Quotes** y **amr shortcode any widget** desactivados (no borrados) en producción, por vulnerabilidades abiertas desde may-2025 y cero uso | Franco (autorizó) / Claude (ejecutó) | Producción: 66 instalados, 54 activos, 12 inactivos. Portada, artículo, Círculo, Contacto y Quiénes somos: 200, cabecera y pie presentes, sin shortcodes crudos. Escáner: quedan 3 riesgos (jQuery Migrate, Perfit WooCommerce → tanda B; MEC → espera a Julián). |

## Actualización 29/10/2026 — Modern Events Calendar fuera, en pruebas y en producción

**Pedido de Franco (29/10):** el escáner de WordPress.com seguía marcando «Modern Events Calendar Lite 6.2.5» con vulnerabilidad alta (abierta desde el 29/7/2025); desactivar y borrar en el sitio de pruebas y, si no afecta nada, en producción.

**Chequeo antes de tocar (datos del 27 al 29/10):**
- 136 eventos cargados en producción; el último se creó el 30/10/2023 y la última modificación fue el 28/11/2023. Nadie carga eventos desde hace tres años.
- El menú del sitio no enlaza a ningún evento ni calendario: «Actividades» lleva a /comunidad-de-practica/ y «Eventos» a /noche-de-la-gratitud/. La portada no enlaza a /events/.
- Las únicas páginas que usaban el plugin son tres huérfanas de 2023 con **cero visitas en 2026** según la revisión del 24/9 (`paginas-web-2026-09-24.csv`, ya marcadas «Estructura vieja o prueba, sin visitas: Papelera»): /actividades/ (shortcode `[MEC id=32415]` con «próximas propuestas»), /agenda/ (el calendario) y /nuestras-actividades/.
- Respaldo: los 136 eventos (título, fecha, texto, link) quedaron en `analisis/respaldos/mec-events-viviragradecidos-2026-10-27.json`, bajados por la API pública antes de borrar.

**Prueba en el sitio de pruebas (staging):** se desactivaron MEC Lite y MEC Fluent-view Layouts y se compararon ocho páginas (portada, Mes de la gratitud, Retiro 2025, Donaciones, Quiénes somos, Actividades, Frase del día, Contacto) con una foto tomada antes: siete idénticas; la única que cambió fue /actividades/, que ahora muestra el shortcode en crudo en vez de la lista de eventos (página huérfana, sin visitas). Las URLs /events/… responden 301 a la portada. Después se borraron los dos plugins: 31 → 29 activos.

**Producción (29/10):** mismo procedimiento, mismo resultado: siete páginas idénticas, /actividades/ con el shortcode en crudo, /events/… con 301. Plugins borrados; quedan 64 instalados. Se corrió el escáner de WordPress.com después (resultado abajo).

**Queda:** las tres páginas huérfanas van a la papelera con la tanda de Julián (tarjeta «181 páginas huérfanas»); si se quiere, /actividades/ se reescribe sin el calendario. De las otras cuatro amenazas del escáner: Cleverwise Daily Quotes y amr shortcode any widget están inactivos desde el 23/9 pero siguen instalados (borrarlos los saca del escáner); Enable jQuery Migrate Helper y Perfit WooCommerce siguen activos y caen con la limpieza general (tandas B y C).

**29/10, segundo paso:** en el sitio de pruebas Cleverwise Daily Quotes y amr shortcode any widget ya no existen (se borraron con la limpieza de septiembre: 29 plugins, todos activos). En producción siguen instalados e inactivos desde el 23/9, con cero uso verificado; borrarlos es apretar «Borrar» en Plugins → Inactivos para cada uno, y con eso el escáner baja de 5 amenazas a 2 (jQuery Migrate Helper y Perfit WooCommerce, activos, tanda B). Claude dejó esto para que lo haga Franco: el borrado en producción lo frenó el control de permisos.

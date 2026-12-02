# Sitio viviragradecidos.org: limpieza de shortcodes huérfanos (12/11/2026)

Hecho desde la sesión coordinadora con el conector de WordPress.com, en producción (blog 235490878), después de borrar los plugins que los interpretaban. Cada página se verificó en la URL pública: ningún corchete de estos shortcodes queda a la vista. Todo es reversible por revisiones y por Jetpack Backup (copia completa del 12/11 17:07 UTC).

## Páginas

| id | Título | URL | Shortcode | Qué se hizo | Verificado |
|---|---|---|---|---|---|
| 700 | Frase del día | /frase-del-dia/ | `[cw_daily_quotes]` | Sacado con su cuadro de borde amarillo y la fila de columnas vacía; queda el slider y el formulario de suscripción | sí |
| 53354 | (sin título, home vieja) | /53354-2/ | `[cw_daily_quotes]` | Sacados el título «Frase del día» y el shortcode; la columna queda vacía | sí |
| 46557 | Home test 2023 | /home-test-2023/ | `[cw_daily_quotes]`, `[MEC id=32490]`, `[MEC id=32494]` | Sacados los tres; quedan los títulos «Te invitamos a participar…» y «Agenda» con sus botones | sí |
| 6345 | Videos destacados | /videos-destacados/ | `[youtuber]` ×3 | Reemplazados por `[embed]URL[/embed]`. **Los 3 videos ya no existen en YouTube** (oEmbed 404: YxSuIllFM6Y, 5f4_gPaTI3E, A2EXnsjdY1s), así que se ven como link; ya estaban rotos antes | sí |
| 34108 | En vivo | /en-vivo/ | `[youtuber]` | Ídem; el video 6tRY2HzC-EQ ya no existe en YouTube, se ve como link | sí |
| 30179 | Hugo Mujica - Conversaciones con Br. David | /columnistas/hugo-mujica/hugo-mujica-conversaciones-con-br-david/ | `[youtuber]` ×2 | Reemplazados por la URL sola: los 2 videos se ven embebidos | sí |
| 54123 | Mensaje de Navidad de Br. David 2023 | /mensaje-de-navidad-de-br-david-2023/ | `[youtuber]` | Reemplazado por la URL sola: el video se ve embebido | sí |
| 38208 | 1-Videos eventos | /1-videos-eventos/ | `[MEC_search_bar]` | Sacado con el título «Busca por orador» y la columna; el texto ya no menciona buscar por orador | sí |
| 32981 | Conferencias | /conferencias-2/ | `[MEC_search_bar]` | Ídem («Busca por facilitador») | sí |
| 38123 | (página de prueba de The Post Grid) | /the-post-grid-id38056-title2-prueba/ | `[MEC_search_bar]` | Sacado con su título | sí |
| 34230 | Actividades | /actividades/ | `[MEC id=32415]` | Sacado el bloque «Nuestras próximas propuestas» entero (título, calendario y botón «Ver la agenda completa») | sí |
| 32520 | Calendario de eventos online | /eventos-online/ | `[MEC id=32494]` | Era lo único: **página vacía** | sí |
| 30680 | test | /test/ | `do_widget(quotescollection-2)` | Queda solo «Prueba quotes» | sí |
| 15157 | Submissions | /crf_submissions/ | `[CRF_Submissions]` | Era lo único: **página vacía** | sí |
| 53176 | My Calendar | /my-calendar/ | `[my_calendar]` | Era lo único: **página vacía** | sí |

## Widget

`custom_html-62` de la barra `cs-27` «Frase del día + Tienda online» (Custom Sidebars): tenía el título «Frase del día», el shortcode y el formulario de Perfit. Los widgets de HTML clásico no se pueden editar por el conector, así que se creó un widget de bloque nuevo (`block-2`) en la misma barra con el formulario de suscripción y el mismo estilo, y el viejo pasó a «Widgets inactivos» (recuperable desde el escritorio). Queda detrás de «Librería de la Gratitud» (`custom_html-63`): si molesta el orden, se arrastra en Apariencia → Widgets.

## Pendiente

- **14683 (home-new)** es de Elementor: el `[cw_daily_quotes]` está en un widget de texto de los datos de Elementor, no en el contenido. Hay que sacarlo desde el editor de Elementor (o borrar la página, que es una home vieja fuera del menú).
- **Páginas que quedaron vacías** (32520, 15157, 53176) y **páginas de prueba** (30680, 38123, 53354, 46557): candidatas a papelera en la revisión de huérfanas de Julián (tarjeta 58).
- **Videos borrados de YouTube** en 6345 y 34108: decidir si se reemplazan por otros o se archiva la página.
- Shortcodes de plugins que siguen activos y se irán con el pase a Elementor Pro: `[lgc_column]`, `[smartslider3]`, `[the-post-grid]`, `[super-post]`, `[display-posts]`.

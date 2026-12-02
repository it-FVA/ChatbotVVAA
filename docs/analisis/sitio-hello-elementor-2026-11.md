# Clon: Hello Elementor en lugar de Born To Give (12/11/2026)

Hecho en el clon (blog 237827906, staging-3803-viviragradecidosdotorg.wpcomstaging.com), no en producción. Franco pidió avanzar con el cambio de tema.

## Qué se hizo
1. `wpcom-switch-theme hello-elementor` en el clon (se instaló desde WordPress.org y quedó activo; Born To Give sigue instalado por si hay que volver).
2. Sin tocar nada más, el encabezado, el pie y la plantilla de entradas siguieron funcionando: son de Elementor Pro (Theme Builder: pie 64907, plantilla 65119), no del tema. La home 2026 se ve idéntica.
3. Lo que cambió fueron las **páginas clásicas** (las 123 sin Elementor): Hello no trae tipografía ni ancho de contenido, así que el texto salía en fuente del sistema, más grande y a todo el ancho, y con el título de la página duplicado arriba.
4. Para eso se cargó un snippet PHP en Code Snippets del clon (id 8, «Hello Elementor: tipografía y ancho como Born To Give (páginas clásicas)», activo) que reproduce los valores medidos en producción con Born To Give. Código al final.

## Comparación clon vs producción (valores calculados en el navegador, 1024 px)

| Página | Qué | Producción (Born To Give) | Clon (Hello + snippet) |
|---|---|---|---|
| /columnistas/hugo-mujica/ | párrafo | Open Sans 14/21 #565656 | igual |
| | h1 | Georgia 28/36 | igual |
| | h2 | Open Sans 17/23 | igual |
| | ancho de contenido | 940 px | 940 px |
| | título duplicado arriba | oculto | oculto |
| /videos-destacados/ | h2, h4, h6, columnas (9) | Open Sans 17, 16, Georgia 24 | igual |
| /actividades/ | h1, h3, p, botón, slider (1), imagen 293 px | Georgia 28, Open Sans 19 semibold, 14, botón negro | igual |
| /un-mundo-distinto/ (entrada) | título | banner del tema oculto («Blog») | h1 «Un mundo distinto» visible, Georgia 28 |
| / (home 2026) | plantillas Elementor | 64841, 64008, 64907 | iguales |
| /contacto/ | formulario | presente | presente |

Diferencias que quedan, a decidir con ojos de diseño (Franco o Julián, mirando el clon):
- En las entradas, Hello muestra el título como h1 arriba del contenido; Born To Give lo escondía en un banner. Parece mejor, pero es un cambio visible.
- Botones de compartir: el clon no tiene WPUpper (producción sí). Antes de pasar el tema, activar Compartir de Jetpack.
- No se revisaron las 203 páginas una por una en el clon; se midieron 5 y la home. Lo que tiene Smart Slider, columnas o Post Grid sigue funcionando porque esos plugins siguen activos.

## Para pasarlo a producción
1. Crear el mismo snippet en producción (copiar el código de abajo, activarlo). No hace nada mientras el tema sea Born To Give (`get_template() !== 'hello-elementor'`).
2. `wpcom-switch-theme hello-elementor` en producción fuera de horario, con copia de Jetpack previa.
3. Mirar home, una entrada, un columnista, contacto y una página clásica. Volver a Born To Give es un clic si algo falla.

## Snippet (Code Snippets, PHP, «Ejecutar en todas partes»)
```php
// (12/11/2026) Hello Elementor: tipografia y ancho de contenido como los tenia Born To Give, para las 123 paginas clasicas (sin Elementor). Probado primero en el clon.
// Valores medidos en produccion con Born To Give: cuerpo Open Sans 14px/21px #565656, contenido 940px, h1 Georgia 28px, h2 17px, h3 19px semibold, h4 16px, h6 Georgia 24px, links #f19f00.
add_action( 'wp_enqueue_scripts', function () {
	if ( get_template() !== 'hello-elementor' ) { return; }
	wp_enqueue_style( 'fva-open-sans', 'https://fonts.googleapis.com/css?family=Open+Sans:400,600&subset=latin&display=swap', array(), null );
	$css = '
body { font-family: "Open Sans", Arial, Helvetica, sans-serif; font-size: 14px; line-height: 21px; color: #565656; }
.page .page-header { display: none; }
body:not(.elementor-page) .site-main, .elementor-widget-theme-post-content { max-width: 940px; margin-left: auto; margin-right: auto; }
.site-main h1, .elementor-widget-theme-post-content h1 { font-family: Georgia, serif; font-size: 28px; line-height: 36px; font-weight: 400; color: #303030; }
.site-main h2, .elementor-widget-theme-post-content h2 { font-family: "Open Sans", Arial, sans-serif; font-size: 17px; line-height: 23px; font-weight: 400; color: #565656; margin-bottom: 15px; }
.site-main h3, .elementor-widget-theme-post-content h3 { font-family: "Open Sans", Arial, sans-serif; font-size: 19px; line-height: 25px; font-weight: 600; color: #232323; margin-bottom: 15px; }
.site-main h4, .elementor-widget-theme-post-content h4 { font-family: "Open Sans", Arial, sans-serif; font-size: 16px; line-height: 26px; font-weight: 400; color: #444444; margin-bottom: 15px; }
.site-main h6, .elementor-widget-theme-post-content h6 { font-family: Georgia, serif; font-size: 24px; line-height: 28px; font-weight: 400; color: #232323; margin-bottom: 15px; }
.site-main p, .elementor-widget-theme-post-content p { margin-bottom: 20px; }
.site-main a, .elementor-widget-theme-post-content a { color: #f19f00; }
.site-main h1 a, .site-main h2 a, .site-main h3 a, .site-main h4 a, .site-main h6 a { color: inherit; }
.site-main button, .elementor-widget-theme-post-content button { font-size: 15px; line-height: 15px; padding: 10px 18px; border: 0; cursor: pointer; color: #000000; }
';
	wp_add_inline_style( 'fva-open-sans', $css );
}, 20 );
```

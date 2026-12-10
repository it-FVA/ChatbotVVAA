# Jetpack Boost: estado antes de tocar nada (10/12/2026, ~12:15)

Leído del panel Jetpack → Boost (wp-admin) y de las páginas públicas con curl sin caché. **No se cambió nada en Boost todavía.**

## Módulos

| Módulo | Estado |
|---|---|
| Optimizar la carga de CSS crítico (manual) | **Activo** («5 archivos generados el aviso del 13 de nov», con aviso de que hay páginas nuevas y conviene regenerar) |
| Páginas de sitio de caché | Activo (caché de WordPress.com) |
| Aplazar el JavaScript no esencial | Activo (excepto: ninguno) |
| Aplazar las fuentes web | Apagado |
| Concatenar JavaScript | Activo (excepto: jquery, jquery-core, underscore, backbone) |
| Concatenar CSS | Apagado |
| Optimiza las imágenes de LCP | Activo |
| CDN de imágenes | Activo |
| Activar guía de imágenes | Apagado |
| Páginas principales | Solo «Página de inicio» |

Puntaje que muestra el panel: escritorio 93, móvil 66, global B.

## CSS crítico que se sirve hoy (copias tal cual del `<style id="jetpack-boost-critical-css">`)

El CSS crítico **no es uno solo**: Boost sirve tres según el tipo de página.

| Archivo | Caracteres | Se sirve en |
|---|---|---|
| `critical-css-antes-portada.css` | 33.305 | portada |
| `critical-css-antes.css` | 27.814 | entradas (`/fidelidad/`) |
| `critical-css-antes-paginas.css` | 61.656 | páginas (`/temas/gratitud/`, la biografía, La Pausa de los Viernes, mismo md5) |

md5: portada 21d09ded97bee5d0c24b4c621d60cf1a, entradas 484b171bf8f792320ef11b69da8052ae, páginas 46be77bc391270e92883c87804f6ae23.

# Plan del sitio viviragradecidos.org (12/11/2026)

> **Estado (13/11/2026, 18:40):** las siete etapas están cerradas. El detalle de cada una está en `HANDOFF.md` (entradas del 12/11 y 13/11).

**Objetivo (Franco):** producción y staging iguales, optimizados, con cada plugin justificado, sin duplicados, sin errores de ortografía, rendimiento en verde en móvil y escritorio, y un diseño prolijo que encaje en los dos formatos.

## Hecho (12/11)
- Plugins: 65 → 29 activos; Jetpack Scan en 0 amenazas. Evidencia por plugin en `sitio-plugins-2026-11.md` y `sitio-tanda3-chequeo-2026-11.md`.
- Tema: Born To Give → Hello Elementor, con snippet de tipografía para las páginas clásicas (`sitio-hello-elementor-2026-11.md`).
- Barras laterales y widgets de Super Post: no se veían en ningún lado desde que el sitio pasó a Elementor Pro; se fueron sin reemplazo. Los 4 listados vivos usan el bloque nativo.
- Páginas: 77 huérfanas fuera de línea (54 con 301). Quedan 38 en el menú y 88 «dudosas» (`sitio-huerfanas-2026-11.md`).
- Ortografía: 347 correcciones en las 38 del menú, con las reglas de Franco (`sitio-ortografia-reemplazos-2026-11.md`).
- Spam y shortcodes huérfanos limpiados.

## Lo que queda, en orden y por qué

### Etapa 1 · Funcional (primero: lo que un visitante usa hoy)
Contacto (CF7 manda), donaciones (botones y retorno), tienda (links al subdominio), buscador, 404, redirecciones 301, Frase del día (snippet + home), compartir en entradas (Compartir de Jetpack en lugar de WPUpper), scripts viejos (Google Analytics UA en 2 páginas), comentarios (Akismet). Si algo falla, se arregla antes de seguir.

### Etapa 2 · Las 88 «dudosas» y los editores viejos
Las decidimos nosotros con regla: se queda lo que es parte de una sección vigente (Temas 2026, fichas de libros, Columnistas, legales y servicio) o tiene visitas en 2026; se redirige lo que tiene tráfico pero está repetido; a la papelera lo demás. Con eso sale la lista final de páginas que todavía usan Smart Slider 3, Lightweight Grid Columns o The Post Grid: esas se rehacen en Elementor Pro una por una (copia previa de Jetpack), y al final se desinstalan los 3 plugins + WPUpper. Staging queda igual que producción.

### Etapa 3 · Ortografía que falta
Entradas del blog (1388, por tandas con las mismas reglas), textos que vienen de listados y formularios (se corrigen en la entrada o en el plugin), y las páginas que se queden de la etapa 2.

### Etapa 4 · Rendimiento
Línea de base con el panel de WordPress.com (Rendimiento) y PageSpeed, en producción y staging. Palancas, en orden: imágenes (115.000 archivos subidos: tamaños y formato), Page Optimize (concatenar/diferir), Elementor (carga diferida, DOM optimizado, fuentes), plugins que cargan en todas las páginas (Smart Slider, The Post Grid hasta que se vayan), Jetpack Boost si hace falta. Probar en staging, aplicar en producción, medir después de cada paso.

### Etapa 5 · Diseño
Revisión página por página en móvil y escritorio, con Franco: retoques (ej. botones «flotantes» de la home: fondo sólido o borde), tipografía consistente, espaciados. Primero las 38 del menú, después lo que quede.
Criterios de Franco (13/11): **no se pierde contenido escrito y nada queda en 404 o inaccesible**; se arranca por lo publicado y visible en la navegación del sitio, y después lo demás. Los links rotos que aparezcan en la ortografía del blog (29781 y 26174 hacia /temas/ viejas) se arreglan acá apuntando a las Temas 2026 o se dejan como texto, nunca a un 404.

### Etapa 6 · Cierre
Rehacer el staging desde producción, verificar que son iguales, dejar la lista de plugins con su justificación y el procedimiento de mantenimiento.

**Por qué este orden:** lo funcional protege lo que ya usa la gente; sacar páginas y plugins antes de optimizar evita medir ruido; la ortografía y el diseño se hacen sobre lo que va a quedar; el staging se rehace al final para no repetir trabajo.

### Etapa 7 · Corpus del chatbot (al final de todo)
Cuando el sitio esté terminado (etapas 1 a 6 cerradas), volver a traer al corpus todas las entradas y páginas de la web, porque van a venir con la ortografía corregida, y reemplazar los fragmentos actuales de origen web en `fragmentos.jsonl` y en Supabase (`fragmentos_emb`). Pedido de Franco del 13/11. Es un paso posterior a todo lo demás, no se mezcla con las etapas del sitio.

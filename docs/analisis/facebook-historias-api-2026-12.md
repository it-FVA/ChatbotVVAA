# Historias de Facebook por la Graph API — análisis (14/12/2026)

*Para la decisión de la weekly del 14/12: la Frase del día pasa a «Frase y Práctica del día», dos historias seguidas en Instagram y lo mismo en Facebook. Hasta hoy la plataforma publica en Facebook posteos, carruseles y videos de la página, pero no historias. Este documento dice qué pide Meta, qué comprobé en vivo con el token de página actual y qué quedó implementado.*

Fuentes: la documentación vigente de Meta (Page Stories API, referencia de `/{page-id}/photos`, changelog de las versiones 25 y 26 de la Graph API), leída el 14/12/2026, más pruebas en vivo contra `graph.facebook.com/v27.0` con el token de página de la Fundación. Lo que no está en esas fuentes se marca como **supuesto** o **sin confirmar**.

- Page Stories API: https://developers.facebook.com/docs/page-stories-api
- Fotos de página: https://developers.facebook.com/docs/graph-api/reference/page/photos
- Changelog v25 (retiro de métricas en junio 2026): https://developers.facebook.com/docs/graph-api/changelog/version25.0
- Anuncio de v25: https://developers.facebook.com/blog/post/2026/02/18/introducing-graph-api-v25-and-marketing-api-v25/

## 1. Resumen

| Pregunta | Respuesta | Fuente |
|---|---|---|
| ¿Se puede publicar una historia de foto en la página por API? | Sí: dos llamadas, subir la foto sin publicar y después `POST /{page-id}/photo_stories` con `photo_id`. | Doc Page Stories API |
| ¿Alcanzan los permisos del token actual? | **Sí.** El token de página tiene `pages_manage_posts`, `pages_read_engagement`, `pages_show_list` y `read_insights`, que es lo que pide la doc. No hay que pedir nada nuevo en developers.facebook.com. | `debug_token` en vivo, 14/12 |
| ¿Formato? | Foto: jpeg, bmp, png, gif o tiff, hasta 10 MB (la referencia de fotos dice 4 MB; vale el menor). Meta no fija relación de aspecto para la foto; el 9:16 (1080×1920) sale de la doc de video y es lo que usa la historia de Instagram. | Doc Page Stories API |
| ¿Se programa? | **No.** La Page Stories API no tiene `scheduled_publish_time`; solo publica en el momento. La cola de la plataforma la publica a su hora. | Doc (ausencia del parámetro) |
| ¿Qué devuelve? | `{"success": true, "post_id": "<id de la historia>"}`. Ese `post_id` es el que lista `GET /{page-id}/stories` y el que lleva a las métricas. | Doc + en vivo |
| ¿Métricas? | `GET /{post_id}/insights` con las métricas propias de historias (vistas, alcance único, interacciones, respuestas, reacciones, compartidos, stickers). **Duran meses**, no 24 h como en Instagram. | En vivo, 14/12 |
| ¿Historia de video? | Sí, `POST /{page-id}/video_stories` en tres fases (start, subida por `file_url`, finish). Implementada pero **sin probar en vivo**. | Doc Page Stories API |

## 2. Publicar una historia de foto

Flujo documentado por Meta (versión de los ejemplos: v27.0):

1. `POST /{page-id}/photos` con `url=<URL pública https de la imagen>` y `published=false`. Devuelve `{"id": "<photo_id>"}`. La foto queda en los servidores de Meta sin salir; si no se usa en 24 horas, Meta la borra.
2. `POST /{page-id}/photo_stories` con `photo_id=<ese id>`. Devuelve `{"success": true, "post_id": "<id de la historia>"}`.

Condiciones que fija la doc:

- La persona que autorizó el token tiene que poder hacer la tarea `CREATE_CONTENT` en la página. Permisos: `pages_manage_posts`, `pages_read_engagement` y `pages_show_list` (`business_management` solo si el token es de un usuario de sistema de Business; no es nuestro caso).
- La foto no puede haberse usado antes en un posteo publicado. La Frase del día compone una imagen vertical aparte para la historia, así que no choca con el posteo cuadrado.
- Sin texto: la API de historias no acepta `caption` ni `message`. La frase y la práctica van dentro de la imagen, igual que en la historia de Instagram.
- Límite de tamaño: 10 MB en la doc de historias, 4 MB en la referencia de fotos. Las compuestas de la plataforma pesan mucho menos que 4 MB (JPG 1080×1920).
- Límite de cantidad por día: **no está en la doc**. Solo aplica el límite general de llamadas por página (error 80001). Supuesto: dos historias por día no se acercan a ningún tope.
- Duración de la historia: la doc no la dice; en la página se ven 24 horas como cualquier historia (supuesto razonable; las que lista la API aparecen como `archived` al día siguiente).

## 3. Historia de video

Documentada en la misma página, tres pasos:

1. `POST /{page-id}/video_stories` con `upload_phase=start` → `{"video_id", "upload_url"}` (la `upload_url` es de `rupload.facebook.com`).
2. `POST` a esa `upload_url` con las cabeceras `Authorization: OAuth <token>` y `file_url: <URL pública del video>` (nuestros recortes viven en WordPress con URL pública). Meta rechaza hosts que bloqueen el user agent `facebookexternalhit/1.1` en robots.txt y URLs de su propio CDN. Devuelve `{"success": true}`.
3. `POST /{page-id}/video_stories` con `video_id` y `upload_phase=finish` → `{"success": true, "post_id"}`. Facebook procesa el video después; el estado se consulta con `GET /{video_id}?fields=status`.

Requisitos del video: mp4, 9:16, 1080×1920 recomendado (mínimo 540×960), de 3 a 60 segundos (la doc dice 90 pero aclara que como historia no puede pasar de 60), H.264 o H.265, 24 a 60 fps, audio AAC. Los recortes de la plataforma salen de `procesar_clips.py` en vertical cuando se eligen así.

## 4. Permisos: comprobación en vivo

Con el token de página cargado en `%USERPROFILE%\.fva\secrets.toml` (el mismo de Render y de GitHub), `GET /debug_token` el 14/12 devolvió: token válido, tipo `PAGE`, sin vencimiento (`expires_at: 0`), acceso a datos hasta el 12/1/2027 (`data_access_expires_at`), app `1365474177851120` («Vivir Agradecidos»), permisos `read_insights`, `pages_show_list`, `pages_read_engagement`, `pages_read_user_content`, `pages_manage_posts`, `public_profile` y los dos de WhatsApp.

Conclusión: los permisos que pide la Page Stories API ya están. No hace falta pedir ninguno nuevo en developers.facebook.com ni pasar por App Review para esto.

Verificado además:

- `GET /{page-id}/stories` responde (200) y lista las historias de la página con `post_id`, `status`, `creation_time`, `media_type` y `media_id`. El 14/12 había historias archivadas publicadas a mano desde la página (la invitación al Círculo de Gratitud del 11/12, la promoción de Navidad de la tienda el 12/12). Las historias que la plataforma manda a Instagram **no** aparecen en Facebook: la cuenta no comparte historias de Instagram a Facebook automáticamente, así que publicar la historia desde la plataforma no duplica nada.
- El objeto de una historia no se lee como posteo: `GET /{post_id}?fields=id` da «nonexisting field». Solo tiene `insights`.

Aviso sobre la versión: `publicar.py` usa `graph.facebook.com/v21.0` para todo Facebook. Según el changelog, v21.0 se retira el **21 de enero de 2027**. Los endpoints de historias existen desde v18, así que funcionan en v21, pero conviene subir `FB_HOST` (y `IG_HOST`) a v25 o posterior antes de esa fecha; es un cambio aparte de este.

## 5. Métricas de una historia (comprobado en vivo)

`GET /{post_id}/insights` sin `metric` devuelve las métricas que aplican. Con `metric` solo acepta estas (lista textual del error de Meta, 14/12):

| Métrica | Qué es | Clave normalizada en la plataforma |
|---|---|---|
| `story_media_view` | vistas (título «Visualizaciones») | `vistas` |
| `story_total_media_view_unique` | personas únicas que la vieron | `alcance` |
| `story_interaction` | interacciones | `interacciones` |
| `pages_fb_story_replies` | respuestas (texto y GIF) | `respuestas` |
| `pages_fb_story_thread_lightweight_reactions` | reacciones | `me_gusta` |
| `pages_fb_story_shares` | compartidos | `compartidos` |
| `pages_fb_story_sticker_interactions` | toques en stickers | solo en `crudo` |
| `page_story_impressions_by_story_id` y `_unique` | impresiones (retiradas con v26, julio 2026) | Meta las ignora en silencio: no las pedimos |

Todas con `period: lifetime` y un solo valor. Ejemplo real del 14/12: la historia del 12/12 a las 08:00 tenía 86 vistas y 82 personas; una del 12/10 seguía dando 252 vistas, 237 personas y 4 interacciones dos meses después. Por eso la captura de métricas no trata estas historias como vencidas a las 26 h (eso sigue valiendo solo para Instagram).

Permiso para leerlas: `read_insights` (ya está en el token). El `media_id` de la historia también acepta `/insights` pero devuelve vacío: hay que usar el `post_id`.

## 6. Qué quedó implementado (14/12)

- `publicar.publicar_facebook_historia(cfg, imagen_url, quien, fecha)`: modos apagado, simulado y real como el resto de Facebook; en real hace las dos llamadas del punto 2 y guarda `post_id` como id de la pieza, más la URL de la historia si `GET /{page-id}/stories` la trae. Con `fecha` futura devuelve error (Facebook no programa historias); la cola la publica a su hora.
- `publicar.publicar_facebook_historia_video(...)`: las tres fases del punto 3. **Sin probar en vivo.**
- `canales.py`: una pieza de Facebook con `resultado.formato = "historia"` se despacha a esas funciones (foto o video). `Canal.va_a_la_cola(modo, formato)`: una historia con fecha va siempre a la cola, aunque Facebook esté en real.
- Frase del día: nueva salida `historia_facebook` en `canales.SALIDAS_FRASE` (interruptor «Facebook (historia, 1080×1920, 24 h)» en Administración → Configuración y en la tarjeta «Mañana»), **apagada por defecto**. Usa la misma imagen vertical que la historia de Instagram (`programar_frases.encolar_frase`).
- Métricas: `metricas_meta.insights_historia_facebook(cfg, post_id)` con la lista del punto 5; `metricas._captura_meta` la usa para las piezas de Facebook con formato historia.
- Pruebas: `api/tests/test_facebook_historia.py` y casos nuevos en `test_frase_cola.py` y `test_metricas.py`.

## 7. Lo que falta decidir o probar

- **Prueba en real**: una historia de prueba en la página (necesita el OK de Franco; el canal Facebook está en real en Render). Con la prueba hecha, prender `historia_facebook` en Configuración para que la Frase del día salga también ahí.
- La **Práctica del día** como segunda historia (práctica sobre fondo plano) es la otra mitad de la decisión de la weekly: pendiente de diseño; cuando exista, sale por el mismo conector.
- Subir la versión de la Graph API en `publicar.py` antes del 21/1/2027.
- Si en algún momento Meta pide App Review para `pages_manage_posts` en modo Live con más usuarios, la app ya está en Live con esos permisos: no aplica hoy.

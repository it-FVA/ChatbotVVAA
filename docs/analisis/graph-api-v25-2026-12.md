# Graph API: de v21.0 a v27.0 (15/12/2026)

*Meta retira la v21.0 de la Graph API el **21 de enero de 2027**. Este documento dice qué cambió entre v22 y v27 en lo que usa la plataforma, qué se comprobó en producción con llamadas de solo lectura y qué quedó sin comprobar. El nombre del archivo dice v25 porque el pedido era «v25 o la última estable»: la última estable es la **v27.0** (4/11/2026) y a esa se subió.*

Fuentes (leídas el 14/12/2026 en developers.facebook.com):

- Lista de versiones y fechas: https://developers.facebook.com/docs/graph-api/changelog/
- Changelogs de v22.0 a v26.0: https://developers.facebook.com/docs/graph-api/changelog/version22.0 (y 23, 24, 25, 26). El de v27.0 está en https://developers.facebook.com/documentation/development/graph-api/changelog/version27.0 (la ruta `/docs/...` da 404).
- Anuncio de v25: https://developers.facebook.com/blog/post/2026/02/18/introducing-graph-api-v25-and-marketing-api-v25/ (v26: `/blog/post/2026/07/29/...`, v27: `/blog/post/2026/11/04/...`)
- Changelog de Instagram Platform: https://developers.facebook.com/documentation/instagram-platform/changelog
- Referencias de insights de Instagram (media y cuenta) y de publicación de contenido, bajo https://developers.facebook.com/documentation/instagram-platform/

Lo que no figura en esas fuentes se marca como **sin confirmar**. No pude leer la referencia de insights de Páginas de Facebook (se dibuja con JavaScript y la página vino vacía): lo de Facebook sale del changelog y de las pruebas en vivo.

## 1. Qué se cambió en el código

| Archivo | Cambio |
|---|---|
| `publicar.py` | Nueva constante `GRAPH_VERSION = "v27.0"`; `IG_HOST` y `FB_HOST` salen de ella. Antes eran dos textos con `v21.0`. |
| `api/salud.py` | Dejó de tener versiones propias: el chequeo del token de la página (`debug_token`, que iba sin versión) y el de Instagram (`/me`, que iba con `v21.0` fijo) usan `publicar.FB_HOST` y `publicar.IG_HOST`. |
| `api/tests/test_metricas.py`, `test_salud.py` | Las URLs esperadas pasan a `v27.0`. |

No hizo falta tocar `metricas_meta.py`: las listas de métricas ya estaban en los nombres vigentes (el cambio de `impressions` a `views` y de `*_impressions_unique` a `*_media_view` se hizo el 8/11). Tampoco `meta_token.py`: `refresh_access_token` no lleva versión y Meta no registra cambios. El código viejo en `corpus-pipeline/archivo/` (conectores históricos) conserva `v21.0` a propósito: está archivado y no corre.

**Por qué v27 y no v25.** v25 vence el 29/7/2028 y v27 todavía no tiene fecha («TBD»), pero lo que pesa es que v27 es la que ya usábamos en las pruebas de historias del 14/12, y que en v26 y v27 Meta empezó a rechazar con error lo que antes ignoraba (ver 3). Probar contra la versión definitiva evita una segunda subida.

## 2. Calendario de versiones (tabla oficial)

| Versión | Lanzamiento | Se retira |
|---|---|---|
| v21.0 | 2/10/2024 | **21/1/2027** (lo que teníamos) |
| v22.0 | 21/1/2025 | 20/5/2027 |
| v23.0 | 29/5/2025 | 8/10/2027 |
| v24.0 | 8/10/2025 | 18/2/2028 |
| v25.0 | 18/2/2026 | 29/7/2028 |
| v26.0 | 29/7/2026 | sin fecha |
| v27.0 | 4/11/2026 | sin fecha (última estable al 14/12/2026) |

## 3. Qué cambió de v22 a v27 en lo que usamos

**Insights de Instagram (todas las versiones, no dependen de la versión que se pida):**

- `impressions` y `plays` retiradas (v22; rigen para todas las versiones desde el 21/4/2025). Reemplazo: `views`. Ya usamos `views`.
- `video_views` (pieza) y las series de tiempo de cuenta `profile_views`, `website_clicks` y similares: retiradas el 8/1/2025 según el changelog. **La prueba en vivo contradice una parte**: `profile_views` con `metric_type=total_value` sigue respondiendo (254 en los últimos 7 días). No la usamos.
- Nuevas: `reposts`, `reels_skip_rate`, `crossposted_views`, `facebook_views` (12/2025); `total_likes`, `total_comments`, `total_views` y `link_clicks` de historias (4 y 6/2026), estas últimas **solo con Facebook Login**, no con nuestro Instagram Login.

**Insights de Páginas de Facebook (todas las versiones):**

- El changelog de v25 anunció que, al lanzarse v26.0 (29/7/2026), las métricas de alcance e impresiones (`page_impressions_unique`, `page_posts_impressions*`, `post_impressions_unique` y variantes, `page_video_views_unique`, `page_story_impressions_by_story_id` y su `_unique`) darían **error en cualquier versión**. Reemplazos: `page_media_view`, `page_total_media_view_unique`, `post_media_view`, `post_total_media_view_unique`, `story_media_view`, `story_total_media_view_unique`. Son las que ya pedimos. (El anuncio de v25 en el blog decía «junio de 2026»; el changelog lo ata a v26. En la prueba en vivo, v25 todavía contesta vacío a las retiradas y v26 y v27 contestan error.)
- v27: `total_video_consumption_rate` se retira sin reemplazo. No la usamos.
- No figuran como cambiadas: `page_post_engagements`, `page_views_total`, `page_daily_follows`, `post_clicks`, `post_reactions_by_type_total`, `story_interaction` ni `pages_fb_story_*`.

**Publicación (Instagram):** sin retiros. Parámetros nuevos opcionales (`alt_text` para imágenes, `trial_params`, `is_ai_generated`) que no usamos. `media_type=VIDEO` ya no vale desde el 9/11/2023 (usamos `REELS`). El 30/7/2026 `media_url` se omite en videos con audio con copyright: no leemos `media_url`. El límite de publicaciones por 24 h figura como 50 y como 100 en distintos lugares de la doc; el valor real que devuelve la API es **50** (`content_publishing_limit`).

**Publicación (Facebook):** ningún changelog de v22 a v27 menciona `/feed`, `/photos`, `/videos`, `/photo_stories`, `/video_stories`, `/stories` ni `debug_token`. v27 suma el parámetro opcional `is_ai_generated` en posteos de página.

**Protocolo (v26 en adelante, todas las versiones desde el 27/10/2026):** `pretty` y `debug` se ignoran, `date_format` y `GET /?ids=` dan error, `If-None-Match` se ignora. v27 además bloquea para apps nuevas `ids`, `date_format`, `method`, `.as()`, `callback` y `asyncbatch`. Revisado el código: no usamos ninguno (se buscó `ids=`, `date_format`, `method=`, `.as(` y `callback=`).

**Instagram Login:** la doc de migración dice que las apps nuevas ya no pueden usarlo y que las funciones nuevas llegan solo con Facebook Login unificado, pero que las integraciones existentes siguen funcionando y «no hay fecha de fin todavía». Es un riesgo a largo plazo, no de esta subida: conviene vigilarlo.

## 4. Qué se comprobó en producción (solo lectura, 15/12/2026)

Con los secretos locales de `%USERPROFILE%\.fva` (cargados con `secretos.cargar_al_entorno`; el token no se imprimió). Mismas llamadas contra `v21.0`, `v25.0`, `v26.0` y `v27.0`, con piezas reales de la cuenta (posteo de feed, carrusel, reel, historia viva de Instagram, posteo e historia de la página).

| Qué | v21 → v27 |
|---|---|
| `GET /me` y datos de la cuenta de Instagram | igual (66.578 seguidores) |
| Insights de cuenta de Instagram: `reach`, `views`, `accounts_engaged`, `total_interactions`, `follows_and_unfollows` | **aceptadas y con el mismo valor** en las cuatro versiones |
| `impressions` de cuenta y de pieza | error en todas (ya no se pide) |
| Insights de posteo/carrusel (`reach`, `views`, `saved`, `shares`, `total_interactions`) | aceptadas, mismos valores (las `views` difieren en unas pocas unidades por el momento de la lectura) |
| Reel (+ `ig_reels_avg_watch_time`) | aceptadas |
| Historia de Instagram (`reach`, `views`, `replies`, `shares`, `navigation`) | aceptadas |
| Página de Facebook: `page_media_view`, `page_total_media_view_unique`, `page_post_engagements`, `page_views_total`, `page_daily_follows` | aceptadas, mismos valores |
| `page_impressions_unique`, `post_impressions_unique` | v21 y v25 contestan vacío; **v26 y v27 error** (confirma el retiro). No las pedimos |
| `page_impressions`, `page_fans` | error en todas desde antes. No las pedimos |
| Posteo de la página: `post_media_view`, `post_total_media_view_unique`, `post_clicks`, `post_reactions_by_type_total` y los campos `shares`, `reactions`, `comments` | aceptadas |
| Historia de la página: `story_media_view`, `story_total_media_view_unique`, `story_interaction`, `pages_fb_story_replies`, `…_thread_lightweight_reactions`, `…_shares` | aceptadas; `…_sticker_interactions` y las dos `page_story_impressions_*` contestan vacío |
| `GET /{page}/stories` | 200 |
| `debug_token` (token de la página) | válido, tipo PAGE, sin vencimiento, 8 permisos, en las cuatro versiones |
| Lecturas de `/{page}/feed`, `/photos`, `/videos` y `GET /{ig}/content_publishing_limit` (con `v27.0`) | 200 (el límite diario devuelve 50 y uso 1) |

Las pruebas automáticas de la plataforma (`python -I -m pytest api/tests -q`) pasan con los hosts en `v27.0`.

## 5. Qué NO se comprobó

- **Las escrituras**: `POST /{ig}/media` y `/media_publish` (posteo, carrusel, reel, historia), `POST /{page}/feed`, `/photos`, `/videos`, `/photo_stories`, `/video_stories`. Probarlas publicaría de verdad. Cuenta a su favor que Meta no registra cambios en esos endpoints entre v22 y v27. La historia de prueba de Facebook del 14/12 se publicó todavía contra `v21.0` (era la constante vigente); lo que se probó en `v27.0` ese día fueron las lecturas. **Primera señal real:** la primera publicación programada tras el deploy; si algo falla, el aviso de error de publicación lo muestra y se vuelve a `v21.0` cambiando una línea de `publicar.py` (antes del 21/1/2027).
- `GET /{container}?fields=status_code` (hace falta un contenedor recién creado).
- `refresh_access_token` de Instagram (renueva el token: no es de solo lectura). No lleva versión y no tiene cambios registrados.
- La referencia de insights de Páginas (no se pudo leer) y los cambios fuera de ciclo de 2026 de la Graph API.
- Que `graph.instagram.com` siga los mismos plazos de retiro que `graph.facebook.com`: la doc no lo dice; los ejemplos oficiales sí usan `graph.instagram.com/v27.0/...` y la llamada en vivo con `v27.0` funciona.

## 6. Pendientes que surgen

- Vigilar la primera publicación de cada canal después del deploy (Instagram posteo, carrusel, reel e historia; Facebook posteo, foto, video e historia).
- El 27/10/2026 ya pasó: los cambios de protocolo de v26 rigen para todas las versiones, así que lo que hoy funciona con `v21.0` ya los vive. No hace falta acción.
- Instagram Login no admite apps nuevas; si Meta fija una fecha de fin, habrá que migrar a Facebook Login unificado (cada cliente se reconecta). Sin fecha hoy.

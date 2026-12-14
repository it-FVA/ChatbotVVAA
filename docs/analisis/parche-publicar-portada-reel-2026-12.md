> **Aplicado el 15/12** en `publicar.py` (commit en `main`, entrada «15/12 · Medición según el documento de Beto» del HANDOFF). Queda como registro.

# Parche pendiente: `cover_url` en `publicar.publicar_instagram_video` (portada del reel)

**Fecha:** 14/12/2026. **Por qué está acá y no aplicado:** la sesión que hizo la portada del reel y el encuadre del vertical no
podía tocar `publicar.py` (otra sesión lo estaba editando ese mismo día). El resto ya está en `main`: la cola deja la tira de
cuadros en `clips.cuadros`, la persona elige la portada en «Mis recortes» (`clips.portada_url`) y `canales._instagram_video`
busca la portada (la elegida o el cuadro del medio) y **la pasa como `cover_url` solo si la función la acepta** (mira la firma con
`inspect`). Hasta que se aplique este parche el reel se publica como hasta hoy, sin portada: Instagram elige el cuadro.

**Qué dice Meta:** el contenedor de un reel (`POST /{ig-user-id}/media` con `media_type=REELS`) acepta `cover_url`, «path to an image
to use as the cover image for the Reels tab»; la imagen tiene que ser JPEG en una URL pública (la API la recorta a 9:16 si hace
falta). Alternativa: `thumb_offset` (milisegundos del video); no la usamos porque la persona elige un cuadro concreto o sube una
imagen propia. Fuente: Instagram Platform › Content Publishing › Reels (developers.facebook.com, doc vigente al 14/12/2026).
No aplica a historias (`media_type=STORIES`).

## El cambio (tres líneas)

```diff
--- a/publicar.py
+++ b/publicar.py
@@ def publicar_instagram_video(cfg, video_url, texto, quien="", historia=False):
-def publicar_instagram_video(cfg, video_url, texto, quien="", historia=False):
+def publicar_instagram_video(cfg, video_url, texto, quien="", historia=False, cover_url=None):
     """Publica un video como REEL (sale en el feed y en Reels) o como HISTORIA (24 h, sin caption).
-    Mismos modos que publicar_instagram. Instagram procesa el video del lado de ellos: se espera hasta ~4 min."""
+    Mismos modos que publicar_instagram. Instagram procesa el video del lado de ellos: se espera hasta ~4 min.
+    (14/12) cover_url: la portada del reel (JPEG público; la elegida en «Mis recortes» o el cuadro del medio de la tira, la manda
+    canales._instagram_video). En historia no se usa."""
     modo = cfg.modo_ig
-    pieza = {"video_url": video_url, "caption": "" if historia else texto, "historia": bool(historia)}
+    pieza = {"video_url": video_url, "caption": "" if historia else texto, "historia": bool(historia), "cover_url": None if historia else cover_url}
@@
     params_media = ({"media_type": "STORIES", "video_url": video_url} if historia else
                     {"media_type": "REELS", "video_url": video_url, "caption": texto, "share_to_feed": "true"})
+    if cover_url and not historia:
+        params_media["cover_url"] = cover_url
     r, err = call(f"{cfg.ig_id}/media", params_media)
```

## Cómo aplicarlo y comprobarlo

1. Hacer esos cambios en `publicar.py` (el parámetro nuevo es opcional: nada de lo que llama hoy cambia).
2. `python -I -m pytest api/tests/test_recortes.py api/tests/test_canales.py -q`: `test_portada_del_reel_en_canales` ya cubre que, con la
   firma nueva, `canales._instagram_video` manda `cover_url` (y no lo manda en historia).
3. Con la API en simulado, mandar un reel desde Diseñar con un recorte que tenga tira: en `resultado.pieza` (o en el registro de
   `_registrar`) tiene que aparecer `cover_url` con la URL del cuadro. En real, el reel sale con esa portada en la pestaña Reels.
4. Anotar en `docs/HANDOFF.md` que el parche entró y borrar este archivo (o marcarlo como aplicado).

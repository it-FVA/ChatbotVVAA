"""(14/12, weekly: Frase y Práctica del día) Historias de la página de Facebook: el conector de foto y el de video (simulado, apagado y
real con la red simulada), el despacho de enviar_pieza por formato y las métricas propias de una historia (metricas_meta). Sin Meta.
Lo que pide la Graph API está en docs/analisis/facebook-historias-api-2026-12.md."""
import json
import urllib.parse

import pytest

import canales
import metricas_meta
import publicar

IMG = "https://wp/frase-del-dia-2026-12-15-historia.jpg"
VID = "https://wp/clip-vertical.mp4"


def _cfg(**modos):
    fuente = {c.variable: modos.get(c.clave, "simulado") for c in canales.CANALES.values()}
    fuente.update({"WP_SITE": "x.org", "WP_USER": "u", "WP_APP_PASSWORD": "p", "META_FB_PAGE_ID": "PG1", "META_FB_PAGE_TOKEN": "tok-fb"})
    return publicar.Config(fuente)


@pytest.fixture
def red(monkeypatch):
    """publicar._http simulado: guarda (ruta, método, parámetros o cabeceras) y responde como la Page Stories API."""
    llamadas = []
    estado = {"falla": None}

    def _http(url, method="GET", headers=None, data=None):
        ruta = url.split("?")[0]
        params = dict(urllib.parse.parse_qsl(data.decode())) if data else dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
        llamadas.append((ruta, method, params, headers or {}))
        if estado["falla"] and estado["falla"] in ruta:
            return None, {"error": {"code": 100, "message": "rechazado tok-fb"}}
        if ruta.endswith("/PG1/photos"):
            return {"id": "foto1"}, None
        if ruta.endswith("/PG1/photo_stories"):
            return {"success": True, "post_id": "3005621278"}, None
        if ruta.endswith("/PG1/stories"):
            return {"data": [{"post_id": "3005621278", "url": "https://facebook.com/stories/3005621278"}, {"post_id": "otra"}]}, None
        if ruta.endswith("/PG1/video_stories"):
            if params.get("upload_phase") == "start":
                return {"video_id": "vid1", "upload_url": "https://rupload.facebook.com/video-upload/v27.0/vid1"}, None
            return {"success": True, "post_id": "4005621278"}, None
        if ruta.startswith("https://rupload.facebook.com/"):
            return {"success": True}, None
        return None, {"error": {"code": 100, "message": "no simulado"}}
    monkeypatch.setattr(publicar, "_http", _http)
    monkeypatch.setattr(publicar, "_registrar", lambda e: e)
    return {"llamadas": llamadas, "estado": estado}


# ---------------- modos ----------------
def test_simulado_y_apagado(red):
    r = publicar.publicar_facebook_historia(_cfg(), IMG, quien="u")
    assert r["ok"] and r["modo"] == "simulado" and r["pieza"] == {"image_url": IMG, "historia": True, "fecha_programada": None, "alt_text": None} and "historia" in r["aviso"]
    r = publicar.publicar_facebook_historia_video(_cfg(), VID, quien="u")
    assert r["ok"] and r["modo"] == "simulado" and "video" in r["aviso"]
    assert publicar.publicar_facebook_historia(_cfg(facebook="apagado"), IMG)["ok"] is False
    assert publicar.publicar_facebook_historia_video(_cfg(facebook="apagado"), VID)["ok"] is False
    assert red["llamadas"] == []                      # ni en simulado ni apagado se toca la API


def test_real_exige_https_claves_y_no_programa(red):
    assert "https" in publicar.publicar_facebook_historia(_cfg(facebook="real"), "http://wp/x.jpg")["aviso"]
    assert "https" in publicar.publicar_facebook_historia_video(_cfg(facebook="real"), "")["aviso"]
    sin_claves = _cfg(facebook="real")
    sin_claves.fb_token = ""
    assert "Faltan las claves" in publicar.publicar_facebook_historia(sin_claves, IMG)["aviso"]
    r = publicar.publicar_facebook_historia(_cfg(facebook="real"), IMG, fecha="2099-01-01T07:00:00")
    assert r["ok"] is False and "no programa historias" in r["aviso"]
    assert red["llamadas"] == []


# ---------------- real: foto ----------------
def test_real_foto_sube_sin_publicar_y_despues_photo_stories(red):
    r = publicar.publicar_facebook_historia(_cfg(facebook="real"), IMG, quien="u")
    assert r["ok"] and r["modo"] == "real" and r["id"] == "3005621278" and r["permalink"] == "https://facebook.com/stories/3005621278"
    assert "24 h" in r["aviso"]
    posts = [(ruta.rsplit("/", 2)[-2:], par) for ruta, m, par, _h in red["llamadas"] if m == "POST"]
    assert [p for p, _ in posts] == [["PG1", "photos"], ["PG1", "photo_stories"]]
    assert posts[0][1] == {"url": IMG, "published": "false", "access_token": "tok-fb"}      # sin caption: la historia no lleva texto
    assert posts[1][1] == {"photo_id": "foto1", "access_token": "tok-fb"}
    gets = [ruta for ruta, m, _p, _h in red["llamadas"] if m == "GET"]
    assert gets == [f"{publicar.FB_HOST}/PG1/stories"]


def test_real_foto_si_falla_la_subida_no_publica(red):
    red["estado"]["falla"] = "/photos"
    r = publicar.publicar_facebook_historia(_cfg(facebook="real"), IMG)
    assert r["ok"] is False and "no aceptó la foto" in r["aviso"] and "tok-fb" not in json.dumps(r)
    assert not any(ruta.endswith("photo_stories") for ruta, *_ in red["llamadas"])
    red["estado"]["falla"] = "/photo_stories"
    r = publicar.publicar_facebook_historia(_cfg(facebook="real"), IMG)
    assert r["ok"] is False and "no publicó la historia" in r["aviso"]


# ---------------- real: video ----------------
def test_real_video_start_subida_finish(red):
    r = publicar.publicar_facebook_historia_video(_cfg(facebook="real"), VID, quien="u")
    assert r["ok"] and r["id"] == "4005621278" and r["permalink"] is None
    posts = [(ruta, par, h) for ruta, m, par, h in red["llamadas"] if m == "POST"]
    assert [p[0].rsplit("/", 1)[-1] for p in posts] == ["video_stories", "vid1", "video_stories"]
    assert posts[0][1] == {"upload_phase": "start", "access_token": "tok-fb"}
    assert posts[1][0] == "https://rupload.facebook.com/video-upload/v27.0/vid1" and posts[1][2] == {"Authorization": "OAuth tok-fb", "file_url": VID}
    assert posts[2][1] == {"video_id": "vid1", "upload_phase": "finish", "access_token": "tok-fb"}


def test_real_video_rechaza_upload_url_ajena(red, monkeypatch):
    orig = publicar._http

    def _http(url, method="GET", headers=None, data=None):
        r, e = orig(url, method, headers, data)
        if r and "upload_url" in r:
            r = dict(r, upload_url="https://otro.example/subir")
        return r, e
    monkeypatch.setattr(publicar, "_http", _http)
    r = publicar.publicar_facebook_historia_video(_cfg(facebook="real"), VID)
    assert r["ok"] is False and "rupload.facebook.com" in r["aviso"]
    assert not any(ruta.startswith("https://otro") for ruta, *_ in red["llamadas"])


# ---------------- despacho ----------------
def test_enviar_pieza_despacha_por_formato(monkeypatch):
    visto = []
    monkeypatch.setattr(publicar, "publicar_facebook_historia", lambda cfg, img, quien="", fecha=None: visto.append(("historia", img, fecha)) or {"ok": True, "modo": "simulado"})
    monkeypatch.setattr(publicar, "publicar_facebook", lambda cfg, img, texto, quien="", fecha=None: visto.append(("post", img, fecha)) or {"ok": True, "modo": "simulado"})
    cfg = _cfg()
    pieza = {"canal": "facebook", "texto": "x", "imagen_url": IMG, "fecha_programada": "2020-01-01T10:00:00+00:00", "resultado": {"formato": "historia"}}
    assert publicar.enviar_pieza(cfg, pieza, "u")["ok"]
    assert publicar.enviar_pieza(cfg, dict(pieza, resultado={"formato": "cuadrado"}), "u")["ok"]
    assert visto == [("historia", IMG, None), ("post", IMG, None)]
    assert canales.CANALES["facebook"].va_a_la_cola("real", "historia")      # con fecha, la cola; Facebook no programa historias


# ---------------- métricas ----------------
def _sim_http(monkeypatch, respuesta):
    visto = []

    def http(url, method="GET", headers=None, data=None):
        visto.append(url)
        return respuesta(url) if callable(respuesta) else respuesta
    monkeypatch.setattr(metricas_meta, "_http", http)
    return visto


class Cfg:
    fb_token, fb_page_id, ig_token, ig_id = "EAAB-TOKEN-FB", "999", "", ""


def test_metricas_de_una_historia(monkeypatch):
    datos = {"data": [{"name": "pages_fb_story_replies", "period": "lifetime", "values": [{"value": 1}]},
                      {"name": "pages_fb_story_thread_lightweight_reactions", "period": "lifetime", "values": [{"value": 3}]},
                      {"name": "pages_fb_story_shares", "period": "lifetime", "values": [{"value": 2}]},
                      {"name": "story_interaction", "period": "lifetime", "values": [{"value": 4}]},
                      {"name": "story_media_view", "period": "lifetime", "values": [{"value": 86}]},
                      {"name": "story_total_media_view_unique", "period": "lifetime", "values": [{"value": 82}]},
                      {"name": "pages_fb_story_sticker_interactions", "period": "lifetime", "values": [{"value": 0}]}]}
    visto = _sim_http(monkeypatch, (datos, None))
    r = metricas_meta.insights_historia_facebook(Cfg(), "30056212783986369")
    assert (r["vistas"], r["alcance"], r["interacciones"], r["respuestas"], r["me_gusta"], r["compartidos"]) == (86, 82, 4, 1, 3, 2)
    assert r["crudo"]["insights"]["pages_fb_story_sticker_interactions"] == 0 and r["errores"] == []
    assert visto[0].startswith(f"{publicar.FB_HOST}/30056212783986369/insights?") and "story_media_view" in visto[0] and "post_media_view" not in visto[0]
    # sin id, sin permiso, y el token nunca se filtra
    assert metricas_meta.insights_historia_facebook(Cfg(), "")["errores"]
    _sim_http(monkeypatch, (None, {"error": {"code": 10, "message": "(#10) permission denied EAAB-TOKEN-FB"}}))
    r = metricas_meta.insights_historia_facebook(Cfg(), "x")
    assert any(e.startswith(metricas_meta.TEXTO_SIN_PERMISO_FB) for e in r["errores"]) and "EAAB-TOKEN-FB" not in json.dumps(r)

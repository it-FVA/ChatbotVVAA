"""(15/12, documento de Beto) Los dos últimos puntos de Diseñar: «una pieza, todos los formatos de una vez» (varias salidas → un grupo de
piezas en `publicaciones`, aprobadas de una vez) y el texto alternativo (alt propuesto desde la frase, alt_text en los contenedores de
Instagram y alt_text_custom en las fotos de Facebook, con la red simulada). Sin Supabase ni Meta."""
import urllib.parse

import pytest

import canales
import db
import publicar
import imagen
import programar_frases
import api.chat_rutas as cr
import api.publicar_rutas as pr
from api.pieza import Pieza, Salida

JPG = b"\xff\xd8\xff\xe0" + b"0" * 64 + b"\xff\xd9"


# ---------------- el texto alternativo propuesto ----------------
def test_alt_de():
    assert publicar.alt_de("La gratitud es la llave", "— Br. David") == "Frase de Br. David: “La gratitud es la llave”"
    assert publicar.alt_de("La gratitud  es\nla llave", "Br. David", "un amanecer en las sierras") == "Frase de Br. David: “La gratitud es la llave” sobre un amanecer en las sierras"
    assert publicar.alt_de("Gracias", None) == "Frase: “Gracias”"
    assert publicar.alt_de("", "Br. David", "una flor") == "Foto: una flor"
    assert publicar.alt_de(None, None) is None
    assert len(publicar.alt_de("x" * 2000, "a")) == publicar.ALT_MAX
    # la pieza: el escrito manda; si no, el propuesto con su firma (o la de la plataforma)
    p = Pieza(canal="instagram", texto_imagen="Gracias", firma="— Lizzie")
    assert p.alt_efectivo("— Br. David") == "Frase de Lizzie: “Gracias”"
    p.alt = "  Una foto de   la montaña "
    assert p.alt_efectivo() == "Una foto de la montaña"
    assert Pieza(canal="instagram", texto_imagen="Gracias").alt_efectivo("— Br. David") == "Frase de Br. David: “Gracias”"
    # carrusel: uno por foto con la frase y la firma de cada una; con alt escrito, el mismo en todas
    c = Pieza(canal="instagram", texto_imagen="Común", imagenes=["https://a/1.jpg", "https://a/2.jpg", "https://a/3.jpg"],
              imagenes_diseno=[{"url": "https://a/1.jpg"}, {"url": "https://a/2.jpg", "texto": "Propia", "firma": "— Otra"}, {"url": "https://a/3.jpg", "texto": ""}])
    c.aplicar_carrusel("instagram")
    assert c.alts_carrusel("— Br. David") == ["Frase de Br. David: “Común”", "Frase de Otra: “Propia”", None]
    c.alt = "Tres fotos"
    assert c.alts_carrusel() == ["Tres fotos"] * 3


# ---------------- los conectores con la red simulada ----------------
def _cfg(**modos):
    fuente = {c.variable: modos.get(c.clave, "simulado") for c in canales.CANALES.values()}
    fuente.update({"WP_SITE": "x.org", "WP_USER": "u", "WP_APP_PASSWORD": "p", "META_FB_PAGE_ID": "PG1", "META_FB_PAGE_TOKEN": "tok-fb",
                   "META_IG_TOKEN": "tok-ig", "META_IG_USER_ID": "IG1"})
    return publicar.Config(fuente)


@pytest.fixture
def red(monkeypatch):
    """publicar._http simulado: guarda (ruta, parámetros) y contesta como la Graph API."""
    llamadas = []

    def _http(url, method="GET", headers=None, data=None):
        ruta = url.split("?")[0]
        params = dict(urllib.parse.parse_qsl(data.decode())) if data else dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
        llamadas.append((ruta, params))
        if ruta.endswith("/IG1/media"):
            return {"id": f"cont-{len(llamadas)}"}, None
        if "status_code" in params.get("fields", ""):
            return {"status_code": "FINISHED"}, None
        if ruta.endswith("/IG1/media_publish"):
            return {"id": "ig-9"}, None
        if ruta.endswith("/PG1/photos"):
            return {"id": f"foto-{len(llamadas)}", "post_id": "PG1_77"}, None
        if ruta.endswith("/PG1/feed"):
            return {"id": "PG1_78"}, None
        if ruta.endswith("/PG1/photo_stories"):
            return {"success": True, "post_id": "3005"}, None
        if ruta.endswith("/PG1/stories"):
            return {"data": []}, None
        return {"permalink": "https://instagram.com/p/9"}, None
    monkeypatch.setattr(publicar, "_http", _http)
    monkeypatch.setattr(publicar, "_registrar", lambda e: e)
    monkeypatch.setattr(publicar.time, "sleep", lambda s: None)
    return llamadas


def _contenedores(llamadas, ruta):
    return [p for r, p in llamadas if r.endswith(ruta)]


def test_instagram_manda_alt_text_en_el_posteo_y_no_en_la_historia(red):
    cfg = _cfg(instagram="real")
    r = publicar.publicar_instagram(cfg, "https://wp/f.jpg", "Hola", quien="u", alt_text="Frase de David: “Gracias”")
    assert r["ok"] and r["pieza"]["alt_text"] == "Frase de David: “Gracias”"
    cont = _contenedores(red, "/IG1/media")
    assert cont[0]["alt_text"] == "Frase de David: “Gracias”" and cont[0]["caption"] == "Hola"
    red.clear()
    r = publicar.publicar_instagram(cfg, "https://wp/f.jpg", "", quien="u", historia=True, alt_text="no va")
    assert r["ok"] and r["pieza"]["alt_text"] is None
    cont = _contenedores(red, "/IG1/media")
    assert cont[0]["media_type"] == "STORIES" and "alt_text" not in cont[0]
    # sin alt no se manda el parámetro; se corta a 1000
    red.clear()
    publicar.publicar_instagram(cfg, "https://wp/f.jpg", "Hola", quien="u")
    assert "alt_text" not in _contenedores(red, "/IG1/media")[0]
    red.clear()
    publicar.publicar_instagram(cfg, "https://wp/f.jpg", "Hola", quien="u", alt_text="x" * 1500)
    assert len(_contenedores(red, "/IG1/media")[0]["alt_text"]) == 1000
    # en simulado la pieza también lo muestra
    assert publicar.publicar_instagram(_cfg(), "https://wp/f.jpg", "Hola", alt_text="a")["pieza"]["alt_text"] == "a"


def test_instagram_carrusel_alt_por_foto_en_los_hijos(red):
    cfg = _cfg(instagram="real")
    fotos = ["https://wp/1.jpg", "https://wp/2.jpg", "https://wp/3.jpg"]
    r = publicar.publicar_instagram_carrusel(cfg, fotos, "Hola", quien="u", alt_text=["uno", None, "tres"])
    assert r["ok"] and r["pieza"]["alt_text"] == ["uno", None, "tres"]
    cont = _contenedores(red, "/IG1/media")
    hijos = [c for c in cont if c.get("is_carousel_item") == "true"]
    padre = [c for c in cont if c.get("media_type") == "CAROUSEL"]
    assert [h.get("alt_text") for h in hijos] == ["uno", None, "tres"]
    assert "alt_text" not in padre[0]       # el contenedor del carrusel no lo acepta
    red.clear()
    publicar.publicar_instagram_carrusel(cfg, fotos[:2], "Hola", quien="u", alt_text="el mismo")
    assert [h.get("alt_text") for h in _contenedores(red, "/IG1/media") if h.get("is_carousel_item")] == ["el mismo", "el mismo"]


def test_facebook_alt_text_custom_en_posteo_carrusel_e_historia(red):
    cfg = _cfg(facebook="real")
    r = publicar.publicar_facebook(cfg, "https://wp/f.jpg", "Hola", quien="u", alt_text="Frase de David: “Gracias”")
    assert r["ok"] and r["pieza"]["alt_text"] == "Frase de David: “Gracias”"
    assert _contenedores(red, "/PG1/photos")[0]["alt_text_custom"] == "Frase de David: “Gracias”"
    # sin foto no hay alt (va al feed)
    red.clear()
    r = publicar.publicar_facebook(cfg, None, "Solo texto", quien="u", alt_text="no va")
    assert r["ok"] and r["pieza"]["alt_text"] is None and "alt_text_custom" not in _contenedores(red, "/PG1/feed")[0]
    # carrusel: una por foto
    red.clear()
    publicar.publicar_facebook_fotos(cfg, ["https://wp/1.jpg", "https://wp/2.jpg"], "Hola", quien="u", alt_text=["a", "b"])
    assert [f["alt_text_custom"] for f in _contenedores(red, "/PG1/photos")] == ["a", "b"]
    # historia: la foto se sube por el mismo /photos y lleva el alt
    red.clear()
    r = publicar.publicar_facebook_historia(cfg, "https://wp/h.jpg", quien="u", alt_text="historia")
    assert r["ok"] and _contenedores(red, "/PG1/photos")[0]["alt_text_custom"] == "historia" and r["pieza"]["alt_text"] == "historia"


def test_enviar_pieza_lleva_el_alt_de_la_fila(red):
    """El despacho único: resultado.alt (o alts) de la fila llega al conector; sin alt, el conector se llama como siempre."""
    cfg = _cfg(instagram="real", facebook="real")
    publicar.enviar_pieza(cfg, {"canal": "instagram", "texto": "Hola", "imagen_url": "https://wp/f.jpg", "resultado": {"alt": "A1"}})
    assert _contenedores(red, "/IG1/media")[0]["alt_text"] == "A1"
    red.clear()
    publicar.enviar_pieza(cfg, {"canal": "facebook", "texto": "Hola", "imagen_url": "https://wp/f.jpg", "resultado": {"formato": "historia", "alt": "A2"}})
    assert _contenedores(red, "/PG1/photos")[0]["alt_text_custom"] == "A2"
    red.clear()
    publicar.enviar_pieza(cfg, {"canal": "facebook", "texto": "Hola", "imagen_url": "https://wp/1.jpg",
                               "resultado": {"imagenes": ["https://wp/1.jpg", "https://wp/2.jpg"], "alts": ["x", "y"]}})
    assert [f["alt_text_custom"] for f in _contenedores(red, "/PG1/photos")] == ["x", "y"]
    red.clear()
    publicar.enviar_pieza(cfg, {"canal": "instagram", "texto": "Hola", "imagen_url": "https://wp/f.jpg", "resultado": {}})
    assert "alt_text" not in _contenedores(red, "/IG1/media")[0]


def test_frase_del_dia_propone_su_alt():
    """programar_frases deja resultado.alt con la frase y el autor (y la práctica, con su texto)."""
    assert programar_frases._alt_de("La gratitud es la llave.", "Br. David") == "Frase de Br. David: “La gratitud es la llave.”"


# ---------------- varias salidas de una vez (publicar_rutas) ----------------
@pytest.fixture
def lizzie():
    from fastapi.testclient import TestClient
    from api.main import app
    with TestClient(app) as c:
        r = c.post("/login", json={"usuario": "lizzie", "clave": "clave-lizzie"})
        assert r.status_code == 200, r.text
        yield c


@pytest.fixture
def base(monkeypatch):
    """Supabase «disponible», Instagram y Facebook en real, WordPress en borrador, y una tabla publicaciones en memoria que soporta
    proponer, aprobar, rechazar y listar por grupo."""
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(cr, "modos", lambda: {"wordpress": "borrador", "instagram": "real", "facebook": "real", "youtube": "privado",
                                              "wp_configurado": True, "ig_configurado": True, "fb_configurado": True, "yt_configurado": True})
    for k, v in (("PUBLICAR_WORDPRESS", "borrador"), ("PUBLICAR_INSTAGRAM", "real"), ("PUBLICAR_FACEBOOK", "real"), ("PUBLICAR_YOUTUBE", "privado")):
        monkeypatch.setenv(k, v)
    filas, subidas, avisados = {}, [], []

    def _proponer(usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None):
        pid = f"p{len(filas) + 1}"
        filas[pid] = {"id": pid, "usuario": usuario, "canal": canal, "modo": modo, "titulo": titulo, "texto": texto, "imagen_url": imagen_url,
                      "fecha_programada": fecha, "estado": "a_aprobar", "resultado": dict(extra or {}, propuesta_por=por or usuario), "creado": f"2026-12-15T10:00:0{len(filas)}"}
        return pid
    monkeypatch.setattr(db, "proponer_publicacion", _proponer)
    monkeypatch.setattr(db, "reproponer_publicacion", lambda pid, usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None, previo=None:
                        filas.__setitem__(pid, {"id": pid, "usuario": usuario, "canal": canal, "titulo": titulo, "texto": texto, "imagen_url": imagen_url,
                                                "fecha_programada": fecha, "estado": "a_aprobar", "resultado": dict(extra or {})}) or pid)
    monkeypatch.setattr(db, "obtener_publicacion", lambda pid: dict(filas[pid]) if pid in filas else None)
    monkeypatch.setattr(db, "listar_grupo", lambda g: [dict(f) for f in filas.values() if (f.get("resultado") or {}).get("grupo") == g])
    monkeypatch.setattr(db, "listar_a_aprobar", lambda limite=50: [dict(f) for f in filas.values() if f["estado"] == "a_aprobar"])
    monkeypatch.setattr(db, "marcar_prueba_reemplazada", lambda *a, **k: [])
    monkeypatch.setattr(db, "actualizar_publicacion", lambda pid, campos: filas[pid].update(campos) or [filas[pid]])
    monkeypatch.setattr(db, "borrar_borrador", lambda pid, usuario: None)
    monkeypatch.setattr(db, "registrar_publicacion", lambda **k: "reg")
    monkeypatch.setattr(db, "_req", lambda *a, **k: [])
    import avisos as _avisos
    monkeypatch.setattr(_avisos, "pieza_a_aprobar", lambda *a, **k: avisados.append(a))
    monkeypatch.setattr(_avisos, "pieza_resuelta", lambda *a, **k: None)

    def _subir(cfg, datos, nombre, titulo="", etiquetas=None, quien="", pieza=""):
        subidas.append((nombre, datos))
        return {"ok": True, "modo": cfg.modo_wp, "url": f"https://wp/compuesta-{len(subidas)}.jpg", "id": len(subidas)}
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", _subir)
    # la compuesta lleva el formato y el encuadre en los bytes: así se ve que cada salida se compuso con lo suyo
    monkeypatch.setattr(imagen, "componer_detalle", lambda foto, texto, **k: (JPG + f"{k.get('formato')}|{k.get('encuadre')}|{k.get('acercamiento')}".encode(), {}))
    pr._CACHE_COMPUESTAS.clear()
    return {"filas": filas, "subidas": subidas, "avisados": avisados}


PIEZA = {"canal": "instagram", "titulo": "Gratitud", "texto": "Hoy agradezco el día", "hashtags": "#Gratitud", "imagen_url": "https://wp/f.jpg",
         "texto_imagen": "La gratitud es la llave", "formato": "cuadrado", "logo": "Amarillo", "encuadre": "abajo centro", "fecha": "2026-12-20", "hora": "9:30"}


def test_tres_salidas_de_una_pieza_quedan_agrupadas(lizzie, base):
    r = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "instagram", "formato": "historia", "encuadre": "arriba centro"},
                                                                     {"canal": "facebook"}, {"canal": "instagram", "formato": "historia"}]))   # la repetida se ignora
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["estado"] == "a_aprobar" and len(d["ids"]) == 3 and d["id"] == d["ids"][0] and d["grupo"]
    assert [x["etiqueta"] for x in d["piezas"]] == ["Instagram · Posteo", "Instagram · Historia", "Facebook · Posteo"]
    assert "3 salidas" in d["mensaje"] and "2026-12-20 09:30" in d["mensaje"]
    filas = base["filas"]
    assert len(filas) == 3
    p1, p2, p3 = (filas[i] for i in d["ids"])
    # el mismo grupo, la misma fecha, cuál es cada una
    assert {p["resultado"]["grupo"] for p in (p1, p2, p3)} == {d["grupo"]}
    assert [p["fecha_programada"] for p in (p1, p2, p3)] == ["2026-12-20T09:30:00-03:00"] * 3
    assert [(p["resultado"]["grupo_n"], p["resultado"]["grupo_total"], p["resultado"]["grupo_salida"]) for p in (p1, p2, p3)] == \
        [(1, 3, "Instagram · Posteo"), (2, 3, "Instagram · Historia"), (3, 3, "Facebook · Posteo")]
    # cada una con su canal y formato, compuesta con lo suyo (la historia con su propio encuadre; Facebook hereda el de la pieza)
    assert (p1["canal"], p1["resultado"]["formato"]) == ("instagram", "cuadrado")
    assert (p2["canal"], p2["resultado"]["formato"]) == ("instagram", "historia")
    assert (p3["canal"], p3["resultado"]["formato"]) == ("facebook", "cuadrado")
    bytes_por_nombre = [b.decode("latin-1")[len(JPG):] for _n, b in base["subidas"]]
    assert bytes_por_nombre == ["cuadrado|abajo centro|1.0", "historia|arriba centro|1.0", "cuadrado|abajo centro|1.0"]
    assert [p["imagen_url"] for p in (p1, p2, p3)] == ["https://wp/compuesta-1.jpg", "https://wp/compuesta-2.jpg", "https://wp/compuesta-3.jpg"]
    # los límites de cada canal: hashtags en Instagram y Facebook; la historia guarda el texto pero la cola no lo manda; mismo alt en las tres
    assert p1["texto"].endswith("\n\n#Gratitud") and p3["texto"].endswith("\n\n#Gratitud")
    assert all(p["resultado"]["alt"] == "Frase de Br. David: “La gratitud es la llave”" for p in (p1, p2, p3))
    # el formulario guardado en cada fila no arrastra las salidas (cada fila es una sola) y sí su formato
    assert p2["resultado"]["pieza"]["salidas"] is None and p2["resultado"]["pieza"]["fmt"] == "historia" and p2["resultado"]["pieza"]["encuadre"] == "arriba centro"
    assert len(base["avisados"]) == 3
    # Aprobación las trae decoradas con el grupo
    r = lizzie.get("/aprobacion/para-aprobar")
    assert r.status_code == 403      # lizzie no aprueba


def test_grupo_se_aprueba_y_se_rechaza_de_una_vez(logueado, lizzie, base):
    d = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "instagram", "formato": "historia"}, {"canal": "facebook"}])).json()
    r = logueado.get("/aprobacion/para-aprobar")
    assert r.status_code == 200
    piezas = r.json()["piezas"]
    assert [p["grupo"] for p in piezas] == [d["grupo"]] * 3 and [p["grupo_n"] for p in piezas] == [1, 2, 3]
    assert piezas[0]["alt"].startswith("Frase de Br. David")
    # aprobar las tres con una fecha
    r = logueado.post(f"/aprobacion/grupo/{d['grupo']}/aprobar", json={"fecha": "2026-12-21", "hora": "08:00"})
    assert r.status_code == 200, r.text
    assert r.json()["n"] == 3 and "Aprobadas las 3" in r.json()["mensaje"]
    assert all(f["estado"] == "pendiente" and f["fecha_programada"] == "2026-12-21T08:00:00-03:00" for f in base["filas"].values())
    assert all(f["resultado"]["aprobada_por"] == "franco" for f in base["filas"].values())
    # ya no hay nada que aprobar en ese grupo
    assert logueado.post(f"/aprobacion/grupo/{d['grupo']}/aprobar", json={}).status_code == 409
    # otro grupo se rechaza entero con una nota
    base["filas"].clear()
    d = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "facebook", "formato": "historia"}])).json()
    r = logueado.post(f"/aprobacion/grupo/{d['grupo']}/rechazar", json={"nota": "otra foto"})
    assert r.status_code == 200 and r.json()["n"] == 2
    assert all(f["estado"] == "rechazada" and f["resultado"]["nota"] == "otra foto" for f in base["filas"].values())
    assert logueado.post("/aprobacion/grupo/no-existe/rechazar", json={"nota": ""}).status_code == 409


def test_salidas_reglas(lizzie, base, monkeypatch):
    # una sola salida: todo como antes (sin grupo)
    r = lizzie.post("/publicar/a-aprobar", json=PIEZA)
    assert r.status_code == 200 and "grupo" not in r.json() and "grupo" not in base["filas"]["p1"]["resultado"]
    # una salida desconocida
    assert lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "youtube"}])).status_code == 400
    # un video o un carrusel no se abren en varias salidas: las extra se ignoran (una sola fila)
    base["filas"].clear()
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "x", "video_url": "https://wp/c.mp4", "vfmt": "reel", "salidas": [{"canal": "facebook"}]})
    assert r.status_code == 200 and len(base["filas"]) == 1
    # si una salida no tiene a dónde ir, no se crea NINGUNA
    base["filas"].clear()
    r = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "facebook"}]))
    assert r.status_code == 200 and len(base["filas"]) == 2
    base["filas"].clear()
    modos = cr.modos()
    monkeypatch.setattr(cr, "modos", lambda: dict(modos, facebook="simulado"))
    r = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "facebook"}]))
    assert r.status_code == 400 and "Facebook" in r.json()["detail"] and len(base["filas"]) == 0
    monkeypatch.setattr(cr, "modos", lambda: modos)
    # la historia sin texto toma la frase como texto (la cola no lo manda, pero la fila no queda vacía)
    base["filas"].clear()
    r = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, salidas=[{"canal": "instagram", "formato": "historia"}]))
    assert r.status_code == 200 and base["filas"]["p2"]["texto"].startswith("Hoy agradezco")


def test_alt_escrito_manda_y_se_guarda_en_el_borrador(lizzie, base, monkeypatch):
    r = lizzie.post("/publicar/a-aprobar", json=dict(PIEZA, alt="Un amanecer con la frase encima"))
    assert r.status_code == 200 and base["filas"]["p1"]["resultado"]["alt"] == "Un amanecer con la frase encima"
    assert base["filas"]["p1"]["resultado"]["pieza"]["alt"] == "Un amanecer con la frase encima"
    # carrusel: uno por foto
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "facebook", "texto": "x", "imagenes": ["https://wp/1.jpg", "https://wp/2.jpg"], "texto_imagen": "Común",
                                                 "imagenes_diseno": [{"url": "https://wp/1.jpg"}, {"url": "https://wp/2.jpg", "texto": "", "compuesta": False}]})
    assert r.status_code == 200 and base["filas"]["p2"]["resultado"]["alts"] == ["Frase de Br. David: “Común”", None]
    # sin foto ni frase no hay alt
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "wordpress", "titulo": "t", "texto": "x"})
    assert r.status_code == 200 and "alt" not in base["filas"]["p3"]["resultado"]
    # el borrador guarda alt y salidas, y «Retomar» los devuelve
    guardado = {}
    monkeypatch.setattr(db, "guardar_borrador", lambda usuario, canal, titulo, texto, imagen_url, fecha, pieza, pid=None, por=None, conservar=None: guardado.update(pieza=pieza) or "b1")
    r = lizzie.post("/publicar/borrador", json=dict(PIEZA, alt="Alt propio", salidas=[{"canal": "facebook", "formato": None, "encuadre": None, "acercamiento": None}, {"canal": "facebook"}]))
    assert r.status_code == 200, r.text
    assert guardado["pieza"]["alt"] == "Alt propio" and guardado["pieza"]["salidas"] == [{"canal": "facebook", "formato": None, "encuadre": None, "acercamiento": None}]
    fila = {"id": "b1", "estado": "borrador", "canal": "instagram", "resultado": {"pieza": guardado["pieza"]}}
    pz = Pieza.desde_fila(fila)
    assert pz.alt == "Alt propio" and [s.canal for s in pz.salidas] == ["facebook"] and pz.salidas[0].clave() == "facebook:posteo"


def test_ver_simulado_con_varias_salidas(lizzie, base):
    r = lizzie.post("/publicar/enviar", json=dict(PIEZA, modo="simulado", fecha=None, salidas=[{"canal": "facebook"}]))
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["ok"] and d["simulado"] and len(d["salidas_resultado"]) == 2
    assert [x["etiqueta"] for x in d["salidas_resultado"]] == ["Instagram · Posteo", "Facebook · Posteo"]
    assert d["salidas_resultado"][1]["canal"] == "facebook" and d["salidas_resultado"][1]["ok"]
    assert all(a.startswith(("Instagram · Posteo:", "Facebook · Posteo:")) for a in d["avisos"])


def test_etiquetas_de_salida():
    assert Salida(canal="instagram", formato="historia").etiqueta() == "Instagram · Historia"
    assert Salida(canal="facebook", formato="vertical").etiqueta() == "Facebook · Posteo (vertical)"
    assert Salida(canal="facebook").clave() == "facebook:posteo"
    p = Pieza(canal="instagram", imagen_url="https://wp/f.jpg", formato="cuadrado", salidas=[Salida(canal="instagram"), Salida(canal="facebook"), Salida(canal="Facebook")])
    assert [s.clave() for s in p.salidas_extra()] == ["facebook:posteo"]     # la principal y la repetida no cuentan

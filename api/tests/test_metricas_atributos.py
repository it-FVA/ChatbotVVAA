"""(15/12, documento de Beto del 12/12 sobre medición, aprobado por Franco el 14/12) Lo que faltaba de Métricas: los atributos de la pieza
derivados solos (metricas.atributos_de, publicaciones.atributos), los UTM al publicar (publicar.con_utm, frase_mail.link_con_utm), la tasa de
cabecera (guardados + compartidos por 100 de alcance) por pieza y por canal, la tabla GET /admin/metricas/piezas, las visitas por utm_content
(metricas_wordpress.insights_utm) y la campaña como objeto (objetivo y fechas en GET /campanas, con el agregado comparado contra las sueltas).
Todo con la base simulada de test_metricas.py."""
import db
import metricas
import publicar
import frase_mail
import metricas_wordpress as mw
from test_metricas import Cfg, mundo, pub, hace, AHORA, iso      # noqa: F401  (mundo es una fixture: Supabase simulada)


def _met(ref, canal, datos, dias=0, fuente="api"):
    return {"id": f"met-{ref}-{fuente}", "ambito": "pieza", "ref": ref, "canal": canal, "fuente": fuente, "capturado": hace(dias), "datos": dict(datos, crudo={}, errores=[])}


def _con_frases_y_guardado(monkeypatch, mundo, frases=None):
    """Las frases (db.consulta sobre `frases`) y lo que se guarda en publicaciones.atributos (db.guardar_atributos)."""
    frases = frases if frases is not None else [{"id": "f1", "autor": "León XIV", "tema": "esperanza"}]
    pedidos, guardados = [], []

    def consulta(tabla, filtros=None, select="*", order=None, limite=None):
        pedidos.append((tabla, filtros))
        assert tabla == "frases"
        ids = dict(filtros or {}).get("id", ("in", []))[1]
        return [f for f in frases if f["id"] in ids]

    def guardar(pid, atributos):
        guardados.append((pid, atributos))
        for p in mundo["pubs"]:
            if p["id"] == pid:
                p["atributos"] = atributos
        return [{"id": pid, "atributos": atributos}]
    monkeypatch.setattr(db, "consulta", consulta)
    monkeypatch.setattr(db, "guardar_atributos", guardar)
    return pedidos, guardados


# ---------------- la tasa de cabecera ----------------
def test_tasa_cabecera():
    assert metricas.tasa_cabecera({"alcance": 1000, "guardados": 12, "compartidos": 8}) == 2.0
    assert metricas.tasa_cabecera({"alcance": 300, "guardados": 5}) == 1.7                 # falta compartidos: cuenta solo guardados
    assert metricas.tasa_cabecera({"alcance": 300, "compartidos": 0}) == 0.0
    assert metricas.tasa_cabecera({"alcance": 0, "guardados": 3}) is None                 # sin alcance no hay tasa
    assert metricas.tasa_cabecera({"alcance": 500, "vistas": 900}) is None                # sin guardados ni compartidos: nada inventado
    assert metricas.tasa_cabecera({"alcance": True, "guardados": 1}) is None and metricas.tasa_cabecera(None) is None


def test_metricas_de_piezas_traen_la_tasa(mundo):
    mundo["filas"] += [_met("pub-1", "instagram", {"alcance": 955, "vistas": 1173, "guardados": 10, "compartidos": 9}),
                       _met("pub-6", "instagram", {"alcance": 100}, fuente="manual")]
    m = metricas.metricas_de_piezas(["pub-1", "pub-6"])
    assert m["pub-1"]["tasa_cabecera"] == 2.0 and m["pub-1"]["fuente"] == "api"
    assert m["pub-6"]["tasa_cabecera"] is None and m["pub-6"]["alcance"] == 100


def test_tasa_del_canal_y_de_cada_pieza_en_canales(logueado, mundo):
    mundo["pubs"] += [pub(10, "instagram", "publicada", 1), pub(11, "instagram", "publicada", 2), pub(12, "facebook", "publicada", 2)]
    mundo["filas"] += [_met("pub-1", "instagram", {"alcance": 1000, "guardados": 10, "compartidos": 10}),       # 2,0
                       _met("pub-10", "instagram", {"alcance": 500, "guardados": 5}),                          # 1,0
                       _met("pub-11", "instagram", {"alcance": 200, "vistas": 9}),                             # sin tasa: no entra en el promedio
                       _met("pub-12", "facebook", {"alcance": 100, "compartidos": 3})]                          # 3,0
    por = {c["clave"]: c for c in logueado.get("/admin/metricas/canales").json()["canales"]}
    assert por["instagram"]["tasas"]["cabecera_por_100_alcance"] == 1.5
    assert por["facebook"]["tasas"]["cabecera_por_100_alcance"] == 3.0
    assert "cabecera_por_100_alcance" not in por["mail"]["tasas"] and "cabecera_por_100_alcance" not in por["sitio"]["tasas"]
    ultimas = {p["id"]: p for p in por["instagram"]["ultimas_piezas"]}
    assert ultimas["pub-10"]["metricas"]["tasa_cabecera"] == 1.0 and ultimas["pub-11"]["metricas"]["tasa_cabecera"] is None
    assert por["instagram"]["mejor_pieza"]["id"] == "pub-1" and por["instagram"]["mejor_pieza"]["metricas"]["tasa_cabecera"] == 2.0


# ---------------- atributos de la pieza ----------------
def test_atributos_de_una_pieza():
    frase = {"id": "f1", "autor": "León XIV", "tema": "esperanza"}
    p = {"id": "x", "canal": "instagram", "usuario": "frase_del_dia", "texto": "Una frase corta de prueba", "imagen_url": None, "procesado_en": "2026-12-14T10:30:00Z",
         "resultado": {"frase_id": "f1", "formato": "historia", "practica": True, "autor": "León XIV"}}
    a = metricas.atributos_de(p, frase, "frase_del_dia", "Frase del día (automática)")
    assert a == {"plantilla": "sin plantilla", "tipo": "historia", "formato": "historia", "fondo": "placa", "autor": "León XIV", "tema": "esperanza",
                 "largo": "hasta 10", "palabras": 5, "hora": 7, "campana": "Frase del día (automática)", "campana_id": "frase_del_dia", "canal": "instagram"}
    # una pieza de Diseñar con plantilla, foto, 23 palabras, carrusel, a las 18:05 de Argentina (21:05 UTC), en una campaña
    p = {"id": "y", "canal": "facebook", "usuario": "pato", "texto": " ".join(["palabra"] * 23), "imagen_url": "https://wp/a.jpg", "procesado_en": "2026-12-14T21:05:00Z",
         "resultado": {"plantilla_id": "e2e0540d", "imagenes": ["https://wp/a.jpg", "https://wp/b.jpg"], "pieza": {"fmt": "vertical"}}}
    a = metricas.atributos_de(p, None, "A", "Lo común nos convoca")
    assert a["plantilla"] == "e2e0540d" and a["tipo"] == "carrusel" and a["formato"] == "carrusel" and a["fondo"] == "foto"
    assert a["autor"] is None and a["tema"] is None and a["largo"] == "más de 20" and a["palabras"] == 23 and a["hora"] == 18
    assert a["campana"] == "Lo común nos convoca" and a["campana_id"] == "A" and a["canal"] == "facebook"
    # frase sin fila de frases: el autor sale de resultado.autor; sin autor, Br. David; el formato de resultado.pieza.fmt; 11 a 20 palabras
    p = {"id": "z", "canal": "mail", "usuario": "frase_del_dia", "texto": " ".join(["p"] * 15), "imagen_url": "https://wp/f.jpg", "fecha_programada": "2026-12-14T04:00:00-03:00",
         "resultado": {"frase_del_dia": "2026-12-14", "pieza": {"fmt": "cuadrado"}}}
    a = metricas.atributos_de(p, None, "sueltas", None)
    assert a["autor"] == "Br. David" and a["tema"] is None and a["tipo"] == "frase" and a["formato"] == "cuadrado" and a["largo"] == "11 a 20" and a["hora"] == 4
    # un video sin foto
    a = metricas.atributos_de({"id": "v", "canal": "youtube", "texto": "", "resultado": {"video_url": "https://wp/c.mp4"}}, None, "sueltas", None)
    assert a["fondo"] == "video" and a["tipo"] == "video" and a["formato"] == "reel" and a["hora"] is None and a["palabras"] == 0


def test_derivar_y_guardar_atributos(mundo, monkeypatch):
    pedidos, guardados = _con_frases_y_guardado(monkeypatch, mundo)
    mundo["pubs"][0]["texto"] = "Gracias por todo"                                                     # pub-1: campaña A, instagram historia
    mundo["pubs"][0]["resultado"].update(frase_id="f1")
    mundo["pubs"] += [dict(pub(20, "instagram", "publicada", 1, formato="cuadrado"), usuario="frase_del_dia", texto="x"),     # servicio, sin carpeta
                      dict(pub(21, "facebook", "publicada", 1), texto="")]                                                    # suelta
    n = metricas.actualizar_atributos([p for p in mundo["pubs"] if p["id"] in ("pub-1", "pub-20", "pub-21")])
    assert n == 3 and len(pedidos) == 1                                                                 # las frases, en una consulta
    por = {pid: a for pid, a in guardados}
    assert por["pub-1"]["campana"] == "Lo común nos convoca" and por["pub-1"]["campana_id"] == "A" and por["pub-1"]["autor"] == "León XIV" and por["pub-1"]["tema"] == "esperanza"
    assert por["pub-1"]["tipo"] == "historia" and por["pub-1"]["plantilla"] == "sin plantilla" and por["pub-1"]["derivado"]
    assert por["pub-20"]["campana_id"] == "frase_del_dia" and por["pub-20"]["campana"] == "Frase del día (automática)" and por["pub-20"]["tipo"] == "posteo"
    assert por["pub-21"]["campana_id"] == "sueltas" and por["pub-21"]["campana"] is None and por["pub-21"]["largo"] == "hasta 10"
    # la segunda vez no cambia nada: no se guarda de nuevo
    assert metricas.actualizar_atributos([p for p in mundo["pubs"] if p["id"] in ("pub-1", "pub-20", "pub-21")]) == 0
    # cambia la campaña (la pieza se movió): se vuelve a guardar solo esa
    mundo["pubs"][-1]["atributos"]["campana_id"] = "B"
    assert metricas.actualizar_atributos([p for p in mundo["pubs"] if p["id"] in ("pub-1", "pub-20", "pub-21")]) == 1
    # la pasada única: solo lo publicado de verdad (pub-7 es de hace 200 días pero entra si `desde` lo cubre; las simuladas no)
    mundo["pubs"] += [pub(22, "instagram", "publicada", 1, modo="simulado")]
    total, guardadas = metricas.pasada_atributos("2000-01-01T00:00:00Z")
    assert total == 4 and guardadas == 1 and {pid for pid, _ in guardados[-1:]} == {"pub-7"}


def test_actualizar_guarda_atributos_y_nunca_tumba_la_captura(logueado, mundo, monkeypatch):
    _, guardados = _con_frases_y_guardado(monkeypatch, mundo)
    import metricas_meta, metricas_youtube
    monkeypatch.setattr(metricas_meta, "insights_cuenta_instagram", lambda cfg, dias=28: {"alcance": 1, "crudo": {}, "errores": []})
    monkeypatch.setattr(metricas_meta, "insights_pieza_instagram", lambda *a, **k: {"alcance": 1, "crudo": {}, "errores": []})
    monkeypatch.setattr(metricas_meta, "insights_pagina_facebook", lambda cfg, dias=28: {"seguidores": 1, "crudo": {}, "errores": []})
    monkeypatch.setattr(metricas_youtube, "insights_canal_youtube", lambda cfg, dias=28: {"vistas": 1, "crudo": {}, "errores": []})
    monkeypatch.setattr(mw, "token_guardado", lambda: None)
    d = logueado.post("/admin/metricas/actualizar").json()
    assert d["atributos"] == 1 and [pid for pid, _ in guardados] == ["pub-1"]                        # la única publicada real de los últimos 60 días (pub-7 es vieja)
    assert d["instagram"]["ok"] is True
    monkeypatch.setattr(metricas, "_publicadas_de_verdad", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    d = logueado.post("/admin/metricas/actualizar").json()
    assert d["atributos"] == 0 and d["instagram"]["ok"] is True


# ---------------- la tabla de piezas ----------------
def test_tabla_de_piezas(logueado, mundo, monkeypatch):
    _con_frases_y_guardado(monkeypatch, mundo)
    mundo["pubs"][0]["texto"] = "Gracias"
    mundo["pubs"][0]["atributos"] = {"plantilla": "sin plantilla", "tipo": "historia", "formato": "historia", "fondo": "foto", "autor": None, "tema": None,
                                     "largo": "hasta 10", "palabras": 1, "hora": 7, "campana": "Lo común nos convoca", "campana_id": "A", "canal": "instagram", "derivado": hace(0)}
    mundo["pubs"] += [dict(pub(30, "facebook", "publicada", 1, plantilla_id="pl-1"), texto=" ".join(["p"] * 12)),              # sin atributos guardados: se derivan al vuelo
                      pub(31, "instagram", "publicada", 2, modo="simulado"), pub(32, "instagram", "pendiente", 0)]           # no entran
    mundo["filas"] += [_met("pub-1", "instagram", {"alcance": 1000, "guardados": 10, "compartidos": 10}),
                       _met("pub-30", "facebook", {"alcance": 200, "vistas": 50}),
                       {"id": "s1", "ambito": "canal", "ref": "sitio", "canal": "sitio", "fuente": "api", "capturado": hace(0),
                        "datos": {"visitas": 100, "crudo": {"utm_content": {"pub-1": 7, "otra": 3}}, "errores": []}}]
    r = logueado.get("/admin/metricas/piezas?dias=90")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["periodo"]["dias"] == 90 and [p["id"] for p in d["piezas"]] == ["pub-30", "pub-1"] and d["tasa_promedio"] == 2.0
    p1, p30 = d["piezas"][1], d["piezas"][0]
    assert p1["tasa_cabecera"] == 2.0 and p1["visitas_sitio"] == 7 and p1["atributos"]["campana"] == "Lo común nos convoca" and p1["atributos"]["hora"] == 7
    assert p1["metricas"]["guardados"] == 10 and p1["canal_texto"] == "Instagram" and p1["ver_url"] == "https://instagram.com/p/1"
    assert "derivado" not in p1["atributos"]
    assert p30["tasa_cabecera"] is None and p30["visitas_sitio"] is None and p30["atributos"]["plantilla"] == "pl-1" and p30["atributos"]["largo"] == "11 a 20"
    assert p30["atributos"]["campana_id"] == "sueltas" and p30["atributos"]["tipo"] == "posteo"
    assert logueado.get("/admin/metricas/piezas?mes=2026-13").status_code == 400


def test_tabla_pide_permiso(cliente):
    assert cliente.get("/admin/metricas/piezas").status_code in (401, 403)


# ---------------- la campaña como objeto ----------------
def test_campanas_con_objetivo_y_comparacion(logueado, mundo, monkeypatch):
    proyectos = {"A": {"id": "A", "nombre": "Lo común nos convoca", "emoji": "🤝", "color": None, "dueno": "pato", "creado": hace(50),
                       "objetivo": "Que la gente comparta lo que la une", "inicio": "2026-11-01", "fin": "2026-12-31"},
                 "B": {"id": "B", "nombre": "Polarizaciones", "emoji": None, "color": None, "dueno": "pato", "creado": hace(120), "objetivo": "   "}}
    monkeypatch.setattr(db.proyectos, "proyectos_por_ids", lambda ids: [proyectos[i] for i in sorted(ids) if i in proyectos])
    mundo["pubs"] += [pub(40, "instagram", "publicada", 1), pub(41, "facebook", "publicada", 2)]       # sueltas con números
    mundo["filas"] += [_met("pub-1", "instagram", {"alcance": 1000, "guardados": 10, "compartidos": 10}),       # A: tasa 2,0
                       _met("pub-40", "instagram", {"alcance": 400, "guardados": 2, "compartidos": 2}),          # suelta: 1,0
                       _met("pub-41", "facebook", {"alcance": 200, "vistas": 7})]                                # suelta sin tasa
    d = logueado.get("/admin/metricas/campanas").json()
    a = next(c for c in d["campanas"] if c["id"] == "A")
    assert a["objetivo"] == "Que la gente comparta lo que la une" and a["inicio"] == "2026-11-01" and a["fin"] == "2026-12-31"
    assert a["agregado"] == {"piezas": 1, "alcance": 1000, "guardados": 10, "compartidos": 10, "alcance_promedio": 1000.0, "tasa_cabecera": 2.0}
    assert a["comparacion"] == {"piezas": 2, "alcance": 600, "guardados": 2, "compartidos": 2, "alcance_promedio": 300.0, "tasa_cabecera": 1.0}
    b = next(c for c in d["campanas"] if c["id"] == "B")
    assert b["objetivo"] is None and b["inicio"] is None and b["agregado"] is None and b["comparacion"]["piezas"] == 2
    assert d["sueltas"]["comparacion"] is None and d["sueltas"]["agregado"]["tasa_cabecera"] == 1.0


# ---------------- UTM ----------------
def test_con_utm():
    t = "Mirá https://viviragradecidos.org/frase-del-dia/, y https://www.viviragradecidos.org/x?a=1#c. Afuera https://instagram.com/p/1 y https://viviragradecidos.org/?utm_source=ya&utm_medium=x"
    r = publicar.con_utm(t, "instagram", "posteo", "Lo común nos convoca", "abc-1")
    assert r == ("Mirá https://viviragradecidos.org/frase-del-dia/?utm_source=instagram&utm_medium=posteo&utm_campaign=lo-comun-nos-convoca&utm_content=abc-1, "
                 "y https://www.viviragradecidos.org/x?a=1&utm_source=instagram&utm_medium=posteo&utm_campaign=lo-comun-nos-convoca&utm_content=abc-1#c. "
                 "Afuera https://instagram.com/p/1 y https://viviragradecidos.org/?utm_source=ya&utm_medium=x")
    assert publicar.con_utm(r, "instagram", "posteo", "Lo común nos convoca", "abc-1") == r            # no se duplican
    assert publicar.con_utm("sin enlaces", "mail", "frase") == "sin enlaces" and publicar.con_utm("", "mail", "frase") == "" and publicar.con_utm(None, "mail", "frase") == ""
    assert publicar.con_utm("https://viviragradecidos.org", "mail", "frase", None) == "https://viviragradecidos.org?utm_source=mail&utm_medium=frase&utm_campaign=sueltas"
    assert publicar.con_utm("https://viviragradecidos.org", "mail", "frase", "frase_del_dia", "p1").endswith("utm_campaign=frase_del_dia&utm_content=p1")
    assert publicar._slug_utm("Gratitud en Acción · enero") == "gratitud-en-accion-enero" and publicar._slug_utm("") == "sueltas"


def _campana_simulada(monkeypatch, ubicaciones, proyectos):
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(db.proyectos, "ubicaciones_de", lambda tipo, item_id: ubicaciones.get(str(item_id), []))
    monkeypatch.setattr(db.proyectos, "proyecto_por_id", lambda pid: proyectos.get(pid))


def test_enviar_pieza_manda_el_texto_con_utm_y_no_toca_la_fila(monkeypatch):
    _campana_simulada(monkeypatch, {"p9": [{"proyecto_id": "A"}]}, {"A": {"id": "A", "nombre": "Lo común nos convoca"}})
    visto = []
    monkeypatch.setattr(publicar, "publicar_facebook", lambda cfg, img, texto, quien="", fecha=None: visto.append(texto) or {"ok": True, "modo": "simulado"})
    cfg = publicar.Config({"PUBLICAR_FACEBOOK": "simulado"})
    pieza = {"id": "p9", "canal": "facebook", "usuario": "pato", "texto": "Leé más en https://viviragradecidos.org/blog/.", "imagen_url": "https://wp/x.jpg",
             "fecha_programada": None, "resultado": {"formato": "cuadrado"}}
    publicar.enviar_pieza(cfg, pieza, "u")
    assert visto == ["Leé más en https://viviragradecidos.org/blog/?utm_source=facebook&utm_medium=posteo&utm_campaign=lo-comun-nos-convoca&utm_content=p9."]
    assert pieza["texto"] == "Leé más en https://viviragradecidos.org/blog/."                     # la fila guardada no cambia
    # suelta, sin id (envío directo): sin utm_content y campaña «sueltas»; un texto sin enlaces al sitio no hace ninguna consulta
    monkeypatch.setattr(db.proyectos, "ubicaciones_de", lambda tipo, item_id: (_ for _ in ()).throw(AssertionError("no debía consultar")))
    publicar.enviar_pieza(cfg, {"canal": "facebook", "usuario": "pato", "texto": "Sin enlace", "resultado": {}}, "u")
    assert visto[-1] == "Sin enlace"
    monkeypatch.setattr(db.proyectos, "ubicaciones_de", lambda tipo, item_id: [])
    publicar.enviar_pieza(cfg, {"canal": "facebook", "usuario": "pato", "texto": "https://viviragradecidos.org/a", "resultado": {}}, "u")
    assert visto[-1] == "https://viviragradecidos.org/a?utm_source=facebook&utm_medium=posteo&utm_campaign=sueltas"
    # la Frase del día (usuario de servicio) sin carpeta: campaña frase_del_dia, tipo historia
    publicar.enviar_pieza(cfg, {"id": "h1", "canal": "facebook", "usuario": "frase_del_dia", "texto": "https://viviragradecidos.org", "resultado": {"formato": "historia"}}, "u")


def test_campana_de_pieza_nunca_lanza(monkeypatch):
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(db.proyectos, "ubicaciones_de", lambda tipo, item_id: (_ for _ in ()).throw(RuntimeError("Supabase caído")))
    assert publicar.campana_de_pieza({"id": "p1", "usuario": "pato"}) is None
    assert publicar.campana_de_pieza({"id": "p1", "usuario": "frase_del_dia"}) == "frase_del_dia"
    assert publicar.utm_de_pieza({"id": "p1", "canal": "instagram", "usuario": "pato", "resultado": {"video_url": "x"}})[:2] == ("instagram", "reel")


def test_link_del_mail_con_utm(monkeypatch):
    _campana_simulada(monkeypatch, {}, {})
    monkeypatch.delenv("DOMINIO_WEB", raising=False)
    assert frase_mail.link_con_utm({"id": "m7", "usuario": "frase_del_dia"}) == "https://viviragradecidos.org?utm_source=mail&utm_medium=frase&utm_campaign=frase_del_dia&utm_content=m7"
    monkeypatch.setattr(publicar, "con_utm", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("x")))
    assert frase_mail.link_con_utm({"id": "m7"}) == "https://viviragradecidos.org"


def test_avanzar_manda_el_link_con_utm(monkeypatch):
    """El contexto del evento de Perfit lleva url y link con los UTM de la pieza del día."""
    _campana_simulada(monkeypatch, {}, {})
    monkeypatch.delenv("DOMINIO_WEB", raising=False)
    contextos = []

    class Perfit:
        @staticmethod
        def modo():
            return "real"

        @staticmethod
        def disparar(email, ctx):
            contextos.append(ctx)
            return {"ok": True, "estado": "enviado", "aviso": ""}

    class DB:
        @staticmethod
        def obtener_frase(fid):
            return {"id": fid, "texto": "Gracias.", "autor": "Br. David"}

        @staticmethod
        def obtener_config(k, d=None):
            return {"frase_pie": "#gracias", "frase_practica": False}.get(k, d)

        @staticmethod
        def envios_pendientes(pid, cupo):
            return [{"id": "e1", "email": "a@b.c"}]

        @staticmethod
        def actualizar_envio(eid, campos):
            pass

        @staticmethod
        def resumen_envios(pid):
            return {"enviado": 1, "pendiente": 0}

        @staticmethod
        def actualizar_publicacion(pid, campos):
            pass

        @staticmethod
        def _ahora_iso():
            return "2026-12-15T10:00:00Z"
    p = {"id": "m1", "usuario": "frase_del_dia", "imagen_url": "https://wp/f.jpg", "fecha_programada": "2026-12-15T04:00:00-03:00", "resultado": {"frase_id": "f1", "frase_del_dia": "2026-12-15"}}
    frase_mail.avanzar(DB, Perfit, piezas=[p])
    assert contextos and contextos[0]["link"] == "https://viviragradecidos.org?utm_source=mail&utm_medium=frase&utm_campaign=frase_del_dia&utm_content=m1"
    assert contextos[0]["url"] == contextos[0]["link"] and contextos[0]["frase"] == "Gracias."


# ---------------- las visitas por utm_content en WordPress.com ----------------
def test_insights_utm(monkeypatch):
    visto = []

    def http(url, method="GET", headers=None, data=None):
        visto.append(url)
        if "stats/utm/utm_content" in url:
            return {"top_utm_values": [{"label": "pub-1", "value": 7}, {"label": "pub-2", "value": "3"}, {"label": "pub-1", "value": 1}, {"label": None, "value": 9}]}, None
        return None, {"error": "not_found"}
    monkeypatch.setattr(mw, "_http", http)
    out, err = mw.insights_utm("TOK", "viviragradecidos.org", 60)
    assert out == {"pub-1": 8, "pub-2": 3} and err is None
    assert "/sites/viviragradecidos.org/stats/utm/utm_content" in visto[0] and "num=60" in visto[0] and "max=0" in visto[0] and "TOK" not in visto[0]
    out, err = mw.insights_utm("TOK", "viviragradecidos.org", 60, param="utm_campaign")
    assert out is None and err and "TOK" not in err
    assert mw.insights_utm("", "x", 60) == (None, mw.TEXTO_SIN_TOKEN)
    # otra forma de respuesta: por día
    monkeypatch.setattr(mw, "_http", lambda url, *a, **k: ({"days": {"2026-12-15": {"top_utm_values": [{"label": "p", "value": 2}]}}}, None))
    assert mw.insights_utm("TOK", "x", 7) == ({"p": 2}, None)
    monkeypatch.setattr(mw, "_http", lambda url, *a, **k: ({"raro": 1}, None))
    out, err = mw.insights_utm("TOK", "x", 7)
    assert out is None and "forma que se entienda" in err

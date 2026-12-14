"""(14/12, weekly «Frase y Práctica del día») La Práctica del día: la placa de color (imagen.componer_placa), la segunda historia que encola
programar_frases con el interruptor `frase_practica` (apagado por defecto), el mail con ${practica} y ${practica_html}, y las rutas
(interruptor, resumen, PATCH de la práctica, vista previa de la placa, mail previa). Todo con la db simulada de test_frase_cola."""
import datetime, io

import pytest
from PIL import Image

import canales
import db
import frase_mail
import imagen
import procesar_cola
import programar_frases as pf
import publicar
import api.frases._comun as fr
from test_frase_cola import DbFalsa, PerfitFalso, _cfg, base   # noqa: F401  (la fixture `base`: db en memoria, hoy fijo, imagen y WordPress simulados)

HOY = datetime.date(2026, 11, 3)
MAN = HOY + datetime.timedelta(days=1)
PRACTICA = "Hoy, antes de dormir, anotá tres cosas chicas por las que estés agradecido."


# ---------------- la placa de color ----------------
def _abrir(jpg):
    return Image.open(io.BytesIO(jpg)).convert("RGB")


def test_componer_placa_formatos_y_fondos():
    """Historia 1080×1920 y cuadrada 1080×1080; el fondo es plano del color pedido (nombre o hex); sin logo ni red."""
    h = _abrir(imagen.componer_placa(PRACTICA, formato="historia", titulo="Práctica del día"))
    assert h.size == (1080, 1920)
    assert h.getpixel((10, 10)) == h.getpixel((1070, 1900)) and max(abs(a - b) for a, b in zip(h.getpixel((10, 10)), (0, 50, 63))) <= 3   # azul Fundación por defecto
    c = _abrir(imagen.componer_placa(PRACTICA, formato="cuadrado", color_fondo="crema", firma="— Br. David"))
    assert c.size == (1080, 1080) and max(abs(a - b) for a, b in zip(c.getpixel((10, 10)), (243, 239, 228))) <= 3
    x = _abrir(imagen.componer_placa("Hola", formato="cuadrado", color_fondo="#ff0000"))
    assert max(abs(a - b) for a, b in zip(x.getpixel((10, 10)), (255, 0, 0))) <= 3
    assert _abrir(imagen.componer_placa("Hola", formato="retrato")).size == (1080, 1440)      # los demás formatos también valen
    assert _abrir(imagen.componer_placa("Hola", formato="inventado")).size == (1080, 1920)     # desconocido → historia


def test_componer_placa_color_del_texto_segun_el_fondo():
    """Fondo oscuro → letra blanca; fondo claro → azul Fundación; `color_texto` lo fuerza. Se mira el centro, donde va el texto."""
    def colores(jpg):
        im = _abrir(jpg).crop((100, 800, 980, 1120))
        return {px for px in im.getdata()}
    oscuro = colores(imagen.componer_placa("Gracias", formato="historia", tamano="grande"))
    assert (255, 255, 255) in oscuro or any(min(px) > 240 for px in oscuro)
    claro = colores(imagen.componer_placa("Gracias", formato="historia", color_fondo="crema", tamano="grande"))
    assert any(abs(px[0] - 0) < 20 and abs(px[1] - 50) < 20 and abs(px[2] - 63) < 20 for px in claro)
    forzado = colores(imagen.componer_placa("Gracias", formato="historia", color_fondo="crema", color_texto="#ff0000", tamano="grande"))
    assert any(px[0] > 230 and px[1] < 40 and px[2] < 40 for px in forzado)
    # sin texto: la placa sale lisa (solo el fondo)
    lisa = _abrir(imagen.componer_placa("", formato="cuadrado"))
    assert len({lisa.getpixel((x, y)) for x in range(0, 1080, 90) for y in range(0, 1080, 90)}) == 1


def test_rgb_acepta_nombres_hex_y_tuplas():
    assert imagen._rgb("azul Fundación", (0, 0, 0)) == (0, 50, 63)
    assert imagen._rgb("blanco", (0, 0, 0)) == (255, 255, 255)        # nombre de COLORES (el color de la cita)
    assert imagen._rgb("#ABC", (0, 0, 0)) == (170, 187, 204) and imagen._rgb("00323f", (0, 0, 0)) == (0, 50, 63)
    assert imagen._rgb((1, 2, 3), (0, 0, 0)) == (1, 2, 3) and imagen._rgb("cualquier cosa", (9, 9, 9)) == (9, 9, 9)


def test_componer_practica_usa_el_estilo_de_la_frase(monkeypatch):
    """La placa de la práctica lleva el título fijo, el fondo provisorio y el logo/tipografía/alineación del estilo de la frase."""
    llamadas = []
    monkeypatch.setattr(imagen, "componer_placa", lambda texto, **k: llamadas.append((texto, k)) or b"placa")
    f = {"id": "f1", "practica": "  Agradecé   algo chico. ", "texto": "x"}
    assert pf.componer_practica(f, {"logo": "Flor blanca", "posicion_logo": "abajo centro", "alineacion": "izquierda"}) == b"placa"
    texto, k = llamadas[0]
    assert texto == "Agradecé algo chico." and k["titulo"] == "Práctica del día" and k["formato"] == "historia"
    assert k["color_fondo"] == "azul Fundación" and k["color_texto"] == "blanco"
    assert k["logo"] == "Flor blanca" and k["posicion_logo"] == "abajo centro" and k["alineacion"] == "izquierda"
    pf.componer_practica(f, {"logo": "Sin logo"}, formato="cuadrado")
    assert llamadas[1][1]["logo"] is None and llamadas[1][1]["formato"] == "cuadrado"
    assert pf.practica_de({"practica": "   "}) is None and pf.practica_de(None) is None


# ---------------- la segunda historia en la cola ----------------
@pytest.fixture
def con_practica(base, monkeypatch):
    base.frases["f1"]["practica"] = PRACTICA
    monkeypatch.setattr(imagen, "componer_placa", lambda texto, **k: b"placa:" + (k.get("formato") or "historia").encode())
    return base


def test_apagada_por_defecto_nada_cambia(con_practica):
    """Sin `frase_practica` en config (= apagada): las mismas piezas y subidas que hoy, aunque la frase tenga práctica."""
    base = con_practica
    assert "frase_practica" not in base.config
    piezas, aviso = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["historia", "historia_facebook", "mail"])
    assert set(piezas) == {"historia", "historia_facebook", "mail"} and "práctica" not in aviso
    assert [n for n, _ in base.subidas] == ["frase-del-dia-2026-11-04.jpg", "frase-del-dia-2026-11-04-historia.jpg"]
    assert set(base.frases["f1"]["piezas"]) == {"historia", "historia_facebook", "mail"}


def test_prendida_encola_la_segunda_historia_un_minuto_despues(con_practica):
    """Prendida: por cada historia (Instagram y Facebook) una segunda pieza con la placa de la práctica, 07:01, enlazada en piezas."""
    base = con_practica
    base.config["frase_practica"] = True
    piezas, aviso = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["historia", "historia_facebook", "mail"])
    assert set(piezas) == {"historia", "historia_facebook", "mail", "historia_practica", "historia_facebook_practica"}
    assert "práctica un minuto después por historia, historia_facebook" in aviso and "encolada para el 2026-11-04 07:00 por historia, historia_facebook, mail" in aviso
    # la placa se compone y sube UNA vez, con su propio nombre
    assert [n for n, _ in base.subidas] == ["frase-del-dia-2026-11-04.jpg", "frase-del-dia-2026-11-04-historia.jpg", "practica-del-dia-2026-11-04.jpg"]
    assert base.subidas[2][1] == b"placa:historia"
    for salida in ("historia", "historia_facebook"):
        p1, p2 = base.pubs[piezas[salida]], base.pubs[piezas[salida + "_practica"]]
        assert p2["canal"] == p1["canal"] and p2["modo"] == "real" and p2["resultado"]["formato"] == "historia"
        assert p2["fecha_programada"] == "2026-11-04T07:01:00-03:00" and p1["fecha_programada"] == "2026-11-04T07:00:00-03:00"
        assert p2["imagen_url"] == "https://wp/practica-del-dia-2026-11-04.jpg" and p2["texto"] == PRACTICA
        assert p2["titulo"].startswith("Práctica del día 04/11/2026") and p2["resultado"]["practica"] is True
        assert p2["resultado"]["pieza_frase"] == piezas[salida] and p2["resultado"]["frase_id"] == "f1" and p2["resultado"]["frase_del_dia"] == "2026-11-04"
    assert base.pubs[piezas["historia_facebook_practica"]]["titulo"].endswith("(historia de Facebook)")
    assert "practica" not in (base.pubs[piezas["mail"]]["resultado"] or {})
    f = base.frases["f1"]
    assert f["piezas"] == piezas and f["publicacion_id"] == piezas["historia"] and f["estado"] == "programada"
    # cerrar el circuito con las cinco piezas publicadas: la frase queda publicada
    for p in base.pubs.values():
        p["estado"] = "publicada"; p["procesado_en"] = "2026-11-04T10:01:00+00:00"
    assert pf.cerrar_circuito(db) == 1 and base.frases["f1"]["estado"] == "publicada"


def test_prendida_sin_practica_no_encola_nada_mas_y_lo_dice(base):
    base.config["frase_practica"] = True
    assert not base.frases["f1"].get("practica")
    piezas, aviso = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["historia", "historia_facebook"])
    assert set(piezas) == {"historia", "historia_facebook"} and "sin práctica: sale solo la frase" in aviso
    assert len(base.subidas) == 2
    # sin salidas de tipo historia (posteo y mail), la práctica no tiene dónde salir: tampoco se compone
    base.frases["f1"].update(practica=PRACTICA, piezas=None, publicacion_id=None)
    base.subidas.clear()
    piezas, aviso = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["instagram", "mail"])
    assert set(piezas) == {"instagram", "mail"} and "práctica" not in aviso and [n for n, _ in base.subidas] == ["frase-del-dia-2026-11-04.jpg"]


def test_wordpress_simulado_la_practica_lleva_la_imagen_de_la_frase(con_practica):
    """Sin URL pública para la placa (WordPress en simulado) la segunda pieza se encola igual con la historia de la frase y el aviso."""
    base = con_practica
    base.config["frase_practica"] = True
    piezas, aviso = pf.encolar_frase(base.frases["f1"], MAN, _cfg(wordpress="simulado"), db, publicar, canales=["historia"])
    p2 = base.pubs[piezas["historia_practica"]]
    assert p2["imagen_url"] == "https://wp/fondo.jpg" and "va la imagen de la frase en su lugar" in p2["resultado"]["aviso_imagen"] and "va la imagen de la frase" in aviso


def test_practica_prendida_despues_se_suma_a_las_historias_que_ya_estan(con_practica, monkeypatch):
    """La frase de mañana ya está en la cola (apagada); se prende la práctica; la pasada siguiente de main suma SOLO la segunda historia."""
    base = con_practica
    piezas, _ = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["historia", "mail"])
    assert pf.practica_faltante(base.frases["f1"], ["historia", "mail"], db) == {}          # apagada
    base.config["frase_practica"] = True
    assert pf.practica_faltante(base.frases["f1"], ["historia", "mail"], db) == {"historia": piezas["historia"]}
    base.config["frase_canales"] = ["historia", "mail"]
    base.frases["f1"]["fecha"] = MAN.isoformat()
    base.frases["hoy"] = dict(base.frases["f1"], id="hoy", texto="La de hoy.", fecha=HOY.isoformat(), practica=None, piezas=None, publicacion_id=None)
    monkeypatch.setattr(procesar_cola, "_cargar_config_local", lambda: None)
    monkeypatch.setattr(pf, "cerrar_circuito", lambda d: 0)
    import os
    for c in canales.CANALES.values():
        monkeypatch.setenv(c.variable, "real" if c.clave != "whatsapp" else "simulado")
    monkeypatch.setenv("WP_SITE", "x.org"); monkeypatch.setenv("WP_USER", "u"); monkeypatch.setenv("WP_APP_PASSWORD", "p")
    assert pf.main([]) == 0
    f = base.frases["f1"]
    assert set(f["piezas"]) == {"historia", "mail", "historia_practica"} and f["piezas"]["historia"] == piezas["historia"]
    assert base.pubs[f["piezas"]["historia_practica"]]["fecha_programada"] == "2026-11-04T07:01:00-03:00"
    # hoy no tiene práctica: salió por historia y mail, sin segunda pieza
    assert set(base.frases["hoy"]["piezas"]) == {"historia", "mail"}
    # otra pasada: nada que sumar
    n = len(base.pubs)
    assert pf.main([]) == 0 and len(base.pubs) == n


def test_un_minuto_despues():
    assert pf.un_minuto_despues("2026-11-04T07:00:00-03:00") == "2026-11-04T07:01:00-03:00"
    assert pf.un_minuto_despues("2026-11-04T23:59:30-03:00") == "2026-11-05T00:00:30-03:00"


# ---------------- el mail ----------------
def test_contexto_del_mail_con_y_sin_practica():
    f = {"texto": "La gratitud es la llave.", "autor": "Br. David", "fuente": "x"}
    ctx = frase_mail.contexto_de(f, "2026-11-04", "https://wp/i.jpg", pie="#Gratitud", practica="  Agradecé  algo <chico>. ")
    assert ctx["practica"] == "Agradecé algo <chico>." and "Práctica del día" in ctx["practica_html"]
    assert "Agradecé algo &lt;chico&gt;." in ctx["practica_html"] and ctx["practica_html"].startswith("<table")
    sin = frase_mail.contexto_de(f, "2026-11-04", "https://wp/i.jpg")
    assert sin["practica"] == "" and sin["practica_html"] == ""
    assert {k: v for k, v in sin.items() if k not in ("practica", "practica_html")} == {k: v for k, v in ctx.items() if k not in ("practica", "practica_html", "pie")} | {"pie": ""}


def test_mail_en_tandas_lleva_la_practica_solo_prendida(con_practica):
    base = con_practica
    piezas, _ = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["mail"])
    p = base.pubs[piezas["mail"]]
    assert frase_mail.practica_de(base.frases["f1"], db) is None             # apagada
    base.config["frase_practica"] = True
    assert frase_mail.practica_de(base.frases["f1"], db) == PRACTICA
    perfit = PerfitFalso("real")
    contextos = []
    perfit.disparar = lambda email, ctx: contextos.append(ctx) or {"ok": True, "estado": "enviado", "aviso": "HTTP 200"}
    frase_mail.iniciar(p, db, perfit); p["estado"] = "enviando"
    frase_mail.avanzar(db, perfit, max_por_corrida=50)
    assert len(contextos) == 5 and all(c["practica"] == PRACTICA and "Práctica del día" in c["practica_html"] for c in contextos)
    # la prueba al equipo también
    r = frase_mail.enviar_prueba(base.frases["f1"], MAN.isoformat(), "https://wp/i.jpg", ["a@x.org"], db, perfit)
    assert r["contexto"]["practica"] == PRACTICA
    base.config["frase_practica"] = False
    r = frase_mail.enviar_prueba(base.frases["f1"], MAN.isoformat(), "https://wp/i.jpg", ["a@x.org"], db, perfit)
    assert r["contexto"]["practica"] == "" and r["contexto"]["practica_html"] == ""


# ---------------- las rutas ----------------
@pytest.fixture
def rutas(con_practica, monkeypatch):
    base = con_practica
    base.config["frase_canales"] = ["historia", "historia_facebook", "mail"]
    monkeypatch.setattr(fr, "_cfg", lambda: (_cfg(), publicar))
    # lo que /frases/resumen lee y la DbFalsa de test_frase_cola no tiene
    monkeypatch.setattr(db, "resumen_frases", lambda: {"total": len(base.frases), "validadas": len(base.frases), "con_fecha": 1, "publicadas": 0})
    monkeypatch.setattr(db, "listar_frases", lambda desde=None, hasta=None, limite=2000: [dict(f) for f in base.frases.values() if f.get("fecha") and (not desde or f["fecha"] >= str(desde))])
    monkeypatch.setattr(db, "frases_sin_fecha", lambda solo_validadas=True, limite=2000: [])
    return base


def test_interruptor_resumen_y_vista_previa(logueado, rutas):
    base = rutas
    r = logueado.get("/frases/resumen")
    assert r.status_code == 200 and r.json()["practica_activa"] is False and r.json()["manana"]["practica"] == {"prendida": False, "hay": True}
    assert all("practica" in x for x in r.json()["manana"]["canales"] if x["canal"] in ("historia", "historia_facebook"))
    assert all("practica" not in x for x in r.json()["manana"]["canales"] if x["canal"] in ("mail", "instagram"))
    r = logueado.put("/frases/practica", json={"activa": True})
    assert r.status_code == 200 and base.config["frase_practica"] is True and "prendida" in r.json()["mensaje"]
    assert logueado.get("/frases/resumen").json()["practica_activa"] is True
    # la placa de la práctica, en historia y cuadrada; sin práctica, 404
    assert logueado.get("/frases/f1/practica.jpg").status_code == 200 and logueado.get("/frases/f1/practica.jpg?formato=cuadrado").status_code == 200
    assert logueado.get("/frases/f1/practica.jpg?formato=reel").status_code == 400
    base.frases["f1"]["practica"] = None
    assert logueado.get("/frases/f1/practica.jpg").status_code == 404
    assert logueado.get("/frases/resumen").json()["manana"]["practica"] == {"prendida": True, "hay": False}
    assert logueado.put("/frases/practica", json={"activa": False}).status_code == 200 and base.config["frase_practica"] is False


def test_editar_la_practica_como_el_texto(logueado, rutas):
    base = rutas
    r = logueado.patch("/frases/f1", json={"practica": "  Agradecé   algo chico.  "})
    assert r.status_code == 200 and r.json()["frase"]["practica"] == "Agradecé algo chico." and base.frases["f1"]["practica"] == "Agradecé algo chico."
    r = logueado.patch("/frases/f1", json={"quitar_practica": True})
    assert r.status_code == 200 and r.json()["frase"]["practica"] is None
    assert logueado.patch("/frases/f1", json={"practica": "   "}).json()["frase"]["practica"] is None
    # ya en la cola: no se edita (igual que el texto)
    pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["historia"])
    assert logueado.patch("/frases/f1", json={"practica": "otra"}).status_code == 409


def test_encolar_manana_suma_la_practica_y_la_pieza_en_la_tarjeta(logueado, rutas):
    base = rutas
    base.config["frase_activa"] = True
    piezas, _ = pf.encolar_frase(base.frases["f1"], MAN, _cfg(), db, publicar, canales=["historia", "historia_facebook", "mail"])
    assert logueado.post("/frases/manana/encolar").status_code == 409        # apagada: nada que sumar
    base.config["frase_practica"] = True
    r = logueado.post("/frases/manana/encolar")
    assert r.status_code == 200 and r.json()["canales"] == ["historia_practica", "historia_facebook_practica"], r.text
    assert "práctica un minuto después" in r.json()["mensaje"]
    man = logueado.get("/frases/resumen").json()["manana"]
    fila = next(x for x in man["canales"] if x["canal"] == "historia")
    assert fila["practica"]["estado"] == "pendiente" and fila["practica"]["fecha_programada"] == "2026-11-04T07:01:00-03:00" and man["en_cola"]
    assert logueado.post("/frases/manana/encolar").status_code == 409        # ya está todo
    # frenar cancela también las segundas historias
    r = logueado.post("/frases/manana/frenar")
    assert r.status_code == 200 and r.json()["canceladas"] == 5
    assert all(p["estado"] == "cancelada" for p in base.pubs.values())


def test_mail_previa_muestra_la_practica_solo_prendida(logueado, rutas, monkeypatch):
    base = rutas
    r = logueado.get(f"/frases/mail/previa/{MAN.isoformat()}")
    assert r.status_code == 200, r.text
    assert r.json()["con_practica"] is False and "Práctica del día" not in r.json()["html"] and r.json()["asunto"].startswith("Frase del día")
    assert "${practica_html}" not in r.json()["html"]
    base.config["frase_practica"] = True
    r = logueado.get(f"/frases/mail/previa/{MAN.isoformat()}")
    j = r.json()
    assert j["con_practica"] is True and j["practica_activa"] is True and j["asunto"].startswith("Frase y Práctica del día")
    assert "Práctica del día" in j["html"] and PRACTICA in j["html"] and j["html"].index("La gratitud es la llave.") < j["html"].index(PRACTICA)
    assert j["contexto"]["practica"] == PRACTICA and j["contexto"]["practica_html"] == "(bloque armado)"
    import perfit
    monkeypatch.setattr(perfit, "probar_conexion", lambda: {"modo": "simulado", "faltan": [], "lista": None, "error": None})
    monkeypatch.setattr(db, "ultimos_envios", lambda fecha=None, limite=50, prueba=None: [])
    est = logueado.get("/frases/mail/estado").json()
    assert "practica_html" in est["contexto_plantilla"] and est["practica_activa"] is True
    base.frases["f1"]["practica"] = None
    j = logueado.get(f"/frases/mail/previa/{MAN.isoformat()}").json()
    assert j["con_practica"] is False and "esta frase no tiene" in j["aviso"]


def test_config_frase_practica_en_administracion():
    """Configuración → Frase y Práctica del día: la clave tiene explicación y se valida como booleano."""
    from fastapi import HTTPException
    from api import admin_rutas
    assert "frase_practica" in admin_rutas.CLAVES_CONFIG
    assert admin_rutas._validar("frase_practica", True) is True and admin_rutas._validar("frase_practica", False) is False
    with pytest.raises(HTTPException):
        admin_rutas._validar("frase_practica", "sí")

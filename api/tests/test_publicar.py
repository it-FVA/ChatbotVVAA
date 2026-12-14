"""Pruebas de api/publicar_rutas.py (fase 3, 22/10) sin Supabase, WordPress ni redes: db, publicar e imagen con monkeypatch.
franco es admin (desde el 5/11 nadie publica directo: manda a aprobación como todos); lizzie, creadora de contenido (todo simulado, manda a aprobación)."""
import io

import pytest

import db
import publicar
import imagen
import api.chat_rutas as cr
import api.publicar_rutas as pr

JPG = b"\xff\xd8\xff\xe0" + b"0" * 64 + b"\xff\xd9"


@pytest.fixture
def lizzie():
    """Un cliente aparte (otra cookie) para la creadora de contenido."""
    from fastapi.testclient import TestClient
    from api.main import app
    with TestClient(app) as c:
        r = c.post("/login", json={"usuario": "lizzie", "clave": "clave-lizzie"})
        assert r.status_code == 200, r.text
        yield c


@pytest.fixture
def base(monkeypatch):
    """Supabase «disponible», modos reales fijos y una tabla publicaciones en memoria mínima para _fila / DELETE."""
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(cr, "modos", lambda: {"wordpress": "borrador", "instagram": "real", "facebook": "simulado", "youtube": "privado",
                                              "wp_configurado": True, "ig_configurado": True, "fb_configurado": False, "yt_configurado": True})
    monkeypatch.setenv("PUBLICAR_WORDPRESS", "borrador")
    monkeypatch.setenv("PUBLICAR_INSTAGRAM", "real")
    monkeypatch.setenv("PUBLICAR_FACEBOOK", "simulado")
    monkeypatch.setenv("PUBLICAR_YOUTUBE", "privado")
    filas = {}
    llamadas = []

    def _req(method, params="", body=None, tabla="conversaciones"):
        llamadas.append((method, params, body, tabla))
        if tabla == "publicaciones" and method == "GET" and params.startswith("?id=eq."):
            pid = params[len("?id=eq."):].split("&")[0]
            return [dict(filas[pid])] if pid in filas else []
        if tabla == "publicaciones" and method == "DELETE":
            pid = params[len("?id=eq."):].split("&")[0]
            filas.pop(pid, None)
        return []
    monkeypatch.setattr(db, "_req", _req)
    monkeypatch.setattr(db, "registrar_publicacion", lambda **k: llamadas.append(("registro", k)) or "reg")
    monkeypatch.setattr(imagen, "componer_imagen", lambda foto, texto, **k: JPG + texto.encode("utf-8"))
    pr._CACHE_COMPUESTAS.clear()
    return {"filas": filas, "llamadas": llamadas}


# ---------------- Opciones, banco, componer ----------------
def test_opciones_por_rol(logueado, lizzie, base, monkeypatch):
    d = logueado.get("/publicar/opciones").json()
    assert d["publica"] is False and d["canales"]["instagram"]["modo"] == "simulado" and d["canales"]["instagram"]["modo_real"] == "real"   # (5/11) también el admin
    assert d["canales"]["wordpress"]["a_aprobar"] is True and d["canales"]["facebook"]["a_aprobar"] is False
    assert "Sin logo" in d["logos"] and d["tipografia_defecto"] in d["tipografias"] and d["formatos"]["historia"] == [1080, 1920]
    assert d["firma_defecto"] == "— Br. David" and d["formato_por_canal"]["instagram"] == "vertical"
    # la creadora ve todo simulado (publicar_ui._cfg), salvo lo apagado
    monkeypatch.setattr(cr, "modos", lambda: {"wordpress": "borrador", "instagram": "real", "facebook": "apagado", "youtube": "privado"})
    d = lizzie.get("/publicar/opciones").json()
    assert d["publica"] is False and d["canales"]["instagram"]["modo"] == "simulado" and d["canales"]["instagram"]["modo_real"] == "real"
    assert d["canales"]["facebook"]["modo"] == "apagado"


def test_subir_al_banco(logueado, base, monkeypatch):
    subidas = []

    def _subir(cfg, datos, nombre, titulo="", etiquetas=None, quien="", pieza=""):
        subidas.append((nombre, titulo, quien, len(datos)))
        return {"ok": True, "modo": cfg.modo_wp, "url": "https://wp/x.jpg", "id": 5}
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", _subir)
    r = logueado.post("/banco/subir", files={"archivo": ("mi foto ñ.jpg", io.BytesIO(JPG), "image/jpeg")}, data={"titulo": "Amanecer"})
    assert r.status_code == 200 and r.json()["url"] == "https://wp/x.jpg" and r.json()["ok"] is True
    assert subidas == [("mi-foto-.jpg", "Amanecer", "franco", len(JPG))]
    assert logueado.post("/banco/subir", files={"archivo": ("a.txt", io.BytesIO(b"x"), "text/plain")}).status_code == 400
    assert logueado.post("/banco/subir", files={"archivo": ("a.jpg", io.BytesIO(b""), "image/jpeg")}).status_code == 400
    # WordPress en simulado: no sube, pero lo dice (no es error HTTP)
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", lambda *a, **k: {"ok": True, "modo": "simulado", "url": None, "id": None, "aviso": "Simulado: la imagen no se subió."})
    r = logueado.post("/banco/subir", files={"archivo": ("a.jpg", io.BytesIO(JPG), "image/jpeg")})
    assert r.status_code == 200 and r.json()["ok"] is False and "Simulado" in r.json()["aviso"]


def test_componer(logueado, base, monkeypatch):
    visto = []
    monkeypatch.setattr(imagen, "componer_imagen", lambda foto, texto, **k: visto.append((foto, texto, k)) or JPG)
    r = logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "La gratitud — Br. David", "firma": "— Br. David",
                                                  "formato": "historia", "tipografia": "Lora", "peso": "negrita", "posicion": "abajo",
                                                  "alineacion": "izquierda", "logo": "Flor amarilla", "posicion_logo": "arriba centro"})
    assert r.status_code == 200 and r.headers["content-type"] == "image/jpeg" and r.content == JPG
    foto, texto, k = visto[0]
    assert foto == "https://wp/f.jpg" and texto == "La gratitud"            # la firma repetida al final del texto no se duplica
    assert k == {"firma": "— Br. David", "formato": "historia", "tipografia": "Lora", "posicion": "abajo", "alineacion": "izquierda",
                 "peso": "negrita", "logo": "Flor amarilla", "posicion_logo": "arriba centro", "color": "blanco",
                 "tamano": "automático", "subtitulo": "",
                 # (15/12, Beto) encuadre, acercamiento y velo automático con sus defaults; escala 1; detalle=True (componer_detalle)
                 "encuadre": "centro", "acercamiento": 1.0, "velo_auto": True, "escala": 1, "detalle": True}
    assert "x-aviso" not in {h.lower() for h in r.headers}      # la lambda devuelve solo bytes: sin aviso
    # (2/12, Julián) carátula: tamaño del título y texto debajo; un tamaño desconocido cae al automático
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/g.jpg", "texto_imagen": "Pará · Mirá · Respondé", "tamano": "grande", "subtitulo": " Tres pasos "})
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/g.jpg", "texto_imagen": "Respondé", "tamano": "enorme"})
    assert visto[1][2]["tamano"] == "grande" and visto[1][2]["subtitulo"] == "Tres pasos"
    assert visto[2][2]["tamano"] == "automático" and visto[2][2]["subtitulo"] == ""
    del visto[1:]
    # (2/12) color del texto: uno de imagen.COLORES llega tal cual, uno desconocido cae al default
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/g.jpg", "texto_imagen": "Hola", "color": "azul Fundación"})
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/g.jpg", "texto_imagen": "Hola", "color": "violeta"})
    assert visto[1][2]["color"] == "azul Fundación" and visto[2][2]["color"] == "blanco"
    del visto[1:]
    # misma composición: sale de la caché (no se vuelve a componer); valores desconocidos caen a los defaults
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "La gratitud — Br. David", "firma": "— Br. David",
                                              "formato": "historia", "tipografia": "Lora", "peso": "negrita", "posicion": "abajo",
                                              "alineacion": "izquierda", "logo": "Flor amarilla", "posicion_logo": "arriba centro"})
    assert len(visto) == 1
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/g.jpg", "texto_imagen": "x", "formato": "raro", "tipografia": "Comic", "logo": "Sin logo"})
    assert visto[1][2]["formato"] == "cuadrado" and visto[1][2]["tipografia"] == imagen.TIPOGRAFIA_DEFAULT and visto[1][2]["logo"] is None
    assert logueado.post("/publicar/componer", json={"imagen_url": "foto.jpg", "texto_imagen": "x"}).status_code == 400
    monkeypatch.setattr(imagen, "componer_imagen", lambda *a, **k: (_ for _ in ()).throw(OSError("sin red")))
    assert logueado.post("/publicar/componer", json={"imagen_url": "https://wp/h.jpg", "texto_imagen": "y"}).status_code == 502


# ---------------- Borrador ----------------
def test_borrador_completo(logueado, base, monkeypatch):
    guardado = {}

    def _guardar(usuario, canal, titulo, texto, imagen_url, fecha, pieza, pid=None, por=None, conservar=None):
        guardado.update(usuario=usuario, canal=canal, titulo=titulo, imagen_url=imagen_url, fecha=fecha, pieza=pieza, pid=pid)
        return pid or "b1"
    monkeypatch.setattr(db, "guardar_borrador", _guardar)
    r = logueado.post("/publicar/borrador", json={"canal": "instagram", "titulo": "T", "texto": "x", "imagen_url": "https://wp/f.jpg", "fecha": "2026-11-02", "hora": "10:00",
                                                  "texto_imagen": "Frase", "firma": "— D", "formato": "historia", "tipografia": "Lora", "peso": "fina", "posicion": "arriba",
                                                  "alineacion": "izquierda", "logo": "Blanco", "posicion_logo": "abajo centro", "usar_compuesta": False, "imagen_busqueda": "mar"})
    assert r.status_code == 200 and r.json()["id"] == "b1" and r.json()["estado"] == "borrador"
    pz = guardado["pieza"]
    assert guardado["fecha"] == "2026-11-02T10:00:00-03:00" and pz["fmt"] == "historia" and pz["logo"] == "Blanco" and pz["plogo"] == "abajo centro"
    assert pz["tipo"] == "Lora" and pz["peso"] == "fina" and pz["pos"] == "arriba" and pz["ali"] == "izquierda" and pz["usar_comp"] is False
    assert pz["busq"] == "mar" and pz["url"] == "https://wp/f.jpg" and pz["origen"] == "web" and pz["fecha"] == "2026-11-02" and pz["hora"] == "10:00"
    # retomando: actualiza el mismo si es propio y sigue siendo borrador
    base["filas"]["b1"] = {"id": "b1", "usuario": "franco", "estado": "borrador", "canal": "instagram", "resultado": {}}
    r = logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "y", "borrador_id": "b1"})
    assert r.status_code == 200 and guardado["pid"] == "b1"
    # (4/11) un aprobador edita el borrador de otra persona y sigue siendo de ella (sin permiso: 409, en test_proyectos)
    base["filas"]["b1"]["usuario"] = "lizzie"
    r = logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "y", "borrador_id": "b1"})
    assert r.status_code == 200 and guardado["usuario"] == "lizzie" and "lizzie" in r.json()["mensaje"]
    base["filas"]["b1"]["estado"] = "a_aprobar"
    assert logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "y", "borrador_id": "b1"}).status_code == 409
    assert logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "y", "borrador_id": "nope"}).status_code == 404
    assert logueado.post("/publicar/borrador", json={"canal": "", "texto": "y"}).status_code == 400


def test_borrador_con_version_vieja_da_409(logueado, base, monkeypatch):
    """(5/11) Aviso de conflicto: si la pantalla manda la versión que cargó y otra persona guardó después, 409; sin versión, como siempre."""
    guardados = []
    monkeypatch.setattr(db, "guardar_borrador", lambda usuario, canal, titulo, texto, img, fecha, pieza, pid=None, por=None, conservar=None:
                        guardados.append(pid) or pid)
    monkeypatch.setattr(db, "listar_usuarios", lambda limite=500: [{"usuario": "lizzie", "nombre": "Lizzie P."}])
    import api.presencia_rutas as prr
    monkeypatch.setattr(prr, "_cache", {"t": 0.0, "nombres": {}})
    base["filas"]["b1"] = {"id": "b1", "usuario": "lizzie", "estado": "borrador", "canal": "instagram",
                           "resultado": {"guardado_en": "2026-11-05T12:00:00+00:00", "editada_por": "lizzie"}}
    base["filas"]["b1"]["resultado"].pop("editada_por")
    cuerpo = {"canal": "instagram", "texto": "y", "borrador_id": "b1"}
    r = logueado.post("/publicar/borrador", json=dict(cuerpo, version="2026-11-05T11:00:00+00:00"))
    assert r.status_code == 409 and guardados == []
    j = r.json()
    assert j["version_actual"] == "2026-11-05T12:00:00+00:00" and j["editada_por"] == "lizzie"
    assert "Otra persona guardó esta pieza hace" in j["detail"] and "Lizzie P." in j["detail"] and "Recargá" in j["detail"]
    r = logueado.post("/publicar/borrador", json=dict(cuerpo, version="2026-11-05T12:00:00+00:00"))        # la vigente: guarda
    assert r.status_code == 200 and guardados == ["b1"] and r.json()["version"] == "2026-11-05T12:00:00+00:00"
    assert logueado.post("/publicar/borrador", json=cuerpo).status_code == 200 and guardados == ["b1", "b1"]   # sin versión: como hoy
    # GET devuelve la versión
    assert logueado.get("/publicaciones/b1").json()["version"] == "2026-11-05T12:00:00+00:00"


# ---------------- A aprobación ----------------
def test_a_aprobar_con_compuesta(lizzie, base, monkeypatch):
    propuesto, subidas = {}, []

    def _proponer(usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None):
        propuesto.update(usuario=usuario, canal=canal, modo=modo, titulo=titulo, texto=texto, imagen_url=imagen_url, fecha=fecha, extra=extra)
        return "p1"
    monkeypatch.setattr(db, "proponer_publicacion", _proponer)
    # (4/11) retomando un borrador, la MISMA fila pasa a a_aprobar (mismo id, la carpeta no se pierde)
    monkeypatch.setattr(db, "reproponer_publicacion", lambda pid, usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None, previo=None:
                        propuesto.update(pid=pid, usuario=usuario, canal=canal, modo=modo, titulo=titulo, texto=texto, imagen_url=imagen_url, fecha=fecha, extra=extra) or pid)

    def _subir(cfg, datos, nombre, titulo="", etiquetas=None, quien="", pieza=""):
        subidas.append((cfg.modo_wp, nombre, etiquetas, datos))
        return {"ok": True, "modo": cfg.modo_wp, "url": "https://wp/compuesta.jpg", "id": 9}
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", _subir)
    base["filas"]["b7"] = {"id": "b7", "usuario": "lizzie", "estado": "borrador"}
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "titulo": "Gratitud", "texto": "**Hola** [link](https://x.y)", "imagen_url": "https://wp/f.jpg",
                                                 "texto_imagen": "La gratitud es la llave", "formato": "vertical", "logo": "Amarillo", "fecha": "2026-11-03", "hora": "9:15",
                                                 "borrador_id": "b7"})
    assert r.status_code == 200, r.text
    assert r.json()["estado"] == "a_aprobar" and r.json()["imagen_url"] == "https://wp/compuesta.jpg" and "franco" in r.json()["mensaje"]
    # la compuesta se subió con la config REAL de WordPress (borrador), etiquetada, y es lo que viaja en la pieza
    assert subidas[0][0] == "borrador" and subidas[0][1].startswith("pieza-") and subidas[0][2] == ["pieza-compuesta"] and subidas[0][3].startswith(JPG)
    assert propuesto["imagen_url"] == "https://wp/compuesta.jpg" and propuesto["modo"] == "real" and propuesto["texto"] == "Hola link"
    assert propuesto["fecha"] == "2026-11-03T09:15:00-03:00"
    extra = dict(propuesto["extra"]); pz = extra.pop("pieza")
    # (15/12) el texto alternativo propuesto desde la frase y la firma por defecto viaja en `alt`
    assert extra == {"texto_imagen": "La gratitud es la llave", "formato": "vertical", "video_url": None, "imagenes": None, "origen": "web",
                     "alt": "Frase de Br. David: “La gratitud es la llave”"}
    assert pz["url"] == "https://wp/f.jpg"         # el formulario guarda la foto original, no la compuesta
    assert propuesto["pid"] == "b7" and r.json()["id"] == "b7"     # el mismo id del borrador retomado
    # sin frase ni logo: no se compone ni se sube nada; «Publicar así» destildado tampoco
    subidas.clear()
    lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "x", "imagen_url": "https://wp/f.jpg", "logo": "Sin logo"})
    lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "x", "imagen_url": "https://wp/f.jpg", "texto_imagen": "f", "usar_compuesta": False})
    assert subidas == [] and propuesto["imagen_url"] == "https://wp/f.jpg" and propuesto["extra"]["formato"] == "vertical"
    # pieza de video: formato = reel/historia, sin composición
    lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "x", "video_url": "https://wp/clip.mp4", "vfmt": "historia", "video_formato": "vertical"})
    assert propuesto["extra"]["video_url"] == "https://wp/clip.mp4" and propuesto["extra"]["formato"] == "historia"
    # reglas: Facebook en simulado no se puede proponer; título obligatorio en WordPress
    assert lizzie.post("/publicar/a-aprobar", json={"canal": "facebook", "texto": "x"}).status_code == 400
    # (5/11) YouTube pasa por aprobación: con su video y título queda a_aprobar con el modo del canal (privado)
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "youtube", "titulo": "t", "texto": "d", "video_url": "https://wp/c.mp4"})
    assert r.status_code == 200 and propuesto["canal"] == "youtube" and propuesto["modo"] == "privado" and propuesto["extra"]["video_url"] == "https://wp/c.mp4"
    assert lizzie.post("/publicar/a-aprobar", json={"canal": "youtube", "titulo": "t", "texto": "d"}).status_code == 400   # sin video no
    assert lizzie.post("/publicar/a-aprobar", json={"canal": "wordpress", "texto": "x"}).status_code == 400


def test_a_aprobar_wp_no_sube(lizzie, base, monkeypatch):
    """Si WordPress no acepta la compuesta, la pieza sigue con la foto sola y un aviso (como Streamlit)."""
    monkeypatch.setattr(db, "proponer_publicacion", lambda *a, **k: "p2")
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", lambda *a, **k: {"ok": False, "modo": "borrador", "aviso": "WordPress no aceptó la imagen: 500"})
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "facebook" if False else "instagram", "texto": "x", "imagen_url": "https://wp/f.jpg", "texto_imagen": "frase"})
    assert r.status_code == 200 and r.json()["imagen_url"] == "https://wp/f.jpg" and "sin la frase" in r.json()["avisos"][0]


# ---------------- Enviar: simulado y real ----------------
def test_ver_simulado_creadora(lizzie, base, monkeypatch):
    """«Ver simulado»: todos los canales en simulado; no sube la compuesta ni llama a ninguna API; queda 'prueba' en el registro."""
    llamadas = base["llamadas"]
    r = lizzie.post("/publicar/enviar", json={"modo": "simulado", "canal": "instagram", "texto": "Hola **mundo**", "imagen_url": "https://wp/f.jpg",
                                              "texto_imagen": "frase", "formato": "cuadrado"})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["ok"] is True and d["modo"] == "simulado" and d["simulado"] is True and d["encolada"] is False
    assert d["pieza"]["caption"] == "Hola mundo" and d["texto_final"] == "Hola mundo" and d["imagen_url"] == "https://wp/f.jpg"
    assert any("foto sola" in a for a in d["avisos"])              # (2/11) la compuesta no se sube en la prueba: aviso claro, no de configuración
    registros = [l for l in llamadas if l[0] == "registro"]
    assert any(k["estado"] == "prueba" and k["usuario"] == "lizzie" and k["canal"] == "instagram" for _, k in registros)
    assert any(k["resultado"].get("texto_imagen") == "frase" and k["resultado"].get("origen") == "web" for _, k in registros)
    # modo real: la creadora no puede
    assert lizzie.post("/publicar/enviar", json={"modo": "real", "canal": "instagram", "texto": "x"}).status_code == 403
    # (26/11) simulado con fecha NO encola (la cola publicaría en real lo que solo se miró en simulado): vista previa + aviso
    monkeypatch.setattr(db, "encolar_publicacion", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no debe encolar")))
    r = lizzie.post("/publicar/enviar", json={"modo": "simulado", "canal": "instagram", "texto": "x", "fecha": "2026-12-01", "hora": "08:00"})
    assert r.status_code == 200 and r.json()["encolada"] is False and r.json()["simulado"] is True
    assert any("no se programa" in a for a in r.json()["avisos"])


def test_enviar_real_da_403_tambien_al_admin(logueado, base, monkeypatch):
    """(5/11) Nadie publica directo: «Enviar a <canal>» en modo real da 403 siempre, también para un admin; no llama a ningún conector."""
    llamado = []
    for f in ("publicar_instagram", "publicar_wordpress", "publicar_youtube", "publicar_facebook"):
        monkeypatch.setattr(publicar, f, lambda *a, **k: llamado.append(f) or {"ok": True})
    monkeypatch.setattr(db, "encolar_publicacion", lambda *a, **k: llamado.append("cola") or "q")
    for canal in ("instagram", "wordpress", "youtube", "facebook"):
        r = logueado.post("/publicar/enviar", json={"modo": "real", "canal": canal, "titulo": "T", "texto": "Hola", "video_url": "https://wp/c.mp4"})
        assert r.status_code == 403 and "Aprobación" in r.json()["detail"]
    assert llamado == []


def test_ver_simulado_instagram_del_admin(logueado, base, monkeypatch):
    """«Ver simulado» sigue para todos: arma la pieza, no sube ni manda; con fecha tampoco encola (26/11), solo muestra."""
    publicado = {}

    def _ig(cfg, imagen_url, texto, quien="", historia=False):
        publicado.update(modo=cfg.modo_ig, imagen_url=imagen_url, texto=texto, historia=historia)
        return {"ok": True, "modo": cfg.modo_ig, "pieza": {"image_url": imagen_url, "caption": texto}, "aviso": "Simulado."}
    monkeypatch.setattr(publicar, "publicar_instagram", _ig)
    r = logueado.post("/publicar/enviar", json={"modo": "simulado", "canal": "instagram", "texto": "Hola", "imagen_url": "https://wp/f.jpg", "formato": "historia"})
    assert r.status_code == 200, r.text
    assert publicado["modo"] == "simulado" and publicado["historia"] is True and r.json()["simulado"] is True
    monkeypatch.setattr(db, "encolar_publicacion", lambda usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None: publicado.update(cola=(canal, modo, fecha)) or "q2")
    r = logueado.post("/publicar/enviar", json={"modo": "simulado", "canal": "instagram", "texto": "Hola", "fecha": "2026-12-24", "hora": "18:00"})
    assert r.json()["encolada"] is False and "cola" not in publicado and publicado["modo"] == "simulado"


def test_simulado_wordpress_y_youtube(logueado, base, monkeypatch):
    import datetime as _dt
    MANANA = (_dt.date.today() + _dt.timedelta(days=1)).isoformat()
    hecho = {}

    def _wp(cfg, titulo, contenido, imagen_id=None, categorias=None, quien="", fecha=None):
        hecho.update(titulo=titulo, contenido=contenido, fecha=fecha, modo=cfg.modo_wp)
        return {"ok": True, "modo": cfg.modo_wp, "estado": "draft", "id": 1, "pieza": {}, "aviso": "Simulado."}
    monkeypatch.setattr(publicar, "publicar_wordpress", _wp)
    r = logueado.post("/publicar/enviar", json={"modo": "simulado", "canal": "wordpress", "titulo": "Entrada", "texto": "<p>**md** se conserva</p>",
                                                "fecha": MANANA, "hora": "07:30", "video_url": "https://wp/clip.mp4"})
    # (12/11) la fecha es relativa: con una fija («2026-11-10») la prueba vencía y la pieza dejaba de ser «programada»
    assert r.status_code == 200 and hecho["titulo"] == "Entrada" and hecho["fecha"] == f"{MANANA}T07:30:00" and hecho["modo"] == "simulado"
    assert hecho["contenido"].startswith("<!-- wp:video -->") and "**md** se conserva" in hecho["contenido"]
    # YouTube simulado: no baja el mp4
    monkeypatch.setattr(publicar, "publicar_youtube", lambda cfg, datos, titulo, desc, **k: hecho.update(yt=(len(datos), titulo, cfg.modo_yt)) or {"ok": True, "modo": cfg.modo_yt, "pieza": {}})
    r = logueado.post("/publicar/enviar", json={"modo": "simulado", "canal": "youtube", "titulo": "T", "texto": "d", "video_url": "https://wp/clip.mp4"})
    assert r.status_code == 200 and hecho["yt"] == (0, "T", "simulado")
    # canal apagado
    monkeypatch.setenv("PUBLICAR_FACEBOOK", "apagado")
    assert logueado.post("/publicar/enviar", json={"modo": "simulado", "canal": "facebook", "texto": "x"}).status_code == 400
    # el conector falla con excepción: ok False, sin 500
    monkeypatch.setattr(publicar, "publicar_wordpress", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    r = logueado.post("/publicar/enviar", json={"modo": "simulado", "canal": "wordpress", "titulo": "E", "texto": "t"})
    assert r.status_code == 200 and r.json()["ok"] is False and "boom" in r.json()["aviso"]


def test_aprobador_aprueba_su_propia_pieza_de_youtube(logueado, base, monkeypatch):
    """(5/11) Un aprobador que mandó una pieza la aprueba desde Aprobación (no hay regla que lo impida) y queda en la cola con el modo del canal."""
    base["filas"]["y1"] = {"id": "y1", "usuario": "franco", "canal": "youtube", "estado": "a_aprobar", "titulo": "T", "texto": "d", "resultado": {"video_url": "https://wp/c.mp4"}}
    aprobadas = []
    monkeypatch.setattr(db, "aprobar_publicacion", lambda pid, usuario, fecha, modo, res: aprobadas.append((pid, usuario, fecha, modo)))
    monkeypatch.setattr("avisos.pieza_resuelta", lambda *a, **k: None)
    r = logueado.post("/aprobacion/y1/aprobar", json={"fecha": "2026-12-01", "hora": "10:00"})
    assert r.status_code == 200 and r.json()["estado"] == "pendiente"
    assert aprobadas == [("y1", "franco", "2026-12-01T10:00:00-03:00", "privado")]


# ---------------- Mis publicaciones: decorar, una, eliminar ----------------
FILAS = [
    {"id": "a", "creado": "2026-10-20T10:00:00", "usuario": "franco", "canal": "instagram", "modo": "real", "titulo": "A", "texto": "t", "imagen_url": "https://wp/a.jpg",
     "estado": "publicada", "fecha_programada": "2026-10-21T09:00:00-03:00", "resultado": {"aprobada_por": "beto", "aprobada_en": "2026-10-20T11:00:00", "ultimo": {"permalink": "https://ig/p/1"}}},
    {"id": "b", "creado": "2026-10-20T10:00:00", "usuario": "franco", "canal": "wordpress", "modo": "borrador", "titulo": "B", "texto": "x", "imagen_url": None,
     "estado": "borrador", "fecha_programada": None, "resultado": {"pieza": {"canal": "wordpress", "titulo": "B", "texto": "x", "fmt": "cuadrado", "logo": "Blanco", "busq": "mar", "fecha": "2026-11-01", "hora": "09:00"}}},
    {"id": "c", "creado": "2026-10-20T10:00:00", "usuario": "franco", "canal": "newsletter", "modo": "", "titulo": "C", "texto": "<html>x</html>", "imagen_url": None,
     "estado": "lista", "fecha_programada": None, "resultado": {"pieza": {"plantilla": "mensual"}}},
    {"id": "d", "creado": "2026-10-20T10:00:00", "usuario": "franco", "canal": "facebook", "modo": "real", "titulo": "", "texto": "x", "imagen_url": None,
     "estado": "error", "fecha_programada": None, "resultado": {"video_url": "https://wp/c.mp4", "ultimo": {"ok": False, "aviso": "Facebook no aceptó el video"}}},
    {"id": "e", "creado": "2026-10-20T10:00:00", "usuario": "franco", "canal": "instagram", "modo": "real", "titulo": "", "texto": "x", "imagen_url": None,
     "estado": "subida", "fecha_programada": None, "resultado": {}},
]


def test_mis_publicaciones_decoradas(logueado, base, monkeypatch):
    monkeypatch.setattr(db, "listar_mias", lambda u: [dict(f) for f in FILAS])
    d = logueado.get("/publicaciones").json()
    por = {p["id"]: p for p in d["piezas"]}
    assert "e" not in por and por["a"]["estado_texto"] == "publicada" and por["a"]["ver_url"] == "https://ig/p/1" and por["a"]["aprobada_por"] == "beto"
    assert por["a"]["eliminable"] is False and por["b"]["retomable"] is True and por["b"]["eliminable"] is True and por["b"]["canal_texto"] == "Blogpost"
    assert por["c"]["plantilla"] == "mensual" and por["c"]["estado_texto"].startswith("lista") and por["d"]["error_texto"].startswith("Facebook no") and por["d"]["video_url"] == "https://wp/c.mp4"
    assert d["solapas"]["Borradores"] == ["b"] and d["solapas"]["Publicadas"] == ["a", "c"] and "borrador" in d["eliminables"]


def test_una_publicacion_y_retomar(logueado, lizzie, base):
    for f in FILAS:
        base["filas"][f["id"]] = dict(f)
    r = logueado.get("/publicaciones/b")
    assert r.status_code == 200
    pz = r.json()["pieza"]
    # (3/11) `pieza` son los campos del modelo Pieza (api/pieza.py): las claves cortas guardadas (fmt, busq…) vuelven como campos
    assert pz["borrador_id"] == "b" and pz["canal"] == "wordpress" and pz["formato"] == "cuadrado" and pz["logo"] == "Blanco" and pz["imagen_busqueda"] == "mar" and pz["fecha"] == "2026-11-01"
    # una pieza sin dict pieza (p. ej. rechazada): se arma con los campos de la fila y la fecha programada
    base["filas"]["a"]["estado"] = "rechazada"
    pz = logueado.get("/publicaciones/a").json()["pieza"]
    assert pz["titulo"] == "A" and pz["imagen_url"] == "https://wp/a.jpg" and pz["fecha"] == "2026-10-21" and pz["hora"] == "09:00"
    assert logueado.get("/publicaciones/zzz").status_code == 404
    # lizzie no es aprobadora: no ve los borradores ni las rechazadas de franco (franco sí vería las de ella)
    assert lizzie.get("/publicaciones/a").status_code == 403 and lizzie.get("/publicaciones/b").status_code == 403
    # (27/11) pero sí lo que ya se mandó, se aprobó o salió: solo lectura
    base["filas"]["a"]["estado"] = "publicada"
    r = lizzie.get("/publicaciones/a")
    assert r.status_code == 200 and r.json()["permiso"] == "ver" and r.json()["propia"] is False


def test_del_equipo_lista_lo_mandado_aprobado_y_publicado(lizzie, base, monkeypatch):
    """(27/11, Franco) «Del equipo» muestra las piezas de los demás que ya se mandaron a aprobar, están aprobadas o publicadas,
    además de las compartidas; sin retomar, eliminar ni compartir."""
    visto = {}
    monkeypatch.setattr(db, "listar_del_equipo", lambda u, limite=80: visto.update(usuario=u) or [dict(FILAS[0])])
    d = lizzie.get("/publicaciones?equipo=1").json()
    assert visto["usuario"] == "lizzie" and [p["id"] for p in d["piezas"]] == ["a"] and d["solapas"]["Todas"] == ["a"]
    p = d["piezas"][0]
    assert p["usuario"] == "franco" and p["propio"] is False and p["retomable"] is False and p["eliminable"] is False and p["puede_compartir"] is False
    assert db.VISIBLES_EQUIPO == ("a_aprobar", "pendiente", "procesando", "publicada")


def test_eliminar(logueado, base, monkeypatch):
    monkeypatch.setattr(db, "eliminar_publicacion", lambda pid, u: pid == "b" and u == "franco")
    assert logueado.delete("/publicaciones/b").json() == {"ok": True}
    assert logueado.delete("/publicaciones/a").status_code == 409


# ---------------- Aprobación ----------------
def test_aprobacion_flujo(logueado, lizzie, base, monkeypatch):
    pend = {"id": "p9", "creado": "2026-10-22T10:00:00", "usuario": "lizzie", "canal": "instagram", "modo": "real", "titulo": "P", "texto": "t", "imagen_url": "https://wp/p.jpg",
            "fecha_programada": "2026-11-05T10:30:00-03:00", "estado": "a_aprobar", "resultado": {"propuesta_por": "lizzie", "texto_imagen": "frase", "formato": "vertical"}}
    base["filas"]["p9"] = dict(pend)
    monkeypatch.setattr(db, "listar_a_aprobar", lambda limite=50: [dict(pend)])
    d = logueado.get("/aprobacion/para-aprobar").json()
    assert d["modos"]["instagram"] == "real" and d["piezas"][0]["fecha_sugerida"] == "2026-11-05" and d["piezas"][0]["hora_sugerida"] == "10:30"
    # Supabase devuelve la fecha en UTC: la sugerencia va en hora Argentina
    monkeypatch.setattr(db, "listar_a_aprobar", lambda limite=50: [dict(pend, fecha_programada="2027-03-20T12:00:00+00:00")])
    assert logueado.get("/aprobacion/para-aprobar").json()["piezas"][0]["hora_sugerida"] == "09:00"
    monkeypatch.setattr(db, "listar_a_aprobar", lambda limite=50: [dict(pend)])
    assert d["piezas"][0]["texto_imagen"] == "frase" and d["piezas"][0]["propuesta_por"] == "lizzie"
    assert lizzie.get("/aprobacion/para-aprobar").status_code == 403
    hecho = {}
    monkeypatch.setattr(db, "aprobar_publicacion", lambda pid, u, fecha, modo, res=None: hecho.update(pid=pid, u=u, fecha=fecha, modo=modo, res=res))
    r = logueado.post("/aprobacion/p9/aprobar", json={"fecha": "2026-11-06", "hora": "8:05"})
    assert r.status_code == 200 and hecho == {"pid": "p9", "u": "franco", "fecha": "2026-11-06T08:05:00-03:00", "modo": "real", "res": pend["resultado"]}
    assert "2026-11-06 08:05" in r.json()["mensaje"]
    # rechazar con nota
    monkeypatch.setattr(db, "rechazar_publicacion", lambda pid, u, nota, res=None: hecho.update(rech=(pid, u, nota)))
    assert logueado.post("/aprobacion/p9/rechazar", json={"nota": " muy largo "}).json()["estado"] == "rechazada" and hecho["rech"] == ("p9", "franco", "muy largo")
    # ya no está pendiente
    base["filas"]["p9"]["estado"] = "rechazada"
    assert logueado.post("/aprobacion/p9/aprobar", json={}).status_code == 409
    assert logueado.post("/aprobacion/p9/rechazar", json={"nota": ""}).status_code == 409
    # newsletter: aprobar = lista
    base["filas"]["n1"] = {"id": "n1", "usuario": "lizzie", "canal": "newsletter", "estado": "a_aprobar", "resultado": {"propuesta_por": "lizzie"}}
    monkeypatch.setattr(db, "actualizar_publicacion", lambda pid, campos: hecho.update(nl=(pid, campos)))
    r = logueado.post("/aprobacion/n1/aprobar", json={})
    assert r.json()["estado"] == "lista" and hecho["nl"][1]["estado"] == "lista" and hecho["nl"][1]["resultado"]["aprobada_por"] == "franco"


def test_cola_registro_papelera(logueado, lizzie, base, monkeypatch):
    base["filas"]["q1"] = {"id": "q1", "usuario": "lizzie", "canal": "facebook", "estado": "pendiente", "resultado": {}}
    monkeypatch.setattr(db, "listar_pendientes", lambda vencidas=False, limite=50: [dict(base["filas"]["q1"], fecha_programada="2026-11-01T09:00:00-03:00")])
    assert logueado.get("/aprobacion/cola").json()[0]["canal_texto"] == "Facebook"
    cancel, avisados = [], []
    base["filas"]["q1"]["resultado"] = {"pieza": {"canal": "facebook", "texto": "x"}, "imagenes": ["https://wp/c1.jpg", "https://wp/c2.jpg"]}
    monkeypatch.setattr(db, "cancelar_publicacion", lambda pid, u, resultado=None: cancel.append((pid, u, resultado)))
    monkeypatch.setattr("avisos.pieza_cancelada", lambda d, p, por, sincrono=False: avisados.append((p["id"], por)))
    assert logueado.post("/aprobacion/q1/cancelar").json()["estado"] == "cancelada"
    # (18/11) la cancelación conserva el formulario y las fotos (para retomarla) y avisa a quien la hizo
    assert cancel == [("q1", "franco", base["filas"]["q1"]["resultado"])] and avisados == [("q1", "franco")]
    base["filas"]["q1"]["estado"] = "cancelada"
    assert logueado.post("/aprobacion/q1/cancelar").status_code == 409
    monkeypatch.setattr(db, "listar_registro", lambda limite=60: [dict(f) for f in FILAS])
    ids = [p["id"] for p in logueado.get("/aprobacion/registro").json()]
    assert ids == ["a", "c", "d"]                      # sin borradores ni subidas (NO_SON_PIEZAS)
    monkeypatch.setattr(db, "listar_papelera", lambda limite=200: [{"id": "c1", "usuario": "lizzie", "titulo": "T", "actualizado": "x", "borrada": "y"}])
    d = logueado.get("/aprobacion/papelera").json()
    assert d["dias"] == db.PAPELERA_DIAS and d["conversaciones"][0]["id"] == "c1"
    rest = []
    monkeypatch.setattr(db, "restaurar_conversacion", lambda cid: rest.append(cid))
    assert logueado.post("/aprobacion/papelera/c1/restaurar").json() == {"ok": True} and rest == ["c1"]
    for ruta in ("/aprobacion/cola", "/aprobacion/registro", "/aprobacion/papelera"):
        assert lizzie.get(ruta).status_code == 403


def test_retirar_desde_mis_publicaciones(logueado, lizzie, base, monkeypatch):
    """(2/12, Julián) POST /publicaciones/{pid}/retirar: la dueña o un aprobador bajan una pieza que espera aprobación o que ya está
    aprobada y en cola. Queda cancelada (editable y eliminable, en Rechazadas); si la retira otra persona se avisa a la dueña;
    una que ya está saliendo (procesando) no se retira."""
    cancel, avisados = [], []
    def _cancelar(pid, u, resultado=None):
        cancel.append((pid, u))
        base["filas"][pid].update(estado="cancelada", resultado=dict(resultado or {}, cancelada_por=u))
    monkeypatch.setattr(db, "cancelar_publicacion", _cancelar)
    monkeypatch.setattr("avisos.pieza_cancelada", lambda d, p, por, sincrono=False: avisados.append((p["id"], por)))
    base["filas"]["r1"] = {"id": "r1", "usuario": "lizzie", "canal": "instagram", "estado": "a_aprobar", "resultado": {"pieza": {"texto": "x"}, "propuesta_por": "lizzie"}}
    base["filas"]["r2"] = {"id": "r2", "usuario": "lizzie", "canal": "instagram", "estado": "pendiente", "fecha_programada": "2026-12-05T09:00:00-03:00", "resultado": {"pieza": {"texto": "y"}}}
    base["filas"]["r3"] = {"id": "r3", "usuario": "lizzie", "canal": "instagram", "estado": "procesando", "resultado": {}}
    base["filas"]["r4"] = {"id": "r4", "usuario": "franco", "canal": "facebook", "estado": "pendiente", "resultado": {}}
    # la bandera en la pieza: solo a_aprobar y pendiente
    una = lizzie.get("/publicaciones/r1").json()
    assert una["retirable"] is True and una["retomable"] is False and una["eliminable"] is False
    assert lizzie.get("/publicaciones/r2").json()["retirable"] is True
    assert lizzie.get("/publicaciones/r3").json()["retirable"] is False
    # la dueña retira la que espera aprobación: cancelada, sin aviso (se la bajó ella misma), y ya se puede editar o eliminar
    r = lizzie.post("/publicaciones/r1/retirar")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["estado"] == "cancelada" and d["retomable"] and d["corregible"] and d["eliminable"] and d["retirable"] is False and d["cancelada_por"] == "lizzie"
    assert d["propia"] is True and d["resultado"]["pieza"] == {"texto": "x"}      # conserva el formulario para retomarla
    assert cancel == [("r1", "lizzie")] and avisados == []
    # un aprobador retira la aprobada de otra persona: aviso a la dueña, como en «Cancelar» de la cola
    r = logueado.post("/publicaciones/r2/retirar")
    assert r.status_code == 200 and r.json()["estado"] == "cancelada" and r.json()["propia"] is False
    assert cancel[-1] == ("r2", "franco") and avisados == [("r2", "franco")]
    # ya está saliendo: no
    r = lizzie.post("/publicaciones/r3/retirar")
    assert r.status_code == 409 and "ya está saliendo" in r.json()["detail"]
    # ya retirada: 409; de otra persona sin ser aprobador: 403
    assert lizzie.post("/publicaciones/r1/retirar").status_code == 409
    assert lizzie.post("/publicaciones/r4/retirar").status_code == 403
    assert lizzie.get("/publicaciones/r4").json()["retirable"] is False       # la ve (VISIBLES_EQUIPO) pero no la retira
    assert len(cancel) == 2
    # el aprobador que mira la pieza de otra persona la ve retirable; cualquiera que no es dueña ni aprueba, no
    base["filas"]["r5"] = {"id": "r5", "usuario": "lizzie", "canal": "instagram", "estado": "pendiente", "resultado": {}, "compartido": True}
    assert logueado.get("/publicaciones/r5").json()["retirable"] is True
    monkeypatch.setattr("api.proyectos.permiso_por_proyectos", lambda *a, **k: "ver")
    base["filas"]["r6"] = {"id": "r6", "usuario": "franco", "canal": "instagram", "estado": "pendiente", "resultado": {}}
    assert lizzie.get("/publicaciones/r6").json()["retirable"] is False


def test_sin_sesion(cliente):
    assert cliente.get("/publicar/opciones").status_code == 401
    assert cliente.post("/publicar/enviar", json={"canal": "instagram", "texto": "x"}).status_code == 401
    assert cliente.get("/aprobacion/para-aprobar").status_code == 401
    assert cliente.delete("/publicaciones/a").status_code == 401


def test_cancelar_conserva_resultado_en_db(monkeypatch):
    """(18/11) db.cancelar_publicacion mezcla cancelada_por con el resultado que había (antes lo pisaba y la pieza no se podía retomar)."""
    import db.publicaciones as pub
    visto = {}
    monkeypatch.setattr(pub._db, "actualizar_publicacion", lambda pid, campos: visto.update(pid=pid, **campos))
    pub.cancelar_publicacion("q1", "franco", {"pieza": {"texto": "x"}, "imagenes": ["a"]})
    assert visto["estado"] == "cancelada" and visto["resultado"]["pieza"] == {"texto": "x"} and visto["resultado"]["imagenes"] == ["a"]
    assert visto["resultado"]["cancelada_por"] == "franco" and visto["resultado"]["cancelada_en"]


def test_prueba_reemplazada_por_la_pieza_real(lizzie, base, monkeypatch):
    """(18/11, Franco) «Ver cómo quedaría» deja una `prueba`; al mandar a aprobación la misma pieza (mismo canal, mismas fotos
    originales y misma frase), la prueba queda marcada reemplazada_por y no aparece más en Mis publicaciones."""
    import db.publicaciones as pub
    monkeypatch.setattr(db, "proponer_publicacion", lambda *a, **k: "real1")
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", lambda *a, **k: {"ok": True, "modo": "borrador", "url": "https://wp/comp.jpg", "id": 1})
    import datetime
    hoy = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    pruebas = [{"id": "t1", "creado": hoy, "canal": "instagram", "resultado": {"pieza": {"url": "https://wp/f.jpg", "imagenes": None, "texto_imagen": "La gratitud"}}},
               {"id": "t2", "creado": hoy, "canal": "instagram", "resultado": {"pieza": {"url": "https://wp/otra.jpg", "imagenes": None, "texto_imagen": "La gratitud"}}},
               {"id": "t3", "creado": hoy, "canal": "instagram", "resultado": {"pieza": {"url": "https://wp/f.jpg", "imagenes": None, "texto_imagen": "Otra frase"}}}]
    consultas, marcadas = [], []
    monkeypatch.setattr(pub._db, "_req", lambda m, q="", body=None, tabla="": consultas.append(q) or pruebas)
    monkeypatch.setattr(pub._db, "actualizar_publicacion", lambda pid, campos: marcadas.append((pid, campos["resultado"]["reemplazada_por"])))
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "Hola", "imagen_url": "https://wp/f.jpg", "texto_imagen": "La gratitud", "logo": "Amarillo"})
    assert r.status_code == 200 and r.json()["id"] == "real1"
    assert marcadas == [("t1", "real1")]            # solo la del mismo diseño; otra foto u otra frase siguen como pruebas
    q = next(c for c in consultas if "estado=eq.prueba" in c)
    assert "usuario=eq.lizzie" in q and "canal=eq.instagram" in q
    # un carrusel: mismas fotos originales (pieza.imagenes), aunque resultado.imagenes sean las compuestas
    marcadas.clear()
    pruebas[:] = [{"id": "t4", "creado": hoy, "canal": "instagram", "resultado": {"imagenes": ["https://wp/comp1.jpg", "https://wp/comp2.jpg"],
                                                                                 "pieza": {"url": "https://wp/1.jpg", "imagenes": ["https://wp/1.jpg", "https://wp/2.jpg"], "texto_imagen": "F"}}}]
    r = lizzie.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "Hola", "imagenes": ["https://wp/1.jpg", "https://wp/2.jpg"], "texto_imagen": "F"})
    assert r.status_code == 200, r.text
    assert marcadas == [("t4", "real1")]
    # Mis publicaciones no lista las reemplazadas (ni en Todas ni en Pruebas); las pruebas sin pieza real siguen
    filas = [dict(f) for f in FILAS] + [{"id": "t1", "creado": hoy, "usuario": "franco", "canal": "instagram", "modo": "simulado", "titulo": "", "texto": "x",
                                         "imagen_url": None, "estado": "prueba", "fecha_programada": None, "resultado": {"reemplazada_por": "real1"}},
                                        {"id": "t9", "creado": hoy, "usuario": "franco", "canal": "instagram", "modo": "simulado", "titulo": "", "texto": "x",
                                         "imagen_url": None, "estado": "prueba", "fecha_programada": None, "resultado": {}}]
    monkeypatch.setattr(db, "listar_mias", lambda u: filas)
    d = lizzie.get("/publicaciones").json()
    ids = [p["id"] for p in d["piezas"]]
    assert "t1" not in ids and "t9" in ids and d["solapas"]["Pruebas"] == ["t9"] and "t1" not in d["solapas"]["Todas"]


# ---------------- (15/12, Beto) encuadre, acercamiento, velo automático, escala y aviso ----------------
def test_componer_encuadre_velo_y_aviso(logueado, base, monkeypatch):
    visto = []

    def _falsa(foto, texto, **k):
        visto.append(k)
        datos = JPG + texto.encode("utf-8")
        if k.get("detalle"):
            return datos, {"aviso": "Esta foto es clara: le puse más velo para que la frase se lea (velo 60 %).", "contraste": 4.6, "velo": 0.6, "velo_subido": True, "sombra": False}
        return datos
    monkeypatch.setattr(imagen, "componer_imagen", _falsa)
    pr._CACHE_COMPUESTAS.clear()
    r = logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "Hola", "encuadre": "arriba izquierda", "acercamiento": 1.8, "velo_auto": False})
    assert r.status_code == 200 and r.content == JPG + b"Hola"
    from urllib.parse import unquote
    assert unquote(r.headers["x-aviso"]).startswith("Esta foto es clara") and r.headers["access-control-expose-headers"] == "X-Aviso"
    assert visto[-1]["encuadre"] == "arriba izquierda" and visto[-1]["acercamiento"] == 1.8 and visto[-1]["velo_auto"] is False and visto[-1]["escala"] == 1
    # un encuadre desconocido cae al centro; el acercamiento se acota a [1, 3]; velo_auto sin mandar = prendido
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "Hola", "encuadre": "esquina", "acercamiento": 9})
    assert visto[-1]["encuadre"] == "centro" and visto[-1]["acercamiento"] == 3.0 and visto[-1]["velo_auto"] is True
    # escala 2: se compone a 2160 y no entra en la caché (se vuelve a pedir y se vuelve a componer)
    n = len(visto)
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "Hola", "escala": 2})
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "Hola", "escala": 2})
    assert len(visto) == n + 2 and visto[-1]["escala"] == 2
    # la misma composición a escala 1 sí sale de la caché
    logueado.post("/publicar/componer", json={"imagen_url": "https://wp/f.jpg", "texto_imagen": "Hola", "encuadre": "esquina", "acercamiento": 9})
    assert len(visto) == n + 2
    # el aviso del velo llega a «Enviar a aprobación» (avisos) y el encuadre queda guardado en la pieza
    guardado = {}
    monkeypatch.setattr(db, "proponer_publicacion", lambda usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None: guardado.update(extra=extra) or "p1")
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", lambda cfg, datos, nombre, **k: {"ok": True, "url": "https://wp/c.jpg", "modo": "borrador"})
    monkeypatch.setattr(db, "marcar_prueba_reemplazada", lambda *a, **k: None)
    import avisos as _avisos
    monkeypatch.setattr(_avisos, "pieza_a_aprobar", lambda *a, **k: None)
    r = logueado.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "Hola", "imagen_url": "https://wp/f.jpg", "texto_imagen": "Hola",
                                                   "encuadre": "abajo derecha", "acercamiento": 2, "velo_auto": True})
    assert r.status_code == 200, r.text
    assert any("le puse más velo" in a for a in r.json()["avisos"])
    assert guardado["extra"]["pieza"]["encuadre"] == "abajo derecha" and guardado["extra"]["pieza"]["acercamiento"] == 2.0 and guardado["extra"]["pieza"]["velo_auto"] is True

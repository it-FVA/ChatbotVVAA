"""Pruebas de las plantillas de campaña (14/12): api/plantillas.py, api/plantillas_rutas.py y lo que publicar_rutas hace con
plantilla_id. Sin Supabase: db._req es un PostgREST de juguete en memoria (eq, in, is.null/true/false, select, order)."""
import uuid
from urllib.parse import unquote

import pytest

import db
import imagen
import publicar
import api.chat_rutas as cr
import api.publicar_rutas as pr
import api.plantillas as pl

JPG = b"\xff\xd8\xff\xe0" + b"0" * 64 + b"\xff\xd9"
TABLAS = ("plantillas", "publicaciones", "proyectos", "proyecto_items", "compartidos", "usuarios")


class FakePostgrest:
    def __init__(self):
        self.t = {k: [] for k in TABLAS}

    def agregar(self, tabla, **fila):
        fila.setdefault("id", str(uuid.uuid4()))
        fila.setdefault("creado", "2026-12-14T10:00:00+00:00")
        if tabla == "usuarios":
            fila.setdefault("activo", True)
        self.t[tabla].append(fila)
        return fila

    @staticmethod
    def _cumple(fila, k, v):
        x = fila.get(k)
        if v.startswith("eq."):
            return str(x) == v[3:]
        if v.startswith("in.("):
            return str(x) in v[4:-1].split(",")
        if v == "is.null":
            return x is None
        if v == "is.true":
            return x is True
        if v == "is.false":
            return x is False
        raise AssertionError(f"filtro no soportado: {k}={v}")

    def __call__(self, method, params="", body=None, tabla="conversaciones", prefer=None, timeout=30):
        qs = params[1:] if params.startswith("?") else params
        filtros, select, order = [], None, None
        for parte in (qs.split("&") if qs else []):
            k, _, v = parte.partition("=")
            v = unquote(v)
            if k == "select":
                select = [c.strip() for c in v.split(",")]
            elif k == "order":
                order = v
            elif k in ("limit",):
                pass
            else:
                filtros.append((k, v))
        filas = [f for f in self.t[tabla] if all(self._cumple(f, k, v) for k, v in filtros)]
        if method == "GET":
            if order:
                col, _, sentido = order.partition(".")
                filas = sorted(filas, key=lambda f: str(f.get(col) or ""), reverse=(sentido == "desc"))
            return [({c: f.get(c) for c in select} if select else dict(f)) for f in filas]
        if method == "POST":
            return [self.agregar(tabla, **dict(body))]
        if method == "PATCH":
            for f in filas:
                f.update(body)
            return [dict(f) for f in filas]
        if method == "DELETE":
            self.t[tabla] = [f for f in self.t[tabla] if f not in filas]
            return [dict(f) for f in filas]
        raise AssertionError(method)


TABLA_PROPIA = True
CAMPANA = "2417b4df-b51b-4c93-aee3-33ca4d16efb1"
OTRA = "11111111-2222-3333-4444-555555555555"
PIEZA_PATO = {"ali": "centro", "fmt": "vertical", "pos": "centro", "url": "https://wp/manos.jpg", "busq": "", "hora": None, "logo": "Sin logo",
              "peso": "normal", "tipo": "Raleway (Fundación)", "vfmt": None, "canal": "instagram", "fecha": None, "firma": "— Br. David",
              "plogo": "abajo derecha", "texto": "Lo común se hace con las manos.", "origen": "web", "titulo": "Lo común", "usar_comp": True,
              "video_url": None, "texto_imagen": "Lo común", "video_formato": None}


@pytest.fixture
def base(monkeypatch):
    fake = FakePostgrest()
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(db, "_req", fake)
    monkeypatch.setattr(cr, "modos", lambda: {"wordpress": "borrador", "instagram": "real", "facebook": "real", "youtube": "privado"})
    monkeypatch.setenv("PUBLICAR_WORDPRESS", "borrador")
    monkeypatch.setenv("PUBLICAR_INSTAGRAM", "real")
    monkeypatch.setattr(imagen, "componer_imagen", lambda foto, texto, **k: JPG + f"{texto}|{k.get('tipografia')}|{k.get('formato')}|{k.get('logo')}".encode())
    monkeypatch.setattr(publicar, "subir_imagen_wordpress", lambda cfg, datos, nombre, **k: {"ok": True, "modo": "borrador", "url": "https://wp/compuesta-nueva.jpg", "id": 9})
    pr._CACHE_COMPUESTAS.clear()
    from api import cuentas
    h = {u: cuentas.hashear(f"clave-{u}") for u in ("franco", "lizzie", "pato")}
    fake.agregar("usuarios", usuario="franco", nombre="Franco", email="franco@viviragradecidos.org", rol="admin", clave_hash=h["franco"])
    fake.agregar("usuarios", usuario="lizzie", nombre="Lizzie", email="lizzie@viviragradecidos.org", rol="creador", clave_hash=h["lizzie"])
    fake.agregar("usuarios", usuario="pato", nombre="Pato", email="pato@viviragradecidos.org", rol="creador", clave_hash=h["pato"])
    fake.agregar("proyectos", id=CAMPANA, nombre="Lo común nos convoca", dueno="julian", padre_id=None, actualizado="2026-12-14T10:00:00+00:00")
    fake.agregar("proyectos", id=OTRA, nombre="Otra campaña", dueno="franco", padre_id=None, actualizado="2026-12-14T10:00:00+00:00")
    fake.agregar("publicaciones", id="p1", usuario="pato", canal="instagram", estado="borrador", modo="borrador", titulo="Lo común",
                 texto="Lo común se hace con las manos.", imagen_url="https://wp/manos.jpg", fecha_programada=None, compartido=False,
                 resultado={"pieza": dict(PIEZA_PATO), "guardado_en": "2026-12-10T10:00:00+00:00"})
    fake.agregar("proyecto_items", proyecto_id=CAMPANA, tipo="pieza", item_id="p1", agregado_por="pato", agregado="2026-12-10T10:00:00+00:00")
    return fake


@pytest.fixture
def logueado(base, cliente):
    r = cliente.post("/login", json={"usuario": "franco", "clave": "clave-franco"})
    assert r.status_code == 200, r.text
    return cliente


def _como(cliente, usuario):
    r = cliente.post("/login", json={"usuario": usuario, "clave": f"clave-{usuario}"})
    assert r.status_code == 200, r.text
    return cliente


PARAMETROS = {"formato": {"instagram": "vertical", "facebook": "cuadrado"}, "tipografia": "Lora", "peso": "negrita", "tamano": "grande",
              "color": "negro", "posicion": "abajo", "alineacion": "izquierda", "logo": "Blanco", "posicion_logo": "arriba derecha",
              "firma": "— Fundación", "usar_compuesta": True, "subtitulo": ""}


def _crear(cliente, **extra):
    datos = dict(dict(nombre="Lo común nos convoca", descripcion="provisoria", proyecto_id=CAMPANA, parametros=PARAMETROS), **extra)
    r = cliente.post("/plantillas", json=datos)
    assert r.status_code == 200, r.text
    return r.json()


# ---------------- Modelo: validación y CRUD ----------------
def test_validar_parametros_y_variables():
    out = pl.validar_parametros(dict(PARAMETROS, basura="x", tamano=None))
    assert "basura" not in out and "tamano" not in out and out["formato"] == {"instagram": "vertical", "facebook": "cuadrado"}
    assert pl.validar_parametros({"formato": "vertical"})["formato"] == {"instagram": "vertical", "facebook": "vertical"}
    with pytest.raises(Exception) as e:
        pl.validar_parametros({"tipografia": "Comic Sans"})
    assert e.value.status_code == 400 and "tipografia" in e.value.detail
    with pytest.raises(Exception) as e:
        pl.validar_parametros({"formato": {"instagram": "historia"}})
    assert e.value.status_code == 400
    assert pl.validar_variables(["foto", "FOTO", "fecha"]) == ["foto", "fecha"]
    with pytest.raises(Exception):
        pl.validar_variables(["color"])
    assert pl.validar_canales(["Instagram", "facebook", "instagram"]) == ["instagram", "facebook"]
    with pytest.raises(Exception):
        pl.validar_canales(["wordpress"])
    with pytest.raises(Exception):
        pl.validar_canales([])


def test_crear_listar_editar_desactivar(logueado, base):
    p = _crear(logueado, por_defecto=True)
    assert p["nombre"] == "Lo común nos convoca" and p["proyecto_id"] == CAMPANA and p["proyecto_nombre"] == "Lo común nos convoca"
    assert p["canales"] == ["instagram", "facebook"] and p["variables"] == list(pl.VARIABLES_DEFECTO) and p["por_defecto"] is True and p["activa"] is True
    assert p["parametros"]["tipografia"] == "Lora" and p["creado_por"] == "franco" and p["canales_texto"] == ["Instagram", "Facebook"]
    # una creadora la ve en la lista (la necesita en Diseñar) pero no la crea ni la edita
    _como(logueado, "lizzie")
    lista = logueado.get("/plantillas").json()
    assert [x["id"] for x in lista["plantillas"]] == [p["id"]] and "foto" in lista["variables"]
    assert logueado.post("/plantillas", json={"nombre": "x", "parametros": {}}).status_code == 403
    assert logueado.patch(f"/plantillas/{p['id']}", json={"nombre": "y"}).status_code == 403
    assert logueado.delete(f"/plantillas/{p['id']}").status_code == 403
    assert logueado.get("/plantillas/proyectos").status_code == 403
    _como(logueado, "franco")
    assert [x["id"] for x in logueado.get("/plantillas/proyectos").json()["proyectos"]] == [CAMPANA, OTRA]
    # una segunda por defecto en la misma campaña desmarca a la primera
    q = _crear(logueado, nombre="Segunda", por_defecto=True)
    assert q["por_defecto"] is True
    assert logueado.get(f"/plantillas/{p['id']}").json()["por_defecto"] is False
    # editar: valores, variables, campaña; un valor inválido es 400
    r = logueado.patch(f"/plantillas/{q['id']}", json={"parametros": dict(PARAMETROS, color="blanco"), "variables": ["foto", "firma"], "descripcion": " lista "})
    assert r.status_code == 200 and r.json()["parametros"]["color"] == "blanco" and r.json()["variables"] == ["foto", "firma"] and r.json()["descripcion"] == "lista"
    assert logueado.patch(f"/plantillas/{q['id']}", json={"parametros": {"peso": "pesadísimo"}}).status_code == 400
    assert logueado.patch(f"/plantillas/{q['id']}", json={"proyecto_id": "no-existe"}).status_code == 404
    r = logueado.patch(f"/plantillas/{q['id']}", json={"proyecto_id": OTRA})      # cambia de campaña: deja de ser la de la anterior
    assert r.json()["proyecto_id"] == OTRA and r.json()["por_defecto"] is False
    assert logueado.patch(f"/plantillas/{q['id']}", json={"proyecto_id": "", "por_defecto": True}).status_code == 400   # general no puede ser por defecto
    # desactivar: no se borra, sale de la lista normal y sigue en todas=1
    assert logueado.delete(f"/plantillas/{p['id']}").json() == {"ok": True, "id": p["id"], "activa": False}
    assert [x["id"] for x in logueado.get("/plantillas").json()["plantillas"]] == [q["id"]]
    todas = logueado.get("/plantillas?todas=1").json()["plantillas"]
    assert {x["id"]: x["activa"] for x in todas} == {p["id"]: False, q["id"]: True}
    assert logueado.get("/plantillas/nope").status_code == 404
    assert logueado.get("/plantillas/variables").json()["opciones"]["formato"] == ["cuadrado", "vertical", "retrato"]
    assert logueado.post("/plantillas", json={"nombre": " ", "parametros": {}}).status_code == 400
    assert logueado.post("/plantillas", json={"nombre": "x", "parametros": {}, "canales": ["youtube"]}).status_code == 400


def test_sin_sesion(cliente):
    assert cliente.get("/plantillas").status_code == 401
    assert cliente.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": "x"}).status_code == 401


# ---------------- Desde una pieza ----------------
def test_guardar_como_plantilla_desde_pieza(logueado, base):
    r = logueado.post("/plantillas/desde-pieza/p1", json={"nombre": "De la pieza de Pato"})
    assert r.status_code == 200, r.text
    p = r.json()
    par = p["parametros"]
    assert par["formato"] == {"instagram": "vertical", "facebook": "cuadrado"} and par["tipografia"] == "Raleway (Fundación)" and par["logo"] == "Sin logo"
    assert par["firma"] == "— Br. David" and par["usar_compuesta"] is True and par["posicion"] == "centro" and par["color"] == "blanco" and par["tamano"] == "automático"
    assert p["proyecto_id"] == CAMPANA and p["desde_pieza"] == "p1" and p["variables"] == list(pl.VARIABLES_DEFECTO)
    # una creadora no puede; una pieza de video tampoco
    _como(logueado, "lizzie")
    assert logueado.post("/plantillas/desde-pieza/p1", json={"nombre": "x"}).status_code == 403
    _como(logueado, "franco")
    base.agregar("publicaciones", id="v1", usuario="pato", canal="instagram", estado="borrador", resultado={"pieza": dict(PIEZA_PATO, video_url="https://wp/c.mp4", url="")})
    assert logueado.post("/plantillas/desde-pieza/v1", json={"nombre": "x"}).status_code == 400
    assert logueado.post("/plantillas/desde-pieza/nope", json={"nombre": "x"}).status_code == 404


# ---------------- Aplicar a una pieza ----------------
def test_aplicar_a_borrador_conserva_foto_texto_y_fecha(logueado, base):
    p = _crear(logueado)
    fila = next(f for f in base.t["publicaciones"] if f["id"] == "p1")
    fila["resultado"]["pieza"].update(fecha="2026-12-20", hora="10:30")
    fila["fecha_programada"] = "2026-12-20T13:30:00+00:00"
    r = logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]})
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["plantilla_id"] == p["id"] and j["recompuesta"] is False and "aplicada" in j["mensaje"]
    g = fila["resultado"]["pieza"]
    # lo fijo viene de la plantilla
    assert g["tipo"] == "Lora" and g["peso"] == "negrita" and g["tamano"] == "grande" and g["color"] == "negro" and g["pos"] == "abajo"
    assert g["ali"] == "izquierda" and g["logo"] == "Blanco" and g["plogo"] == "arriba derecha" and g["firma"] == "— Fundación" and g["fmt"] == "vertical"
    assert g["subtitulo"] is None and g["plantilla_id"] == p["id"]
    # lo variable se conserva
    assert g["url"] == "https://wp/manos.jpg" and g["texto"] == "Lo común se hace con las manos." and g["texto_imagen"] == "Lo común"
    assert g["titulo"] == "Lo común" and g["fecha"] == "2026-12-20" and g["hora"] == "10:30"
    assert fila["resultado"]["plantilla_id"] == p["id"] and fila["resultado"]["plantilla_aplicada_por"] == "franco" and fila["imagen_url"] == "https://wp/manos.jpg"
    assert fila["resultado"]["editada_por"] == "franco"           # la pieza sigue siendo de Pato; queda quién la tocó
    assert j["pieza"]["plantilla_id"] == p["id"] and j["pieza"]["pieza"]["tipografia"] == "Lora"
    # GET la devuelve con plantilla_id
    assert logueado.get("/publicaciones/p1").json()["plantilla_id"] == p["id"]


def test_aplicar_respeta_variables_y_canal(logueado, base):
    p = _crear(logueado, variables=["foto", "texto", "frase", "bajada", "firma", "fecha", "canal"], canales=["facebook"])
    # canal distinto: 400 y nada cambia
    r = logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]})
    assert r.status_code == 400 and "Facebook" in r.json()["detail"]
    fila = next(f for f in base.t["publicaciones"] if f["id"] == "p1")
    assert fila["resultado"]["pieza"]["tipo"] == "Raleway (Fundación)"
    logueado.patch(f"/plantillas/{p['id']}", json={"canales": ["instagram", "facebook"]})
    fila["resultado"]["pieza"]["subtitulo"] = "Una bajada"
    r = logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]})
    assert r.status_code == 200, r.text
    g = fila["resultado"]["pieza"]
    assert g["firma"] == "— Br. David" and g["subtitulo"] == "Una bajada" and g["tipo"] == "Lora"     # firma y bajada son variables: quedan
    # sin «frase» entre las variables, la frase sobre la foto se saca
    q = _crear(logueado, nombre="Solo logo", variables=["foto", "texto", "fecha", "canal"])
    logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": q["id"]})
    g = fila["resultado"]["pieza"]
    assert g["texto_imagen"] == "" and g["plantilla_id"] == q["id"]


def test_aplicar_permisos_y_estados(logueado, base):
    p = _crear(logueado)
    # otra creadora, sin permiso sobre la pieza de Pato: 403; la dueña sí
    _como(logueado, "lizzie")
    assert logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]}).status_code == 403
    _como(logueado, "pato")
    assert logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]}).status_code == 200
    # plantilla desactivada: 409; inexistente: 404
    _como(logueado, "franco")
    logueado.delete(f"/plantillas/{p['id']}")
    assert logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]}).status_code == 409
    assert logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": "nope"}).status_code == 404
    # una publicada ya no se toca
    q = _crear(logueado, nombre="Otra")
    fila = next(f for f in base.t["publicaciones"] if f["id"] == "p1")
    fila["estado"] = "publicada"
    r = logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": q["id"]})
    assert r.status_code == 409 and "publicada" in r.json()["detail"]
    # una de video tampoco
    base.agregar("publicaciones", id="v1", usuario="franco", canal="instagram", estado="borrador", resultado={"pieza": dict(PIEZA_PATO, video_url="https://wp/c.mp4", url="")})
    assert logueado.post("/publicaciones/v1/aplicar-plantilla", json={"plantilla_id": q["id"]}).status_code == 400
    assert logueado.post("/publicaciones/nope/aplicar-plantilla", json={"plantilla_id": q["id"]}).status_code == 404


def test_aplicar_a_una_a_aprobar_recompone_y_sube(logueado, base, monkeypatch):
    p = _crear(logueado)
    fila = next(f for f in base.t["publicaciones"] if f["id"] == "p1")
    fila["estado"] = "a_aprobar"
    fila["imagen_url"] = "https://wp/compuesta-vieja.jpg"       # la cola publica esto: hay que rehacerla
    fila["resultado"].update(texto_imagen="Lo común", formato="vertical")
    compuestas = []
    monkeypatch.setattr(imagen, "componer_imagen", lambda foto, texto, **k: compuestas.append((foto, texto, k)) or JPG)
    r = logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]})
    assert r.status_code == 200, r.text
    assert r.json()["recompuesta"] is True and "volvió a componer" in r.json()["mensaje"]
    assert compuestas and compuestas[0][0] == "https://wp/manos.jpg" and compuestas[0][1] == "Lo común"
    k = compuestas[0][2]
    assert k["tipografia"] == "Lora" and k["peso"] == "negrita" and k["logo"] == "Blanco" and k["formato"] == "vertical" and k["firma"] == "— Fundación"
    assert fila["imagen_url"] == "https://wp/compuesta-nueva.jpg" and fila["resultado"]["formato"] == "vertical" and fila["resultado"]["plantilla_id"] == p["id"]


# ---------------- Diseñar con plantilla elegida: la API vuelve a aplicar los valores fijos ----------------
def test_borrador_y_a_aprobar_con_plantilla_id(logueado, base, monkeypatch):
    p = _crear(logueado)
    r = logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "x", "imagen_url": "https://wp/f.jpg", "texto_imagen": "Frase",
                                                  "tipografia": "Raleway (Fundación)", "peso": "fina", "logo": "Sin logo", "plantilla_id": p["id"]})
    assert r.status_code == 200, r.text
    fila = next(f for f in base.t["publicaciones"] if f["id"] == r.json()["id"])
    g = fila["resultado"]["pieza"]
    assert g["tipo"] == "Lora" and g["peso"] == "negrita" and g["logo"] == "Blanco" and g["plantilla_id"] == p["id"] and g["texto_imagen"] == "Frase"
    assert fila["resultado"]["plantilla_id"] == p["id"]
    # a aprobación: la compuesta sale con la plantilla y resultado.plantilla_id queda
    compuestas = []
    monkeypatch.setattr(imagen, "componer_imagen", lambda foto, texto, **k: compuestas.append(k) or JPG)
    propuesto = {}
    monkeypatch.setattr(db, "proponer_publicacion", lambda usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None, por=None: propuesto.update(extra=extra, imagen_url=imagen_url) or "n1")
    monkeypatch.setattr(db, "marcar_prueba_reemplazada", lambda *a, **k: None)
    r = logueado.post("/publicar/a-aprobar", json={"canal": "instagram", "texto": "x", "imagen_url": "https://wp/f.jpg", "texto_imagen": "Frase",
                                                   "tipografia": "Raleway (Fundación)", "plantilla_id": p["id"]})
    assert r.status_code == 200, r.text
    assert compuestas[0]["tipografia"] == "Lora" and compuestas[0]["logo"] == "Blanco"
    assert propuesto["extra"]["plantilla_id"] == p["id"] and propuesto["extra"]["pieza"]["plantilla_id"] == p["id"] and propuesto["imagen_url"] == "https://wp/compuesta-nueva.jpg"
    # «Ver cómo quedaría» también
    r = logueado.post("/publicar/enviar", json={"canal": "instagram", "texto": "x", "imagen_url": "https://wp/f.jpg", "texto_imagen": "Frase", "modo": "simulado", "plantilla_id": p["id"]})
    assert r.status_code == 200, r.text
    assert compuestas[-1]["tipografia"] == "Lora"
    # plantilla de otro canal: 400; desactivada: 400
    q = _crear(logueado, nombre="Solo FB", canales=["facebook"])
    assert logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "x", "plantilla_id": q["id"]}).status_code == 400
    logueado.delete(f"/plantillas/{p['id']}")
    r = logueado.post("/publicar/borrador", json={"canal": "instagram", "texto": "x", "plantilla_id": p["id"]})
    assert r.status_code == 400 and "desactivada" in r.json()["detail"]


def test_plantilla_sugerida_por_la_campana(logueado, base):
    """Una pieza en una campaña con plantilla por defecto: GET /publicaciones/{id} la propone; con plantilla ya puesta, no."""
    assert logueado.get("/publicaciones/p1").json()["plantilla_sugerida"] is None
    p = _crear(logueado, por_defecto=True)
    s = logueado.get("/publicaciones/p1").json()["plantilla_sugerida"]
    assert s == {"id": p["id"], "nombre": "Lo común nos convoca"}
    _crear(logueado, nombre="Solo FB", canales=["facebook"], por_defecto=True)     # la por defecto ahora no es del canal de la pieza
    assert logueado.get("/publicaciones/p1").json()["plantilla_sugerida"] is None
    logueado.patch(f"/plantillas/{p['id']}", json={"por_defecto": True})
    logueado.post("/publicaciones/p1/aplicar-plantilla", json={"plantilla_id": p["id"]})
    assert logueado.get("/publicaciones/p1").json()["plantilla_sugerida"] is None

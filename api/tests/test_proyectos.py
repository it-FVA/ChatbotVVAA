"""Pruebas de api/proyectos.py (22/10) sin Supabase: db._req reemplazado por un PostgREST de juguete en memoria que entiende
los filtros que usa el módulo (eq, in, is.null, select, order). Así se prueba la lógica real de permisos y de «un ítem
vive en un solo proyecto», no solo las rutas."""
import re, uuid
from urllib.parse import unquote

import pytest

import db
import api.proyectos as pr


class FakePostgrest:
    def __init__(self):
        self.t = {k: [] for k in ("proyectos", "proyecto_items", "compartidos", "conversaciones", "clips", "publicaciones", "usuarios")}
        self.llamadas = []

    def agregar(self, tabla, **fila):
        fila.setdefault("id", str(uuid.uuid4()))
        fila.setdefault("creado", "2026-10-22T10:00:00+00:00")
        if tabla in ("proyectos", "conversaciones"):
            fila.setdefault("actualizado", fila["creado"])
        if tabla == "proyecto_items":
            fila.setdefault("agregado", fila["creado"])
        if tabla == "usuarios":
            fila.setdefault("activo", True)
        self.t[tabla].append(fila)
        return fila

    def _filtros(self, params):
        qs = params[1:] if params.startswith("?") else params
        filtros, select, order = [], None, None
        for parte in qs.split("&") if qs else []:
            if not parte:
                continue
            k, _, v = parte.partition("=")
            v = unquote(v)
            if k == "select":
                select = [c.strip() for c in v.split(",")]
            elif k == "order":
                order = v
            elif k == "limit":
                pass
            else:
                filtros.append((k, v))
        return filtros, select, order

    def _cumple(self, fila, k, v):
        x = fila.get(k)
        if v.startswith("eq."):
            return str(x) == v[3:]
        if v.startswith("in.("):
            return str(x) in v[4:-1].split(",")
        if v == "is.null":
            return x is None
        raise AssertionError(f"filtro no soportado en el fake: {k}={v}")

    def __call__(self, method, params="", body=None, tabla="conversaciones"):
        self.llamadas.append((method, tabla, params))
        filtros, select, order = self._filtros(params)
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
            if tabla == "proyectos":      # on delete cascade
                ids = {f["id"] for f in filas}
                self.t["proyecto_items"] = [i for i in self.t["proyecto_items"] if i["proyecto_id"] not in ids]
                for p in list(self.t["proyectos"]):
                    if p.get("padre_id") in ids:
                        self("DELETE", f"?id=eq.{p['id']}", tabla="proyectos")
            return [dict(f) for f in filas]
        raise AssertionError(method)


TABLA_PROPIA = True   # los usuarios viven en su FakePostgrest (fixture `base`), no en la tabla simulada del conftest


@pytest.fixture
def base(monkeypatch):
    fake = FakePostgrest()
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(db, "_req", fake)
    from api import cuentas
    h = {u: cuentas.hashear(f"clave-{u}") for u in ("franco", "lizzie")}      # el login mira la tabla primero (hash bcrypt)
    fake.agregar("usuarios", usuario="franco", nombre="Franco", email="franco@viviragradecidos.org", rol="admin", clave_hash=h["franco"])
    fake.agregar("usuarios", usuario="lizzie", nombre="Lizzie", email="lizzie@viviragradecidos.org", rol="creador", clave_hash=h["lizzie"])
    fake.agregar("usuarios", usuario="julian", nombre="Julián", email="julian@viviragradecidos.org", rol="creador")
    fake.agregar("usuarios", usuario="dormido", nombre="Baja", email="x@x.org", rol="creador", activo=False)
    fake.agregar("conversaciones", id="c1", usuario="franco", titulo="Gratitud", mensajes=[{"role": "user", "content": "hola"}], borrada=None)
    fake.agregar("conversaciones", id="c2", usuario="lizzie", titulo="De Lizzie", mensajes=[], borrada=None)
    fake.agregar("clips", id="k1", video_id="abc123def", titulo="Clip", formato="vertical", estado="listo", url="https://x/clip.mp4", pedido_por="franco")
    fake.agregar("publicaciones", id="p1", usuario="franco", canal="instagram", estado="borrador", titulo="", texto="Un texto " * 20, imagen_url="https://x/foto.jpg")
    return fake


@pytest.fixture
def logueado(base, cliente):
    """Como el del conftest, pero después de armar `base`: los usuarios están en su base simulada."""
    r = cliente.post("/login", json={"usuario": "franco", "clave": "clave-franco"})
    assert r.status_code == 200, r.text
    return cliente


def _como(cliente, usuario):
    """`logueado` y `cliente` son el MISMO TestClient (misma cookie): acá se cambia de persona."""
    r = cliente.post("/login", json={"usuario": usuario, "clave": f"clave-{usuario}"})
    assert r.status_code == 200, r.text
    return cliente


def _lizzie(cliente):
    return _como(cliente, "lizzie")


# ---------------- CRUD de proyectos y subcarpetas ----------------
def test_crear_listar_editar_borrar(logueado, base):
    r = logueado.post("/proyectos", json={"nombre": "  Campaña   gratitud ", "emoji": "🙏"})
    assert r.status_code == 200, r.text
    p = r.json()
    assert p["nombre"] == "Campaña gratitud" and p["permiso"] == "dueño" and p["padre_id"] is None and p["emoji"] == "🙏"
    sub = logueado.post("/proyectos", json={"nombre": "Octubre", "padre_id": p["id"]}).json()
    assert sub["padre_id"] == p["id"]
    lista = logueado.get("/proyectos").json()
    assert [x["nombre"] for x in lista["proyectos"]] == ["Campaña gratitud", "Octubre"]
    # renombrar y mover: la raíz no puede ir adentro de su hija
    assert logueado.patch(f"/proyectos/{sub['id']}", json={"nombre": "Noviembre"}).json()["nombre"] == "Noviembre"
    assert logueado.patch(f"/proyectos/{p['id']}", json={"padre_id": sub["id"]}).status_code == 400
    assert logueado.patch(f"/proyectos/{p['id']}", json={"padre_id": p["id"]}).status_code == 400
    assert logueado.patch(f"/proyectos/{sub['id']}", json={"padre_id": ""}).json()["padre_id"] is None
    assert logueado.post("/proyectos", json={"nombre": "   "}).status_code == 400
    # ver: migas y subcarpetas
    logueado.patch(f"/proyectos/{sub['id']}", json={"padre_id": p["id"]})
    v = logueado.get(f"/proyectos/{sub['id']}").json()
    assert [m["nombre"] for m in v["migas"]] == ["Campaña gratitud", "Noviembre"] and v["permiso"] == "dueño"
    v = logueado.get(f"/proyectos/{p['id']}").json()
    assert [s["nombre"] for s in v["subcarpetas"]] == ["Noviembre"]
    # borrar la raíz se lleva la subcarpeta
    assert logueado.delete(f"/proyectos/{p['id']}").json()["ok"]
    assert logueado.get(f"/proyectos/{sub['id']}").status_code == 404
    assert logueado.get("/proyectos").json()["proyectos"] == []


def test_profundidad_maxima(logueado, base):
    padre = None
    for i in range(pr.PROFUNDIDAD_MAX):
        r = logueado.post("/proyectos", json={"nombre": f"n{i}", "padre_id": padre})
        assert r.status_code == 200, r.text
        padre = r.json()["id"]
    assert logueado.post("/proyectos", json={"nombre": "demasiado", "padre_id": padre}).status_code == 400


# ---------------- Ítems ----------------
def test_items_resumen_y_un_solo_proyecto(logueado, base):
    a = logueado.post("/proyectos", json={"nombre": "A"}).json()
    b = logueado.post("/proyectos", json={"nombre": "B"}).json()
    r = logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "conversacion", "item_id": "c1"})
    assert r.status_code == 200, r.text
    it = r.json()["item"]
    assert it["titulo"] == "Gratitud" and it["tipo"] == "conversacion" and it["propio"] and not r.json()["ya"]
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "conversacion", "item_id": "c1"}).json()["ya"]
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "recorte", "item_id": "k1"})
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "p1"})
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "imagen", "item_id": "https://x/compuesta.jpg", "datos": {"titulo": "Frase con logo"}})
    v = logueado.get(f"/proyectos/{a['id']}").json()
    por = {i["tipo"]: i for i in v["items"]}
    assert por["recorte"]["miniatura"].endswith("abc123def/hqdefault.jpg") and por["recorte"]["estado"] == "listo"
    assert por["pieza"]["miniatura"] == "https://x/foto.jpg" and por["pieza"]["titulo"].endswith("…") and por["pieza"]["canal"] == "instagram"
    assert por["imagen"]["titulo"] == "Frase con logo" and por["imagen"]["url"] == "https://x/compuesta.jpg"
    assert len(v["items"]) == 4
    # ubicaciones en la lista
    lista = logueado.get("/proyectos").json()
    assert lista["ubicaciones"]["conversacion"]["c1"] == a["id"] and lista["proyectos"][0]["n_items"] == 4
    # la misma conversación a B: se va de A
    logueado.post(f"/proyectos/{b['id']}/items", json={"tipo": "conversacion", "item_id": "c1"})
    assert {i["tipo"] for i in logueado.get(f"/proyectos/{a['id']}").json()["items"]} == {"recorte", "pieza", "imagen"}
    assert logueado.get("/proyectos").json()["ubicaciones"]["conversacion"]["c1"] == b["id"]
    # mover el recorte a B y quitar la pieza
    rec = por["recorte"]
    r = logueado.post(f"/proyectos/{a['id']}/items/{rec['id']}/mover", json={"proyecto_id": b["id"]})
    assert r.status_code == 200 and r.json()["item"]["proyecto_id"] == b["id"]
    assert logueado.delete(f"/proyectos/{a['id']}/items/{por['pieza']['id']}").json()["ok"]
    assert {i["tipo"] for i in logueado.get(f"/proyectos/{a['id']}").json()["items"]} == {"imagen"}
    assert logueado.delete(f"/proyectos/{a['id']}/items/{por['pieza']['id']}").status_code == 404
    # validaciones
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "conversacion", "item_id": "c2"}).status_code == 404   # de Lizzie, no compartida
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "recorte", "item_id": "zzz"}).status_code == 404
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "otro", "item_id": "x"}).status_code == 400
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "imagen", "item_id": "no-es-url"}).status_code == 400
    # quitar del proyecto no borra el original
    assert base.t["clips"][0]["id"] == "k1" and len(base.t["publicaciones"]) == 1


def test_item_borrado_sigue_listado(logueado, base):
    a = logueado.post("/proyectos", json={"nombre": "A"}).json()
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "recorte", "item_id": "k1"})
    base.t["clips"] = []
    v = logueado.get(f"/proyectos/{a['id']}").json()
    assert v["items"][0]["estado"] == "no_existe" and not v["items"][0]["existe"]


# ---------------- Compartir ----------------
def test_compartir_proyecto_ver_y_editar(logueado, base, cliente):
    a = logueado.post("/proyectos", json={"nombre": "Compartida"}).json()
    sub = logueado.post("/proyectos", json={"nombre": "Sub", "padre_id": a["id"]}).json()
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "conversacion", "item_id": "c1"})
    assert logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "nadie", "permiso": "ver"}).status_code == 404
    assert logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "franco"}).status_code == 400
    r = logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "Lizzie", "permiso": "ver"})
    assert r.status_code == 200 and r.json() == {"ok": True, "usuario": "lizzie", "permiso": "ver", "nuevo": True}
    con = logueado.get(f"/compartidos/proyecto/{a['id']}").json()
    assert con["dueno"] and con["con"][0]["usuario"] == "lizzie" and con["con"][0]["nombre"] == "Lizzie"
    assert logueado.get("/proyectos").json()["proyectos"][0]["compartido_con_n"] == 1

    # Lizzie lo ve (con la subcarpeta, permiso heredado) pero no lo cambia
    _lizzie(cliente)
    lista = cliente.get("/proyectos").json()["proyectos"]
    assert {(p["nombre"], p["permiso"], p.get("raiz_compartida")) for p in lista} == {("Compartida", "ver", True), ("Sub", "ver", False)}
    assert lista[0]["compartido_por"] == "franco"
    v = cliente.get(f"/proyectos/{a['id']}").json()
    assert v["permiso"] == "ver" and v["items"][0]["titulo"] == "Gratitud" and not v["items"][0]["propio"] and v["compartido_con"] == []
    assert cliente.patch(f"/proyectos/{a['id']}", json={"nombre": "x"}).status_code == 403
    assert cliente.post(f"/proyectos/{sub['id']}/items", json={"tipo": "conversacion", "item_id": "c2"}).status_code == 403
    assert cliente.delete(f"/proyectos/{a['id']}").status_code == 403
    assert cliente.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "julian"}).status_code == 403
    conmigo = cliente.get("/compartidos-conmigo").json()
    assert [p["nombre"] for p in conmigo["proyectos"]] == ["Compartida"] and conmigo["proyectos"][0]["n_items"] == 1
    # la conversación de adentro se abre en el chat en modo lectura
    c = cliente.get("/conversaciones/c1").json()
    assert c["compartida"] == {"por": "franco", "permiso": "ver"}
    assert cliente.post("/conversaciones/c1/mensajes", json={"texto": "hola"}).status_code == 404

    # Franco sube el permiso a editar: Lizzie agrega a la subcarpeta y renombra; sigue sin poder borrar ni compartir
    _como(logueado, "franco")
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "editar"})
    assert len(base.t["compartidos"]) == 1
    _lizzie(cliente)
    assert cliente.post(f"/proyectos/{sub['id']}/items", json={"tipo": "conversacion", "item_id": "c2"}).status_code == 200
    assert cliente.patch(f"/proyectos/{sub['id']}", json={"nombre": "Sub de Lizzie"}).json()["nombre"] == "Sub de Lizzie"
    assert cliente.patch(f"/proyectos/{sub['id']}", json={"padre_id": ""}).status_code == 403
    assert cliente.delete(f"/proyectos/{a['id']}").status_code == 403
    assert cliente.get("/conversaciones/c1").json()["compartida"]["permiso"] == "editar"
    # ahora Franco ve la conversación de Lizzie por el proyecto
    _como(logueado, "franco")
    assert logueado.get("/conversaciones/c2").json()["compartida"] == {"por": "lizzie", "permiso": "editar"}

    # descompartir: Lizzie se saca sola; después ya no ve nada
    _lizzie(cliente)
    assert cliente.delete(f"/compartidos/proyecto/{a['id']}/julian").status_code == 403
    assert cliente.delete(f"/compartidos/proyecto/{a['id']}/lizzie").json()["ok"]
    assert cliente.get(f"/proyectos/{a['id']}").status_code == 404
    assert cliente.get("/compartidos-conmigo").json()["proyectos"] == []


def test_compartir_conversacion_suelta(logueado, base, cliente):
    assert logueado.put("/compartidos/conversacion/c2", json={"usuario": "julian"}).status_code == 404   # no es de Franco
    r = logueado.put("/compartidos/conversacion/c1", json={"usuario": "julian", "permiso": "ver"})
    assert r.status_code == 200
    cliente.post("/login", json={"usuario": "lizzie", "clave": "clave-lizzie"})
    assert cliente.get("/conversaciones/c1").status_code == 404      # con Lizzie no
    base.agregar("usuarios", usuario="julian2")
    base.t["compartidos"][0]["con_usuario"] = "lizzie"               # (simulamos que era con Lizzie)
    c = cliente.get("/conversaciones/c1").json()
    assert c["compartida"] == {"por": "franco", "permiso": "ver"} and c["titulo"] == "Gratitud"
    conmigo = cliente.get("/compartidos-conmigo").json()
    assert conmigo["conversaciones"][0]["id"] == "c1" and conmigo["conversaciones"][0]["compartido_por"] == "franco"
    # la puede guardar en una carpeta suya (la ve), pero no renombrarla (chat_rutas sigue exigiendo que sea propia)
    a = cliente.post("/proyectos", json={"nombre": "Mías"}).json()
    assert cliente.post(f"/proyectos/{a['id']}/items", json={"tipo": "conversacion", "item_id": "c1"}).status_code == 200
    assert cliente.patch("/conversaciones/c1", json={"titulo": "x"}).status_code == 404


def test_compartir_avisa_solo_al_compartir_nuevo(logueado, base, cliente, monkeypatch):
    """(3/12, Julián vía Franco) Al compartir una carpeta con alguien se le avisa por mail y Slack (avisos.carpeta_compartida)
    con el nombre de la carpeta, el permiso y quién la compartió; al cambiar el permiso de un compartido que ya existía, no."""
    import avisos
    avisados, original = [], avisos.carpeta_compartida
    monkeypatch.setattr(avisos, "carpeta_compartida", lambda *a, **k: avisados.append(a[1:]))
    a = logueado.post("/proyectos", json={"nombre": "Diciembre: Honrar"}).json()
    r = logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "Lizzie", "permiso": "ver"})
    assert r.status_code == 200 and r.json()["nuevo"]
    assert avisados == [("lizzie", "franco", "proyecto", "Diciembre: Honrar", a["id"], "ver")]
    # cambiar el permiso del mismo compartido no avisa de nuevo
    r = logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "editar"})
    assert r.status_code == 200 and not r.json()["nuevo"] and len(avisados) == 1
    # una conversación suelta: avisa con su título
    logueado.put("/compartidos/conversacion/c1", json={"usuario": "julian", "permiso": "editar"})
    assert avisados[-1] == ("julian", "franco", "conversacion", "Gratitud", "c1", "editar")
    # el aviso de verdad, con Slack configurado pero caído: el compartido igual queda guardado y la ruta contesta 200
    monkeypatch.setattr(avisos, "carpeta_compartida", original)
    monkeypatch.setenv("SLACK_WEBHOOK_URL", "https://hooks.slack.test/abc")
    def rompe(texto):
        raise RuntimeError("sin red")
    monkeypatch.setattr(avisos, "_slack", rompe)
    monkeypatch.setattr(avisos, "_en_hilo", lambda fn, *a: fn(*a))        # sincrónico para que el fallo pase dentro del pedido
    b = logueado.post("/proyectos", json={"nombre": "Enero"}).json()
    r = logueado.put(f"/compartidos/proyecto/{b['id']}", json={"usuario": "julian", "permiso": "ver"})
    assert r.status_code == 200 and r.json()["nuevo"]
    assert [c["con_usuario"] for c in base.t["compartidos"] if c["item_id"] == b["id"]] == ["julian"]


def test_buscar_usuarios(logueado, base):
    r = logueado.get("/usuarios/buscar?q=li")
    assert [u["usuario"] for u in r.json()] == ["julian", "lizzie"]     # «julian@…» y «Lizzie»; sin «dormido» (inactivo) ni franco
    assert [u["usuario"] for u in logueado.get("/usuarios/buscar?q=viviragradecidos").json()] == ["julian", "lizzie"]
    assert logueado.get("/usuarios/buscar?q=zzz").json() == []


def test_sin_supabase_y_sin_sesion(cliente, monkeypatch):
    """Sin Supabase para lo demás: solo la tabla de usuarios simulada (para poder iniciar sesión)."""
    from api import cuentas
    from tabla_usuarios import instalar_base
    instalar_base(monkeypatch, db, cuentas)
    logueado = cliente
    assert logueado.post("/login", json={"usuario": "franco", "clave": "clave-franco"}).status_code == 200
    assert logueado.get("/proyectos").json() == {"proyectos": [], "ubicaciones": {}}
    assert logueado.post("/proyectos", json={"nombre": "x"}).status_code == 503
    assert logueado.get("/compartidos-conmigo").json() == {"proyectos": [], "conversaciones": []}
    cliente.cookies.clear()
    assert cliente.get("/proyectos").status_code == 401
    assert cliente.get("/compartidos-conmigo").status_code == 401
    assert cliente.get("/usuarios/buscar").status_code == 401


def test_pieza_ajena_se_abre_por_proyecto_compartido(logueado, base, cliente):
    """(4/11, Franco) «cuando quiero abrir una pieza que me comparten no se abre»: GET /publicaciones/{id} deja verla en solo
    lectura a quien la tiene en un proyecto compartido (propia=false, sin Retomar ni Eliminar)."""
    _lizzie(cliente)
    assert cliente.get("/publicaciones/p1").status_code == 403          # de Franco, sin compartir: Lizzie no la ve
    _como(logueado, "franco")
    a = logueado.post("/proyectos", json={"nombre": "Campaña"}).json()
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "p1"}).status_code == 200
    mia = logueado.get("/publicaciones/p1").json()
    assert mia["propia"] is True and mia["retomable"] is True
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "ver"})
    _lizzie(cliente)
    r = cliente.get("/publicaciones/p1")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["propia"] is False and d["retomable"] is False and d["eliminable"] is False and d["pieza"]["texto"].startswith("Un texto")
    # si dejan de compartirle la carpeta, ya no la ve
    _como(logueado, "franco")
    logueado.delete(f"/compartidos/proyecto/{a['id']}/lizzie")
    _lizzie(cliente)
    assert cliente.get("/publicaciones/p1").status_code == 403


def test_pieza_ajena_compartida_con_el_equipo_entra_a_un_proyecto(logueado, base, cliente):
    """(4/11) Como los recortes: una pieza ajena que su dueña compartió con el equipo se puede guardar en un proyecto propio.
    (27/11) Un borrador ajeno no entra; lo que ya se mandó, se aprobó o salió entra sin compartir (db.VISIBLES_EQUIPO)."""
    base.agregar("publicaciones", id="p2", usuario="franco", canal="facebook", estado="borrador", titulo="De Franco", texto="x", compartido=False)
    _lizzie(cliente)
    a = cliente.post("/proyectos", json={"nombre": "Mías"}).json()
    assert cliente.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "p2"}).status_code == 403
    base.t["publicaciones"][-1]["compartido"] = True
    assert cliente.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "p2"}).status_code == 200
    assert cliente.get("/publicaciones/p2").json()["propia"] is False
    base.agregar("publicaciones", id="p3", usuario="franco", canal="facebook", estado="publicada", titulo="Salió", texto="x", compartido=False)
    assert cliente.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "p3"}).status_code == 200


def _sin_envio_real(monkeypatch):
    """Para «Enviar a aprobación» sin red: el canal acepta propuestas, no hay imagen compuesta y no se avisa a nadie."""
    import api.publicar_rutas as pub
    import avisos
    monkeypatch.setattr(pub.cr, "modos", lambda: {"facebook": "real"})
    monkeypatch.setattr(pub.cr, "_puede_proponer", lambda canal, r: True)
    monkeypatch.setattr(pub, "_compuesta_de", lambda p, canal, av: (None, None))
    avisados = []
    monkeypatch.setattr(avisos, "pieza_a_aprobar", lambda *a, **k: avisados.append(a[1]))
    monkeypatch.setattr(avisos, "pieza_resuelta", lambda *a, **k: None)
    return avisados


def test_pieza_ajena_se_edita_en_colaboracion(logueado, base, cliente, monkeypatch):
    """(4/11, Franco) «poder abrir una pieza que te comparten y seguir editándola de manera colaborativa no está funcionando,
    incluso aunque tengas permisos de edición». Con «editar» por la carpeta (o la de arriba) se guarda el mismo borrador, que
    sigue siendo de su dueña; al mandarlo a aprobación va a su nombre y la carpeta pasa a tener la pieza nueva. Con «ver», no."""
    _sin_envio_real(monkeypatch)
    _como(logueado, "franco")
    a = logueado.post("/proyectos", json={"nombre": "Campaña"}).json()
    sub = logueado.post("/proyectos", json={"nombre": "Noviembre", "padre_id": a["id"]}).json()
    assert logueado.post(f"/proyectos/{sub['id']}/items", json={"tipo": "pieza", "item_id": "p1"}).status_code == 200
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "ver"})
    guardar = {"canal": "instagram", "texto": "Cambiado por Lizzie", "borrador_id": "p1"}

    _lizzie(cliente)
    d = cliente.get("/publicaciones/p1").json()
    assert d["permiso"] == "ver" and d["retomable"] is False
    assert cliente.post("/publicar/borrador", json=guardar).status_code == 409      # con «ver» no lo cambia
    assert base.t["publicaciones"][0]["texto"].startswith("Un texto")

    _como(logueado, "franco")
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "editar"})
    _lizzie(cliente)
    d = cliente.get("/publicaciones/p1").json()           # heredado de la carpeta de arriba
    assert d["permiso"] == "editar" and d["retomable"] is True and d["eliminable"] is False and d["propia"] is False
    r = cliente.post("/publicar/borrador", json=guardar)
    assert r.status_code == 200 and r.json()["id"] == "p1", r.text
    fila = next(p for p in base.t["publicaciones"] if p["id"] == "p1")
    assert fila["usuario"] == "franco" and fila["texto"] == "Cambiado por Lizzie" and fila["resultado"]["editada_por"] == "lizzie"
    assert cliente.get("/publicaciones/p1").json()["editada_por"] == "lizzie"
    assert cliente.delete("/publicaciones/p1").status_code in (403, 404, 409)      # borrar sigue siendo de la dueña

    # mandarlo a aprobación: la misma fila (mismo id) pasa a a_aprobar, sigue siendo de Franco, la propuso Lizzie, y sigue en la subcarpeta
    r = cliente.post("/publicar/a-aprobar", json={"canal": "facebook", "texto": "Listo para aprobar", "borrador_id": "p1"})
    assert r.status_code == 200 and r.json()["id"] == "p1", r.text
    fila = next(p for p in base.t["publicaciones"] if p["id"] == "p1")
    assert fila["usuario"] == "franco" and fila["resultado"]["propuesta_por"] == "lizzie" and fila["estado"] == "a_aprobar"
    assert len(base.t["publicaciones"]) == 1
    items = [i for i in base.t["proyecto_items"] if i["tipo"] == "pieza"]
    assert [(i["proyecto_id"], i["item_id"]) for i in items] == [(sub["id"], "p1")]


def test_borrador_ajeno_sin_permiso_no_se_toca(logueado, base, cliente, monkeypatch):
    """Sin permiso de edición, mandar a aprobación con el id de un borrador ajeno crea una pieza propia y no borra el ajeno."""
    _sin_envio_real(monkeypatch)
    _lizzie(cliente)
    r = cliente.post("/publicar/a-aprobar", json={"canal": "facebook", "texto": "Mío", "borrador_id": "p1"})
    assert r.status_code == 200, r.text
    fila = next(p for p in base.t["publicaciones"] if p["id"] == r.json()["id"])
    assert fila["usuario"] == "lizzie"
    assert any(p["id"] == "p1" and p["usuario"] == "franco" for p in base.t["publicaciones"])


def test_recorte_ajeno_se_edita_por_proyecto(logueado, base, cliente):
    """(4/11) Un recorte en una carpeta compartida con «editar» abre el editor y acepta la edición; con «ver», no."""
    base.t["clips"][0].update(inicio_ms=0, fin_ms=30000)
    _como(logueado, "franco")
    a = logueado.post("/proyectos", json={"nombre": "Videos"}).json()
    assert logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "recorte", "item_id": "k1"}).status_code == 200
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "ver"})
    _lizzie(cliente)
    d = cliente.get("/recortes/k1").json()
    assert d["puede_editar"] is False and d["permiso"] == "ver"
    assert cliente.post("/recortes/k1/edicion", json={"inicio_ms": 0, "fin_ms": 5000}).status_code == 403
    _como(logueado, "franco")
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "editar"})
    _lizzie(cliente)
    d = cliente.get("/recortes/k1").json()
    assert d["puede_editar"] is True and d["permiso"] == "editar" and d["puede_borrar"] is False
    r = cliente.post("/recortes/k1/edicion", json={"inicio_ms": 0, "fin_ms": 5000})
    assert r.status_code == 200, r.text
    assert base.t["clips"][0]["estado"] == "pedido" and "lizzie" in base.t["clips"][0]["nota"]


def _rechazada(base):
    p1 = base.t["publicaciones"][0]
    p1.update(estado="rechazada", resultado={"rechazada_por": "julian", "rechazada_en": "2026-11-04T20:00:00+00:00",
                                             "nota": "se retorna para colaborar", "propuesta_por": "franco"})
    return p1


def test_rechazada_se_corrige_y_se_reenvia(logueado, base, cliente, monkeypatch):
    """(4/11, Franco) Una rechazada deja de ser final: se corrige en la misma fila (la dueña, un aprobador o quien tiene «editar» por
    una carpeta) y se reenvía a aprobación con el mismo id, sin perder el rechazo ni la carpeta. Con «ver», 409."""
    avisados = _sin_envio_real(monkeypatch)
    p1 = _rechazada(base)
    _como(logueado, "franco")
    d = logueado.get("/publicaciones/p1").json()
    assert d["retomable"] is True and d["corregible"] is True and d["pieza"]["borrador_id"] == "p1"
    a = logueado.post("/proyectos", json={"nombre": "De Julián"}).json()
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "p1"})
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "ver"})

    _lizzie(cliente)
    d = cliente.get("/publicaciones/p1").json()
    assert d["permiso"] == "ver" and d["retomable"] is False and d["nota"] == "se retorna para colaborar"
    assert cliente.post("/publicar/borrador", json={"canal": "facebook", "texto": "Corregido", "borrador_id": "p1"}).status_code == 409
    assert p1["estado"] == "rechazada"

    _como(logueado, "franco")
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "editar"})
    _lizzie(cliente)
    assert cliente.get("/publicaciones/p1").json()["retomable"] is True
    # guardar la corrección: misma fila, pasa a borrador, conserva el rechazo y anota quién corrigió
    r = cliente.post("/publicar/borrador", json={"canal": "facebook", "texto": "Corregido", "borrador_id": "p1"})
    assert r.status_code == 200 and r.json()["id"] == "p1", r.text
    assert p1["estado"] == "borrador" and p1["usuario"] == "franco" and p1["texto"] == "Corregido"
    res = p1["resultado"]
    assert res["rechazada_por"] == "julian" and res["nota"] == "se retorna para colaborar" and res["corregida_por"] == "lizzie"
    assert res["editada_por"] == "lizzie" and res["pieza"]["texto"] == "Corregido"
    # guardar otra vez no pierde el historial
    cliente.post("/publicar/borrador", json={"canal": "facebook", "texto": "Corregido 2", "borrador_id": "p1"})
    assert p1["resultado"]["rechazada_por"] == "julian"
    # reenviar: la misma fila vuelve a a_aprobar, con el aviso de siempre a los aprobadores
    r = cliente.post("/publicar/a-aprobar", json={"canal": "facebook", "texto": "Corregido final", "borrador_id": "p1"})
    assert r.status_code == 200 and r.json()["id"] == "p1", r.text
    assert p1["estado"] == "a_aprobar" and p1["usuario"] == "franco" and p1["texto"] == "Corregido final"
    res = p1["resultado"]
    assert res["propuesta_por"] == "lizzie" and res["rechazada_por"] == "julian" and res["corregida_por"] == "lizzie" and res["reenviada_en"]
    assert res["pieza"]["texto"] == "Corregido final" and avisados == ["p1"] and len(base.t["publicaciones"]) == 1
    assert [i["item_id"] for i in base.t["proyecto_items"] if i["tipo"] == "pieza"] == ["p1"]
    # si la vuelven a rechazar, el rechazo anterior queda en la lista
    _como(logueado, "franco")
    assert logueado.post("/aprobacion/p1/rechazar", json={"nota": "falta la firma"}).status_code == 200
    res = p1["resultado"]
    assert p1["estado"] == "rechazada" and res["nota"] == "falta la firma" and res["rechazada_por"] == "franco"
    assert res["rechazos"] == [{"por": "julian", "en": "2026-11-04T20:00:00+00:00", "nota": "se retorna para colaborar"}]


def test_rechazada_se_reenvia_directo_y_publicada_no_se_retoma(logueado, base, cliente, monkeypatch):
    """La dueña reenvía una rechazada sin guardar antes. Una publicada o cancelada sigue cerrada: solo «Usar como base»."""
    _sin_envio_real(monkeypatch)
    p1 = _rechazada(base)
    _como(logueado, "franco")
    r = logueado.post("/publicar/a-aprobar", json={"canal": "facebook", "texto": "Arreglado", "borrador_id": "p1"})
    assert r.status_code == 200 and r.json()["id"] == "p1" and p1["estado"] == "a_aprobar" and p1["resultado"]["nota"] == "se retorna para colaborar"
    for est in ("publicada", "a_aprobar", "pendiente"):
        p1["estado"] = est
        d = logueado.get("/publicaciones/p1").json()
        assert d["retomable"] is False and d["corregible"] is False, est
        assert logueado.post("/publicar/borrador", json={"canal": "facebook", "texto": "x", "borrador_id": "p1"}).status_code == 409, est
    # (18/11, Franco) una cancelada (aprobada y bajada de la cola) sí se retoma, como una rechazada: vuelve a borrador en la misma fila
    p1["estado"] = "cancelada"
    d = logueado.get("/publicaciones/p1").json()
    assert d["retomable"] is True and d["corregible"] is True
    assert logueado.post("/publicar/borrador", json={"canal": "facebook", "texto": "x", "borrador_id": "p1"}).status_code == 200
    assert p1["estado"] == "borrador"


def test_rechazada_vieja_no_compone_la_frase_dos_veces(logueado, base):
    """Una pieza mandada a aprobación antes del 4/11 no guardaba el formulario: su imagen ya trae la frase. Al corregirla,
    «Publicar así» arranca destildado para no ponerle la frase encima otra vez."""
    p1 = _rechazada(base)
    p1["resultado"]["texto_imagen"] = "La gratitud es la llave"
    _como(logueado, "franco")
    pz = logueado.get("/publicaciones/p1").json()["pieza"]
    assert pz["texto_imagen"] == "La gratitud es la llave" and pz["usar_compuesta"] is False
    p1["resultado"]["pieza"] = {"txt": "x", "url": "https://x/original.jpg"}     # una nueva sí guarda el formulario: se compone normal
    assert logueado.get("/publicaciones/p1").json()["pieza"]["usar_compuesta"] is True


def test_newsletter_ajeno_se_corrige_por_carpeta(logueado, base, cliente, monkeypatch):
    """(4/11, Franco) El newsletter con la misma lógica que las piezas: con «ver» 409; con «editar» por la carpeta se abre en su
    editor, se guarda en la misma fila (sigue siendo de la dueña) y una rechazada se corrige y vuelve a aprobación con el mismo id."""
    avisados = _sin_envio_real(monkeypatch)
    nl = base.agregar("publicaciones", id="n1", usuario="franco", canal="newsletter", modo="borrador", estado="rechazada", titulo="Octubre",
                      texto="<html>", resultado={"plantilla": "mensual", "datos": {"asunto": "Octubre"}, "propuesta_por": "franco",
                                                 "rechazada_por": "julian", "rechazada_en": "2026-11-04T20:00:00+00:00", "nota": "falta la agenda"})
    _como(logueado, "franco")
    d = logueado.get("/publicaciones/n1").json()
    assert d["retomable"] is True and d["corregible"] is True
    a = logueado.post("/proyectos", json={"nombre": "Newsletter"}).json()
    logueado.post(f"/proyectos/{a['id']}/items", json={"tipo": "pieza", "item_id": "n1"})
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "ver"})
    cuerpo = {"plantilla": "mensual", "datos": {"asunto": "Octubre corregido"}, "borrador_id": "n1"}

    _lizzie(cliente)
    assert cliente.get("/publicaciones/n1").json()["retomable"] is False
    assert cliente.get("/newsletter/borradores/n1").status_code == 409
    assert cliente.post("/newsletter/borrador", json=cuerpo).status_code == 409
    assert cliente.post("/newsletter/a-aprobar", json=cuerpo).status_code == 409
    assert nl["estado"] == "rechazada"

    _como(logueado, "franco")
    logueado.put(f"/compartidos/proyecto/{a['id']}", json={"usuario": "lizzie", "permiso": "editar"})
    _lizzie(cliente)
    r = cliente.get("/newsletter/borradores/n1")          # una propuesta vieja: plantilla y datos sueltos en resultado
    assert r.status_code == 200 and r.json()["duena"] == "franco" and r.json()["datos"]["asunto"] == "Octubre"
    assert r.json()["rechazo"] == {"por": "julian", "en": "2026-11-04T20:00:00+00:00", "nota": "falta la agenda"}
    r = cliente.post("/newsletter/borrador", json=cuerpo)
    assert r.status_code == 200 and r.json()["id"] == "n1" and "franco" in r.json()["mensaje"]
    res = nl["resultado"]
    assert nl["estado"] == "borrador" and nl["usuario"] == "franco" and res["corregida_por"] == "lizzie" and res["editada_por"] == "lizzie"
    assert res["nota"] == "falta la agenda" and res["pieza"]["datos"]["asunto"] == "Octubre corregido"
    r = cliente.post("/newsletter/a-aprobar", json=cuerpo)
    assert r.status_code == 200 and r.json()["id"] == "n1", r.text
    res = nl["resultado"]
    assert nl["estado"] == "a_aprobar" and nl["usuario"] == "franco" and res["propuesta_por"] == "lizzie" and res["rechazada_por"] == "julian"
    assert avisados == ["n1"] and [i["item_id"] for i in base.t["proyecto_items"] if i["tipo"] == "pieza"] == ["n1"]


def test_objetivo_y_fechas_de_la_campana(logueado, base):
    """(15/12, documento de Beto) La campaña como objeto: objetivo (la frase escrita antes de arrancar) e inicio/fin, al crear y al editar."""
    r = logueado.post("/proyectos", json={"nombre": "Gratitud en Acción", "objetivo": "  Que cada pieza invite a hacer algo concreto  ", "inicio": "2027-01-05", "fin": ""})
    assert r.status_code == 200, r.text
    p = r.json()
    assert p["objetivo"] == "Que cada pieza invite a hacer algo concreto" and p["inicio"] == "2027-01-05" and p["fin"] is None
    r = logueado.patch(f"/proyectos/{p['id']}", json={"fin": "2027-01-31"})
    assert r.status_code == 200 and r.json()["fin"] == "2027-01-31" and r.json()["objetivo"] == "Que cada pieza invite a hacer algo concreto"
    assert logueado.patch(f"/proyectos/{p['id']}", json={"fin": "2026-12-01"}).status_code == 400                 # termina antes de empezar
    assert logueado.patch(f"/proyectos/{p['id']}", json={"inicio": "ayer"}).status_code == 400
    assert logueado.post("/proyectos", json={"nombre": "x", "inicio": "2027-02-01", "fin": "2027-01-01"}).status_code == 400
    r = logueado.patch(f"/proyectos/{p['id']}", json={"objetivo": "", "inicio": ""})
    assert r.json()["objetivo"] is None and r.json()["inicio"] is None and r.json()["fin"] == "2027-01-31"
    listado = logueado.get("/proyectos").json()["proyectos"]
    assert next(x for x in listado if x["id"] == p["id"])["fin"] == "2027-01-31"
    assert logueado.get(f"/proyectos/{p['id']}").json()["proyecto"]["fin"] == "2027-01-31"

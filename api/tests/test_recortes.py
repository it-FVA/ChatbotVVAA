"""Pruebas de api/recortes.py sin Supabase ni WordPress: la tabla clips es una lista en memoria (monkeypatch de db.*)."""
import copy, io, os
import pytest

import db
import publicar
import api.recortes as rec
import recortar_clip as rc

SRT = "1\n00:00:00,500 --> 00:00:02,000\nLa gratitud es la llave\n\n2\n00:00:02,100 --> 00:00:04,000\nde la alegría\n"
URL = "https://viviragradecidos.org/wp-content/uploads/2026/10/clip-abc-10-40-vertical.mp4"

FILAS = [
    {"id": "c1", "creado": "2026-10-20T10:00:00", "video_id": "abc123def", "inicio_ms": 10000, "fin_ms": 40000, "formato": "vertical", "compartido": True,
     "titulo": "Charla sobre la gratitud", "pedido_por": "franco", "estado": "listo", "url": URL, "error": None,
     "procesado_en": None, "srt": SRT, "edicion": None, "nota": None, "estilo": None},
    {"id": "c2", "creado": "2026-10-20T11:00:00", "video_id": "abc123def", "inicio_ms": 10000, "fin_ms": 40000, "formato": "horizontal",
     "titulo": "Charla (horizontal)", "pedido_por": "lizzie", "estado": "listo", "url": URL.replace("-vertical", ""), "error": None,
     "procesado_en": None, "srt": None, "edicion": None, "nota": None, "estilo": None},
    {"id": "c3", "creado": "2026-10-20T12:00:00", "video_id": "xyz", "inicio_ms": 0, "fin_ms": 5000, "formato": "vertical",
     "titulo": "Fallido", "pedido_por": "lizzie", "estado": "error", "url": None, "error": "WordPress: 500",
     "procesado_en": None, "srt": None, "edicion": None, "nota": None, "estilo": None},
    {"id": "c4", "creado": "2026-10-20T13:00:00", "video_id": "abc123def", "inicio_ms": 50000, "fin_ms": 60000, "formato": "vertical",
     "titulo": "Del bot", "pedido_por": "bot", "estado": "pedido", "url": None, "error": None,
     "procesado_en": None, "srt": None, "edicion": None, "nota": None, "estilo": None},
]


@pytest.fixture
def tabla(monkeypatch):
    filas = copy.deepcopy(FILAS)
    cambios = []
    config = {}
    borrados_wp = []

    def _actualizar(cid, campos):
        cambios.append((cid, campos))
        for f in filas:
            if f["id"] == cid:
                f.update(campos)
        return [campos]

    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(db, "listar_clips", lambda limite=60: list(filas))
    monkeypatch.setattr(db, "obtener_clip", lambda cid: next((copy.deepcopy(f) for f in filas if f["id"] == cid), None))
    monkeypatch.setattr(db, "actualizar_clip", _actualizar)
    def _borrar(cid):
        filas[:] = [f for f in filas if f["id"] != cid]

    monkeypatch.setattr(db, "borrar_clip", _borrar)
    monkeypatch.setattr(db, "publicaciones_con_video", lambda url: [{"id": 7, "canal": "wordpress", "estado": "publicada"}] if url == URL else [])
    monkeypatch.setattr(db, "obtener_config", lambda clave, defecto=None: config.get(clave, defecto))
    monkeypatch.setattr(db, "guardar_config", lambda clave, valor, usuario=None: config.__setitem__(clave, valor))
    monkeypatch.setattr(publicar, "borrar_media_por_url", lambda cfg, url, quien="": (borrados_wp.append(url) or True, "Archivo borrado de WordPress."))
    return {"filas": filas, "cambios": cambios, "config": config, "borrados_wp": borrados_wp}


def _login(cliente, usuario, clave):
    r = cliente.post("/login", json={"usuario": usuario, "clave": clave})
    assert r.status_code == 200, r.text
    return cliente


# ---------------- Lista ----------------
def test_mis_recortes(cliente, tabla):
    _login(cliente, "lizzie", "clave-lizzie")
    r = cliente.get("/recortes")
    assert r.status_code == 200
    ids = [c["id"] for c in r.json()]
    assert ids == ["c2", "c3", "c4"]              # los míos y los del bot; nunca el de franco
    c2 = r.json()[0]
    assert c2["propio"] and c2["puede_editar"] and c2["puede_borrar"]
    assert c2["miniatura"].endswith("abc123def/hqdefault.jpg") and c2["duracion_ms"] == 30000
    assert c2["estado_texto"] == "listo"
    assert r.json()[1]["puede_editar"] is False     # con error no se edita
    assert cliente.get("/recortes?todos=1").status_code == 403


def test_equipo_y_todos(cliente, tabla):
    _login(cliente, "lizzie", "clave-lizzie")
    eq = cliente.get("/recortes?equipo=1").json()
    assert [c["id"] for c in eq] == ["c1"]           # solo los LISTOS de otras personas
    assert eq[0]["propio"] is False and eq[0]["puede_editar"] is False and eq[0]["puede_borrar"] is False
    _login(cliente, "franco", "clave-franco")
    todos = cliente.get("/recortes?todos=1").json()
    assert [c["id"] for c in todos] == ["c1", "c2", "c3", "c4"]
    assert todos[1]["puede_editar"] and todos[1]["puede_borrar"]     # el aprobador puede con los ajenos
    assert [c["id"] for c in cliente.get("/recortes?todos=1&buscar=fallido").json()] == ["c3"]


def test_regenerando(cliente, tabla):
    tabla["filas"][0].update(estado="pedido", edicion={"srt": SRT})
    _login(cliente, "franco", "clave-franco")
    c = cliente.get("/recortes").json()[0]
    assert c["regenerando"] is True and c["estado_texto"] == "regenerando con los cambios"


# ---------------- Opciones, estilo por defecto, detalle ----------------
def test_opciones(logueado, tabla):
    d = logueado.get("/recortes/opciones").json()
    assert d["tipografias"] == list(rc.FUENTES_CLIPS) and d["posiciones"] == ["abajo", "centro", "arriba"]
    assert d["colores"]["amarillo de la marca"] == "F4B43C"
    assert d["fondos"]["sombra oscura"] == {"tipo": "caja", "color": "000000", "alpha": "90"}
    assert d["estilo_defecto"] == rc.ESTILO_DEFECTO and d["estilo_equipo"] is None
    assert d["limites"] == {"min_ms": 2000, "max_ms": 180000, "min_pedazo_ms": 500, "portada_mb": 5}
    # (14/12) encuadre del vertical y tira de cuadros
    assert d["encuadres"] == {"completo": None, "izquierda": 0, "centro": 50, "derecha": 100}
    assert d["encuadre_defecto"] == {"modo": "completo", "x": 50} and d["cuadros_tira"] == 7


def test_estilo_defecto(cliente, tabla):
    _login(cliente, "lizzie", "clave-lizzie")
    assert cliente.get("/recortes/estilo-defecto").json() == {"estilo": rc.ESTILO_DEFECTO, "guardado": False}
    assert cliente.put("/recortes/estilo-defecto", json={"estilo": {"color": "crema"}}).status_code == 403
    _login(cliente, "franco", "clave-franco")
    r = cliente.put("/recortes/estilo-defecto", json={"estilo": {"color": "crema", "posicion": "centro", "tamano": "enorme"}})
    assert r.status_code == 200 and r.json()["estilo"]["color"] == "crema" and r.json()["estilo"]["tamano"] == "normal"
    assert tabla["config"]["clips_estilo"]["posicion"] == "centro"
    d = cliente.get("/recortes/estilo-defecto").json()
    assert d["guardado"] is True and d["estilo"]["color"] == "crema"
    assert cliente.get("/recortes/opciones").json()["estilo_equipo"]["color"] == "crema"


def test_detalle(logueado, tabla):
    r = logueado.get("/recortes/c1")
    assert r.status_code == 200
    c = r.json()
    assert len(c["lineas"]) == 2 and c["lineas"][0]["texto"] == "La gratitud es la llave" and c["lineas"][0]["inicio"] == "00:00:00,500"
    assert c["estilo_actual"] == rc.ESTILO_DEFECTO and c["estilo_propio"] is False and c["srt_corregido"] is False
    assert logueado.get("/recortes/nada").status_code == 404


# ---------------- Editar (regenerar) ----------------
def test_editar_validaciones(logueado, tabla):
    assert logueado.post("/recortes/c1/edicion", json={}).status_code == 400                       # nada cambió
    assert logueado.post("/recortes/c1/edicion", json={"fin_ms": 10000}).status_code == 400          # fin <= inicio
    assert logueado.post("/recortes/c1/edicion", json={"fin_ms": 11000}).status_code == 400          # 1 s
    assert logueado.post("/recortes/c1/edicion", json={"fin_ms": 200000}).status_code == 400         # > 3 min
    assert logueado.post("/recortes/c3/edicion", json={"fin_ms": 9000}).status_code == 409           # no está listo
    assert logueado.post("/recortes/c1/edicion", json={"segmentos": [[0, 1000]]}).status_code == 400  # fuera del tramo
    # (22/10) pedazos que se pisan, uno de menos de medio segundo, total de menos de 2 s
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[10000, 21000], [20000, 40000]]})
    assert r.status_code == 400 and "se pisan" in r.json()["detail"]
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[10000, 20000], [25000, 25300]]})
    assert r.status_code == 400 and "medio segundo" in r.json()["detail"]
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[10000, 10600], [20000, 20700]]})
    assert r.status_code == 400 and "menos de 2 segundos" in r.json()["detail"]
    assert logueado.post("/recortes/c1/edicion", json={"lineas": [{"inicio": "00:00:00,500", "fin": "00:00:02,000", "texto": "  "}]}).status_code == 400
    assert tabla["cambios"] == []


def test_editar_tramo_y_pausas(logueado, tabla):
    r = logueado.post("/recortes/c1/edicion", json={"inicio_ms": 12000, "fin_ms": 40000, "quitar_pausas": True})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["edicion"] == {"inicio_ms": 12000, "fin_ms": 40000, "quitar_pausas": True}
    assert d["partes"] == ["tramo 00:12–00:40", "sin pausas largas"]
    cid, campos = tabla["cambios"][0]
    assert cid == "c1" and campos["estado"] == "pedido" and campos["error"] is None
    assert campos["nota"].startswith("Cambios de franco el ") and "tramo 00:12–00:40" in campos["nota"]
    assert "se arman de nuevo" in d["avisos"][0]


def test_editar_subtitulos_y_estilo(logueado, tabla):
    lineas = [{"inicio": "00:00:00,500", "fin": "00:00:02,000", "texto": "La gratitud es la LLAVE"},
              {"inicio": "00:00:02,100", "fin": "00:00:04,000", "texto": ""}]      # la segunda se saca
    r = logueado.post("/recortes/c1/edicion", json={"lineas": lineas, "estilo": {"color": "amarillo de la marca", "negrita": True}})
    assert r.status_code == 200, r.text
    e = r.json()["edicion"]
    assert e["srt"] == "1\n00:00:00,500 --> 00:00:02,000\nLa gratitud es la LLAVE\n"
    assert e["estilo"]["color"] == "amarillo de la marca" and e["estilo"]["negrita"] is True and e["estilo"]["tipografia"] == "Raleway"
    assert "inicio_ms" not in e and r.json()["partes"] == ["subtítulos corregidos", "estilo"]
    # mismo estilo que el actual → no se guarda como cambio
    assert logueado.post("/recortes/c2/edicion", json={"estilo": rc.ESTILO_DEFECTO}).status_code == 400


def test_editar_segmentos(logueado, tabla):
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[10000, 20000], [25000, 40000], [8000, 9000]]})
    assert r.status_code == 200, r.text
    assert r.json()["edicion"] == {"segmentos": [[10000, 20000], [25000, 40000]]}     # el de 8-9 s cae fuera y se descarta
    assert r.json()["partes"] == ["2 pedazos conservados"]
    # segmentos que cubren todo = sin pedazos
    tabla["filas"][0].update(estado="listo", edicion={"segmentos": [[10000, 20000], [25000, 40000]]})
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[10000, 40000]]})
    assert r.status_code == 200 and r.json()["edicion"] == {} and r.json()["partes"] == ["sin pedazos sacados"]
    # partir sin sacar nada (dos pedazos contiguos, en orden) tampoco es un cambio
    tabla["filas"][0].update(estado="listo", edicion=None)
    assert logueado.post("/recortes/c1/edicion", json={"segmentos": [[10000, 20000], [20000, 40000]]}).status_code == 400


def test_editar_segmentos_reordenados(logueado, tabla):
    """(22/10) El orden de la lista es el orden de salida: se guarda tal cual y se avisa en las partes."""
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[30000, 40000], [10000, 15000], [20000, 25000]]})
    assert r.status_code == 200, r.text
    assert r.json()["edicion"] == {"segmentos": [[30000, 40000], [10000, 15000], [20000, 25000]]}
    assert r.json()["partes"] == ["3 pedazos conservados en otro orden"]
    assert "los pedazos" in r.json()["avisos"][0]    # vertical sin SRT corregido: se arman de nuevo, sin descartar nada
    # con pedazos contiguos pero en otro orden no se unen: [20-30] + [10-20] sale dado vuelta
    tabla["filas"][0].update(estado="listo", edicion=None)
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[20000, 30000], [10000, 20000]]})
    assert r.status_code == 200 and r.json()["edicion"]["segmentos"] == [[20000, 30000], [10000, 20000]]
    # en un horizontal no hay aviso de subtítulos
    r = logueado.post("/recortes/c2/edicion", json={"segmentos": [[30000, 40000], [10000, 15000]]})
    assert r.status_code == 200 and r.json()["avisos"] == []


def test_cambiar_pedazos_descarta_srt_corregido(logueado, tabla):
    """(22/10) Misma regla que al cambiar el tramo: los subtítulos corregidos eran de otra timeline."""
    tabla["filas"][0]["edicion"] = {"srt": SRT.replace("alegría", "ALEGRÍA")}
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[25000, 40000], [10000, 20000]]})
    assert r.status_code == 200, r.text
    assert "srt" not in r.json()["edicion"] and "subtítulos rearmados" in r.json()["partes"] and "los pedazos" in r.json()["avisos"][0]
    tabla["filas"][0].update(estado="listo", edicion={"srt": SRT.replace("alegría", "ALEGRÍA")})
    r = logueado.post("/recortes/c1/edicion", json={"segmentos": [[25000, 40000], [10000, 20000]], "descartar_srt": False})
    assert r.status_code == 200 and "ALEGRÍA" in r.json()["edicion"]["srt"] and "video anterior" in r.json()["avisos"][0]


def test_editar_tramo_descarta_srt_corregido(logueado, tabla):
    tabla["filas"][0]["edicion"] = {"srt": SRT.replace("alegría", "ALEGRÍA")}
    r = logueado.post("/recortes/c1/edicion", json={"inicio_ms": 11000})
    assert r.status_code == 200 and "srt" not in r.json()["edicion"] and "subtítulos rearmados" in r.json()["partes"]
    tabla["filas"][0].update(estado="listo", edicion={"srt": SRT.replace("alegría", "ALEGRÍA")})
    r = logueado.post("/recortes/c1/edicion", json={"inicio_ms": 11000, "descartar_srt": False})
    assert r.status_code == 200 and "ALEGRÍA" in r.json()["edicion"]["srt"] and "tramo anterior" in r.json()["avisos"][0]


def test_apagar_pausas_descarta_srt(logueado, tabla):
    tabla["filas"][0]["edicion"] = {"quitar_pausas": True, "sin_pausas": {"antes": 30, "despues": 25, "pausas": 3}, "srt": SRT}
    r = logueado.post("/recortes/c1/edicion", json={"quitar_pausas": False})
    assert r.status_code == 200
    assert r.json()["edicion"]["quitar_pausas"] is False and "srt" not in r.json()["edicion"] and "sin pausas" in r.json()["avisos"][0]


def test_editar_horizontal_ignora_subtitulos(logueado, tabla):
    r = logueado.post("/recortes/c2/edicion", json={"srt": "1\n00:00:00,000 --> 00:00:01,000\nhola\n", "fin_ms": 35000})
    assert r.status_code == 200 and r.json()["edicion"] == {"inicio_ms": 10000, "fin_ms": 35000}


def test_editar_ajeno(cliente, tabla):
    _login(cliente, "lizzie", "clave-lizzie")
    assert cliente.post("/recortes/c1/edicion", json={"fin_ms": 30000}).status_code == 403
    _login(cliente, "franco", "clave-franco")                                                   # aprobador: sí
    assert cliente.post("/recortes/c2/edicion", json={"fin_ms": 30000}).status_code == 200


# ---------------- Borrar, usos, reintentar ----------------
def test_borrar(cliente, tabla):
    _login(cliente, "lizzie", "clave-lizzie")
    assert cliente.get("/recortes/c1/usos").json()[0]["canal"] == "wordpress"
    assert cliente.get("/recortes/c3/usos").json() == []
    assert cliente.delete("/recortes/c1").status_code == 403                 # ajeno
    r = cliente.delete("/recortes/c2")
    assert r.status_code == 200 and r.json()["aviso"] == "Archivo borrado de WordPress."
    assert tabla["borrados_wp"] == [URL.replace("-vertical", "")]
    assert [f["id"] for f in tabla["filas"]] == ["c1", "c3", "c4"]
    assert cliente.delete("/recortes/c3").status_code == 200                 # con error: sin archivo, se borra la fila
    assert tabla["borrados_wp"] == [URL.replace("-vertical", "")]
    assert cliente.delete("/recortes/c3").status_code == 404


def test_borrar_wp_falla(cliente, tabla, monkeypatch):
    monkeypatch.setattr(publicar, "borrar_media_por_url", lambda cfg, url, quien="": (False, "WordPress no lo borró"))
    _login(cliente, "franco", "clave-franco")
    r = cliente.delete("/recortes/c1")
    assert r.status_code == 502 and "no lo borró" in r.json()["detail"]
    assert [f["id"] for f in tabla["filas"]][0] == "c1"


def test_reintentar(cliente, tabla):
    _login(cliente, "lizzie", "clave-lizzie")
    assert cliente.post("/recortes/c3/reintentar").status_code == 403
    _login(cliente, "franco", "clave-franco")
    assert cliente.post("/recortes/c1/reintentar").status_code == 409
    assert cliente.post("/recortes/c3/reintentar").status_code == 200
    assert tabla["cambios"][-1] == ("c3", {"estado": "pedido", "error": None})


def test_sin_sesion(cliente):
    for ruta in ("/recortes", "/recortes/opciones", "/recortes/estilo-defecto", "/recortes/c1", "/recortes/c1/usos"):
        assert cliente.get(ruta).status_code == 401, ruta
    assert cliente.post("/recortes/c1/edicion", json={}).status_code == 401
    assert cliente.delete("/recortes/c1").status_code == 401


# ---------------- (3/11) Descargar ----------------
def test_descargar(cliente, tabla, monkeypatch):
    _login(cliente, "lizzie", "clave-lizzie")
    pedidas = []
    monkeypatch.setattr(publicar, "bajar_bytes", lambda url, timeout=300: (pedidas.append(url), (b"MP4!", None))[1])
    r = cliente.get("/recortes/c2/descargar")
    assert r.status_code == 200, r.text
    assert r.content == b"MP4!" and r.headers["content-type"].startswith("video/mp4")
    assert r.headers["content-disposition"] == 'attachment; filename="clip-abc-10-40.mp4"'
    assert pedidas == [URL.replace("-vertical", "")]
    assert cliente.get("/recortes/c4/descargar").status_code == 409        # en proceso: no hay archivo
    monkeypatch.setattr(publicar, "bajar_bytes", lambda url, timeout=300: (None, "timeout"))
    assert cliente.get("/recortes/c2/descargar").status_code == 502


# ---------------- Subir un video (5/11) ----------------
@pytest.fixture
def subidas(monkeypatch, tabla):
    """Simula la creación de la fila y la subida a WordPress; guarda lo que recibió."""
    recibido = {"subidas": [], "tam": []}

    def _subir(cfg, ruta, nombre, titulo="", quien=""):
        import os
        recibido["tam"].append(os.path.getsize(ruta))
        recibido["subidas"].append((nombre, titulo, quien))
        return {"ok": True, "modo": "simulado", "id": 9, "url": "https://viviragradecidos.org/wp-content/uploads/" + nombre}

    def _crear(video_id, dur, formato, titulo, usuario, url):
        fila = {"id": "s1", "creado": "2026-11-05T10:00:00", "video_id": video_id, "inicio_ms": 0, "fin_ms": dur, "formato": formato,
                "titulo": titulo, "pedido_por": usuario, "estado": "listo", "url": url, "error": None, "procesado_en": "x",
                "srt": None, "edicion": None, "nota": None, "estilo": None, "compartido": False}
        tabla["filas"].append(fila)
        return "s1"

    monkeypatch.setattr(publicar, "subir_video_wordpress", _subir)
    monkeypatch.setattr(db, "crear_clip_subido", _crear)
    monkeypatch.setattr(rc, "duracion_video", lambda ruta, ffmpeg="ffmpeg": 12.5)
    return recibido


def test_subir_video(cliente, tabla, subidas):
    _login(cliente, "lizzie", "clave-lizzie")
    r = cliente.post("/recortes/subir", data={"titulo": "Charla editada", "formato": "vertical"},
                     files={"archivo": ("editado.mp4", b"0" * 2048, "video/mp4")})
    assert r.status_code == 200, r.text
    assert r.json()["id"] == "s1"
    assert subidas["tam"] == [2048] and subidas["subidas"][0][1:] == ("Charla editada", "lizzie")
    fila = tabla["filas"][-1]
    assert fila["video_id"].startswith("subido:") and fila["fin_ms"] == 12500 and fila["estado"] == "listo"
    c = next(x for x in cliente.get("/recortes").json() if x["id"] == "s1")
    assert c["subido"] and c["miniatura"] is None and c["estado_texto"] == "subido" and c["puede_editar"] is False and c["puede_compartir"]
    # borrar un subido borra el archivo de WordPress como los demás
    assert cliente.delete("/recortes/s1").status_code == 200
    assert tabla["borrados_wp"] == [fila["url"]]


def test_subir_video_muy_pesado(cliente, tabla, subidas, monkeypatch):
    _login(cliente, "lizzie", "clave-lizzie")
    monkeypatch.setattr(rec, "MAX_SUBIDA_MB", 1)
    r = cliente.post("/recortes/subir", data={"titulo": "Grande", "formato": "horizontal"},
                     files={"archivo": ("grande.mp4", b"0" * (3 * 1024 * 1024), "video/mp4")})
    assert r.status_code == 413
    assert "El video pesa 3 MB; el máximo es 1 MB." in r.json()["detail"]
    assert subidas["subidas"] == []


def test_subir_video_tipo_invalido(cliente, tabla, subidas):
    _login(cliente, "lizzie", "clave-lizzie")
    r = cliente.post("/recortes/subir", data={"titulo": "x", "formato": "horizontal"},
                     files={"archivo": ("foto.png", b"0" * 10, "image/png")})
    assert r.status_code == 415
    assert subidas["subidas"] == []


# ---------------- (5/11) Aviso de conflicto: control de versión ----------------
def test_editar_con_version_vieja_da_409_y_sin_version_guarda(logueado, tabla):
    d = logueado.get("/recortes/c1").json()
    assert d["version"] is None
    r = logueado.post("/recortes/c1/edicion", json={"quitar_pausas": True, "version": None})
    assert r.status_code == 200 and r.json()["version"]
    v1 = r.json()["version"]
    assert tabla["filas"][0]["edicion"]["guardado_en"] == v1 and tabla["filas"][0]["edicion"]["guardado_por"] == "franco"
    assert "guardado_en" not in r.json()["edicion"]
    tabla["filas"][0]["estado"] = "listo"                       # la cola terminó
    assert logueado.get("/recortes/c1").json()["version"] == v1
    # otra persona guardó después de que esta pantalla cargó: la pantalla manda la versión que tenía (ninguna / una vieja)
    tabla["filas"][0]["edicion"].update(guardado_en="2026-11-05T12:00:00+00:00", guardado_por="lizzie")
    r = logueado.post("/recortes/c1/edicion", json={"inicio_ms": 12000, "version": v1})
    assert r.status_code == 409
    j = r.json()
    assert j["version_actual"] == "2026-11-05T12:00:00+00:00" and j["editada_por"] == "lizzie"
    assert "Otra persona guardó este recorte hace" in j["detail"] and "Recargá" in j["detail"]
    assert tabla["filas"][0]["edicion"].get("inicio_ms") != 12000
    # con la versión vigente guarda; sin versión (cliente viejo) también
    r = logueado.post("/recortes/c1/edicion", json={"inicio_ms": 12000, "version": "2026-11-05T12:00:00+00:00"})
    assert r.status_code == 200, r.text
    tabla["filas"][0]["estado"] = "listo"
    assert logueado.post("/recortes/c1/edicion", json={"inicio_ms": 13000}).status_code == 200


# ---------------- Encuadre del vertical y portada del reel (14/12, documento de Beto del 12/12) ----------------
CUADROS = {"tira": [f"https://wp/cuadro-{i}.jpg" for i in range(1, 8)], "horizontal": "https://wp/horizontal.jpg"}


def test_normalizar_encuadre():
    assert rc.normalizar_encuadre(None) == {"modo": "completo", "x": 50}
    assert rc.normalizar_encuadre("izquierda") == {"modo": "recorte", "x": 0}
    assert rc.normalizar_encuadre("Centro") == {"modo": "recorte", "x": 50}
    assert rc.normalizar_encuadre("derecha") == {"modo": "recorte", "x": 100}
    assert rc.normalizar_encuadre("completo") == {"modo": "completo", "x": 50}
    assert rc.normalizar_encuadre(35) == {"modo": "recorte", "x": 35}
    assert rc.normalizar_encuadre("35 %") == {"modo": "recorte", "x": 35}
    assert rc.normalizar_encuadre({"modo": "recorte", "x": "72.6"}) == {"modo": "recorte", "x": 73}
    assert rc.normalizar_encuadre({"modo": "completo", "x": 10}) == {"modo": "completo", "x": 50}
    # la cola no se rompe con basura; la API avisa
    assert rc.normalizar_encuadre("arriba") == {"modo": "completo", "x": 50}
    assert rc.normalizar_encuadre({"modo": "recorte", "x": 250}) == {"modo": "recorte", "x": 100}
    assert rc.normalizar_encuadre(True) == {"modo": "completo", "x": 50}
    for malo in ("arriba", 250, -1, {"modo": "zoom", "x": 10}, {"modo": "recorte", "x": "mucho"}, {"modo": "recorte", "x": 101}, [1]):
        with pytest.raises(ValueError):
            rc.normalizar_encuadre(malo, estricto=True)
    assert rc.texto_encuadre(None) == "cuadro entero" and rc.texto_encuadre("izquierda") == "izquierda"
    assert rc.texto_encuadre({"modo": "recorte", "x": 35}) == "al 35 %" and rc.texto_encuadre(50) == "centro"


def test_filtro_vertical():
    op, vf = rc.filtro_vertical(None, ",subtitles=x.srt")
    assert op == "-filter_complex" and "boxblur" in vf and "overlay=(W-w)/2:(H-h)/2" in vf and vf.endswith(",subtitles=x.srt")
    op, vf = rc.filtro_vertical({"modo": "recorte", "x": 0})
    assert op == "-vf" and vf.startswith("crop=w='min(iw,floor(ih*9/16/2)*2)':h=ih:x='(iw-ow)*0.0000':y=0,scale=1080:1920")
    assert "boxblur" not in vf and vf.endswith("crop=1080:1920,format=yuv420p")
    assert "x='(iw-ow)*1.0000'" in rc.filtro_vertical("derecha")[1] and "x='(iw-ow)*0.3500'" in rc.filtro_vertical(35)[1]


def test_editar_encuadre(logueado, tabla):
    r = logueado.post("/recortes/c1/edicion", json={"encuadre": "izquierda"})
    assert r.status_code == 200, r.text
    assert r.json()["edicion"] == {"encuadre": {"modo": "recorte", "x": 0}} and r.json()["partes"] == ["encuadre izquierda"]
    assert tabla["filas"][0]["estado"] == "pedido"
    tabla["filas"][0]["estado"] = "listo"
    # el mismo encuadre que ya tiene → nada cambió; un porcentaje distinto sí
    assert logueado.post("/recortes/c1/edicion", json={"encuadre": {"modo": "recorte", "x": 0}}).status_code == 400
    r = logueado.post("/recortes/c1/edicion", json={"encuadre": 35})
    assert r.status_code == 200 and r.json()["partes"] == ["encuadre al 35 %"] and tabla["filas"][0]["edicion"]["encuadre"] == {"modo": "recorte", "x": 35}
    tabla["filas"][0]["estado"] = "listo"
    r = logueado.post("/recortes/c1/edicion", json={"encuadre": "completo"})
    assert r.status_code == 200 and r.json()["partes"] == ["encuadre cuadro entero"]
    tabla["filas"][0]["estado"] = "listo"
    # inválido, y en horizontal no existe
    r = logueado.post("/recortes/c1/edicion", json={"encuadre": "arriba"})
    assert r.status_code == 400 and "izquierda" in r.json()["detail"]
    r = logueado.post("/recortes/c2/edicion", json={"encuadre": "centro"})
    assert r.status_code == 400 and "solo para los recortes verticales" in r.json()["detail"]


def test_detalle_con_cuadros_y_portada_por_defecto(logueado, tabla):
    tabla["filas"][0]["cuadros"] = CUADROS
    c = logueado.get("/recortes/c1").json()
    assert c["cuadros"] == CUADROS and c["portada_url"] is None
    assert c["portada_efectiva"] == "https://wp/cuadro-4.jpg"         # el del medio de una tira de 7
    assert c["miniatura"] == "https://wp/cuadro-4.jpg"                 # la tarjeta y el póster muestran la portada
    assert c["encuadre"] == {"modo": "completo", "x": 50}
    assert logueado.get("/recortes/c2").json()["encuadre"] is None    # horizontal: no hay encuadre
    # en la lista también
    fila = next(x for x in logueado.get("/recortes").json() if x["id"] == "c1")
    assert fila["portada_efectiva"] == "https://wp/cuadro-4.jpg"
    assert rec.portada_para_publicar({"cuadros": {"tira": ["a", "b"]}}) == "b" and rec.portada_para_publicar({}) is None
    assert rec.portada_para_publicar({"cuadros": CUADROS, "portada_url": "https://wp/mia.jpg"}) == "https://wp/mia.jpg"


def test_elegir_portada(cliente, tabla):
    _login(cliente, "franco", "clave-franco")
    tabla["filas"][0]["cuadros"] = CUADROS
    r = cliente.post("/recortes/c1/portada", json={"url": "https://wp/cuadro-2.jpg"})
    assert r.status_code == 200, r.text
    assert r.json() == {"ok": True, "portada_url": "https://wp/cuadro-2.jpg", "portada_efectiva": "https://wp/cuadro-2.jpg"}
    assert tabla["cambios"][-1] == ("c1", {"portada_url": "https://wp/cuadro-2.jpg"}) and tabla["filas"][0]["estado"] == "listo"
    assert tabla["borrados_wp"] == []                                   # un cuadro de la tira no se borra al cambiar
    # una url que no es de la tira, no
    r = cliente.post("/recortes/c1/portada", json={"url": "https://otro/x.jpg"})
    assert r.status_code == 400 and "Subir una portada" in r.json()["detail"]
    # sacarla: vuelve a valer el del medio
    r = cliente.post("/recortes/c1/portada", json={"url": None})
    assert r.status_code == 200 and r.json()["portada_url"] is None and r.json()["portada_efectiva"] == "https://wp/cuadro-4.jpg"
    # ajeno (lizzie no aprueba), en proceso
    _login(cliente, "lizzie", "clave-lizzie")
    assert cliente.post("/recortes/c1/portada", json={"url": "https://wp/cuadro-2.jpg"}).status_code == 403
    assert cliente.post("/recortes/c4/portada", json={"url": None}).status_code == 409


def _png():
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (2400, 1200), (200, 30, 30)).save(buf, "PNG")
    return buf.getvalue()


def test_subir_portada(logueado, tabla, monkeypatch):
    subidas = []

    def _subir(cfg, datos, nombre, titulo="", etiquetas=None, quien="", pieza="", banco=False):
        subidas.append((nombre, datos, titulo, etiquetas, quien))
        return {"ok": True, "url": f"https://wp/{nombre}", "id": 9}

    monkeypatch.setattr(publicar, "subir_imagen_wordpress", _subir)
    tabla["filas"][0]["cuadros"] = CUADROS
    r = logueado.post("/recortes/c1/portada/subir", files={"archivo": ("mia.png", _png(), "image/png")})
    assert r.status_code == 200, r.text
    nombre, datos, titulo, etiquetas, quien = subidas[0]
    assert nombre.startswith("portada-c1-") and nombre.endswith(".jpg") and etiquetas == ["clip-portada"] and quien == "franco"
    assert titulo.startswith("Portada · Charla sobre la gratitud")
    from PIL import Image
    im = Image.open(io.BytesIO(datos))
    assert im.format == "JPEG" and im.size == (1080, 540)                 # a JPEG y como mucho 1080 de ancho
    assert r.json()["portada_url"] == f"https://wp/{nombre}" and tabla["filas"][0]["portada_url"] == f"https://wp/{nombre}"
    # otra imagen propia reemplaza a la anterior, que se borra de WordPress; elegir un cuadro de la tira después también la borra
    r = logueado.post("/recortes/c1/portada/subir", files={"archivo": ("otra.jpg", _png(), "image/jpeg")})
    assert r.status_code == 200 and tabla["borrados_wp"] == [f"https://wp/{nombre}"]
    r = logueado.post("/recortes/c1/portada", json={"url": "https://wp/cuadro-1.jpg"})
    assert r.status_code == 200 and len(tabla["borrados_wp"]) == 2 and tabla["borrados_wp"][1] == f"https://wp/{subidas[1][0]}"
    # tipo inválido y archivo vacío
    assert logueado.post("/recortes/c1/portada/subir", files={"archivo": ("x.gif", b"GIF89a", "image/gif")}).status_code == 415
    assert logueado.post("/recortes/c1/portada/subir", files={"archivo": ("x.png", b"", "image/png")}).status_code == 400
    assert logueado.post("/recortes/c1/portada/subir", files={"archivo": ("x.png", b"no es una imagen", "image/png")}).status_code == 400


def test_borrar_borra_los_cuadros(cliente, tabla):
    _login(cliente, "franco", "clave-franco")
    tabla["filas"][0]["cuadros"] = CUADROS
    tabla["filas"][0]["portada_url"] = "https://wp/mia.jpg"
    assert cliente.delete("/recortes/c1").status_code == 200
    assert tabla["borrados_wp"] == [URL] + CUADROS["tira"] + ["https://wp/horizontal.jpg", "https://wp/mia.jpg"]


def test_portada_del_reel_en_canales(monkeypatch):
    """canales._instagram_video manda cover_url cuando publicar_instagram_video lo acepta (parche en docs/analisis/) y no antes."""
    import canales
    filas = {"https://wp/clip.mp4": {"id": "c1", "portada_url": None, "cuadros": CUADROS},
             "https://wp/elegida.mp4": {"id": "c2", "portada_url": "https://wp/mia.jpg", "cuadros": CUADROS}}
    monkeypatch.setattr(db, "clip_por_url", lambda url: filas.get(url))
    assert canales._portada_reel("https://wp/clip.mp4") == "https://wp/cuadro-4.jpg"
    assert canales._portada_reel("https://wp/elegida.mp4") == "https://wp/mia.jpg"
    assert canales._portada_reel("https://wp/otro.mp4") is None
    llamadas = []
    # la función de hoy (sin cover_url): se llama como siempre
    monkeypatch.setattr(publicar, "publicar_instagram_video", lambda cfg, url, texto, quien="", historia=False: llamadas.append(("vieja", url, historia)) or {"ok": True})
    pieza = {"texto": "Hola", "resultado": {"video_url": "https://wp/clip.mp4", "formato": "reel"}}
    canales._instagram_video(None, pieza, "u", None)
    # con el parche aplicado: cover_url = la portada efectiva; en historia no va
    monkeypatch.setattr(publicar, "publicar_instagram_video",
                        lambda cfg, url, texto, quien="", historia=False, cover_url=None: llamadas.append(("nueva", url, historia, cover_url)) or {"ok": True})
    canales._instagram_video(None, pieza, "u", None)
    canales._instagram_video(None, {"texto": "", "resultado": {"video_url": "https://wp/elegida.mp4", "formato": "reel"}}, "u", None)
    canales._instagram_video(None, {"texto": "", "resultado": {"video_url": "https://wp/elegida.mp4", "formato": "historia"}}, "u", None)
    canales._instagram_video(None, {"texto": "", "resultado": {"video_url": "https://wp/otro.mp4", "formato": "reel", "portada_url": "https://wp/de-la-pieza.jpg"}}, "u", None)
    assert llamadas == [("vieja", "https://wp/clip.mp4", False),
                        ("nueva", "https://wp/clip.mp4", False, "https://wp/cuadro-4.jpg"),
                        ("nueva", "https://wp/elegida.mp4", False, "https://wp/mia.jpg"),
                        ("nueva", "https://wp/elegida.mp4", True, None),
                        ("nueva", "https://wp/otro.mp4", False, "https://wp/de-la-pieza.jpg")]


# ---------------- Con ffmpeg de verdad (se saltea si no está): crop del vertical y tira de cuadros ----------------
def _ffmpeg():
    import shutil
    f = shutil.which("ffmpeg")
    if f:
        return f
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def _tamano(path, ffmpeg):
    import re as _re
    r = rc._run_ffmpeg(ffmpeg, ["-i", path])
    m = _re.search(r"Video:.*?, (\d{2,5})x(\d{2,5})", r.stderr)
    return (int(m.group(1)), int(m.group(2))) if m else None


@pytest.mark.skipif(_ffmpeg() is None, reason="sin ffmpeg")
def test_crop_vertical_y_tira_con_ffmpeg(tmp_path, monkeypatch):
    import subprocess
    ffmpeg = _ffmpeg()
    monkeypatch.chdir(tmp_path)
    # un original sintético de 3 s, 1280×720, con una franja de color distinta a cada lado (así se ve qué conserva cada encuadre)
    subprocess.check_call([ffmpeg, "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:s=426x720:d=3", "-f", "lavfi", "-i", "color=c=green:s=428x720:d=3",
                           "-f", "lavfi", "-i", "color=c=blue:s=426x720:d=3", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=3",
                           "-filter_complex", "[0:v][1:v][2:v]hstack=inputs=3[v]", "-map", "[v]", "-map", "3:a", "-shortest",
                           "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "original.mp4"])
    info = {}
    rc.cortar("original.mp4", "clip-v.mp4", 0.5, 2.5, ffmpeg, "vertical", None, None, None, info=info, encuadre="izquierda")
    assert _tamano("clip-v.mp4", ffmpeg) == (1080, 1920)
    assert info["encuadre"] == {"modo": "recorte", "x": 0}
    assert info["cuadro_horizontal"] and os.path.exists(info["cuadro_horizontal"])
    from PIL import Image
    assert Image.open(info["cuadro_horizontal"]).size == (1280, 720)         # el cuadro de muestra es el tramo horizontal, sin lienzo
    tira = rc.extraer_cuadros("clip-v.mp4", 7, ffmpeg)
    assert len(tira) == 7 and all(os.path.exists(t) for t in tira) and tira[3].endswith(".cuadro-4.jpg")
    im = Image.open(tira[3]).convert("RGB")
    assert im.size == (1080, 1920)
    r, g, b = im.getpixel((540, 960))
    assert r > 150 and g < 90 and b < 90, (r, g, b)      # encuadre izquierda: la ventana 9:16 cae en la franja roja
    # el mismo tramo con el cuadro entero (lo de siempre) sigue saliendo 1080×1920, y en horizontal no hay cuadro de muestra
    info2 = {}
    rc.cortar("original.mp4", "clip-c.mp4", 0.5, 2.5, ffmpeg, "vertical", None, None, None, info=info2)
    assert _tamano("clip-c.mp4", ffmpeg) == (1080, 1920) and info2["encuadre"]["modo"] == "completo"
    info3 = {}
    rc.cortar("original.mp4", "clip-h.mp4", 0.5, 2.5, ffmpeg, "horizontal", None, None, None, info=info3)
    assert "cuadro_horizontal" not in info3 and _tamano("clip-h.mp4", ffmpeg) == (1280, 720)

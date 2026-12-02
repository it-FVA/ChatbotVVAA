"""(2/12, pedido de Franco) Preferencias del chat por persona: GET/PUT /chat/preferencias (validación, mezcla, opciones con los popes),
la nota para el modelo (solo lo que no es default), el filtro `autores` de nucleo._buscar (Br. David siempre entra), el canal por
defecto y «hashtags nunca» en las piezas, y la compatibilidad de Mensaje.solo_david (None = la preferencia guardada)."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

import db
import nucleo
from api import chat, preferencias as prefs

# Corpus de juguete: Br. David, dos popes (>= 100 fragmentos) y un autor chico que no llega.
CORPUS = ([{"fragmento_id": f"d:{i}", "documento_id": f"dd{i}", "fuente": "web", "titulo": f"David {i}", "autor": "Br. David", "texto": "gratitud"} for i in range(3)]
          + [{"fragmento_id": f"m:{i}", "documento_id": f"dm{i}", "fuente": "web", "titulo": f"Mujica {i}", "autor": "Hugo Mujica", "texto": "miedo"} for i in range(120)]
          + [{"fragmento_id": f"g:{i}", "documento_id": f"dg{i}", "fuente": "web", "titulo": f"Gawel {i}", "autor": "Virginia Gawel", "texto": "miedo"} for i in range(100)]
          + [{"fragmento_id": f"s:{i}", "documento_id": f"ds{i}", "fuente": "web", "titulo": f"Saporiti {i}", "autor": "Andy Saporiti", "texto": "miedo"} for i in range(5)]
          + [{"fragmento_id": "c:0", "documento_id": "dc0", "fuente": "web", "titulo": "Coautoría", "autor": "David Steindl-Rast y Hugo Mujica", "texto": "x"}]
          + [{"fragmento_id": "x:0", "documento_id": "dx0", "fuente": "web", "titulo": "Sin autor", "autor": "—", "texto": "x"}] * 150)


@pytest.fixture
def corpus(monkeypatch):
    frs = [dict(f) for f in CORPUS]
    nucleo._anotar_procedencia(frs)
    monkeypatch.setattr(nucleo, "_FRS", frs)
    return frs


# ---------------- Normalizar y popes ----------------
def test_defaults_y_normalizar():
    assert prefs.normalizar({}) == prefs.PREFERENCIAS_DEFECTO
    assert prefs.normalizar(None)["autores"] == [] and prefs.normalizar(None) is not prefs.PREFERENCIAS_DEFECTO
    p = prefs.normalizar({"largo": "Corto", "canal_defecto": "Instagram", "autores": ["Hugo Mujica", "Hugo Mujica", " "], "otra": 1})
    assert p["largo"] == "corto" and p["canal_defecto"] == "instagram" and p["autores"] == ["Hugo Mujica"] and "otra" not in p
    for malo in ({"largo": "enorme"}, {"citas": "libres"}, {"idioma_citas": "fr"}, {"canal_defecto": "tiktok"}, {"hashtags": "siempre"},
                 {"fuentes": "nunca"}, {"solo_david": "sí"}, {"autores": "Hugo Mujica"}):
        with pytest.raises(ValueError):
            prefs.normalizar(malo)
    # autores contra la lista: estricto es error, si no se descarta en silencio
    with pytest.raises(ValueError):
        prefs.normalizar({"autores": ["Nadie"]}, autores_validos=["Hugo Mujica"], estricto=True)
    assert prefs.normalizar({"autores": ["Nadie", "Hugo Mujica"]}, autores_validos=["Hugo Mujica"])["autores"] == ["Hugo Mujica"]


def test_popes(corpus):
    assert prefs.popes() == [{"nombre": "Hugo Mujica", "fragmentos": 120}, {"nombre": "Virginia Gawel", "fragmentos": 100}]
    assert prefs.popes() is not prefs.popes()                     # copia; la caché vale mientras el corpus sea el mismo
    assert prefs.nombres_popes() == ["Hugo Mujica", "Virginia Gawel"]
    assert prefs.opciones()["canales"] == nucleo.CANALES_CHAT and set(prefs.opciones()["explicaciones"]) == set(prefs.PREFERENCIAS_DEFECTO)


# ---------------- Rutas ----------------
def test_get_devuelve_defaults_y_opciones(logueado, corpus):
    r = logueado.get("/chat/preferencias")
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["preferencias"] == prefs.PREFERENCIAS_DEFECTO
    assert d["opciones"] == {"autores": [{"nombre": "Hugo Mujica", "fragmentos": 120, "etiqueta": None}, {"nombre": "Virginia Gawel", "fragmentos": 100, "etiqueta": None}],
                             "canales": nucleo.CANALES_CHAT, "idiomas_citas": ["original", "es", "en", "de"],
                             "largos": ["corto", "normal", "largo"], "citas": ["textuales", "adaptadas"],
                             "fuentes": ["siempre", "a_pedido"], "hashtags": ["proponer", "nunca"], "explicaciones": prefs.EXPLICACIONES}


def test_put_valida_y_mezcla(logueado, corpus, tabla_usuarios):
    r = logueado.put("/chat/preferencias", json={"largo": "enorme"})
    assert r.status_code == 400 and "largo" in r.json()["detail"]
    r = logueado.put("/chat/preferencias", json={"autores": ["Andy Saporiti"]})
    assert r.status_code == 400 and "Andy Saporiti" in r.json()["detail"]
    assert logueado.put("/chat/preferencias", json={"canal_defecto": "tiktok"}).status_code == 400
    r = logueado.put("/chat/preferencias", json={"largo": "corto", "autores": ["Hugo Mujica"]})
    assert r.status_code == 200, r.text
    assert r.json()["preferencias"] == dict(prefs.PREFERENCIAS_DEFECTO, largo="corto", autores=["Hugo Mujica"])
    # queda guardado en la fila y el GET lo devuelve completo
    fila = next(f for f in tabla_usuarios.filas.values() if f["usuario"] == "franco")
    assert fila["preferencias"] == dict(prefs.PREFERENCIAS_DEFECTO, largo="corto", autores=["Hugo Mujica"])
    assert logueado.get("/chat/preferencias").json()["preferencias"]["largo"] == "corto"
    # otro PUT parcial mezcla: no pisa lo que no vino
    r = logueado.put("/chat/preferencias", json={"pregunta_final": True, "canal_defecto": "instagram"})
    p = r.json()["preferencias"]
    assert p["largo"] == "corto" and p["autores"] == ["Hugo Mujica"] and p["pregunta_final"] is True and p["canal_defecto"] == "instagram"
    assert logueado.put("/chat/preferencias", json={"autores": []}).json()["preferencias"]["autores"] == []
    # un pope guardado que después bajó de 100 fragmentos se descarta sin romper el GET
    fila["preferencias"]["autores"] = ["Hugo Mujica", "Alguien Que Ya No Está"]
    assert logueado.get("/chat/preferencias").json()["preferencias"]["autores"] == ["Hugo Mujica"]


def test_preferencias_sin_sesion(cliente):
    assert cliente.get("/chat/preferencias").status_code == 401
    assert cliente.put("/chat/preferencias", json={}).status_code == 401


# ---------------- La nota para el modelo ----------------
def test_nota_para_el_modelo():
    assert prefs.nota_para_el_modelo({}) == "" and prefs.nota_para_el_modelo(prefs.PREFERENCIAS_DEFECTO) == ""
    assert prefs.nota_para_el_modelo({"solo_david": True}) == ""          # ese lo cubre el system propio del chat
    assert prefs.nota_para_el_modelo({"fuentes": "a_pedido"}) == ""       # es de la web
    nota = prefs.nota_para_el_modelo({"largo": "corto", "hashtags": "nunca", "autores": ["Hugo Mujica"]})
    assert nota.startswith("PREFERENCIAS DE ESTA PERSONA") and nota.count("\n- ") == 3
    assert "Hugo Mujica" in nota and "pocas líneas" in nota and "hashtags vacío" in nota
    assert "Pregunta final" not in nota and "campaña" not in nota.lower().split("hashtags")[0]
    # con solo_david los autores no cuentan
    assert "Hugo Mujica" not in prefs.nota_para_el_modelo({"solo_david": True, "autores": ["Hugo Mujica"]})
    todo = prefs.nota_para_el_modelo({"citas": "adaptadas", "idioma_citas": "en", "largo": "largo", "pregunta_final": True,
                                      "modo_campana": True, "canal_defecto": "wordpress"})
    assert todo.count("\n- ") == 6 and "inglés" in todo and "wordpress" in todo and "proponer_campana" in todo


# ---------------- El filtro `autores` en la búsqueda ----------------
def test_filtro_autores_en_buscar(monkeypatch):
    frs = [{"fragmento_id": "a", "documento_id": "d0", "fuente": "web", "titulo": "David", "autor": "Br. David", "texto": "miedo"},
           {"fragmento_id": "b", "documento_id": "d1", "fuente": "web", "titulo": "Mujica", "autor": "Hugo Mujica", "texto": "miedo"},
           {"fragmento_id": "c", "documento_id": "d2", "fuente": "web", "titulo": "Gawel", "autor": "Virginia Gawel", "texto": "miedo"},
           {"fragmento_id": "d", "documento_id": "d3", "fuente": "web", "titulo": "Mixta", "autor": "David Steindl-Rast y Hugo Mujica", "texto": "miedo"}]
    nucleo._anotar_procedencia(frs)
    monkeypatch.setattr(nucleo, "_FRS", frs)
    monkeypatch.setattr(nucleo, "_EMB", np.eye(4, 512, dtype="float32"))
    monkeypatch.setattr(nucleo, "_BM25", None)
    monkeypatch.setattr(nucleo, "_traducir_en", lambda t: t)
    monkeypatch.setattr(nucleo, "expandir_consulta", lambda c, max_terminos=8: "")
    monkeypatch.setenv("BUSQUEDA_HIBRIDA", "0")
    monkeypatch.setenv("LIMPIEZA_EXTRA", "0")
    monkeypatch.delenv("VECTORES", raising=False)
    monkeypatch.delenv("LEXICO", raising=False)

    def _embed(q):
        v = np.zeros(512, dtype="float32")
        v[:4] = [0.5, 0.9, 0.8, 0.7]
        return v
    monkeypatch.setattr(nucleo, "embed_query", _embed)
    todos = nucleo.buscar("miedo", n=4, rerank=False)
    assert {r["doc"] for r in todos} == {"d0", "d1", "d2", "d3"}
    con = nucleo.buscar("miedo", n=4, rerank=False, autores=["Hugo Mujica"])
    assert {r["doc"] for r in con} == {"d0", "d1", "d3"}          # Br. David y la coautoría entran siempre; Gawel queda afuera
    assert nucleo.buscar("miedo", n=4, rerank=False, autores=["", " "]) == todos     # nombres vacíos = sin filtro
    # por la herramienta, como lo inyecta api/chat.py
    _, res = nucleo._ejecutar_tool("buscar_material", {"consulta": "miedo", "n": 4, "autores": ["Virginia Gawel"]})
    assert {r["doc"] for r in res} == {"d0", "d2", "d3"}
    # solo_david manda sobre autores
    _, res = nucleo._ejecutar_tool("buscar_material", {"consulta": "miedo", "n": 4, "autores": ["Virginia Gawel"], "solo_david": True})
    assert {r["doc"] for r in res} == {"d0", "d3"}


# ---------------- Aplicadas en el chat ----------------
def _cerebro(monkeypatch, llamadas, tool="buscar_material", args=None):
    """El modelo pide una herramienta (mockeada); se registran el system y los args que llegan a nucleo._ejecutar_tool."""
    def _chat_falso(cl, messages, **kw):
        llamadas.append(("chat", [m["content"] for m in messages if m["role"] == "system"]))
        tc = SimpleNamespace(id="call_1", function=SimpleNamespace(name=tool, arguments=json.dumps(args or {"consulta": "gratitud"})))
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="", tool_calls=[tc]))])

    def _tool(nombre, a, usuario=None):
        llamadas.append(("tool", nombre, a))
        return "nada", []

    def _stream(cl, messages, **kw):
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="Listo."))])
    monkeypatch.setattr(nucleo, "_get_client", lambda: None)
    monkeypatch.setattr(nucleo, "system_msg", lambda: "system de prueba")
    monkeypatch.setattr(nucleo, "_chat", _chat_falso)
    monkeypatch.setattr(nucleo, "_ejecutar_tool", _tool)
    monkeypatch.setattr(nucleo, "titular", lambda msgs: "T")
    monkeypatch.setattr(chat, "_chat_stream", _stream)


def _tool_args(llamadas):
    return next(l[2] for l in llamadas if l[0] == "tool")


def _systems(llamadas):
    return next(l[1] for l in llamadas if l[0] == "chat")


def test_generar_aplica_autores_canal_y_hashtags(monkeypatch):
    historial = [{"role": "user", "content": "buscá sobre gratitud"}]
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar(historial, prefs={"autores": ["Hugo Mujica"], "largo": "corto"}))
    assert _tool_args(ll)["autores"] == ["Hugo Mujica"] and "solo_david" not in _tool_args(ll)
    assert any(s.startswith("PREFERENCIAS DE ESTA PERSONA") and "pocas líneas" in s for s in _systems(ll))
    # con solo_david: el system propio, el filtro forzado y los autores no viajan
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar(historial, prefs={"solo_david": True, "autores": ["Hugo Mujica"]}))
    assert _tool_args(ll)["solo_david"] is True and "autores" not in _tool_args(ll)
    assert any("solo Br. David" in s for s in _systems(ll))
    # solo_david=True por parámetro (compatibilidad) pisa la preferencia apagada
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar(historial, solo_david=True, prefs={"solo_david": False}))
    assert _tool_args(ll)["solo_david"] is True
    # sin preferencias: nada extra
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar(historial))
    assert _systems(ll) == ["system de prueba"] and _tool_args(ll) == {"consulta": "gratitud"}
    # canal por defecto solo si el modelo no mandó canal; hashtags «nunca» vacía el campo
    pieza = {"texto": "Hola", "titulo": "T", "canal": "", "imagen_busqueda": "x", "hashtags": "#Gratitud"}
    ll = []
    _cerebro(monkeypatch, ll, "proponer_publicacion", pieza)
    list(chat.generar([{"role": "user", "content": "dale"}], prefs={"canal_defecto": "instagram", "hashtags": "nunca"}))
    assert _tool_args(ll)["canal"] == "instagram" and _tool_args(ll)["hashtags"] == ""
    ll = []
    _cerebro(monkeypatch, ll, "proponer_publicacion", dict(pieza, canal="wordpress"))
    list(chat.generar([{"role": "user", "content": "dale"}], prefs={"canal_defecto": "instagram"}))
    assert _tool_args(ll)["canal"] == "wordpress" and _tool_args(ll)["hashtags"] == "#Gratitud"
    ll = []
    _cerebro(monkeypatch, ll, "proponer_campana", {"nombre": "C", "piezas": [{"canal": "instagram", "texto": "a", "hashtags": "#Uno"}]})
    list(chat.generar([{"role": "user", "content": "armá la campaña"}], prefs={"hashtags": "nunca"}))
    assert _tool_args(ll)["piezas"][0]["hashtags"] == ""


def test_canal_defecto_llega_a_la_pieza():
    """De punta a punta en nucleo: el canal inyectado queda en el recuadro."""
    _, res = nucleo._ejecutar_tool("proponer_publicacion", {"texto": "Hola", "titulo": "T", "canal": "instagram", "imagen_busqueda": "x", "hashtags": ""})
    assert res["__pieza__"]["canal"] == "instagram" and res["__pieza__"]["hashtags"] == ""


def test_mensaje_toma_la_preferencia_guardada(logueado, monkeypatch, tabla_usuarios):
    """Mensaje.solo_david=None (la web nueva no lo manda): vale lo guardado; si viene, pisa solo ese mensaje."""
    fila = next(f for f in tabla_usuarios.filas.values() if f["usuario"] == "franco")
    fila["preferencias"] = {"solo_david": True, "largo": "largo"}
    ll = []
    _cerebro(monkeypatch, ll)
    r = logueado.post("/conversaciones/nueva/mensajes", json={"texto": "¿qué dice sobre la gratitud?"})
    assert r.status_code == 200, r.text
    assert _tool_args(ll)["solo_david"] is True and any("desarrollá completo" in s for s in _systems(ll))
    ll = []
    _cerebro(monkeypatch, ll)
    logueado.post("/conversaciones/nueva/mensajes", json={"texto": "¿qué dice sobre la gratitud?", "solo_david": False})
    assert "solo_david" not in _tool_args(ll)
    # sin preferencias guardadas y con el interruptor viejo prendido
    fila["preferencias"] = {}
    ll = []
    _cerebro(monkeypatch, ll)
    logueado.post("/conversaciones/nueva/mensajes", json={"texto": "¿qué dice sobre la gratitud?", "solo_david": True})
    assert _tool_args(ll)["solo_david"] is True

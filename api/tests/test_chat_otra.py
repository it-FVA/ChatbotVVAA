"""(15/12, Julián) «Otra»: al pedir citas de un libro, las primeras siempre eran las mismas y recién insistiendo aparecían distintas.
Causas: (1) la búsqueda deja UN fragmento por documento y un libro entero es un documento: «una frase del libro Confiar» traía una de
Confiar y cinco de otros libros; (2) el modelo, ante «otra», reusaba el «MATERIAL YA ENCONTRADO» en vez de buscar de nuevo.
Arreglo: nucleo.buscar(excluir_frag=…, titulo=…), nucleo.pide_otra / claves_mostradas / nota_ya_mostrado y su uso en api/chat.generar.
Sin Supabase ni OpenAI: corpus de juguete y modelo mockeado."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

import nucleo
from api import chat


def _corpus():
    frs = [{"fragmento_id": f"libro:Confiar en la práctica:{i:04d}", "documento_id": "Confiar en la práctica", "fuente": "libro",
            "titulo": "Confiar en la práctica", "autor": "Br. David", "pagina": str(10 + i),
            "texto": f"Confiar en la vida, pasaje número {i}."} for i in range(8)]
    frs += [{"fragmento_id": f"libro:Otro libro {j}:0000", "documento_id": f"Otro libro {j}", "fuente": "libro",
             "titulo": f"Otro libro {j}", "autor": "Br. David", "pagina": "5", "texto": f"Otra cosa sobre confiar {j}."} for j in range(4)]
    return frs


@pytest.fixture
def buscador(monkeypatch):
    frs = _corpus()
    nucleo._anotar_procedencia(frs)
    emb = np.zeros((len(frs), 512), dtype="float32")
    for i in range(len(frs)):
        emb[i, 0] = 1.0 - i * 0.01          # mismo orden que el corpus: el pasaje 0 es el más parecido
    monkeypatch.setattr(nucleo, "_FRS", frs)
    monkeypatch.setattr(nucleo, "_EMB", emb)
    monkeypatch.setattr(nucleo, "_BM25", None)
    monkeypatch.setattr(nucleo, "_traducir_en", lambda t: t)
    monkeypatch.setattr(nucleo, "expandir_consulta", lambda c, max_terminos=8: "")
    monkeypatch.setenv("BUSQUEDA_HIBRIDA", "0")
    monkeypatch.setenv("LIMPIEZA_EXTRA", "0")
    monkeypatch.setenv("AGRUPAR_DOC", "0")
    monkeypatch.delenv("VECTORES", raising=False)
    monkeypatch.delenv("LEXICO", raising=False)

    def _embed(q):
        v = np.zeros(512, dtype="float32")
        v[0] = 1.0
        return v
    monkeypatch.setattr(nucleo, "embed_query", _embed)
    return frs


# ---------------- Detectar el pedido de «otra» ----------------
@pytest.mark.parametrize("texto", ["otra", "Otra más", "otra distinta, por favor", "dame otro clip", "algo diferente", "traeme más citas",
                                   "la siguiente", "another one", "give me a different quote", "more quotes please", "noch eine"])
def test_pide_otra_si(texto):
    assert nucleo.pide_otra(texto)


@pytest.mark.parametrize("texto", ["una frase de Br. David del libro Confiar", "armá el posteo con la primera", "otra vez, gracias",
                                   "mostrame lo de la gratitud", ""])
def test_pide_otra_no(texto):
    assert not nucleo.pide_otra(texto)


# ---------------- La búsqueda ----------------
def test_sin_titulo_un_fragmento_por_documento(buscador):
    res = nucleo.buscar("confiar", n=6, rerank=False)
    docs = [r["doc"] for r in res]
    assert len(docs) == len(set(docs)) and docs.count("Confiar en la práctica") == 1     # el comportamiento de siempre
    assert all(r["fragmento_id"] for r in res)


def test_titulo_trae_varios_del_mismo_libro(buscador):
    res = nucleo.buscar("confiar", n=5, rerank=False, titulo="confiar en la practica")
    assert len(res) == 5 and {r["doc"] for r in res} == {"Confiar en la práctica"}
    assert nucleo.buscar("confiar", n=5, rerank=False, titulo="Título que no existe") == []


def test_excluir_fragmentos_ya_mostrados(buscador):
    primera = nucleo.buscar("confiar", n=3, rerank=False, titulo="Confiar")
    ids = [r["fragmento_id"] for r in primera]
    segunda = nucleo.buscar("confiar", n=3, rerank=False, titulo="Confiar", excluir_frag=ids)
    assert len(segunda) == 3 and not set(ids) & {r["fragmento_id"] for r in segunda}
    # sin título: igual cada «otra» trae el siguiente pasaje del mismo libro (el documento no queda vedado por el fragmento excluido)
    sin_titulo = nucleo.buscar("confiar", n=3, rerank=False, excluir_frag=ids[:1])
    confiar = [r for r in sin_titulo if r["doc"] == "Confiar en la práctica"]
    assert len(confiar) == 1 and confiar[0]["fragmento_id"] != ids[0]


def test_tarjetas_guardadas_sin_fragmento_id(buscador):
    """Las conversaciones anteriores al 15/12 guardaron tarjetas sin fragmento_id: se reconocen por documento + comienzo del texto."""
    r0 = nucleo.buscar("confiar", n=1, rerank=False, titulo="Confiar")[0]
    vieja = {k: v for k, v in r0.items() if k != "fragmento_id"}
    historial = [{"role": "user", "content": "una frase"}, {"role": "assistant", "content": "…", "mats": [vieja]}]
    claves = nucleo.claves_mostradas(historial)
    assert claves and "libro:" not in claves[0]
    res = nucleo.buscar("confiar", n=3, rerank=False, titulo="Confiar", excluir_frag=claves)
    assert r0["fragmento_id"] not in {r["fragmento_id"] for r in res}


def test_herramienta_buscar_material_con_titulo_y_exclusion(buscador):
    texto, res = nucleo._ejecutar_tool("buscar_material", {"consulta": "confiar", "n": 3, "tipo": "libro", "titulo": "Confiar"})
    assert len(res) == 3 and "Confiar en la vida, pasaje número 0" in texto
    ya = nucleo.claves_mostradas([{"role": "assistant", "content": "", "mats": res}])
    _, res2 = nucleo._ejecutar_tool("buscar_material", {"consulta": "confiar", "n": 3, "tipo": "libro", "titulo": "Confiar", "excluir_fragmentos": ya})
    assert len(res2) == 3 and not {r["fragmento_id"] for r in res} & {r["fragmento_id"] for r in res2}


def test_pedir_tres_veces_nunca_repite(buscador):
    """La conversación de Julián: «una frase del libro Confiar», «otra», «otra más», «otra»… cada una distinta."""
    historial, vistos = [], []
    for pedido in ["una frase de Br. David del libro Confiar", "otra", "otra más", "otra"]:
        historial.append({"role": "user", "content": pedido})
        args = {"consulta": "confiar", "n": 2, "tipo": "libro", "titulo": "Confiar"}
        if nucleo.pide_otra(pedido):
            args["excluir_fragmentos"] = nucleo.claves_mostradas(historial)
        _, res = nucleo._ejecutar_tool("buscar_material", args)
        ids = [r["fragmento_id"] for r in res]
        assert ids and not set(ids) & set(vistos), pedido
        vistos += ids
        historial.append({"role": "assistant", "content": "…", "mats": res})
    # 8 pasajes en total: la cuarta «otra» ya no tiene nada nuevo y lo dice la búsqueda (vacío), no repite
    historial.append({"role": "user", "content": "otra"})
    _, res = nucleo._ejecutar_tool("buscar_material", {"consulta": "confiar", "n": 2, "titulo": "Confiar",
                                                       "excluir_fragmentos": nucleo.claves_mostradas(historial)})
    assert res == []


# ---------------- En el chat ----------------
def _cerebro(monkeypatch, llamadas, args=None):
    def _chat_falso(cl, messages, **kw):
        llamadas.append(("chat", [m["content"] for m in messages if m["role"] == "system"]))
        tc = SimpleNamespace(id="call_1", function=SimpleNamespace(name="buscar_material", arguments=json.dumps(args or {"consulta": "confiar"})))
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
    monkeypatch.setattr(chat, "_chat_stream", _stream)


MAT = {"tag": "LIBRO · Confiar", "titulo": "Confiar en la práctica", "texto": "Confiar en la vida, pasaje número 0.", "autor": "Br. David",
       "fuente": "libro", "url": None, "doc": "Confiar en la práctica", "pagina": "10", "fragmento_id": "libro:Confiar:0000",
       "procedencia": "directa", "ir": None}


def _hist(ultimo):
    return [{"role": "user", "content": "una frase del libro Confiar"},
            {"role": "assistant", "content": "“Confiar…”", "mats": [MAT]},
            {"role": "user", "content": ultimo}]


def _sistemas(ll):
    return next(l[1] for l in ll if l[0] == "chat")


def _args(ll):
    return next(l[2] for l in ll if l[0] == "tool")


def test_otra_en_el_chat_excluye_y_avisa_al_modelo(monkeypatch):
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar(_hist("otra más")))
    sistemas = _sistemas(ll)
    assert any(s.startswith("PEDIDO DE «OTRA»") and "YA MOSTRADO" in s and "Confiar en la práctica" in s for s in sistemas)
    assert not any(s.startswith("MATERIAL YA ENCONTRADO") for s in sistemas)       # no se le ofrece para reusar
    assert "libro:Confiar:0000" in _args(ll)["excluir_fragmentos"]


def test_sin_otra_el_chat_sigue_como_siempre(monkeypatch):
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar(_hist("armá un posteo con esa frase")))
    sistemas = _sistemas(ll)
    assert any(s.startswith("MATERIAL YA ENCONTRADO") for s in sistemas) and not any("PEDIDO DE «OTRA»" in s for s in sistemas)
    assert "excluir_fragmentos" not in _args(ll)


def test_distinta_del_modelo_tambien_excluye(monkeypatch):
    """Si el modelo entiende que la persona pidió otra aunque la frase no lo diga a las claras, manda distinta=true."""
    ll = []
    _cerebro(monkeypatch, ll, args={"consulta": "confiar", "distinta": True})
    list(chat.generar(_hist("seguí con más de lo mismo")))
    assert "libro:Confiar:0000" in _args(ll)["excluir_fragmentos"]


def test_otra_sin_material_previo_no_inventa_nota(monkeypatch):
    ll = []
    _cerebro(monkeypatch, ll)
    list(chat.generar([{"role": "user", "content": "otra"}]))
    assert not any("PEDIDO DE «OTRA»" in s for s in _sistemas(ll))
    assert "excluir_fragmentos" in _args(ll) and _args(ll)["excluir_fragmentos"] == []


def test_prompt_y_herramienta_mencionan_otra():
    props = next(t["function"]["parameters"]["properties"] for t in nucleo.TOOLS if t["function"]["name"] == "buscar_material")
    assert "distinta" in props and "titulo" in props
    assert "DISTINTA de todo lo que ya mostraste" in nucleo.SYSTEM_MSG_V2

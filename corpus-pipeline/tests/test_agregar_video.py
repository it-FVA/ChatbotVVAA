"""Pruebas de agregar_video.py con AssemblyAI y OpenAI simulados y un corpus temporal chico."""
import glob
import json
import os
import sys
import types

import numpy as np
import pytest

import agregar_video as av

CAMPOS = ['fragmento_id', 'documento_id', 'fuente', 'tipo', 'titulo', 'url', 'fecha', 'autor',
          'idioma', 'speaker', 'inicio_ms', 'fin_ms', 'texto']
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = "AbCdEfGhIjK"
llamadas = {"embed": 0, "aai": 0}


def registro(vid=VID, n=40):
    """Transcripción sintética con el formato de youtube/transcripts/<id>.json (frases de ~5 s)."""
    seg = [{"speaker": "A" if i % 7 else "B", "inicio_ms": i * 6000, "fin_ms": i * 6000 + 5000,
            "texto": f"Esta es la frase número {i} de la charla sobre gratitud."} for i in range(n)]
    return {"id": vid, "tipo": "video", "fuente": "youtube", "url": f"https://www.youtube.com/watch?v={vid}",
            "titulo": "Meditación guiada - Dr. Joaquín Grehan", "fecha": "2026-11-01", "duracion_seg": n * 6,
            "idioma": "es", "texto": " ".join(s["texto"] for s in seg), "segmentos": seg}


def embed_falso(textos):
    llamadas["embed"] += 1
    rng = np.random.default_rng(len(textos))
    v = rng.normal(size=(len(textos), 512)).astype("float32")
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def guardar(reg):
    with open(os.path.join(av.DIR_TRANS, reg["id"] + ".json"), "w", encoding="utf-8") as f:
        json.dump(reg, f)


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    (tmp_path / "corpus").mkdir()
    (tmp_path / "youtube" / "transcripts").mkdir(parents=True)
    frag, npy = tmp_path / "corpus" / "fragmentos.jsonl", tmp_path / "corpus" / "fragmentos_openai.npy"
    filas = [{"fragmento_id": f"libro:L:{i:04d}", "documento_id": "L", "fuente": "libro", "tipo": "libro",
              "titulo": "L", "url": None, "fecha": None, "autor": "Br. David", "idioma": "es", "speaker": None,
              "inicio_ms": None, "fin_ms": None, "texto": f"Texto {i}.", "pagina": 1} for i in range(5)]
    frag.write_text("".join(json.dumps(f) + "\n" for f in filas), encoding="utf-8")
    np.save(npy, embed_falso(["x"] * 5))
    monkeypatch.setattr(av, "FRAG", str(frag))
    monkeypatch.setattr(av, "NPY", str(npy))
    monkeypatch.setattr(av, "MANIFIESTO", str(tmp_path / "youtube" / "videos.json"))
    monkeypatch.setattr(av, "DIR_TRANS", str(tmp_path / "youtube" / "transcripts"))
    monkeypatch.setattr(av, "DIR_CRUDOS", str(tmp_path / "youtube" / "crudos"))
    monkeypatch.setattr(av, "embed_todo", embed_falso)
    llamadas.update(embed=0, aai=0)

    # AssemblyAI / yt-dlp simulados: un módulo transcribir_youtube falso
    falso = types.ModuleType("transcribir_youtube")

    def procesar(video, tmp):
        llamadas["aai"] += 1
        reg = registro(video["id"])
        with open(os.path.join(falso.DIR_TRANS, video["id"] + ".json"), "w", encoding="utf-8") as f:
            json.dump(reg, f)
        return reg

    falso.procesar = procesar
    monkeypatch.setitem(sys.modules, "transcribir_youtube", falso)
    monkeypatch.setenv("ASSEMBLYAI_API_KEY", "x")
    return types.SimpleNamespace(frag=frag, npy=npy, dir=tmp_path)


def n_lineas(p):
    with open(p, encoding="utf-8") as f:
        return sum(1 for _ in f)


def test_extraer_id():
    assert av.extraer_id(VID) == VID
    assert av.extraer_id(f"https://www.youtube.com/watch?v={VID}&t=5s") == VID
    assert av.extraer_id(f"https://youtu.be/{VID}") == VID
    with pytest.raises(SystemExit):
        av.extraer_id("no es un video")


def test_corta_y_formato(entorno):
    assert av.main([VID]) == 0
    with open(entorno.frag, encoding="utf-8") as f:
        filas = [json.loads(l) for l in f]
    nuevos = [f for f in filas if f["documento_id"] == VID]
    assert len(nuevos) >= 3
    for i, f in enumerate(nuevos):
        assert list(f) == CAMPOS                           # mismos campos y mismo orden que los reales
        assert f["fragmento_id"] == f"youtube:{VID}:{i:04d}"
        assert (f["fuente"], f["tipo"], f["autor"], f["idioma"]) == ("youtube", "video", "Joaquín Grehan", "es")
        assert f["fin_ms"] > f["inicio_ms"] and f["texto"].strip()
    assert nuevos[0]["inicio_ms"] == 0 and nuevos[-1]["fin_ms"] == 39 * 6000 + 5000
    assert all(a["fin_ms"] < b["inicio_ms"] for a, b in zip(nuevos, nuevos[1:]))   # sin solapar
    assert all(len(f["texto"]) <= 1500 for f in nuevos)
    assert llamadas["aai"] == 1


def test_npy_alineado_y_backup(entorno):
    with open(entorno.frag, "rb") as f:
        antes = f.read()
    av.main([VID])
    assert n_lineas(entorno.frag) == np.load(entorno.npy).shape[0] > 5
    assert np.load(entorno.npy).shape[1] == 512
    bj = glob.glob(str(entorno.dir / "corpus" / "*.backup-*.jsonl"))
    bn = glob.glob(str(entorno.dir / "corpus" / "*.backup-*.npy"))
    assert len(bj) == 1 and len(bn) == 1
    with open(bj[0], "rb") as f:
        assert f.read() == antes
    assert np.load(bn[0]).shape[0] == 5
    with open(entorno.frag, "rb") as f:
        assert f.read().startswith(antes)                  # lo anterior intacto, agrega al final
    with open(av.MANIFIESTO, encoding="utf-8") as f:
        m = json.load(f)
    assert m == [{"id": VID, "titulo": "Meditación guiada - Dr. Joaquín Grehan",
                  "url": f"https://www.youtube.com/watch?v={VID}", "duracion_seg": 240}]


def test_no_duplica(entorno):
    av.main([VID])
    n, tam = n_lineas(entorno.frag), os.path.getsize(entorno.npy)
    llamadas.update(embed=0, aai=0)
    assert av.main([f"https://youtu.be/{VID}"]) == 0
    assert n_lineas(entorno.frag) == n and os.path.getsize(entorno.npy) == tam
    assert llamadas == {"embed": 0, "aai": 0}
    assert len(glob.glob(str(entorno.dir / "corpus" / "*.backup-*"))) == 2     # no hizo otro backup


def test_ya_transcripto_salta_transcripcion(entorno):
    guardar(registro())
    av.main([VID])
    assert llamadas["aai"] == 0 and llamadas["embed"] == 1


def test_probar_no_escribe(entorno, capsys):
    guardar(registro())
    antes = {}
    for p in (entorno.frag, entorno.npy):
        with open(p, "rb") as f:
            antes[p] = f.read()
    assert av.main([VID, "--probar"]) == 0
    for p, b in antes.items():
        with open(p, "rb") as f:
            assert f.read() == b
    assert glob.glob(str(entorno.dir / "corpus" / "*.backup-*")) == []
    assert not os.path.exists(av.MANIFIESTO) and llamadas == {"embed": 0, "aai": 0}
    assert "US$" in capsys.readouterr().out


def test_probar_sin_transcribir_no_llama_a_assemblyai(entorno):
    av.main([VID, "--probar"])
    assert llamadas["aai"] == 0 and not os.listdir(av.DIR_TRANS)


def test_si_falla_openai_no_toca_el_corpus(entorno, monkeypatch):
    def boom(t):
        raise RuntimeError("OpenAI caído")

    monkeypatch.setattr(av, "embed_todo", boom)
    with open(entorno.frag, "rb") as f:
        antes = f.read()
    with pytest.raises(RuntimeError):
        av.main([VID])
    with open(entorno.frag, "rb") as f:
        assert f.read() == antes
    assert np.load(entorno.npy).shape[0] == 5


def test_video_sin_texto_no_agrega(entorno):
    guardar(dict(registro(), texto="", segmentos=[], nota="sin audio hablado (no se transcribió)"))
    assert av.main([VID]) == 0
    assert n_lineas(entorno.frag) == 5 and llamadas["embed"] == 0


def test_corpus_desalineado_se_niega(entorno):
    np.save(entorno.npy, embed_falso(["x"] * 3))
    with pytest.raises(SystemExit):
        av.main([VID])


def test_formato_identico_a_video_real():
    """Con datos reales del repo: re-fragmentar un video ya cargado da EXACTAMENTE sus fragmentos del corpus."""
    frag = os.path.join(RAIZ, "corpus", "fragmentos.jsonl")
    if not os.path.exists(frag):
        pytest.skip("no hay corpus real")
    reales, doc = [], None
    with open(frag, encoding="utf-8") as f:
        for l in f:
            r = json.loads(l)
            if r["tipo"] != "video" or (doc is not None and r["documento_id"] != doc):
                continue
            if doc is None:
                if not os.path.exists(os.path.join(RAIZ, "youtube", "transcripts", r["documento_id"] + ".json")):
                    continue
                doc = r["documento_id"]
            reales.append(r)
    if not reales:
        pytest.skip("no hay transcripciones reales")
    with open(os.path.join(RAIZ, "youtube", "transcripts", doc + ".json"), encoding="utf-8") as f:
        reg = json.load(f)
    assert av.fragmentos_de(reg, autor=reales[0]["autor"]) == reales

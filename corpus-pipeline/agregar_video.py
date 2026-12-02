"""
agregar_video.py — Suma al corpus uno o varios videos NUEVOS de YouTube, de punta a punta, sin pisar nada.

Uso (desde la carpeta del proyecto):
    python agregar_video.py <id o URL de YouTube> [<id o URL> ...]
    python agregar_video.py <id o URL> --probar     # NO escribe ni transcribe: dice qué haría y el costo estimado

Para cada video:
  1. Si ya está en el corpus (hay fragmentos con ese documento_id): avisa y lo saltea. No duplica.
  2. Si no está en youtube/transcripts/: lo transcribe con transcribir_youtube.procesar (AssemblyAI; mismo
     resultado en youtube/crudos y youtube/transcripts) y lo agrega a youtube/videos.json.
     Necesita ASSEMBLYAI_API_KEY (variable de entorno o clave.env) y yt-dlp + assemblyai instalados.
  3. Corta la transcripción con LA MISMA función que armó el corpus (archivo/scripts/armar_corpus.py,
     fragmentar_video: acumula frases hasta 45 s o 900 caracteres, une la cola de menos de 120 caracteres al
     fragmento anterior). Verificado el 5/11/2026: reproduce los 15.334 fragmentos de video del corpus
     (inicio_ms, fin_ms, texto y speaker) sin ninguna diferencia.
  4. Pide los embeddings (agregar_al_corpus.embed_todo: OpenAI text-embedding-3-small, 512 dim) y agrega al
     final de corpus/fragmentos.jsonl y corpus/fragmentos_openai.npy, con backup previo de ambos.

Qué NO se puede reconstruir desde el crudo: el campo `autor` de los fragmentos de video salió de
`autor_por_texto(titulo)` (coincidencia con una lista de oradores) y después se corrigió con el Inventario
(aplicar_autores_inventario.py). Acá se usa autor_por_texto; si no reconoce a nadie queda en null.
Se puede forzar con --autor (vale para todos los videos de esa corrida) y se corrige después con el Inventario.
"""
import os, re, sys, json, time, shutil, argparse, tempfile, importlib.util
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
NPY = os.path.join(BASE, "corpus", "fragmentos_openai.npy")
MANIFIESTO = os.path.join(BASE, "youtube", "videos.json")
DIR_TRANS = os.path.join(BASE, "youtube", "transcripts")
DIR_CRUDOS = os.path.join(BASE, "youtube", "crudos")
ARMAR = os.path.join(BASE, "archivo", "scripts", "armar_corpus.py")

import agregar_al_corpus as ac
from agregar_al_corpus import embed_todo, _cargar_env, TRUNC

USD_POR_MILLON_TOKENS = 0.02      # text-embedding-3-small (tarifa publicada; SUPUESTO a confirmar si cambia)
CHARS_POR_TOKEN = 3.5             # aproximación para texto en español (SUPUESTO: no se tokeniza de verdad)


def _cargar_armar():
    spec = importlib.util.spec_from_file_location("armar_corpus", ARMAR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def extraer_id(valor):
    """Id de YouTube (11 caracteres) desde un id suelto o una URL (watch?v=, youtu.be/, shorts/, embed/)."""
    v = valor.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", v):
        return v
    m = re.search(r"(?:[?&]v=|youtu\.be/|/shorts/|/embed/|/live/)([A-Za-z0-9_-]{11})", v)
    if not m:
        raise SystemExit(f"No pude sacar el id de YouTube de: {valor!r}")
    return m.group(1)


def costo_embeddings(textos):
    """(tokens estimados, USD estimados). Estimación: los textos se truncan a TRUNC como en embed_todo."""
    chars = sum(min(len(t), TRUNC) for t in textos)
    tokens = int(chars / CHARS_POR_TOKEN)
    return tokens, tokens * USD_POR_MILLON_TOKENS / 1e6


def transcribir(vid):
    """Transcribe con transcribir_youtube.procesar y suma al manifiesto. Devuelve el registro."""
    _cargar_env(next((r for r in (os.path.join(os.path.expanduser("~"), ".fva", "clave.env"), os.path.join(BASE, "clave.env")) if os.path.exists(r)), os.path.join(BASE, "clave.env")))  # (5/11) primero ~/.fva, fuera de Drive
    if not os.environ.get("ASSEMBLYAI_API_KEY"):
        raise SystemExit("Falta ASSEMBLYAI_API_KEY (variable de entorno o clave.env) para transcribir.")
    import transcribir_youtube as ty                  # importa yt_dlp y assemblyai: recién acá
    ty.DIR_TRANS, ty.DIR_CRUDOS = DIR_TRANS, DIR_CRUDOS
    os.makedirs(DIR_TRANS, exist_ok=True)
    os.makedirs(DIR_CRUDOS, exist_ok=True)
    url = f"https://www.youtube.com/watch?v={vid}"
    tmp = tempfile.mkdtemp()
    try:
        reg = ty.procesar({"id": vid, "url": url}, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    agregar_a_manifiesto(reg)
    return reg


def agregar_a_manifiesto(reg):
    """Suma {id, titulo, url, duracion_seg} a youtube/videos.json si no está (mismo formato que los demás)."""
    videos = json.load(open(MANIFIESTO, encoding="utf-8")) if os.path.exists(MANIFIESTO) else []
    if any(v.get("id") == reg["id"] for v in videos):
        return False
    videos.append({"id": reg["id"], "titulo": reg.get("titulo"), "url": reg.get("url"),
                   "duracion_seg": reg.get("duracion_seg")})
    os.makedirs(os.path.dirname(MANIFIESTO), exist_ok=True)
    json.dump(videos, open(MANIFIESTO, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return True


def fragmentos_de(reg, autor=None, armar=None):
    """Fragmentos con el formato exacto de los de video del corpus."""
    armar = armar or _cargar_armar()
    aut = autor or armar.autor_por_texto(reg.get("titulo"))
    out = []
    for i, (a0, a1, txt, spks) in enumerate(armar.fragmentar_video(reg)):
        spk = {}
        for s in spks:
            if s:
                spk[s] = spk.get(s, 0) + 1
        b = armar.frag_base(f"youtube:{reg['id']}:{i:04d}", reg["id"], "youtube", "video",
                            reg.get("titulo"), reg.get("url"), reg.get("fecha"), aut, reg.get("idioma"))
        b.update({"speaker": max(spk, key=spk.get) if spk else None,   # empate: el primero, como Counter.most_common
                  "inicio_ms": a0, "fin_ms": a1, "texto": txt})
        out.append(b)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Suma videos nuevos de YouTube al corpus.")
    ap.add_argument("videos", nargs="+", help="id o URL de YouTube")
    ap.add_argument("--probar", action="store_true", help="No escribe ni transcribe: muestra qué haría")
    ap.add_argument("--autor", help="Fuerza el autor de los fragmentos (si no, se deduce del título)")
    a = ap.parse_args(argv)

    ids = []
    for v in a.videos:
        i = extraer_id(v)
        if i not in ids:
            ids.append(i)

    existentes = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
    n_prev = len(existentes)
    en_corpus = {d.get("documento_id") for d in existentes}
    del existentes
    if not a.probar or os.path.exists(NPY):
        arr_prev = np.load(NPY) if os.path.exists(NPY) else None
        if arr_prev is not None and arr_prev.shape[0] != n_prev:
            raise SystemExit(f"El corpus ya está desalineado: jsonl={n_prev} npy={arr_prev.shape[0]}. Arreglar eso primero.")
    armar = _cargar_armar()

    nuevos, resumen, avisos = [], [], []
    for vid in ids:
        if vid in en_corpus:
            avisos.append(f"{vid}: ya tiene fragmentos en el corpus, se saltea (no se duplica).")
            continue
        p = os.path.join(DIR_TRANS, vid + ".json")
        if os.path.exists(p):
            reg = json.load(open(p, encoding="utf-8"))
            print(f"{vid}: ya transcripto, se salta la transcripción.")
        elif a.probar:
            avisos.append(f"{vid}: no está transcripto; se transcribiría con AssemblyAI (no se hace en --probar, "
                          f"costo de AssemblyAI no estimado) y de ahí saldrían los fragmentos.")
            continue
        else:
            print(f"{vid}: transcribiendo con AssemblyAI...")
            reg = transcribir(vid)
        if reg.get("nota") or not (reg.get("texto") or "").strip():
            avisos.append(f"{vid}: sin texto transcripto ({reg.get('nota') or 'vacío'}), no se agrega nada.")
            continue
        frs = fragmentos_de(reg, a.autor, armar)
        if not frs:
            avisos.append(f"{vid}: la transcripción no dio fragmentos.")
            continue
        nuevos.extend(frs)
        resumen.append((vid, reg.get("titulo"), len(frs)))
        print(f"{vid}: '{(reg.get('titulo') or '')[:60]}' · {len(frs)} fragmentos · autor={frs[0]['autor']}")

    tokens, usd = costo_embeddings([x["texto"] for x in nuevos])
    for m in avisos:
        print("AVISO", m)

    if a.probar:
        print(f"\n--probar: no se escribió nada. Saldrían {len(nuevos)} fragmentos de {len(resumen)} video(s) · "
              f"corpus {n_prev} → {n_prev + len(nuevos)} · embeddings ≈ {tokens:,} tokens ≈ US${usd:.4f} (estimado).")
        for x in nuevos[:3]:
            print("  ---", x["fragmento_id"], x["inicio_ms"], x["fin_ms"], "|", x["texto"][:120].replace("\n", " "), "…")
        return 0
    if not nuevos:
        print("\nNada para agregar. El corpus no se tocó.")
        return 0

    # Los embeddings se piden ANTES de tocar nada: si OpenAI falla, el corpus queda como estaba.
    vec = embed_todo([x["texto"] for x in nuevos])
    if vec.shape != (len(nuevos), ac.DIM):
        raise SystemExit(f"Embeddings con forma inesperada {vec.shape}; no se escribió nada.")

    stamp = time.strftime("%Y-%m-%d-%H%M%S")
    shutil.copy(FRAG, FRAG.replace(".jsonl", f".backup-{stamp}.jsonl"))
    shutil.copy(NPY, NPY.replace(".npy", f".backup-{stamp}.npy"))
    np.save(NPY, np.concatenate([arr_prev, vec.astype(arr_prev.dtype)], axis=0))
    with open(FRAG, "a", encoding="utf-8") as f:
        for x in nuevos:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

    n_now = sum(1 for _ in open(FRAG, encoding="utf-8"))
    n_npy = np.load(NPY).shape[0]
    print(f"\n=== RESUMEN ===\nVideos agregados: {len(resumen)} · fragmentos nuevos: {len(nuevos)}")
    print(f"Corpus: {n_prev} → {n_now} fragmentos · npy {n_npy}" + ("" if n_now == n_npy else "  ⚠ DESALINEADO"))
    print(f"Costo estimado de embeddings: ≈ {tokens:,} tokens ≈ US${usd:.4f} (estimación; la transcripción con AssemblyAI no se estima)")
    print(f"Backups: corpus/*.backup-{stamp}.*")
    print("\nPasos siguientes:\n"
          "  1. Copiar corpus/fragmentos.jsonl y corpus/fragmentos_openai.npy a la raíz de ChatbotVVAA (la carpeta de arriba, ..).\n"
          "  2. Allí: python subir_embeddings.py  y después commit + push.")
    return 0 if n_now == n_npy else 1


if __name__ == "__main__":
    sys.exit(main())

"""
agregar_al_corpus.py — Suma UN documento nuevo al corpus sin regenerar nada.

Reproduce el criterio de corte del corpus actual, medido el 23/9 sobre los 8 libros
(HANDOFF: "Reconstruir el pipeline"):
  - fuente de texto: pdftotext (sin -layout); páginas separadas por \\f
  - fragmentos de HASTA 1.000 caracteres, cortados en fin de oración (. ? !), sin solapamiento
  - `pagina` = página donde EMPIEZA el fragmento (un fragmento puede cruzar de página)
  - fragmento_id = "libro:<titulo>:NNNN", documento_id = <titulo>
  - embeddings: OpenAI text-embedding-3-small, 512 dim, normalizados, texto truncado a 2.000 chars
    (idéntico a reembed_openai.py), agregados AL FINAL de corpus/fragmentos_openai.npy
    en el mismo orden en que se agregan las líneas a corpus/fragmentos.jsonl.

Uso (desde la carpeta del proyecto):
    python agregar_al_corpus.py "libros/originales/Libro.pdf" --titulo "Título" --autor "Br. David" --idioma es
    python agregar_al_corpus.py "libros/La musica del silencio.txt" --titulo "La musica del silencio" --idioma es
    python agregar_al_corpus.py ... --probar          # NO escribe: muestra cuántos fragmentos saldrían y los primeros
    python agregar_al_corpus.py ... --sin-embeddings   # escribe el jsonl pero no llama a OpenAI (queda desalineado: solo para pruebas)

Formatos: .pdf (pdftotext), .docx (python-docx o pandoc), .txt (páginas separadas por \\f si las tiene; si no, pagina=None).
Autor: --autor, o el de libros/_autores.json por título; si no está en ninguno, se detiene y pide el dato. No adivina.

Seguridad: se niega a agregar un documento_id que ya existe (para no duplicar), y verifica al final que
len(jsonl) == npy.shape[0]. Antes de escribir hace copia de seguridad de ambos archivos.
"""
import os, sys, re, json, time, shutil, argparse, subprocess, urllib.request, urllib.error
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
NPY = os.path.join(BASE, "corpus", "fragmentos_openai.npy")
AUTORES = os.path.join(BASE, "libros", "_autores.json")
MAX_CHARS = 1000          # medido: máx 1.001 en el corpus actual, mediana ~950
MODEL, DIM, TRUNC = "text-embedding-3-small", 512, 2000


# ---------- texto ----------
def extraer(path):
    """Devuelve el texto con páginas separadas por \\f (o sin \\f si el formato no tiene páginas)."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        try:
            r = subprocess.run(["pdftotext", path, "-"], capture_output=True)
            if r.returncode == 0:
                return r.stdout.decode("utf-8", "replace")
        except FileNotFoundError:
            pass                                   # sin poppler (Windows): pdfplumber
        try:
            import pdfplumber
        except ImportError:
            raise SystemExit("Hace falta pdftotext (poppler) o pdfplumber: pip install pdfplumber")
        with pdfplumber.open(path) as pdf:
            paginas = [(p.extract_text() or "") for p in pdf.pages]
        print(f"  (pdfplumber: {len(paginas)} páginas)")
        return "\f".join(paginas)
    if ext == ".txt":
        return open(path, encoding="utf-8", errors="replace").read()
    if ext == ".docx":
        try:
            import docx  # python-docx
            d = docx.Document(path)
            return "\n".join(p.text for p in d.paragraphs)
        except ImportError:
            r = subprocess.run(["pandoc", path, "-t", "plain", "--wrap=none"], capture_output=True)
            if r.returncode != 0:
                raise SystemExit("Para .docx instalá python-docx (pip install python-docx) o pandoc.")
            return r.stdout.decode("utf-8", "replace")
    raise SystemExit(f"Formato no soportado: {ext}. Convertilo a PDF o TXT.")


def fragmentar(texto, max_chars=MAX_CHARS):
    """Corta en fin de oración, hasta max_chars por fragmento, sin solapamiento.
    Devuelve [(pagina, texto)]. La página se calcula por los \\f anteriores al inicio del fragmento."""
    tiene_paginas = "\f" in texto
    # posiciones de inicio de página (en el texto CON \f) para mapear después
    plano = texto.replace("\f", "\n")
    fines = [m.end() for m in re.finditer(r"[.?!](?=\s|$)", plano)]
    out, start = [], 0
    while start < len(plano):
        while start < len(plano) and plano[start].isspace():
            start += 1
        if start >= len(plano):
            break
        cand = [e for e in fines if e > start]
        elegido = None
        for e in cand:
            if e - start <= max_chars:
                elegido = e
            else:
                break
        if elegido is None:                      # oración más larga que el máximo: se toma entera
            elegido = cand[0] if cand else len(plano)
        seg = plano[start:elegido]
        if seg.strip():
            pagina = texto[:start].count("\f") + 1 if tiene_paginas else None
            out.append((pagina, seg))
        start = elegido
    return out


# ---------- embeddings (copiado de reembed_openai.py) ----------
def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def embed_todo(textos):
    _cargar_env(next((r for r in (os.path.join(os.path.expanduser("~"), ".fva", "clave.env"), os.path.join(BASE, "clave.env")) if os.path.exists(r)), os.path.join(BASE, "clave.env")))  # (5/11) primero ~/.fva, fuera de Drive
    api = os.environ.get("OPENAI_API_KEY")
    if not api:
        raise SystemExit("Falta OPENAI_API_KEY (clave.env o variable de entorno).")

    def embed(batch):
        body = json.dumps({"model": MODEL, "input": batch, "dimensions": DIM}).encode("utf-8")
        req = urllib.request.Request("https://api.openai.com/v1/embeddings", data=body,
                                     headers={"Authorization": "Bearer " + api, "Content-Type": "application/json"})
        for intento in range(5):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return [e["embedding"] for e in json.load(r)["data"]]
            except (urllib.error.HTTPError, urllib.error.URLError) as e:
                if intento < 4 and (isinstance(e, urllib.error.URLError) or getattr(e, "code", 0) in (429, 500, 502, 503)):
                    time.sleep(3 * (intento + 1)); continue
                raise

    vecs = []
    for i in range(0, len(textos), 200):
        vecs.extend(embed([t[:TRUNC] for t in textos[i:i + 200]]))
        print(f"  embeddings {min(i + 200, len(textos))}/{len(textos)}")
    arr = np.array(vecs, dtype="float32")
    return arr / (np.linalg.norm(arr, axis=1, keepdims=True) + 1e-9)


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--titulo", required=True, help="Título del documento; es también el documento_id")
    ap.add_argument("--autor", help="Si no se da, se busca en libros/_autores.json por título")
    ap.add_argument("--idioma", required=True, choices=["es", "en", "de", "it"])
    ap.add_argument("--tipo", default="libro", choices=["libro", "articulo", "video"])
    ap.add_argument("--url", default=None)
    ap.add_argument("--fecha", default=None)
    ap.add_argument("--probar", action="store_true", help="No escribe nada")
    ap.add_argument("--sin-embeddings", action="store_true")
    a = ap.parse_args()

    autor = a.autor
    if not autor and os.path.exists(AUTORES):
        autor = json.load(open(AUTORES, encoding="utf-8")).get(a.titulo)
    if not autor:
        raise SystemExit(f"No sé el autor de '{a.titulo}'. Pasalo con --autor o agregalo a libros/_autores.json. No adivino.")

    existentes = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
    if any(d.get("documento_id") == a.titulo for d in existentes):
        raise SystemExit(f"'{a.titulo}' ya está en el corpus ({sum(1 for d in existentes if d.get('documento_id')==a.titulo)} fragmentos). No se duplica.")
    n_prev = len(existentes)

    texto = extraer(a.archivo)
    frs = fragmentar(texto)
    nuevos = []
    for i, (pag, seg) in enumerate(frs):
        nuevos.append({
            "fragmento_id": f"{a.tipo}:{a.titulo}:{i:04d}", "documento_id": a.titulo,
            "fuente": a.tipo, "tipo": a.tipo, "titulo": a.titulo, "url": a.url, "fecha": a.fecha,
            "autor": autor, "idioma": a.idioma, "speaker": None, "inicio_ms": None, "fin_ms": None,
            "texto": seg, "pagina": pag,
        })
    lens = [len(x["texto"]) for x in nuevos]
    pags = [x["pagina"] for x in nuevos if x["pagina"]]
    print(f"'{a.titulo}' · autor={autor} · idioma={a.idioma}")
    print(f"  texto: {len(texto.split()):,} palabras · {'%d páginas' % (texto.count(chr(12))+1) if chr(12) in texto else 'sin páginas'}")
    print(f"  fragmentos: {len(nuevos)} · chars mediana={sorted(lens)[len(lens)//2]} min={min(lens)} max={max(lens)}"
          + (f" · páginas {min(pags)}-{max(pags)}" if pags else ""))
    if a.probar:
        for x in nuevos[:3]:
            print("  ---", x["fragmento_id"], "pág", x["pagina"], "|", x["texto"][:160].replace("\n", " "), "…")
        print("\n(--probar: no se escribió nada)")
        return

    arr_prev = np.load(NPY)                       # entero en memoria: en Windows, mmap bloquea el archivo y np.save falla
    if arr_prev.shape[0] != n_prev:
        raise SystemExit(f"El corpus ya está desalineado: jsonl={n_prev} npy={arr_prev.shape[0]}. Arreglar eso primero.")

    stamp = time.strftime("%Y-%m-%d-%H%M")
    shutil.copy(FRAG, FRAG.replace(".jsonl", f".backup-{stamp}.jsonl"))
    shutil.copy(NPY, NPY.replace(".npy", f".backup-{stamp}.npy"))

    if not a.sin_embeddings:
        vec = embed_todo([x["texto"] for x in nuevos])
        arr = np.concatenate([arr_prev, vec], axis=0)
        del arr_prev
        np.save(NPY, arr)
    with open(FRAG, "a", encoding="utf-8") as f:
        for x in nuevos:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")

    n_now = sum(1 for _ in open(FRAG, encoding="utf-8"))
    n_npy = np.load(NPY).shape[0]
    print(f"\nListo: {n_prev} → {n_now} fragmentos · npy {n_npy}" + ("" if n_now == n_npy or a.sin_embeddings else "  ⚠ DESALINEADO"))
    if a.sin_embeddings:
        print("⚠ --sin-embeddings: el .npy NO se actualizó; el corpus queda desalineado hasta que se embeban estos fragmentos.")
    print("Backups en corpus/*.backup-%s.*" % stamp)


if __name__ == "__main__":
    main()

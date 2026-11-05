"""
Arma el CORPUS ÚNICO de fragmentos (web + YouTube + libros) en corpus/fragmentos.jsonl.
Todas las fuentes quedan con la misma estructura. Correr:  python armar_corpus.py
"""
import json, glob, re, collections, os

BASE = os.path.dirname(os.path.abspath(__file__))
DIR_YT = os.path.join(BASE, "youtube", "transcripts")
WEB = os.path.join(BASE, "web", "articulos.jsonl")
DIR_LIBROS = os.path.join(BASE, "libros")
SALIDA = os.path.join(BASE, "corpus", "fragmentos.jsonl")

TARGET_MS = 45000
MAXCHARS = 900
MINCHARS = 120

ORAD = {"Joaquín Grehan":"grehan","Virginia Gawel":"gawel","Daniel Tocchini":"tocchini",
        "Fabiana Fondevila":"fondevila","Andy/Andrea Saporiti":"saporiti",
        "Br. David":"david|steindl","Maite Moreno":"moreno","Hugo Mujica":"mujica",
        "Christian Plebst":"plebst"}

def autor_por_texto(*textos):
    t = " · ".join(x or "" for x in textos)
    for n,p in ORAD.items():
        if re.search(p, t, re.I): return n
    m = re.split(r"\s[-–]\s", textos[0] or "")
    return m[0].strip() if len(m) > 1 and len(m[0]) < 40 else None

def frag_base(fid, doc, fuente, tipo, titulo, url, fecha, autor, idioma):
    return {"fragmento_id": fid, "documento_id": str(doc), "fuente": fuente, "tipo": tipo,
            "titulo": titulo, "url": url, "fecha": (fecha or "")[:10] or None,
            "autor": autor, "idioma": idioma or "es",
            "speaker": None, "inicio_ms": None, "fin_ms": None, "texto": ""}

def fragmentar_video(r):
    frags=[]; buf=[]; ini=None
    for s in (r.get("segmentos") or []):
        if ini is None: ini = s["inicio_ms"]
        buf.append(s)
        texto = " ".join(x["texto"] for x in buf)
        if (s["fin_ms"]-ini) >= TARGET_MS or len(texto) >= MAXCHARS:
            frags.append([ini, s["fin_ms"], texto, [x.get("speaker") for x in buf]]); buf=[]; ini=None
    if buf:
        frags.append([ini, buf[-1]["fin_ms"], " ".join(x["texto"] for x in buf),
                      [x.get("speaker") for x in buf]])
    if len(frags) >= 2 and len(frags[-1][2]) < MINCHARS:
        p,u = frags[-2], frags.pop(); p[1]=u[1]; p[2]=(p[2]+" "+u[2]).strip(); p[3]+=u[3]
    return frags

def fragmentar_texto(texto, target=750):
    frases = re.split(r"(?<=[.!?])\s+", texto or "")
    chunks=[]; buf=""
    for f in frases:
        if buf and len(buf)+len(f) > target:
            chunks.append(buf.strip()); buf=f
        else:
            buf=(buf+" "+f).strip()
    if buf: chunks.append(buf.strip())
    return [c for c in chunks if len(c) >= 40]

def main():
    out=[]
    # --- YouTube ---
    nv=0
    for f in sorted(glob.glob(os.path.join(DIR_YT, "*.json"))):
        r=json.load(open(f,encoding="utf-8"))
        if "nota" in r or not (r.get("texto") or "").strip(): continue
        nv+=1
        a=autor_por_texto(r.get("titulo"))
        for i,(a0,a1,txt,spks) in enumerate(fragmentar_video(r)):
            spk=collections.Counter([x for x in spks if x])
            b=frag_base(f"youtube:{r['id']}:{i:04d}", r["id"], "youtube", "video",
                        r.get("titulo"), r.get("url"), r.get("fecha"), a, r.get("idioma"))
            b.update({"speaker": spk.most_common(1)[0][0] if spk else None,
                      "inicio_ms": a0, "fin_ms": a1, "texto": txt})
            out.append(b)
    # --- Web ---
    na=0
    if os.path.exists(WEB):
        for l in open(WEB,encoding="utf-8"):
            r=json.loads(l)
            if not (r.get("texto") or "").strip(): continue
            na+=1
            a=autor_por_texto(r.get("titulo"), " ".join(r.get("categorias") or []))
            for i,chunk in enumerate(fragmentar_texto(r.get("texto"), 750)):
                b=frag_base(f"web:{r['id']}:{i:04d}", r["id"], "web", "articulo",
                            r.get("titulo"), r.get("url"), r.get("fecha"), a, r.get("idioma"))
                b.update({"texto": chunk})
                out.append(b)
    # --- Libros (cada .txt en libros/ es un libro; el nombre del archivo = título) ---
    # Autor: se toma de libros/_autores.json {titulo: autor}; si no está, "Br. David".
    autores_libros = {}
    ruta_autores = os.path.join(DIR_LIBROS, "_autores.json")
    if os.path.exists(ruta_autores):
        autores_libros = json.load(open(ruta_autores, encoding="utf-8"))
    nl=0
    for f in sorted(glob.glob(os.path.join(DIR_LIBROS, "*.txt"))):
        titulo=os.path.splitext(os.path.basename(f))[0]
        texto=open(f,encoding="utf-8").read()
        if not texto.strip(): continue
        nl+=1
        autor = autores_libros.get(titulo, "Br. David")
        for i,chunk in enumerate(fragmentar_texto(texto, 1000)):
            b=frag_base(f"libro:{titulo}:{i:04d}", titulo, "libro", "libro",
                        titulo, None, None, autor, "es")
            b.update({"texto": chunk})
            out.append(b)

    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA,"w",encoding="utf-8") as fo:
        for x in out: fo.write(json.dumps(x, ensure_ascii=False)+"\n")
    web=sum(1 for x in out if x["fuente"]=="web")
    yt=sum(1 for x in out if x["fuente"]=="youtube")
    lib=sum(1 for x in out if x["fuente"]=="libro")
    print(f"CORPUS ÚNICO: {len(out)} fragmentos  ->  YouTube: {yt} ({nv} videos) | "
          f"Web: {web} ({na} artículos) | Libros: {lib} ({nl} libros)")
    print(f"Guardado en {SALIDA}")

if __name__ == "__main__":
    main()

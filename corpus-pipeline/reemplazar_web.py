"""Reemplaza en el corpus los fragmentos que vienen de la web (fuente == "web") por una versión
nueva armada desde `web/articulos.jsonl` (o el archivo que se indique), con la ortografía ya
corregida en el sitio (etapa 7 del plan del sitio, 13/11/2026).

Qué hace:
  1. Lee corpus/fragmentos.jsonl y corpus/fragmentos_openai.npy (alineados por posición).
  2. Fragmenta cada entrada de la web con la misma regla de siempre (archivo/scripts/armar_corpus.py:
     frases, bloques de hasta 750 caracteres, se descartan los de menos de 40) y los mismos ids
     (`web:<id>:NNNN`, documento_id = id de WordPress).
  3. Conserva para cada documento el autor, el idioma y la fecha que ya tenía en el corpus (los autores
     los revisó Pato a mano); para entradas nuevas usa la heurística de armar_corpus.
  4. Reembebe solo los fragmentos web (text-embedding-3-small, 512 dims, como agregar_al_corpus.embed_todo).
  5. Reescribe el jsonl y el npy: los fragmentos no web quedan en su orden; el bloque web nuevo ocupa el
     lugar del bloque web viejo (arranca en la misma posición). Backup previo de los dos archivos.
  6. Imprime cuántas posiciones cambian, para saber desde dónde volver a subir a Supabase
     (`subir_embeddings.py --desde N`) y si sobran filas al final (`idx >= total nuevo`).

Uso:
    python reemplazar_web.py --probar                      # solo cuenta, no escribe ni embebe
    python reemplazar_web.py                               # usa web/articulos.jsonl
    python reemplazar_web.py --articulos web/articulos_nuevo.jsonl
"""
import argparse, importlib.util, json, os, shutil, sys
from datetime import datetime

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(BASE, "corpus", "fragmentos.jsonl")
NPY = os.path.join(BASE, "corpus", "fragmentos_openai.npy")


def _modulo(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


armar = _modulo("armar_corpus", os.path.join(BASE, "archivo", "scripts", "armar_corpus.py"))
agregar = _modulo("agregar_al_corpus", os.path.join(BASE, "agregar_al_corpus.py"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--articulos", default=os.path.join(BASE, "web", "articulos.jsonl"))
    ap.add_argument("--probar", action="store_true")
    args = ap.parse_args()

    with open(CORPUS, encoding="utf-8") as f:
        filas = [json.loads(l) for l in f]
    vec = np.load(NPY)
    assert len(filas) == vec.shape[0], f"corpus desalineado: {len(filas)} filas y {vec.shape[0]} vectores"

    with open(args.articulos, encoding="utf-8") as f:
        articulos = [json.loads(l) for l in f]

    # metadatos curados por documento (autor, idioma, fecha) desde el corpus actual
    meta = {}
    for r in filas:
        if r.get("fuente") == "web" and r["documento_id"] not in meta:
            meta[r["documento_id"]] = {"autor": r.get("autor"), "idioma": r.get("idioma"), "fecha": r.get("fecha")}

    nuevos = []
    docs_sin_frag = []
    for a in articulos:
        doc = str(a["id"])
        m = meta.get(doc)
        autor = m["autor"] if m else armar.autor_por_texto(a.get("titulo"), " ".join(a.get("categorias") or []))
        idioma = (m["idioma"] if m and m["idioma"] else a.get("idioma")) or "es"
        chunks = armar.fragmentar_texto(a.get("texto") or "", target=750)
        if not chunks:
            docs_sin_frag.append(doc)
        for i, c in enumerate(chunks):
            fr = armar.frag_base(f"web:{doc}:{i:04d}", doc, "web", "articulo", a.get("titulo"), a.get("url"),
                                 a.get("fecha"), autor, idioma)
            fr["texto"] = c
            nuevos.append(fr)

    pos_web = [i for i, r in enumerate(filas) if r.get("fuente") == "web"]
    inicio = pos_web[0] if pos_web else len(filas)
    viejos = len(pos_web)
    docs_viejos = {r["documento_id"] for r in filas if r.get("fuente") == "web"}
    docs_nuevos = {r["documento_id"] for r in nuevos}

    print(f"corpus actual: {len(filas)} fragmentos; web: {viejos} fragmentos en {len(docs_viejos)} documentos, bloque desde la posición {inicio}")
    print(f"web nueva: {len(nuevos)} fragmentos en {len(docs_nuevos)} documentos; entradas sin fragmentos: {len(docs_sin_frag)} {docs_sin_frag[:10]}")
    print(f"documentos que entran: {len(docs_nuevos - docs_viejos)}; que salen: {len(docs_viejos - docs_nuevos)} {sorted(docs_viejos - docs_nuevos)[:10]}")
    total_nuevo = len(filas) - viejos + len(nuevos)
    print(f"total nuevo: {total_nuevo} (antes {len(filas)}); volver a subir a Supabase desde {inicio}; "
          + (f"sobran {len(filas) - total_nuevo} filas al final (idx >= {total_nuevo})" if total_nuevo < len(filas) else "no sobra nada al final"))
    if args.probar:
        return

    print("embeddings de los fragmentos web nuevos...")
    vec_nuevos = agregar.embed_todo([r["texto"] for r in nuevos])
    assert vec_nuevos.shape == (len(nuevos), vec.shape[1])

    sello = datetime.now().strftime("%Y-%m-%d-%H%M")
    for p in (CORPUS, NPY):
        raiz, ext = os.path.splitext(p)
        shutil.copy(p, f"{raiz}.backup-{sello}{ext}")
    print(f"backups con sello {sello}")

    antes = [i for i in range(len(filas)) if i < inicio and filas[i].get("fuente") != "web"]
    despues = [i for i in range(len(filas)) if i >= inicio and filas[i].get("fuente") != "web"]
    filas_out = [filas[i] for i in antes] + nuevos + [filas[i] for i in despues]
    vec_out = np.concatenate([vec[antes], vec_nuevos, vec[despues]]).astype("float32")
    assert len(filas_out) == vec_out.shape[0] == total_nuevo

    with open(CORPUS, "w", encoding="utf-8") as f:
        for r in filas_out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    np.save(NPY, vec_out)
    print(f"escrito: {len(filas_out)} fragmentos, {vec_out.shape} vectores. Siguiente: copiar corpus/* a ChatbotVVAA y "
          f"`python subir_embeddings.py --desde {inicio}`" + (f" y borrar idx >= {total_nuevo}" if total_nuevo < len(filas) else ""))


if __name__ == "__main__":
    main()

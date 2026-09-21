"""
Búsqueda POR SIGNIFICADO sobre el corpus único (web + YouTube + libros), con filtros.

Modelo de embeddings: intfloat/multilingual-e5-base (abierto, multilingüe, local).

Uso:
  python buscar.py "TEXTO A BUSCAR" [opciones]

Opciones:
  --autor NOMBRE      filtra por autor (coincidencia parcial, ej: --autor "Br. David")
  --fuente FUENTE     solo una fuente: web | youtube | libro
  --desde FECHA       fecha mínima (YYYY o YYYY-MM-DD)
  --hasta FECHA       fecha máxima (YYYY o YYYY-MM-DD)
  --diverso           como máximo un resultado por documento (clips/artículos/libros variados)
  -n CANTIDAD         cuántos resultados mostrar (por defecto 8)

Ejemplos:
  python buscar.py "dia de la madre"
  python buscar.py "gratitud" --autor Grehan
  python buscar.py "el primer paso a la gratitud" --fuente libro
  python buscar.py "confiar en la vida" --autor "Br. David" --fuente libro
  python buscar.py "silencio" --fuente youtube --diverso
  python buscar.py "acompañar el duelo" --desde 2024 --hasta 2026
  python buscar.py "que es la gratitud" -n 12
"""
import json, sys, os, argparse
os.environ.setdefault("HF_HUB_OFFLINE", "1")   # usa el modelo ya descargado, sin salir a internet
import numpy as np
from sentence_transformers import SentenceTransformer

MODELO = "intfloat/multilingual-e5-base"
BASE = os.path.dirname(os.path.abspath(__file__))


def mmss(ms):
    s = int((ms or 0) / 1000); return f"{s//60:02d}:{s%60:02d}"


def main():
    ap = argparse.ArgumentParser(description="Búsqueda por significado sobre el corpus único.")
    ap.add_argument("consulta", nargs="+", help="lo que querés buscar")
    ap.add_argument("--autor", default=None, help="filtra por autor (coincidencia parcial)")
    ap.add_argument("--fuente", choices=["web", "youtube", "libro"], default=None, help="solo web, youtube o libro")
    ap.add_argument("--desde", default=None, help="fecha mínima YYYY o YYYY-MM-DD")
    ap.add_argument("--hasta", default=None, help="fecha máxima YYYY o YYYY-MM-DD")
    ap.add_argument("--diverso", action="store_true", help="máximo un resultado por documento")
    ap.add_argument("-n", type=int, default=8, help="cantidad de resultados")
    a = ap.parse_args()
    q = " ".join(a.consulta)

    frs = [json.loads(l) for l in open(os.path.join(BASE, "corpus", "fragmentos.jsonl"), encoding="utf-8")]
    emb = np.load(os.path.join(BASE, "corpus", "fragmentos_vectores.npy"))

    def pasa(f):
        if a.fuente and f.get("fuente") != a.fuente:
            return False
        if a.autor and a.autor.lower() not in (f.get("autor") or "").lower():
            return False
        fe = f.get("fecha") or ""
        if a.desde and fe and fe < a.desde:
            return False
        if a.hasta and fe and fe > a.hasta:
            return False
        return True

    idxs = [i for i, f in enumerate(frs) if pasa(f)]
    if not idxs:
        print("No hay fragmentos que cumplan esos filtros.")
        return

    model = SentenceTransformer(MODELO)
    qv = model.encode(["query: " + q], normalize_embeddings=True)[0]
    sims = emb[idxs] @ qv
    orden = np.argsort(-sims)

    filtros = [x for x in [
        f"autor~{a.autor}" if a.autor else None,
        f"fuente={a.fuente}" if a.fuente else None,
        f"desde={a.desde}" if a.desde else None,
        f"hasta={a.hasta}" if a.hasta else None,
        "diverso" if a.diverso else None] if x]
    cab = f'\nBúsqueda: "{q}"'
    if filtros:
        cab += "   [" + ", ".join(filtros) + "]"
    print(cab + f"   ({len(idxs)} fragmentos en el filtro)\n" + "=" * 62)

    vistos = set(); mostrados = 0
    for k in orden:
        i = idxs[int(k)]; f = frs[i]
        if a.diverso:
            if f["documento_id"] in vistos:
                continue
            vistos.add(f["documento_id"])
        fuente = f.get("fuente", "?")
        if fuente == "web":
            loc = "artículo web"
        elif fuente == "youtube":
            loc = f"CLIP {mmss(f['inicio_ms'])}-{mmss(f['fin_ms'])}"
        else:
            loc = "libro"
        meta = [fuente.upper(), f.get("autor") or "—", loc]
        if f.get("fecha"):
            meta.append(f.get("fecha"))
        print(f"\n[{sims[int(k)]:.2f}] " + " · ".join(meta))
        print(f"   {(f.get('titulo') or '')[:60]}")
        if f.get("url"):
            print(f"   {f.get('url')}")
        print(f'   "{(f.get("texto") or "")[:160]}..."')
        mostrados += 1
        if mostrados >= a.n:
            break


if __name__ == "__main__":
    main()

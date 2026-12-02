"""
Etiqueta cada fragmento del corpus con el TEMA y la FACETA más cercanos de la
taxonomía v0.2 (normalizada), usando los embeddings que YA tenemos.
No re-vectoriza el corpus: solo embebe las ~90 anclas de la taxonomía (unos centavos).

Qué agrega a cada fragmento:
  - tema            : el tema principal más cercano (o None si no supera el umbral)
  - tema_score      : qué tan cerca (0 a 1)
  - temas_sec       : otros temas que también aplican (por encima de un umbral menor)
  - faceta_id       : la faceta específica más cercana (ej. F007)
  - faceta          : descripción corta de esa faceta
  - faceta_score

Sirve para: (a) ver cuánto material cae en cada tema/faceta -> validar la taxonomía;
(b) habilitar filtros por tema/faceta en el buscador; (c) base para la ponderación
por procedencia y las distinciones (paso siguiente).

Correr (una vez), desde la carpeta fva-transcripcion:
    (poné tu OPENAI_API_KEY en clave.env, o en el entorno)
    python etiquetar_taxonomia_v2.py
Para solo verificar que lee bien la taxonomía, sin usar la API:
    python etiquetar_taxonomia_v2.py --dry
"""
import os, sys, json, time, urllib.request, urllib.error
from collections import Counter, defaultdict
import numpy as np
import openpyxl

BASE = os.path.dirname(os.path.abspath(__file__))
DRY = "--dry" in sys.argv

MODEL = "text-embedding-3-small"
DIM = 512
UMBRAL = 0.28          # mínimo para asignar un tema
UMBRAL_SEC = 0.30      # mínimo para listar un tema secundario
UMBRAL_FAC = 0.30      # mínimo para asignar una faceta

TAX = os.path.join(BASE, "analisis", "Taxonomia_v02_normalizada.xlsx")
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
VEC = os.path.join(BASE, "corpus", "fragmentos_openai.npy")
OUT = os.path.join(BASE, "corpus", "fragmentos_con_taxonomia.jsonl")


def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _col(headers, *nombres):
    """Encuentra el índice de una columna por su encabezado (tolerante)."""
    low = [(h or "").strip().lower() for h in headers]
    for n in nombres:
        for i, h in enumerate(low):
            if h == n or n in h:
                return i
    return None


def leer_taxonomia(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    # --- Temas ---
    ws = wb["Temas"] if "Temas" in wb.sheetnames else wb[wb.sheetnames[1]]
    filas = list(ws.iter_rows(values_only=True))
    h = filas[0]
    c_num = _col(h, "#")
    c_tema = _col(h, "tema principal", "tema")
    c_def = _col(h, "definición", "definicion")
    temas = []
    for row in filas[1:]:
        num = row[c_num] if (c_num is not None and c_num < len(row)) else None
        # solo filas de tema real: las que tienen número (1..6) en la columna "#"
        es_num = isinstance(num, (int, float)) or (isinstance(num, str) and num.strip().isdigit())
        if not es_num:
            continue
        nombre = (row[c_tema] or "").strip() if c_tema is not None and c_tema < len(row) else ""
        defi = (row[c_def] or "").strip() if c_def is not None and c_def < len(row) else ""
        if nombre and len(nombre) > 3:
            temas.append({"tema": nombre, "def": defi, "facetas_txt": []})
    # --- Facetas ---
    facetas = []
    if "Facetas" in wb.sheetnames:
        wsf = wb["Facetas"]
        filasf = list(wsf.iter_rows(values_only=True))
        hf = filasf[0]
        ci = _col(hf, "id")
        ct = _col(hf, "tema")
        cs = _col(hf, "subtema")
        cf = _col(hf, "faceta")
        cx = _col(hf, "texto y cita", "texto")
        for row in filasf[1:]:
            def g(c): return (row[c] or "").strip() if c is not None and c < len(row) else ""
            fid, tema, sub, fac, txt = g(ci), g(ct), g(cs), g(cf), g(cx)
            if not (fid or sub or fac or txt):
                continue
            desc = " · ".join(x for x in [sub, fac] if x)
            ancla = ". ".join(x for x in [sub, fac, txt] if x)[:2500]
            if not ancla.strip():
                continue
            fid = fid or f"F{len(facetas)+1:03d}"
            # IDs repetidos en la planilla (pasó con F067/F068 el 11/9): se les
            # agrega un sufijo para no mezclar dos facetas distintas bajo una clave.
            usados = {f["id"] for f in facetas}
            base_id, k = fid, 2
            while fid in usados:
                fid = f"{base_id}-{k}"; k += 1
            if fid != base_id:
                print(f"   ⚠ ID repetido en la planilla: {base_id} → lo anoto como {fid}")
            facetas.append({"id": fid, "tema": tema,
                            "desc": desc or (txt[:60] if txt else ""), "ancla": ancla,
                            "sin_texto": not txt.strip()})
            for t in temas:
                if t["tema"] == tema:
                    t["facetas_txt"].append(desc or txt[:80])
    return temas, facetas


def embed(textos):
    api = os.environ.get("OPENAI_API_KEY")
    body = json.dumps({"model": MODEL, "input": textos, "dimensions": DIM}).encode("utf-8")
    req = urllib.request.Request("https://api.openai.com/v1/embeddings", data=body,
        headers={"Authorization": "Bearer " + api, "Content-Type": "application/json"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return [e["embedding"] for e in json.load(r)["data"]]
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < 4:
                time.sleep(3 * (i + 1)); continue
            raise


def norm(M):
    M = np.array(M, dtype="float32")
    return M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-9)


def main():
    _cargar_env(os.path.join(BASE, "clave.env"))
    temas, facetas = leer_taxonomia(TAX)
    sin_texto = sum(1 for f in facetas if f["sin_texto"])
    print(f"Taxonomía v0.2: {len(temas)} temas, {len(facetas)} facetas.")
    if sin_texto:
        print(f"   ⚠ {sin_texto} facetas SIN texto: su ancla es solo la etiqueta (dos o tres palabras).\n"
              f"     Sus asignaciones van a ser débiles. Se reportan aparte al final.")
    for t in temas:
        print(f"   · {t['tema'][:50]:50} ({len(t['facetas_txt'])} facetas)")

    if DRY:
        print("\n[--dry] Solo verifiqué la lectura de la taxonomía. No se usó la API ni se etiquetó nada.")
        print("Ejemplos de facetas:")
        for f in facetas[:6]:
            print(f"   [{f['id']}] {f['tema'][:22]:22} | {f['desc'][:40]:40} | {f['ancla'][:60]}…")
        return

    api = os.environ.get("OPENAI_API_KEY")
    if not api or api.strip() in ("", "sk-PEGA-TU-KEY-ACA"):
        raise SystemExit("⚠ Falta tu API key. Ponela en clave.env (OPENAI_API_KEY=...).")
    print("Verificando la API key…")
    try:
        embed(["test"])
    except urllib.error.HTTPError as e:
        raise SystemExit("⚠ API key inválida (HTTP %s)." % e.code)
    print("✔ OK.\n")

    perfiles = [f"{t['tema']}. {t['def']} Facetas: {', '.join(t['facetas_txt'])}"[:3000] for t in temas]
    TV = norm(embed(perfiles))
    FV = norm(embed([f["ancla"] for f in facetas])) if facetas else None

    frs = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
    EMB = np.load(VEC)
    print(f"Corpus: {len(frs)} fragmentos. Etiquetando…")

    sim_t = EMB @ TV.T
    sim_f = EMB @ FV.T if FV is not None else None
    cont, docs, sintema = Counter(), defaultdict(set), 0
    cont_fac = Counter()

    # Dos formas de asignar el TEMA:
    #   faceta  (DEFAULT desde el 11/9): el tema se hereda de la faceta más cercana. Como
    #                         las 111 facetas tienen cita textual, el ancla es texto real
    #                         de Br. David y no depende del largo del perfil.
    #   perfil  (--tema-por-perfil): el fragmento se compara contra un perfil largo por
    #                         tema (nombre + definición + etiquetas de sus facetas). Sensible
    #                         a cuán largo quedó escrito cada tema en la planilla: el 11/9
    #                         mandó el 33,7% del corpus a "El Misterio" solo porque ese tema
    #                         tenía las etiquetas más largas. Por faceta dio 13,1%.
    # Cómo se eligió: la trilogía Detenernos/Mirar/Responder cae en Gratitud como tema nº1
    # con los dos métodos, pero el de perfil infla los temas con etiquetas largas.
    POR_FACETA = ("--tema-por-perfil" not in sys.argv) and sim_f is not None
    print(f"Asignación de tema: {'por faceta más cercana' if POR_FACETA else 'por perfil de tema'}")

    for i, f in enumerate(frs):
        st = sim_t[i]
        b = int(st.argmax())
        # facetas primero, porque en modo faceta el tema sale de acá
        bf, sf_b = None, 0.0
        if sim_f is not None:
            sf = sim_f[i]; bf = int(sf.argmax()); sf_b = float(sf[bf])
            if sf_b >= UMBRAL_FAC:
                f["faceta_id"] = facetas[bf]["id"]
                f["faceta"] = facetas[bf]["desc"]
                f["faceta_score"] = round(sf_b, 3)
                cont_fac[facetas[bf]["id"]] += 1
        if POR_FACETA:
            if sf_b >= UMBRAL_FAC:
                tema = facetas[bf]["tema"]
                f["tema"] = tema; f["tema_score"] = round(sf_b, 3)
                f["tema_metodo"] = "faceta"
                cont[tema] += 1; docs[tema].add(f.get("documento_id"))
            else:
                f["tema"] = None; sintema += 1
            # los temas secundarios siguen saliendo del perfil, como referencia
            f["temas_sec"] = [temas[j]["tema"] for j in np.argsort(-st)
                              if temas[j]["tema"] != f.get("tema") and st[j] >= UMBRAL_SEC][:2]
        else:
            if st[b] < UMBRAL:
                f["tema"] = None; sintema += 1
            else:
                f["tema"] = temas[b]["tema"]; f["tema_score"] = round(float(st[b]), 3)
                f["tema_metodo"] = "perfil"
                f["temas_sec"] = [temas[j]["tema"] for j in np.argsort(-st)
                                  if j != b and st[j] >= UMBRAL_SEC][:2]
                cont[temas[b]["tema"]] += 1; docs[temas[b]["tema"]].add(f.get("documento_id"))

    with open(OUT, "w", encoding="utf-8") as fo:
        for f in frs:
            fo.write(json.dumps(f, ensure_ascii=False) + "\n")

    print("\n=== COBERTURA por tema  (fragmentos | documentos únicos | %) ===")
    for t in temas:
        n = t["tema"]
        print(f"  {cont[n]:6} | {len(docs[n]):5} | {100*cont[n]/len(frs):5.1f}%  ·  {n[:48]}")
    print(f"  {sintema:6} |       |        ·  (sin tema, bajo el umbral {UMBRAL})")
    # --- Test de sanidad: ¿los libros caen en el tema que les corresponde? ---
    # No es una métrica formal; es un chequeo de que la asignación tiene sentido.
    # Solo libros de UN tema. "Confiar plenamente en la vida" NO sirve de test:
    # es una compilación por capítulos (el cap. 1 es "Detenerse, mirar y responder")
    # y su título no define su contenido. El 11/9 se probó y daba 7% a Confianza
    # por eso, no por un fallo del método.
    LIBROS_TEST = {
        "Detenernos - El primer paso a la gratitud": "Gratitud como",
        "Mirar - El segundo paso a la gratitud": "Gratitud como",
        "Responder - El tercer paso a la gratitud": "Gratitud como",
    }
    print("\n=== TEST DE SANIDAD: libros de un solo tema vs. tema esperado ===")
    for libro, esperado in LIBROS_TEST.items():
        fl = [f for f in frs if f.get("fuente") == "libro" and f.get("documento_id") == libro]
        if not fl:
            continue
        por_tema = Counter((f.get("tema") or "(sin tema)")[:28] for f in fl)
        ok = sum(1 for f in fl if (f.get("tema") or "").startswith(esperado))
        top = ", ".join(f"{t} {n}" for t, n in por_tema.most_common(3))
        print(f"  {libro[:42]:42} {ok:>4}/{len(fl):<4} al esperado ({100*ok/len(fl):4.0f}%)  ·  top: {top}")

    con_texto = [f for f in facetas if not f["sin_texto"]]
    print(f"\nFacetas con al menos 1 fragmento: {len(cont_fac)}/{len(facetas)}"
          f"  (con texto: {sum(1 for f in con_texto if cont_fac[f['id']])}/{len(con_texto)})")
    print(f"Total: {len(frs)} | etiquetados con tema: {len(frs)-sintema} "
          f"({100*(len(frs)-sintema)/len(frs):.1f}%)")
    print(f"Guardado: {OUT}")

    # Histórico: una línea por corrida, para comparar antes/después de cada versión
    # de la taxonomía sin depender de la memoria de nadie.
    import datetime
    hist = os.path.join(BASE, "analisis", "etiquetado-historico.jsonl")
    registro = {
        "fecha": datetime.datetime.now().isoformat(timespec="seconds"),
        "metodo_tema": "faceta" if POR_FACETA else "perfil",
        "temas": len(temas), "facetas": len(facetas), "facetas_sin_texto": sin_texto,
        "fragmentos": len(frs), "con_tema": len(frs) - sintema,
        "pct_con_tema": round(100 * (len(frs) - sintema) / len(frs), 1),
        "facetas_con_material": len(cont_fac),
        "por_tema": {t["tema"][:60]: {"fragmentos": cont[t["tema"]],
                                       "pct": round(100 * cont[t["tema"]] / len(frs), 1)}
                     for t in temas},
    }
    with open(hist, "a", encoding="utf-8") as fo:
        fo.write(json.dumps(registro, ensure_ascii=False) + "\n")
    print(f"Histórico: {hist}")


if __name__ == "__main__":
    main()

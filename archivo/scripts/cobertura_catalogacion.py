"""
Cobertura del esquema de catalogacion (metodologia Guada/Edu) sobre el corpus actual.
SOLO MIDE. No completa campos, no infiere, no propone.

La pregunta que responde con numeros:
  de los 15 campos que releva la Fase 2 de la metodologia, cuantos ya se llenan
  con datos que estan en el corpus, cuantos hay que ir a buscar afuera, y cuantos
  son decision humana. Y sobre todo: cuanto material queda sin cubrir en cada uno.

Reglas de la medicion:
  - Un campo se cuenta CUBIERTO solo si hay un dato concreto en el documento.
    Vacio, None o string vacio = NO cubierto. No se rellena con defaults.
  - Los campos que la metodologia marca como interpretativos (comentario
    hermeneutico, descripcion, palabras clave) se reportan como NO DERIVABLES del
    corpus: no se estiman, se listan como trabajo humano.
  - "autor" se mide aparte y por fuente, porque es el hueco conocido.
  - El idioma declarado se CONTRASTA contra el idioma detectado del texto real.
    Si no coinciden, se reporta: es un dato mal cargado, no una opinion.

Correr desde la carpeta fva-transcripcion:
    python cobertura_catalogacion.py
"""
import os, re, json, hashlib, unicodedata
from collections import defaultdict, Counter

BASE = os.path.dirname(os.path.abspath(__file__))
CANDIDATOS = [os.path.join(BASE, "corpus", "fragmentos_con_taxonomia.jsonl"),
              os.path.join(BASE, "corpus", "fragmentos.jsonl")]
OUT = os.path.join(BASE, "analisis", "cobertura-catalogacion.json")

STOP = {
    "es": "de la que el en y a los del se las por un para con no una su al lo como mas pero sus le ya o este si porque esta entre cuando muy sin sobre",
    "en": "the of and to in a is that it for was as with on be by not this are from at or an but have has had they you we all which their there",
    "de": "der die und in den von zu das mit sich des auf fur ist im dem nicht ein eine als auch es an werden aus er hat dass sie nach wird bei",
    "it": "di che e il la per un in una non sono mi si ma con le ha come io ci se da lo cosa questo tutto qui piu quando",
}
STOP = {k: set(v.split()) for k, v in STOP.items()}


def norm_txt(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9\s]+", " ", re.sub(r"\s+", " ", s)).strip()


def detectar_idioma(texto):
    pal = norm_txt(texto).split()
    if len(pal) < 80:
        return None, 0.0
    m = pal[:20000]
    p = {k: sum(1 for w in m if w in v) / len(m) for k, v in STOP.items()}
    o = sorted(p.items(), key=lambda x: -x[1])
    return o[0][0], round(o[0][1] - o[1][1], 4)


def lleno(v):
    """Un campo esta cubierto solo si trae contenido real."""
    if v is None:
        return False
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, (list, tuple, dict, set)):
        return len(v) > 0
    return True


# Campo de la metodologia -> como se cubre hoy.
#   ("corpus", <campo>)   se lee directo del corpus
#   ("derivado", <fn>)    se calcula del texto que ya tenemos
#   ("externo", motivo)   hay que verificarlo contra fuentes externas
#   ("humano", motivo)    es decision curatorial, no se automatiza
CAMPOS = [
    ("1. Nombre del archivo / id",        ("corpus", "documento_id")),
    ("2. Presencia de titulo",            ("corpus", "titulo")),
    ("3. Titulo (original o propuesto)",  ("corpus", "titulo")),
    ("4. Estado de publicacion",          ("externo", "requiere cotejo bibliografico; la metodologia prohibe inferirlo por ausencia")),
    ("5. Datos bibliograficos",           ("externo", "solo si figuran explicitos en el documento")),
    ("6. Cantidad de palabras",           ("derivado", "palabras")),
    ("7. Genero / tipologia documental",  ("corpus", "tipo")),
    ("8. Temas / conceptos principales",  ("corpus", "tema")),
    ("9. Palabras clave",                 ("humano", "la metodologia pide relevancia, no frecuencia")),
    ("10. Descripcion breve",             ("humano", "redaccion descriptiva por documento")),
    ("11. Comentario interpretativo",     ("humano", "hermeneutico por definicion")),
    ("12. Fecha de creacion",             ("corpus", "fecha")),
    ("13. Autores / participantes",       ("corpus", "autor")),
    ("14. Idioma",                        ("corpus", "idioma")),
    ("15. Estado del texto",              ("externo", "completo/borrador/fragmento: se juzga sobre el archivo original, no sobre el fragmento")),
    ("+ Duplicados / versiones",          ("derivado", "hash")),
]


def main():
    ruta = next((p for p in CANDIDATOS if os.path.exists(p)), None)
    if not ruta:
        raise SystemExit("No encuentro corpus/fragmentos*.jsonl")
    print(f"Leyendo {os.path.basename(ruta)} …")

    # --- agregar fragmentos a DOCUMENTOS (la catalogacion es por documento) ---
    docs = {}
    nfrag = 0
    for linea in open(ruta, encoding="utf-8"):
        f = json.loads(linea)
        nfrag += 1
        k = (f.get("fuente"), str(f.get("documento_id")))
        d = docs.get(k)
        if d is None:
            d = docs[k] = {"fuente": f.get("fuente"), "documento_id": f.get("documento_id"),
                           "titulo": f.get("titulo"), "url": f.get("url"),
                           "fecha": f.get("fecha"), "autor": f.get("autor"),
                           "idioma": f.get("idioma"), "tipo": f.get("tipo"),
                           "tema": f.get("tema"), "textos": [], "n_frag": 0}
        d["n_frag"] += 1
        d["textos"].append(f.get("texto") or "")
        if not lleno(d.get("tema")) and lleno(f.get("tema")):
            d["tema"] = f.get("tema")
    for d in docs.values():
        d["texto"] = " ".join(d.pop("textos"))
        d["palabras"] = len(d["texto"].split())
        d["hash"] = hashlib.sha1(norm_txt(d["texto"]).encode()).hexdigest()

    total = len(docs)
    fuentes = sorted({d["fuente"] for d in docs.values()})
    print(f"{nfrag} fragmentos  ->  {total} documentos  ({', '.join(fuentes)})\n")

    # --- cobertura campo por campo, total y por fuente ---
    filas = []
    for etiqueta, (clase, ref) in CAMPOS:
        por_fuente = {}
        for fu in fuentes:
            sub = [d for d in docs.values() if d["fuente"] == fu]
            if clase == "corpus":
                n = sum(1 for d in sub if lleno(d.get(ref)))
            elif clase == "derivado":
                n = len(sub)  # se calcula del texto: cobertura total por definicion
            else:
                n = 0
            por_fuente[fu] = (n, len(sub))
        n_tot = sum(v[0] for v in por_fuente.values())
        filas.append({"campo": etiqueta, "clase": clase, "referencia": ref,
                      "cubiertos": n_tot, "total": total,
                      "pct": round(100 * n_tot / total, 1) if total else 0.0,
                      "por_fuente": {k: {"cubiertos": v[0], "total": v[1],
                                         "pct": round(100 * v[0] / v[1], 1) if v[1] else 0.0}
                                     for k, v in por_fuente.items()}})

    ancho = max(len(f["campo"]) for f in filas)
    print("=== COBERTURA POR CAMPO (documentos) ===")
    print(f"{'campo':{ancho}}  {'clase':9} {'cubierto':>9}  " + "  ".join(f"{f:>9}" for f in fuentes))
    for f in filas:
        pf = "  ".join(f"{f['por_fuente'][fu]['pct']:>8.1f}%" for fu in fuentes)
        print(f"{f['campo']:{ancho}}  {f['clase']:9} {f['pct']:>8.1f}%  {pf}")

    print("\n  clase corpus   = ya esta en el dato")
    print("  clase derivado = se calcula del texto que ya tenemos")
    print("  clase externo  = hay que verificarlo contra fuentes (no se infiere)")
    print("  clase humano   = decision curatorial del equipo")

    # --- el hueco conocido: autor / procedencia ---
    print("\n=== AUTOR / PROCEDENCIA (el hueco a cerrar) ===")
    faltantes = defaultdict(list)
    for d in docs.values():
        if not lleno(d.get("autor")):
            faltantes[d["fuente"]].append(d)
    for fu in fuentes:
        sub = [d for d in docs.values() if d["fuente"] == fu]
        n = len(faltantes[fu])
        frags = sum(d["n_frag"] for d in faltantes[fu])
        print(f"  {fu:9} {n:>5} de {len(sub):>5} documentos sin autor "
              f"({100*n/len(sub) if sub else 0:.1f}%)  ·  {frags} fragmentos afectados")
    n_tot = sum(len(v) for v in faltantes.values())
    print(f"  {'TOTAL':9} {n_tot:>5} de {total:>5} documentos ({100*n_tot/total if total else 0:.1f}%)")

    # --- contraste idioma declarado vs. detectado ---
    print("\n=== IDIOMA: declarado vs. detectado en el texto real ===")
    choques, sin_dato, ok, cortos = [], 0, 0, 0
    for d in docs.values():
        det, margen = detectar_idioma(d["texto"])
        if det is None:
            cortos += 1
            continue
        decl = (d.get("idioma") or "").strip().lower()[:2]
        if not decl:
            sin_dato += 1
        elif decl == det:
            ok += 1
        elif margen >= 0.02:
            choques.append({"documento_id": d["documento_id"], "fuente": d["fuente"],
                            "titulo": (d.get("titulo") or "")[:70],
                            "declarado": decl, "detectado": det, "margen": margen})
    print(f"  coinciden: {ok} · sin idioma cargado: {sin_dato} · texto muy corto: {cortos}")
    print(f"  NO coinciden (dato mal cargado): {len(choques)}")
    for c in choques[:15]:
        print(f"    [{c['fuente']}] {c['titulo']:70} decl={c['declarado']} det={c['detectado']}")

    # --- duplicados exactos dentro del corpus ---
    porhash = defaultdict(list)
    for d in docs.values():
        porhash[d["hash"]].append(f"{d['fuente']}:{d['documento_id']}")
    dups = [v for v in porhash.values() if len(v) > 1]
    print(f"\n=== DUPLICADOS EXACTOS EN EL CORPUS: {len(dups)} grupos ===")
    for g in dups[:15]:
        print("  " + " == ".join(g[:4]) + (" …" if len(g) > 4 else ""))

    # --- que tipologias hay realmente (campo 7) ---
    print("\n=== TIPOLOGIA DOCUMENTAL PRESENTE (campo 7) ===")
    for (fu, tp), n in sorted(Counter((d["fuente"], d["tipo"]) for d in docs.values()).items()):
        print(f"  {fu:9} {str(tp):12} {n:>6} documentos")

    datos = {"corpus": os.path.basename(ruta), "fragmentos": nfrag, "documentos": total,
             "cobertura": filas,
             "sin_autor": {fu: len(faltantes[fu]) for fu in fuentes},
             "idioma_no_coincide": choques,
             "duplicados_exactos": dups}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fo:
        json.dump(datos, fo, ensure_ascii=False, indent=2)
    print(f"\nGuardado: {OUT}")


if __name__ == "__main__":
    main()

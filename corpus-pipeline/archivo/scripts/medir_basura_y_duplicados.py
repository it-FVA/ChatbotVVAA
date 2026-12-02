"""
MEDIR BASURA Y DUPLICADOS — solo cuenta, no toca el corpus.

Responde con números dos cosas que aparecieron leyendo resultados reales del
buscador (ver SUGERENCIAS.md §13 y §14):

  1. ¿Cuánta "basura" hay en el corpus que los filtros actuales NO atrapan?
     - solapas / biografías ("co-fundador de www…", "visitantes diarios")
     - pies de artículo ("También te puede interesar", "reproducido con permiso")
     - datos de catálogo (ISBN, "1a ed.", "Impreso en")
     Cuenta cuántos fragmentos matchea cada patrón candidato y muestra ejemplos,
     para decidir con evidencia si vale la pena agregarlo al filtro y con qué
     riesgo de filtrar de más.

  2. ¿Cuántos duplicados hay que el dedup por documento no ve?
     - documentos con el mismo título dentro de la misma fuente
     - documentos con el mismo texto completo
     - fragmentos con el mismo texto en documentos DISTINTOS
       (ej. un artículo web que reproduce una página de libro)

Correr desde la carpeta fva-transcripcion:
    python medir_basura_y_duplicados.py

Salida: por pantalla, y analisis/basura-y-duplicados.json con todos los casos.
"""
import os, re, json, hashlib, unicodedata
from collections import defaultdict, Counter

BASE = os.path.dirname(os.path.abspath(__file__))
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
OUT = os.path.join(BASE, "analisis", "basura-y-duplicados.json")

# --- filtros que YA aplica la app (copiados de nucleo.py) ---
JUNK_ACTUAL = re.compile(r"(suscr[íi]b|clic[k]?\s*(aqu[íi]|ac[áa])|haz\s*clic|hac[ée]\s*clic|inscrib[íi]|"
                         r"para mayor informaci|hasta la pr[óo]xima|dejo un momento a solas|"
                         r"los invito a volver|d[ée]jen(me)? sus comentarios|gracias por (acompañ|hacerme compañ)|"
                         r"much[íi]sim[ao]s?\s+gracias|un placer|nos vemos|desmute|pongan? las? c[áa]mara|"
                         r"una peque[ñn]a encuesta|levant[áa]?\s+la\s+mano|cerr[áa]\s+los\s+ojos|inhal|exhal|"
                         r"vamos a (dejar|girar|movernos)|hacia el otro lado|en c[áa]mara lenta|un par de giros)", re.I)


def es_indice_actual(t):
    nums = len(re.findall(r"\b\d{1,3}\b", t))
    marc = len(re.findall(r"\b\d{1,3}\s*[-–.]", t))
    pal = max(len(t.split()), 1)
    return (nums >= 6 and nums / pal > 0.18) or marc >= 5


# --- patrones CANDIDATOS (todavía no se aplican en ningún lado) ---
CANDIDATOS = {
    "solapa_bio":      r"co-?fundador de www|visitantes diarios|es autor de (numerosos|varios) libros|naci[óo] en \d{4}|monje benedictino,? nacido",
    "pie_web":         r"tambi[ée]n te puede interesar|art[íi]culo reproducido con permiso|reproducido con autorizaci[óo]n|fuente:\s*https?://|leer m[áa]s\b|ver m[áa]s\b|compartir en (facebook|twitter|whatsapp)",
    "catalogo":        r"\bISBN\b|1a\.? ed|impreso en|hecho el dep[óo]sito|dep[óo]sito que marca la ley|todos los derechos reservados|cdd \d",
    "url_suelta":      r"https?://\S+|www\.\S+\.(org|com|net)",
    "creditos":        r"traducci[óo]n( al español)?:|fotograf[íi]as?:|dise[ñn]o( de tapa)?:|correcci[óo]n de textos",
}
CANDIDATOS = {k: re.compile(v, re.I) for k, v in CANDIDATOS.items()}


def norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]+", " ", s)).strip()


def h(s):
    return hashlib.sha1(s.encode()).hexdigest()


def main():
    frs = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
    print(f"Corpus: {len(frs)} fragmentos\n")

    # ====================================================== 1. BASURA
    print("=== 1. BASURA ===\n")
    ya = sum(1 for f in frs if JUNK_ACTUAL.search(f.get("texto") or ""))
    ind = sum(1 for f in frs if es_indice_actual(f.get("texto") or ""))
    print(f"Filtros actuales de la app (ya se excluyen al buscar):")
    print(f"  JUNK       {ya:>6} fragmentos")
    print(f"  índices    {ind:>6} fragmentos\n")

    print("Patrones candidatos (NO se aplican todavía):")
    print(f"  {'patrón':14}{'fragmentos':>11}{'docs':>7}   de los cuales YA filtrados")
    basura = {}
    for nombre, pat in CANDIDATOS.items():
        hits = [f for f in frs if pat.search(f.get("texto") or "")]
        ya_filtrados = sum(1 for f in hits
                           if JUNK_ACTUAL.search(f.get("texto") or "") or es_indice_actual(f.get("texto") or ""))
        docs = len({(f["fuente"], f["documento_id"]) for f in hits})
        por_fuente = Counter(f["fuente"] for f in hits)
        basura[nombre] = {
            "fragmentos": len(hits), "documentos": docs, "ya_filtrados": ya_filtrados,
            "por_fuente": dict(por_fuente),
            "ejemplos": [{"id": f["fragmento_id"], "titulo": (f.get("titulo") or "")[:60],
                          "texto": re.sub(r"\s+", " ", f.get("texto") or "")[:160]}
                         for f in hits[:6]],
        }
        pf = ", ".join(f"{k} {v}" for k, v in por_fuente.most_common())
        print(f"  {nombre:14}{len(hits):>11}{docs:>7}   {ya_filtrados:>4}     ({pf})")

    print("\nEjemplos por patrón (para juzgar si es basura de verdad o contenido legítimo):")
    for nombre, d in basura.items():
        print(f"\n  [{nombre}]")
        for e in d["ejemplos"][:3]:
            print(f"    · {e['titulo']:45} | {e['texto'][:110]}…")

    # ====================================================== 2. DUPLICADOS
    print("\n\n=== 2. DUPLICADOS ===\n")

    # 2a. mismo título dentro de la misma fuente, distinto documento_id
    por_titulo = defaultdict(set)
    for f in frs:
        por_titulo[(f["fuente"], norm(f.get("titulo") or ""))].add(str(f["documento_id"]))
    mismo_titulo = {k: sorted(v) for k, v in por_titulo.items() if len(v) > 1 and k[1]}
    print(f"2a. Mismo título en la misma fuente, distinto documento_id: {len(mismo_titulo)} títulos")
    for (fu, tit), docs in list(mismo_titulo.items())[:8]:
        print(f"    [{fu}] {tit[:55]:55} → {len(docs)} documentos")

    # 2b. mismo texto COMPLETO de documento
    texto_doc = defaultdict(list)
    for f in frs:
        texto_doc[(f["fuente"], str(f["documento_id"]))].append(norm(f.get("texto") or ""))
    hash_doc = defaultdict(list)
    for k, partes in texto_doc.items():
        hash_doc[h(" ".join(partes))].append(k)
    docs_identicos = [v for v in hash_doc.values() if len(v) > 1]
    print(f"\n2b. Documentos con texto completo idéntico: {len(docs_identicos)} grupos")
    for g in docs_identicos[:8]:
        print("    " + "  ==  ".join(f"{fu}:{d}" for fu, d in g[:3]))

    # 2c. mismo fragmento en documentos distintos (texto normalizado idéntico)
    hash_frag = defaultdict(list)
    for f in frs:
        t = norm(f.get("texto") or "")
        if len(t) >= 80:                      # ignorar fragmentos muy cortos
            hash_frag[h(t)].append(f)
    cruzados = []
    for grupo in hash_frag.values():
        docs = {(f["fuente"], str(f["documento_id"])) for f in grupo}
        if len(docs) > 1:
            cruzados.append(grupo)
    n_frag_cruz = sum(len(g) for g in cruzados)
    print(f"\n2c. Fragmentos idénticos en documentos DISTINTOS: {len(cruzados)} grupos, "
          f"{n_frag_cruz} fragmentos")
    tipos = Counter(tuple(sorted({f['fuente'] for f in g})) for g in cruzados)
    for combo, n in tipos.most_common():
        print(f"    {' + '.join(combo):22} {n:>5} grupos")
    print("    ejemplos:")
    for g in cruzados[:6]:
        srcs = " | ".join(f"{f['fuente']}:{(f.get('titulo') or '')[:35]}" for f in g[:3])
        print(f"      {srcs}")

    # 2d. mismo ARRANQUE de fragmento (primeros 120 chars) en documentos distintos:
    #     atrapa reproducciones con diferencias al final (recortes distintos)
    pref = defaultdict(list)
    for f in frs:
        t = norm(f.get("texto") or "")
        if len(t) >= 120:
            pref[t[:120]].append(f)
    cruz_pref = [g for g in pref.values() if len({(f["fuente"], str(f["documento_id"])) for f in g}) > 1]
    print(f"\n2d. Mismo arranque (120 chars) en documentos distintos: {len(cruz_pref)} grupos "
          f"(incluye los de 2c; la diferencia son reproducciones parciales)")

    # ====================================================== guardar
    datos = {
        "fragmentos": len(frs),
        "basura": {"filtro_actual_junk": ya, "filtro_actual_indices": ind, "candidatos": basura},
        "duplicados": {
            "mismo_titulo": [{"fuente": fu, "titulo": tit, "documentos": docs}
                             for (fu, tit), docs in mismo_titulo.items()],
            "documentos_identicos": [[f"{fu}:{d}" for fu, d in g] for g in docs_identicos],
            "fragmentos_cruzados": [[{"id": f["fragmento_id"], "fuente": f["fuente"],
                                      "titulo": (f.get("titulo") or "")[:60]} for f in g]
                                    for g in cruzados],
            "mismo_arranque_grupos": len(cruz_pref),
        },
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fo:
        json.dump(datos, fo, ensure_ascii=False, indent=2)
    print(f"\nGuardado: {OUT}")
    print("\nNada se filtró ni se borró. Con estos números se decide si conviene\n"
          "agregar patrones al filtro o un dedup por contenido, y con qué riesgo.")


if __name__ == "__main__":
    main()

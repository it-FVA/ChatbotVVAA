"""
BANCO DE PRUEBAS — T1 del plan de búsqueda.

Corre el conjunto dorado contra el buscador y reporta recall@10, recall@20 y MRR.
Un comando, y guarda histórico para comparar configuraciones entre sí.

    python banco_de_pruebas.py                        # las 3 configuraciones, como la app
    python banco_de_pruebas.py --autor "Br. David"    # igual que se generó el set dorado
    python banco_de_pruebas.py --crudo                # sin los filtros de la app
    python banco_de_pruebas.py --sin-api              # solo BM25, no toca OpenAI

Configuraciones:
    vectorial   lo que usa la app hoy (embeddings OpenAI)
    bm25        palabra exacta
    hibrida     fusión RRF de las dos

------------------------------------------------------------------------------
CÓMO BUSCA LA APP (replicado acá; ver nucleo.py del repo ChatbotVVAA)

La app NO devuelve los N fragmentos más parecidos. Antes de cortar:
  1. descarta fragmentos con frases basura (saludos, "suscribite", indicaciones
     de meditación guiada)                                  -> JUNK
  2. descarta páginas de índice y datos de catálogo         -> _es_indice
  3. si se pidió un autor, filtra por autor
  4. DEDUPLICA POR DOCUMENTO: un solo fragmento por documento_id

El paso 4 es el que más cambia el resultado. Sin él, el "top 10" puede ser
10 fragmentos del mismo libro; con él, son 10 documentos distintos.

También replicado:
  5. búsqueda bilingüe: la app traduce la consulta al inglés (gpt-4o-mini) y se
     queda con el máximo de las dos similitudes. Br. David habla mucho en inglés.
     Se puede apagar con --sin-bilingue para ver cuánto aporta.

NO está replicado, a propósito:
  · el reranker casero por LLM que reordena los candidatos finales.
Por eso esto mide la RECUPERACIÓN, que es la capa sobre la que opera T2. El
reranker (T3) no se puede medir contra este set dorado: los pasajes de
referencia son su propia salida.
------------------------------------------------------------------------------

ADVERTENCIA DE MÉTODO — leer antes de citar cualquier número:
    Los pasajes "correctos" del borrador del set dorado los propuso el propio
    sistema. Medir contra candidatos que generó el sistema es medirlo contra sí
    mismo. El script detecta si la columna Validación está vacía y marca los
    resultados como NO VÁLIDOS COMO LÍNEA DE BASE.

Qué cuenta como acierto — se reportan dos criterios:
    · por frase     el fragmento contiene la frase distintiva (criterio estricto,
                    es el que fija la hoja de Instrucciones del set dorado)
    · por documento el fragmento pertenece al documento donde vive esa frase
                    (criterio laxo: para componer una pieza, traer el documento
                    correcto ya sirve aunque el recorte no sea idéntico)

Requisitos:
    pip install rank_bm25 numpy
    Para 'vectorial' e 'hibrida': OPENAI_API_KEY en clave.env o en el entorno.
"""
import os, re, sys, csv, json, time, unicodedata, argparse
import urllib.request, urllib.error
from datetime import datetime

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
VEC = os.path.join(BASE, "corpus", "fragmentos_openai.npy")
ORO = os.path.join(BASE, "analisis", "Set-dorado-BORRADOR.xlsx - Borrador.csv")
HIST = os.path.join(BASE, "analisis", "banco-pruebas-historico.jsonl")

MODEL = "text-embedding-3-small"
DIM = 512
# La app recorre TODO el ranking hasta juntar sus candidatos (for k in orden: …),
# no un tope. Con filtro de autor + dedup por documento, cortar antes deja
# consultas con menos de K_MAX resultados y hunde el recall sin que sea culpa
# del buscador. 0 = sin tope, igual que la app.
CRUDOS = 0
K_MAX = 20            # profundidad que se evalúa
RRF_K = 60
PREFIJO_FRASE = 60

VALIDA_OK = {"ok", "cambiar"}     # 'cambiar' = "sirve pero hay uno mejor"

# --- copiado literal de nucleo.py para replicar el filtrado de la app ---
JUNK = re.compile(r"(suscr[íi]b|clic[k]?\s*(aqu[íi]|ac[áa])|haz\s*clic|hac[ée]\s*clic|inscrib[íi]|"
                  r"para mayor informaci|hasta la pr[óo]xima|dejo un momento a solas|"
                  r"los invito a volver|d[ée]jen(me)? sus comentarios|gracias por (acompañ|hacerme compañ)|"
                  r"much[íi]sim[ao]s?\s+gracias|un placer|nos vemos|desmute|pongan? las? c[áa]mara|"
                  r"una peque[ñn]a encuesta|levant[áa]?\s+la\s+mano|cerr[áa]\s+los\s+ojos|inhal|exhal|"
                  r"vamos a (dejar|girar|movernos)|hacia el otro lado|en c[áa]mara lenta|un par de giros)", re.I)

_STOP_AUTOR = {"brother", "hermano", "dr", "doctor", "sr", "del", "los", "las"}


def _es_indice(t):
    nums = len(re.findall(r"\b\d{1,3}\b", t))
    marc = len(re.findall(r"\b\d{1,3}\s*[-–.]", t))
    pal = max(len(t.split()), 1)
    return (nums >= 6 and nums / pal > 0.18) or marc >= 5


def _coincide_autor(fautor, pedido):
    fa = (fautor or "").lower()
    claves = [w for w in re.split(r"[^a-záéíóúñ]+", (pedido or "").lower())
              if len(w) >= 3 and w not in _STOP_AUTOR]
    return any(w in fa for w in claves) if claves else True


# ---------------------------------------------------------------- utilidades

def norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]+", " ", s)).strip()


def abrir_texto(path):
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            with open(path, encoding=enc, newline="") as f:
                return f.read(), enc
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"No pude decodificar {path}")


def cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# ------------------------------------------------------------ conjunto dorado

def cargar_conjunto_dorado(path):
    texto, enc = abrir_texto(path)
    primera = texto.split("\n")[0]
    delim = ";" if primera.count(";") > primera.count(",") else ","
    filas = list(csv.DictReader(texto.splitlines(), delimiter=delim))
    if not filas:
        raise SystemExit("El set dorado está vacío.")

    def col(fila, *nombres):
        for n in nombres:
            for k in fila:
                if k and n in k.strip().lower():
                    return (fila[k] or "").strip()
        return ""

    consultas, actual, hay_validacion = [], None, False
    for fila in filas:
        n = col(fila, "n°", "nro", "#")
        consulta = col(fila, "consulta")
        if n and consulta:
            actual = {"n": n, "consulta": consulta,
                      "tipo": col(fila, "tipo").lower(),
                      "dificultad": col(fila, "dificultad").lower(),
                      "oro": []}
            consultas.append(actual)
        if actual is None:
            continue
        frase = col(fila, "frase distintiva", "frase")
        if not frase:
            continue
        val = col(fila, "validaci").lower()
        if val:
            hay_validacion = True
        actual["oro"].append({"frase": frase, "validacion": val,
                              "titulo": col(fila, "título del contenido", "titulo"),
                              "ubicacion": col(fila, "ubicaci")})

    if hay_validacion:
        for c in consultas:
            c["oro"] = [o for o in c["oro"] if o["validacion"] in VALIDA_OK]

    for c in consultas:
        c["claves"] = [k for k in (norm(o["frase"])[:PREFIJO_FRASE] for o in c["oro"])
                       if len(k) >= 20]

    print(f"Set dorado: {len(consultas)} consultas, "
          f"{sum(len(c['oro']) for c in consultas)} pasajes de referencia  [{enc}]")
    if hay_validacion:
        print("  (columna Validación cargada: se cuentan solo OK y 'cambiar')")
    return consultas, hay_validacion


# ------------------------------------------------------------- recuperación

def _post_openai(ruta, payload, timeout=120, intentos=6):
    """POST a OpenAI con reintentos. Cubre 429 (límite) Y cortes de red
    (URLError: DNS, conexión), que antes mataban la corrida entera."""
    api = os.environ.get("OPENAI_API_KEY")
    body = json.dumps(payload).encode()
    req = urllib.request.Request("https://api.openai.com/v1/" + ruta, data=body,
                                 headers={"Authorization": "Bearer " + api,
                                          "Content-Type": "application/json"})
    for i in range(intentos):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and i < intentos - 1:
                time.sleep(3 * (i + 1)); continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            if i < intentos - 1:
                espera = 5 * (i + 1)
                print(f"    (red caída: {getattr(e, 'reason', e)} — reintento en {espera}s)")
                time.sleep(espera); continue
            raise


def embed(textos):
    d = _post_openai("embeddings", {"model": MODEL, "input": textos, "dimensions": DIM})
    return [e["embedding"] for e in d["data"]]


TRADUCCIONES_FALLIDAS = []


def traducir_en(texto, cache={}):
    """Igual que nucleo._traducir_en: gpt-4o-mini, misma instrucción, cacheado.
    Si después de reintentar no hay traducción, sigue solo en español y lo anota,
    para que se sepa que esa consulta se midió sin la mitad bilingüe."""
    if texto in cache:
        return cache[texto]
    try:
        d = _post_openai("chat/completions", {
            "model": "gpt-4o-mini", "max_tokens": 60,
            "messages": [
                {"role": "system", "content": "Traducí al inglés SOLO la frase que te doy, sin comillas ni explicaciones."},
                {"role": "user", "content": texto}],
        }, timeout=60)
        t = d["choices"][0]["message"]["content"].strip()
    except Exception:
        t = ""
        TRADUCCIONES_FALLIDAS.append(texto)
    cache[texto] = t
    return t


def rrf(*rankings):
    puntaje = {}
    for lista in rankings:
        for pos, idx in enumerate(lista):
            puntaje[idx] = puntaje.get(idx, 0.0) + 1.0 / (RRF_K + pos + 1)
    return [i for i, _ in sorted(puntaje.items(), key=lambda x: -x[1])]


def como_la_app(indices, frs, autor, crudo):
    """Aplica el mismo filtrado que nucleo.buscar(): junk, índices, autor, dedup."""
    if crudo:
        return indices[:K_MAX]
    salida, vistos = [], set()
    for i in indices:
        f = frs[i]
        if autor and not _coincide_autor(f.get("autor"), autor):
            continue
        t = f.get("texto") or ""
        if JUNK.search(t) or _es_indice(t):
            continue
        doc = f.get("documento_id")
        if doc in vistos:
            continue
        vistos.add(doc)
        salida.append(i)
        if len(salida) >= K_MAX:
            break
    return salida


# ------------------------------------------------------------------ métricas

def evaluar(consultas, recuperar, frs):
    det = []
    for c in consultas:
        if not c["claves"]:
            continue
        idxs = recuperar(c["consulta"])
        n_devueltos = len(idxs)
        pos_frase, pos_doc = [], []
        for pos, i in enumerate(idxs):
            if any(k in TEXTOS_NORM[i] for k in c["claves"]):
                pos_frase.append(pos + 1)
            if frs[i].get("documento_id") in c["docs_oro"]:
                pos_doc.append(pos + 1)
        nf = len(c["claves"])
        nd = max(len(c["docs_oro"]), 1)
        det.append({
            "n": c["n"], "tipo": c["tipo"], "dificultad": c["dificultad"],
            "consulta": c["consulta"],
            "recall@10": sum(1 for p in pos_frase if p <= 10) / nf,
            "recall@20": sum(1 for p in pos_frase if p <= 20) / nf,
            "rr": 1.0 / pos_frase[0] if pos_frase else 0.0,
            "recall@10_doc": min(sum(1 for p in pos_doc if p <= 10) / nd, 1.0),
            "recall@20_doc": min(sum(1 for p in pos_doc if p <= 20) / nd, 1.0),
            "rr_doc": 1.0 / pos_doc[0] if pos_doc else 0.0,
            "primer_acierto": pos_frase[0] if pos_frase else None,
            "devueltos": n_devueltos,
        })
    return det


def prom(det, campo, filtro=None):
    sub = [d for d in det if filtro is None or filtro(d)]
    return round(sum(d[campo] for d in sub) / len(sub), 3) if sub else 0.0


def resumen(det):
    base = {k: prom(det, k) for k in
            ("recall@10", "recall@20", "rr", "recall@10_doc", "recall@20_doc", "rr_doc")}
    base["consultas"] = len(det)
    # Diagnóstico: si una consulta devuelve menos de K_MAX resultados, el recall
    # baja por falta de candidatos, no por mal ordenamiento.
    base["devueltos_promedio"] = round(sum(d["devueltos"] for d in det) / max(len(det), 1), 1)
    base["consultas_incompletas"] = sum(1 for d in det if d["devueltos"] < K_MAX)
    base["por_tipo"] = {
        t: {"consultas": sum(1 for d in det if d["tipo"] == t),
            **{k: prom(det, k, lambda d: d["tipo"] == t)
               for k in ("recall@10", "recall@20", "rr", "recall@20_doc", "rr_doc")}}
        for t in sorted({d["tipo"] for d in det if d["tipo"]})}
    base["por_dificultad"] = {
        x: {"consultas": sum(1 for d in det if d["dificultad"] == x),
            **{k: prom(det, k, lambda d: d["dificultad"] == x)
               for k in ("recall@10", "rr")}}
        for x in sorted({d["dificultad"] for d in det if d["dificultad"]})}
    return base


def resolver_documentos(consultas, frs):
    """Para cada pasaje dorado, a qué documento pertenece. Y qué frases no existen."""
    huerfanas = []
    for c in consultas:
        c["docs_oro"] = set()
        for k, o in zip(c["claves"], c["oro"]):
            docs = {frs[i].get("documento_id") for i, t in enumerate(TEXTOS_NORM) if k in t}
            if docs:
                c["docs_oro"] |= docs
            else:
                huerfanas.append((c["n"], o["titulo"][:45], o["frase"][:50]))
    return huerfanas


# ---------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=["vectorial", "bm25", "hibrida", "todas"], default="todas")
    ap.add_argument("--sin-api", action="store_true", help="solo BM25; no llama a OpenAI")
    ap.add_argument("--crudo", action="store_true",
                    help="sin los filtros de la app (sirve para ver cuánto aportan)")
    ap.add_argument("--autor", default="", help='filtrar por autor, ej: "Br. David"')
    ap.add_argument("--sin-bilingue", action="store_true",
                    help="no traducir la consulta al inglés (la app sí lo hace)")
    ap.add_argument("--nota", default="", help="etiqueta para el histórico")
    args = ap.parse_args()

    cargar_env(os.path.join(BASE, "clave.env"))
    consultas, validado = cargar_conjunto_dorado(ORO)

    global TEXTOS_NORM
    frs = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
    TEXTOS_NORM = [norm(f.get("texto") or "") for f in frs]
    print(f"Corpus: {len(frs)} fragmentos")

    modo = "crudo (sin filtros)" if args.crudo else "como la app (junk + índices + dedup por documento)"
    print(f"Modo de recuperación: {modo}" + (f" · autor={args.autor}" if args.autor else "")
          + (" · sin bilingüe" if args.sin_bilingue else " · bilingüe es+en"))

    print("\nResolviendo a qué documento pertenece cada pasaje de referencia…")
    huerfanas = resolver_documentos(consultas, frs)
    if huerfanas:
        print(f"⚠ {len(huerfanas)} pasajes NO aparecen en ningún fragmento del corpus:")
        for n, tit, fr in huerfanas[:10]:
            print(f"    consulta {n:>3} · {tit:45} · {fr}…")
        if len(huerfanas) > 10:
            print(f"    (+{len(huerfanas)-10} más)")

    configs = ["bm25"] if args.sin_api else (
        [args.config] if args.config != "todas" else ["vectorial", "bm25", "hibrida"])

    from rank_bm25 import BM25Okapi
    print("\nArmando índice BM25…")
    bm25 = BM25Okapi([t.split() for t in TEXTOS_NORM])

    EMB, cache = None, {}
    if any(c in ("vectorial", "hibrida") for c in configs):
        if not os.environ.get("OPENAI_API_KEY"):
            raise SystemExit("Falta OPENAI_API_KEY. Usá --sin-api para correr solo BM25.")
        EMB = np.load(VEC)

    def vec_de(q):
        if q not in cache:
            v = np.array(embed([q])[0], dtype="float32")
            cache[q] = v / (np.linalg.norm(v) + 1e-9)
        return cache[q]

    def _tope(orden):
        return list(orden[:CRUDOS] if CRUDOS else orden)

    def crudo_bm25(q):
        return _tope(np.argsort(-bm25.get_scores(norm(q).split())))

    def sims_vect(q):
        """Igual que la app: similitud en español y, si hay traducción, el máximo con la inglesa."""
        s = EMB @ vec_de(q)
        if not args.sin_bilingue:
            en = traducir_en(q)
            if en and en.lower() != q.lower():
                s = np.maximum(s, EMB @ vec_de(en))
        return s

    def crudo_vect(q):
        return _tope(np.argsort(-sims_vect(q)))

    def envolver(fn):
        return lambda q: como_la_app([int(i) for i in fn(q)], frs, args.autor, args.crudo)

    RECUP = {
        "bm25": envolver(crudo_bm25),
        "vectorial": envolver(crudo_vect),
        "hibrida": envolver(lambda q: rrf(crudo_vect(q), crudo_bm25(q))),
    }

    resultados = {}
    for nombre in configs:
        print(f"\nCorriendo: {nombre} …")
        resultados[nombre] = resumen(evaluar(consultas, RECUP[nombre], frs))

    print("\n" + "=" * 78)
    print("ACIERTO POR FRASE (estricto)")
    print(f"{'configuración':14}{'consultas':>10}{'recall@10':>12}{'recall@20':>12}{'MRR':>9}")
    for n, s in resultados.items():
        print(f"{n:14}{s['consultas']:>10}{s['recall@10']:>12.3f}{s['recall@20']:>12.3f}{s['rr']:>9.3f}")

    print("\nACIERTO POR DOCUMENTO (laxo — el documento correcto apareció)")
    print(f"{'configuración':14}{'consultas':>10}{'recall@10':>12}{'recall@20':>12}{'MRR':>9}")
    for n, s in resultados.items():
        print(f"{n:14}{s['consultas']:>10}{s['recall@10_doc']:>12.3f}"
              f"{s['recall@20_doc']:>12.3f}{s['rr_doc']:>9.3f}")

    for n, s in resultados.items():
        print(f"\n--- {n} · por tipo de consulta (frase / documento) ---")
        for t, v in s["por_tipo"].items():
            print(f"  {t:10} ({v['consultas']:>2})  recall@20 {v['recall@20']:.3f} / "
                  f"{v['recall@20_doc']:.3f}   MRR {v['rr']:.3f} / {v['rr_doc']:.3f}")
        if s["por_dificultad"]:
            print(f"--- {n} · por dificultad ---")
            for t, v in s["por_dificultad"].items():
                print(f"  {t:10} ({v['consultas']:>2})  recall@10 {v['recall@10']:.3f}  MRR {v['rr']:.3f}")

    print("\n--- diagnóstico: ¿alcanzaron los candidatos? ---")
    for n, s in resultados.items():
        aviso = "" if s["consultas_incompletas"] == 0 else \
            f"   ⚠ {s['consultas_incompletas']} consultas devolvieron menos de {K_MAX}"
        print(f"  {n:12} promedio devueltos: {s['devueltos_promedio']:>5} de {K_MAX}{aviso}")

    if TRADUCCIONES_FALLIDAS:
        print(f"\n⚠ {len(TRADUCCIONES_FALLIDAS)} consultas se midieron SIN la mitad bilingüe "
              f"(falló la traducción). Los números de 'vectorial' e 'hibrida' están un poco "
              f"por debajo de lo real. Volver a correr con la red estable.")

    print("\nReferencia del plan: recall@20 > 0,85.")
    print("Para el chatbot manda el MRR; para el modo composición, el recall.")

    registro = {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "nota": args.nota,
        "modo": "crudo" if args.crudo else "como_la_app",
        "autor": args.autor or None,
        "bilingue": not args.sin_bilingue,
        "traducciones_fallidas": len(TRADUCCIONES_FALLIDAS),
        "conjunto_dorado_validado": validado,
        "consultas": len(consultas),
        "pasajes_huerfanos": len(huerfanas),
        "modelo_embeddings": MODEL, "dim": DIM, "crudos": CRUDOS,
        "resultados": resultados,
    }
    os.makedirs(os.path.dirname(HIST), exist_ok=True)
    with open(HIST, "a", encoding="utf-8") as fo:
        fo.write(json.dumps(registro, ensure_ascii=False) + "\n")
    print(f"\nGuardado en el histórico: {HIST}")

    if not validado:
        print("\n" + "!" * 70)
        print("ESTOS NÚMEROS NO SON UNA LÍNEA DE BASE.")
        print("La columna Validación del set dorado está vacía: los pasajes de")
        print("referencia los propuso el propio sistema, así que esto mide el")
        print("sistema contra sí mismo. Sirve para verificar que el banco corre,")
        print("no para decidir nada.")
        print("Para que valga: que alguien que conozca el mensaje marque")
        print("OK / cambiar / sacar en las 50 consultas, y volver a correrlo.")
        print("!" * 70)


if __name__ == "__main__":
    main()

"""
Etiqueta cada fragmento del corpus con el TEMA más cercano de la taxonomía (v0.1),
usando los embeddings que YA tenemos. No re-vectoriza nada: solo agrega el campo 'tema'.

Sirve para:
  (a) ver cuánto material real cae en cada tema  -> input para validar la taxonomía
  (b) habilitar después filtros por tema en el chatbot.

Correr (una vez):
    cd C:\\Users\\Franco\\Downloads\\fva-transcripcion
    (poné tu OPENAI_API_KEY en clave.env, o en el entorno)
    python etiquetar_temas.py

Costo: unos centavos (solo se embeben los 6 temas; el corpus ya está vectorizado).
"""
import os, json, time, urllib.request, urllib.error
from collections import Counter, defaultdict
import numpy as np
import openpyxl

BASE = os.path.dirname(os.path.abspath(__file__))


def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_cargar_env(os.path.join(BASE, "clave.env"))
API = os.environ.get("OPENAI_API_KEY")
if not API or API.strip() in ("", "sk-PEGA-TU-KEY-ACA"):
    raise SystemExit("⚠ Falta tu API key. Abrí clave.env y pegá tu key REAL de OpenAI después del '=' (sin comillas).")

MODEL = "text-embedding-3-small"
DIM = 512
UMBRAL = 0.28  # si el mejor tema no supera esto -> "sin tema" (ajustable)
TAX = os.path.join(BASE, "analisis", "Taxonomia-v0.1.xlsx")
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
VEC = os.path.join(BASE, "corpus", "fragmentos_openai.npy")
OUT = os.path.join(BASE, "corpus", "fragmentos_con_temas.jsonl")


def leer_taxonomia(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[wb.sheetnames[0]]
    temas, actual = [], None
    for row in ws.iter_rows(min_row=2, values_only=True):
        tema = (row[1] or "").strip() if len(row) > 1 else ""
        defi = (row[2] or "").strip() if len(row) > 2 else ""
        sub = (row[3] or "").strip() if len(row) > 3 else ""
        if tema and tema.lower() != "tema principal":
            actual = {"tema": tema, "def": defi, "subs": []}
            temas.append(actual)
        if sub and sub.lower() != "subtema" and actual:
            actual["subs"].append(sub)
    return temas


def embed(textos):
    body = json.dumps({"model": MODEL, "input": textos, "dimensions": DIM}).encode("utf-8")
    req = urllib.request.Request("https://api.openai.com/v1/embeddings", data=body,
        headers={"Authorization": "Bearer " + API, "Content-Type": "application/json"})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return [e["embedding"] for e in json.load(r)["data"]]
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < 4:
                time.sleep(3 * (i + 1)); continue
            raise


# --- Chequeo rápido de la API key ANTES de procesar todo (falla claro, no con traceback) ---
print("Verificando la API key…")
try:
    embed(["test"])
    print("✔ API key OK.\n")
except urllib.error.HTTPError as e:
    if e.code == 401:
        raise SystemExit("⚠ La API key es INVÁLIDA (401 Unauthorized): está vencida, revocada o mal pegada.\n"
                         "  → Creá una nueva en platform.openai.com (API keys) y pegala en clave.env.")
    raise SystemExit(f"⚠ Error verificando la key (HTTP {e.code}).")
except Exception as e:
    raise SystemExit(f"⚠ No pude conectar con OpenAI: {e}")

temas = leer_taxonomia(TAX)
print(f"Taxonomía: {len(temas)} temas. Embebiendo…")
perfiles = [f"{t['tema']}. {t['def']} Subtemas: {', '.join(t['subs'])}"[:3000] for t in temas]
TV = np.array(embed(perfiles), dtype="float32")
TV /= (np.linalg.norm(TV, axis=1, keepdims=True) + 1e-9)

frs = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
EMB = np.load(VEC)
sims = EMB @ TV.T                 # (n_fragmentos x n_temas)
best = sims.argmax(1)
bestscore = sims.max(1)

cont, docs, sintema = Counter(), defaultdict(set), 0
for i, f in enumerate(frs):
    if bestscore[i] < UMBRAL:
        f["tema"] = None
        sintema += 1
    else:
        nombre = temas[best[i]]["tema"]
        f["tema"] = nombre
        f["tema_score"] = round(float(bestscore[i]), 3)
        cont[nombre] += 1
        docs[nombre].add(f.get("documento_id"))

with open(OUT, "w", encoding="utf-8") as fo:
    for f in frs:
        fo.write(json.dumps(f, ensure_ascii=False) + "\n")

print("\n=== COBERTURA por tema  (fragmentos | documentos únicos) ===")
for t in temas:
    n = t["tema"]
    print(f"  {cont[n]:6} | {len(docs[n]):5}  ·  {n[:55]}")
print(f"  {sintema:6} |        ·  (sin tema, bajo el umbral {UMBRAL})")
print(f"\nTotal fragmentos: {len(frs)} | etiquetados: {len(frs)-sintema}")
print(f"Guardado: {OUT}")

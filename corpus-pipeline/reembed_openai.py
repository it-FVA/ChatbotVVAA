"""
Re-genera los embeddings del corpus con OpenAI (text-embedding-3-small, 512 dim).
Sirve para correr la app en la nube (Streamlit) sin el modelo local pesado.

- NO toca tu archivo actual (fragmentos_vectores.npy queda igual).
- Crea uno nuevo: corpus/fragmentos_openai.npy

CÃ³mo correrlo (una sola vez):
    cd C:\\Users\\Franco\\Documents\\GitHub\\ChatbotVVAA\\corpus-pipeline
    python reembed_openai.py

La API key la lee sola de app/clave.env (o de la variable OPENAI_API_KEY).
Costo aproximado: ~US$0,10 (una vez).
"""
import os, json, time, urllib.request, urllib.error
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))

# --- leer la API key de app/clave.env si no estÃ¡ en el entorno ---
def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

_cargar_env(os.path.join(BASE, "clave.env"))
API = os.environ.get("OPENAI_API_KEY")
if not API:
    raise SystemExit("Falta OPENAI_API_KEY (ponela en app/clave.env o en el entorno).")

MODEL = "text-embedding-3-small"
DIM = 512
FRAG = os.path.join(BASE, "corpus", "fragmentos.jsonl")
OUT = os.path.join(BASE, "corpus", "fragmentos_openai.npy")

frs = [json.loads(l) for l in open(FRAG, encoding="utf-8")]
textos = [(f.get("texto") or "")[:2000] for f in frs]
print(f"Fragmentos a embeber: {len(frs)}")
print(f"Modelo: {MODEL} ({DIM} dimensiones). Empezando...\n")


def embed(batch):
    body = json.dumps({"model": MODEL, "input": batch, "dimensions": DIM}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/embeddings", data=body,
        headers={"Authorization": "Bearer " + API, "Content-Type": "application/json"})
    for intento in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.load(r)
            return [e["embedding"] for e in d["data"]]
        except urllib.error.HTTPError as e:
            if e.code == 429 and intento < 4:
                time.sleep(3 * (intento + 1))
                continue
            raise


B = 200
vecs = []
for i in range(0, len(textos), B):
    vecs.extend(embed(textos[i:i + B]))
    print(f"  {min(i + B, len(textos))}/{len(textos)}")

arr = np.array(vecs, dtype="float32")
arr = arr / (np.linalg.norm(arr, axis=1, keepdims=True) + 1e-9)   # normalizado para bÃºsqueda por coseno
np.save(OUT, arr)
print(f"\nListo: {arr.shape} guardado en {OUT}")

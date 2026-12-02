"""
Calcula el embedding (vector de significado) de cada fragmento con un modelo
abierto multilingüe corriendo LOCAL (gratis).

Requisitos (una vez):  python -m pip install -U sentence-transformers
La primera corrida baja el modelo (~400 MB). Correr:  python vectorizar.py
Genera: fragmentos_vectores.npy
"""
import json, os
os.environ.setdefault("HF_HUB_OFFLINE", "1")   # usa el modelo ya descargado, sin salir a internet
import numpy as np
from sentence_transformers import SentenceTransformer

MODELO = "intfloat/multilingual-e5-base"
BASE = os.path.dirname(os.path.abspath(__file__))

def main():
    frs = [json.loads(l) for l in open(os.path.join(BASE, "corpus", "fragmentos.jsonl"), encoding="utf-8")]
    print(f"Fragmentos a vectorizar: {len(frs)}")
    print(f"Cargando modelo {MODELO} (la primera vez lo descarga)...")
    model = SentenceTransformer(MODELO)
    textos = ["passage: " + (f.get("texto") or "") for f in frs]
    emb = model.encode(textos, batch_size=32, normalize_embeddings=True, show_progress_bar=True)
    np.save(os.path.join(BASE, "corpus", "fragmentos_vectores.npy"), emb)
    print(f"Listo: {emb.shape[0]} fragmentos vectorizados (dim {emb.shape[1]}) -> fragmentos_vectores.npy")

if __name__ == "__main__":
    main()

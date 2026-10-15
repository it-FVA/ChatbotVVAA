"""
EXPORTAR LAS PALABRAS CON TIEMPOS PARA LOS SUBTÍTULOS DE LOS CLIPS (15/10). Para cada video del corpus,
del crudo de AssemblyAI (youtube/crudos/<id>.assemblyai.json, que no está en el repo: 660 MB) saca solo
[palabra, inicio_ms, fin_ms] y lo guarda como <id>.palabras.json en la carpeta de Drive
"VIVIR AGRADECIDOS/chatbot/Videos originales" (la misma de los mp4, se sincroniza sola). De ahí lo lee
recortar_clip.py en GitHub Actions para quemar los subtítulos. Unos 30 KB por video.

Uso: python conectores/exportar_palabras.py        (salta los que ya están)
"""
import os, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
CRUDOS = os.path.join(HERE, "..", "youtube", "crudos")
DESTINO = r"G:\Mi unidad\VIVIR AGRADECIDOS\chatbot\Videos originales"


def main():
    os.makedirs(DESTINO, exist_ok=True)
    n = ya = sin = 0
    for p in sorted(glob.glob(os.path.join(CRUDOS, "*.assemblyai.json"))):
        vid = os.path.basename(p)[:-len(".assemblyai.json")]
        salida = os.path.join(DESTINO, f"{vid}.palabras.json")
        if os.path.exists(salida):
            ya += 1
            continue
        d = json.load(open(p, encoding="utf-8"))
        palabras = [[w["text"], w["start"], w["end"]] for w in (d.get("words") or []) if w.get("text")]
        if not palabras:
            sin += 1
            continue
        with open(salida, "w", encoding="utf-8") as f:
            json.dump(palabras, f, ensure_ascii=False, separators=(",", ":"))
        n += 1
    print(f"exportados {n} · ya estaban {ya} · sin palabras {sin}")


if __name__ == "__main__":
    main()

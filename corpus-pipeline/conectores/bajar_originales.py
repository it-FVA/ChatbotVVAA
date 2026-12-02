"""
BAJAR LOS ORIGINALES DE YOUTUBE A LA CARPETA DE DRIVE (15/10). Una tanda, desde la computadora de Franco
(desde un servidor YouTube bloquea). Baja cada video del corpus a 1080p (o 720p si YouTube no da más) como <id>.mp4 en la carpeta de Drive
para escritorio "VIVIR AGRADECIDOS/chatbot/Videos originales" (G:), que se sincroniza sola; de ahí los lee
recortar_clip.py en GitHub Actions.

Orden: primero Br. David, después el resto por autor. Salta los que ya están. Reintenta una vez con un
formato más bajo si el primero da 403 (YouTube bloquea algunas variantes). Pausa entre videos.

Uso (desde fva-transcripcion):
    python conectores/bajar_originales.py                 # todo lo que falte
    python conectores/bajar_originales.py --max 20        # de a tandas
Deja un registro en analisis/originales-bajada.log.
"""
import os, sys, json, time, argparse, subprocess, datetime
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "..", "..", "ChatbotVVAA", "fragmentos.jsonl")
DESTINO = r"G:\Mi unidad\VIVIR AGRADECIDOS\chatbot\Videos originales"
# (15/10) yt-dlp baja a una carpeta local y recién el .mp4 terminado se mueve a Drive: si baja directo a G:,
# Drive para escritorio intenta subir los .part a medio escribir y tira "no tienes permiso para añadir archivos".
STAGING = os.path.join(HERE, "staging")
LOG = os.path.join(HERE, "..", "analisis", "originales-bajada.log")
FFMPEG_DIR = os.path.join(HERE, "bin")   # ffmpeg.exe copiado del paquete imageio-ffmpeg (yt-dlp necesita ese nombre para unir video y audio)
PRIORIDAD = ["Br. David"]


def lista():
    dur, aut = Counter(), {}
    for l in open(CORPUS, encoding="utf-8"):
        f = json.loads(l)
        if f.get("fuente") == "youtube":
            dur[f["documento_id"]] = max(dur[f["documento_id"]], f.get("fin_ms") or 0)
            aut[f["documento_id"]] = f.get("autor") or "—"
    ids = sorted(dur, key=lambda d: (0 if aut[d] in PRIORIDAD else 1, aut[d], -dur[d]))
    return ids, aut, dur


def bajar(vid):
    salida = os.path.join(DESTINO, f"{vid}.mp4")
    if os.path.exists(salida) and os.path.getsize(salida) > 1_000_000:
        return "ya estaba"
    # (15/10, Franco) 1080p primero: para publicar clips y para el vertical (1080x1920) hace falta; 720p solo si YouTube no da más.
    os.makedirs(STAGING, exist_ok=True)
    for fmt in ("bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4][height<=1080]",
                "bestvideo[ext=mp4][height<=720]+bestaudio[ext=m4a]/best[ext=mp4][height<=720]",
                "bv*[height<=720]+ba/b[height<=720]", "best"):
        cmd = ["yt-dlp", "--quiet", "--no-warnings", "--ffmpeg-location", FFMPEG_DIR, "-f", fmt,
               "--merge-output-format", "mp4", "-o", os.path.join(STAGING, "%(id)s.%(ext)s"),
               f"https://www.youtube.com/watch?v={vid}"]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        temp = os.path.join(STAGING, f"{vid}.mp4")
        if r.returncode == 0 and os.path.exists(temp):
            import shutil
            shutil.move(temp, salida)
            return f"ok ({os.path.getsize(salida) // 1_000_000} MB, {fmt[:18]})"
        for p in os.listdir(STAGING):
            if p.startswith(vid):
                os.remove(os.path.join(STAGING, p))
        err = (r.stderr or "").strip().splitlines()[-1:] or ["?"]
        time.sleep(5)
    return "ERROR: " + err[0][:160]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=0)
    ap.add_argument("--pausa", type=float, default=8.0)
    a = ap.parse_args()
    os.makedirs(DESTINO, exist_ok=True)
    ids, aut, dur = lista()
    hechos = {p[:-4] for p in os.listdir(DESTINO) if p.endswith(".mp4")}
    faltan = [v for v in ids if v not in hechos]
    print(f"{len(ids)} videos · {len(hechos)} ya están · {len(faltan)} faltan")
    n = 0
    with open(LOG, "a", encoding="utf-8") as log:
        for vid in faltan:
            if a.max and n >= a.max:
                break
            t0 = time.time()
            res = bajar(vid)
            linea = f"{datetime.datetime.now():%Y-%m-%d %H:%M} {vid} {aut[vid][:25]:<25} {dur[vid] // 60000:>3} min · {res} · {time.time() - t0:.0f}s"
            print(linea, flush=True)
            log.write(linea + "\n"); log.flush()
            n += 1
            if not res.startswith("ya"):
                time.sleep(a.pausa)
    print("fin")


if __name__ == "__main__":
    main()

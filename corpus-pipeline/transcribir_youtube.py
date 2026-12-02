"""
Transcribe en TANDA los videos de YouTube de FVA con AssemblyAI y guarda, por video:
 - transcripts/<id>.json        : el registro estructurado (el que usamos)
 - crudos/<id>.youtube.json     : metadata cruda completa de YouTube (seguro)
 - crudos/<id>.assemblyai.json  : respuesta cruda completa de AssemblyAI (seguro)

Reanudable: saltea los ya hechos. Procesa de a MAX_VIDEOS por corrida (default 100).
Requisitos:  python -m pip install -U yt-dlp assemblyai
Variable de entorno:  ASSEMBLYAI_API_KEY
"""
import glob
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime

import yt_dlp
import assemblyai as aai

CANAL = os.environ.get("YOUTUBE_CANAL", "https://www.youtube.com/@VivirAgradecidosOficial/videos")
MAX_VIDEOS = int(os.environ.get("MAX_VIDEOS", "100"))

BASE = os.path.dirname(os.path.abspath(__file__))
MANIFIESTO = os.path.join(BASE, "youtube", "videos.json")
DIR_TRANS = os.path.join(BASE, "youtube", "transcripts")
DIR_CRUDOS = os.path.join(BASE, "youtube", "crudos")

aai.settings.api_key = os.environ.get("ASSEMBLYAI_API_KEY", "")
if not aai.settings.api_key:
    sys.exit("Falta la variable ASSEMBLYAI_API_KEY.")


def fecha_iso(upload_date):
    s = str(upload_date or "")
    return f"{s[:4]}-{s[4:6]}-{s[6:]}" if len(s) == 8 else None


def enumerar_canal():
    print("No hay videos.json; enumerando el canal (solo esta vez)...")
    with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True, "skip_download": True}) as ydl:
        info = ydl.extract_info(CANAL, download=False)
    videos = [{"id": e.get("id"), "titulo": e.get("title"),
               "url": e.get("url") or f"https://www.youtube.com/watch?v={e.get('id')}",
               "duracion_seg": e.get("duration")}
              for e in info.get("entries", []) if e.get("id")]
    json.dump(videos, open(MANIFIESTO, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"  {len(videos)} videos guardados en videos.json\n")
    return videos


def bajar_audio_y_meta(url, carpeta):
    opts = {"format": "bestaudio", "outtmpl": os.path.join(carpeta, "audio.%(ext)s"),
            "quiet": True, "no_warnings": True, "noplaylist": True,
            "retries": 10, "fragment_retries": 10, "socket_timeout": 30}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.sanitize_info(ydl.extract_info(url, download=True))
    audios = glob.glob(os.path.join(carpeta, "audio.*"))
    if not audios:
        raise RuntimeError("yt-dlp no dejó audio")
    return audios[0], info


def transcribir(audio_path):
    config = aai.TranscriptionConfig(
        speech_models=["universal-3-pro"],
        speaker_labels=True,
        language_detection=True,
    )
    t = aai.Transcriber().transcribe(audio_path, config)
    if t.status == aai.TranscriptStatus.error:
        raise RuntimeError(f"AssemblyAI devolvió error: {t.error}")

    crudo = getattr(t, "json_response", None)
    if not crudo:
        crudo = {
            "id": t.id, "text": t.text, "language_code": None,
            "utterances": [{"speaker": u.speaker, "start": u.start, "end": u.end, "text": u.text}
                           for u in (t.utterances or [])],
            "words": [{"text": w.text, "start": w.start, "end": w.end,
                       "confidence": getattr(w, "confidence", None),
                       "speaker": getattr(w, "speaker", None)} for w in (t.words or [])],
        }

    segmentos = []
    try:
        for sen in t.get_sentences():
            segmentos.append({"speaker": getattr(sen, "speaker", None),
                              "inicio_ms": sen.start, "fin_ms": sen.end, "texto": sen.text})
    except Exception:
        for u in (t.utterances or []):
            segmentos.append({"speaker": u.speaker, "inicio_ms": u.start,
                              "fin_ms": u.end, "texto": u.text})

    idioma = (crudo.get("language_code") if isinstance(crudo, dict) else None) or "es"
    return t, crudo, segmentos, idioma


def procesar(video, tmp):
    vid = video["id"]
    url = video.get("url") or f"https://www.youtube.com/watch?v={vid}"
    carpeta = os.path.join(tmp, vid)
    os.makedirs(carpeta, exist_ok=True)

    try:
        audio, meta = bajar_audio_y_meta(url, carpeta)
    except Exception as e:
        # Videos borrados/privados/no disponibles: se marcan como hechos y no se reintentan.
        msg = str(e).lower()
        if any(s in msg for s in ("not available", "video unavailable", "private video",
                                  "has been removed", "no longer available", "been terminated",
                                  "removed by the uploader")):
            registro = {"id": vid, "tipo": "video", "fuente": "youtube", "url": url,
                        "titulo": video.get("titulo"), "idioma": None, "texto": "", "segmentos": [],
                        "transcript_id": None, "nota": "video no disponible en YouTube (borrado/privado)",
                        "fecha_procesado": datetime.now().isoformat(timespec="seconds")}
            json.dump(registro, open(os.path.join(DIR_TRANS, vid + ".json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)
            return registro
        raise
    json.dump(meta, open(os.path.join(DIR_CRUDOS, vid + ".youtube.json"), "w", encoding="utf-8"),
              ensure_ascii=False)

    base = {
        "id": vid, "tipo": "video", "fuente": "youtube",
        "url": meta.get("webpage_url") or url,
        "titulo": meta.get("title"),
        "fecha": fecha_iso(meta.get("upload_date")),
        "duracion_seg": meta.get("duration"),
        "canal": meta.get("channel") or meta.get("uploader"),
        "vistas": meta.get("view_count"),
        "descripcion": meta.get("description"),
        "miniatura": meta.get("thumbnail"),
        "modelo": "universal-3-pro",
        "fecha_procesado": datetime.now().isoformat(timespec="seconds"),
    }

    try:
        t, crudo_aai, segmentos, idioma = transcribir(audio)
    except RuntimeError as e:
        # Videos sin audio hablado (placas, música): se marcan como hechos y no se reintentan.
        if "no spoken audio" in str(e).lower():
            registro = dict(base, idioma=None, texto="", segmentos=[],
                            transcript_id=None, nota="sin audio hablado (no se transcribió)")
            json.dump(registro, open(os.path.join(DIR_TRANS, vid + ".json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)
            return registro
        raise

    json.dump(crudo_aai, open(os.path.join(DIR_CRUDOS, vid + ".assemblyai.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    registro = dict(base, idioma=idioma, texto=t.text or "",
                    segmentos=segmentos, transcript_id=t.id)
    json.dump(registro, open(os.path.join(DIR_TRANS, vid + ".json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    return registro


def main():
    os.makedirs(DIR_TRANS, exist_ok=True)
    os.makedirs(DIR_CRUDOS, exist_ok=True)
    videos = json.load(open(MANIFIESTO, encoding="utf-8")) if os.path.exists(MANIFIESTO) else enumerar_canal()

    hechos = {os.path.splitext(os.path.basename(p))[0]
              for p in glob.glob(os.path.join(DIR_TRANS, "*.json"))}
    pendientes = [v for v in videos if v.get("id") and v["id"] not in hechos]
    total = len(videos)
    print(f"Total: {total} | ya hechos: {len(hechos)} | pendientes: {len(pendientes)}")
    print(f"Esta corrida procesa hasta {MAX_VIDEOS} videos.\n")

    ok = err = 0
    tmp = tempfile.mkdtemp()
    try:
        for v in pendientes[:MAX_VIDEOS]:
            vid = v["id"]
            try:
                reg = procesar(v, tmp)
                ok += 1
                pal = len((reg["texto"] or "").split())
                print(f"  [{len(hechos)+ok}/{total}] OK {vid}  "
                      f"{(reg.get('titulo') or '')[:45]}  ({pal} palabras, "
                      f"{len(reg['segmentos'])} segmentos, {reg['idioma']})")
            except Exception as e:
                err += 1
                with open(os.path.join(DIR_TRANS, "_errores.log"), "a", encoding="utf-8") as f:
                    f.write(f"{vid}\t{v.get('titulo','')}\t{repr(e)}\n")
                print(f"  ERROR {vid}: {e}")
            finally:
                shutil.rmtree(os.path.join(tmp, vid), ignore_errors=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    restantes = total - (len(hechos) + ok)
    print("\n=== RESUMEN ===")
    print(f"Hechos en esta corrida: {ok} | errores: {err}")
    print(f"Total transcriptos: {len(hechos)+ok} de {total} | faltan: {restantes}")
    print("Volvé a correr el script para seguir." if restantes > 0
          else "¡Completo! Todos los videos transcriptos.")


if __name__ == "__main__":
    main()
"""
APLICAR AUTORES DEL INVENTARIO AL CORPUS (7/10/2026).

Pato terminó de identificar el autor de todos los artículos web (pestaña "Artículos web")
y de todos los videos (pestaña "Videos") en el Sheet "Inventario de material"
(https://docs.google.com/spreadsheets/d/1NEAWoTQJGG_wvgs8OwQwv4ormglo7IgrGyV8eI_SKf4).
Este script lleva esa atribución al corpus SIN regenerarlo: solo cambia el campo "autor"
de cada fragmento, conservando el orden y la cantidad de líneas (los embeddings .npy de la
app están alineados por línea, así que no hay que re-embeddear).

Cruce:
  - web:     por URL exacta (columna Enlace de "Artículos web" ↔ campo url del fragmento),
             con normalización (sin barra final, sin http/https, sin www).
  - youtube: por id de video (v=... en el Enlace ↔ v=... en el url del fragmento).
  - libros y otros: no se tocan.

Reglas:
  - El Inventario manda: si trae un autor, reemplaza al del corpus (incluso si el corpus
    tenía otro). Se informa cuántos cambian y cuáles.
  - "(sin identificar)", vacío, o valores que no son un autor (títulos de ciclos como
    "Saludo al sol", "Tienda online") NO pisan nada: el fragmento queda como estaba.
    La lista de valores que no son autor está abajo (NO_SON_AUTOR); si Pato agrega alguno
    nuevo, sumarlo acá.
  - Se normalizan variantes del mismo nombre (ALIAS): "Joaquin Grehan" → "Joaquín Grehan",
    "David Steindl-Rast" → "Br. David", "Adm VA" / "VA" → "Vivir Agradecidos (institucional)".
    Las coautorías y "(con Amalia Insua)" se dejan como están: son informativas y el buscador
    compara por contención.

Uso (desde fva-transcripcion):
    python aplicar_autores_inventario.py "<ruta al Inventario.xlsx exportado>" --probar   # solo informa
    python aplicar_autores_inventario.py "<ruta al Inventario.xlsx exportado>"            # aplica
Deja backup en corpus/fragmentos.backup-<fecha>.jsonl y escribe corpus/fragmentos.jsonl.
Después: copiar corpus/fragmentos.jsonl a ChatbotVVAA/fragmentos.jsonl y pushear.
"""
import os, sys, json, re, argparse, datetime, unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "corpus", "fragmentos.jsonl")

ALIAS = {
    "joaquin grehan": "Joaquín Grehan",
    "david steindl-rast": "Br. David",
    "br. david steindl-rast": "Br. David",
    "fabiana fondevilla": "Fabiana Fondevila",
    "virginia gawuel": "Virginia Gawel",
    "maritchu seitun": "Maritchu Seitún",
    "adm va": "Vivir Agradecidos (institucional)",
    "va": "Vivir Agradecidos (institucional)",
    "vivir agradecidos": "Vivir Agradecidos (institucional)",
    "andy saporiti": "Andy/Andrea Saporiti",        # etiqueta que ya usa nucleo._AUTORES
    "andrea saporiti": "Andy/Andrea Saporiti",
    "claudia di paolo mamani": "Claudia Dipaq Mamani",
    "claudia mamani": "Claudia Dipaq Mamani",
    "carl r. rogers": "Carl Rogers",
    "viktor frankl": "Víctor Frankl",
    "roberto perez": "Roberto Pérez",
    "jose chamorro": "José Chamorro",
}
# Valores de la columna Autor que no son una persona ni una institución: nombres de ciclos,
# secciones del sitio o títulos. No se aplican.
NO_SON_AUTOR = {
    "(sin identificar)", "hatha yoga", "uniendo partes", "danza rítmica e intuitiva", "saludo al sol",
    "anima film fest", "educando a nuestro futuro", "encontrarte", "presencia en la vida cotidiana",
    "programa brújula", "retiro presencial", "programa presencia", "tienda online", "ecos",
    "la gratitud, camino a la presencia", "acompañar a los chicos", "anthem (fragmento)", "ashtanga yoga",
    "danzar la vida", "descubre la gratitud", "el impacto social de la pandemia", "fuimos peces",
    "honrar a la pacha", "hoy puede ser un gran día", "la neurobiología del miedo", "la pausa de los viernes",
    "meditación para médicos", "solsticio de verano", "tiempo de florecer", "yoga de luz",
    "¿qué le ocurre a nuestra cultura?", "campaña para terminar con la soledad", "11.11 cambio social",
    "programa presencia (institucional)",
}


def _n(s):
    s = unicodedata.normalize("NFD", (s or "").strip())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def normalizar_autor(a):
    a = " ".join(str(a or "").split())
    if not a:
        return None
    k = _n(a)
    if k in NO_SON_AUTOR:
        return None
    return ALIAS.get(k, a)


def url_clave(u):
    u = (u or "").strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    return u.rstrip("/")


def video_id(u):
    m = re.search(r"[?&]v=([A-Za-z0-9_-]{6,})", u or "")
    if m:
        return m.group(1)
    m = re.search(r"youtu\.be/([A-Za-z0-9_-]{6,})", u or "")
    return m.group(1) if m else None


def leer_inventario(xlsx):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    web, yt, raros = {}, {}, Counter()
    ws = wb["Artículos web"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[0]:
            continue
        titulo, autor, enlace = r[0], r[1], r[2]
        a = normalizar_autor(autor)
        if a is None:
            raros[str(autor).strip()] += 1
            continue
        if enlace:
            web[url_clave(enlace)] = a
    ws = wb["Videos"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r or not r[0]:
            continue
        titulo, autor, enlace = r[0], r[1], r[2]
        a = normalizar_autor(autor)
        if a is None:
            raros[str(autor).strip()] += 1
            continue
        vid = video_id(enlace)
        if vid:
            yt[vid] = a
    return web, yt, raros


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("xlsx")
    ap.add_argument("--probar", action="store_true")
    a = ap.parse_args()
    web, yt, raros = leer_inventario(a.xlsx)
    print(f"Inventario: {len(web)} artículos con autor aplicable · {len(yt)} videos con autor aplicable")
    print(f"  valores no aplicados (no son autor / sin identificar): {sum(raros.values())} filas · {dict(raros.most_common(6))}")

    lineas = open(CORPUS, encoding="utf-8").read().splitlines()
    cambios = Counter()            # (fuente, tipo) -> n fragmentos
    docs_cambiados = {}            # documento_id -> (antes, despues)
    sin_match = Counter()
    nuevas = []
    for l in lineas:
        if not l.strip():
            nuevas.append(l); continue
        f = json.loads(l)
        fu, antes = f.get("fuente"), f.get("autor")
        nuevo = None
        if fu == "web":
            nuevo = web.get(url_clave(f.get("url")))
        elif fu == "youtube":
            vid = video_id(f.get("url"))
            nuevo = yt.get(vid) if vid else None
        if nuevo is None:
            if fu in ("web", "youtube") and not antes:
                sin_match[fu] += 1
            nuevas.append(l); continue
        if nuevo == antes:
            nuevas.append(l); continue
        tipo = "completado" if not antes else "corregido"
        cambios[(fu, tipo)] += 1
        docs_cambiados[f.get("documento_id")] = (antes, nuevo)
        f["autor"] = nuevo
        nuevas.append(json.dumps(f, ensure_ascii=False))

    print("\nCambios en fragmentos:", dict(cambios))
    print(f"Documentos afectados: {len(docs_cambiados)}")
    corr = [(d, v) for d, v in docs_cambiados.items() if v[0]]
    print(f"  completados (antes sin autor): {len(docs_cambiados) - len(corr)}")
    print(f"  corregidos (antes tenían otro autor): {len(corr)}")
    for d, (b, n) in sorted(corr)[:25]:
        print(f"     · {str(d)[:70]}: {b!r} → {n!r}")
    print(f"Quedan sin autor y sin fila en el Inventario: {dict(sin_match)} (fragmentos)")

    if a.probar:
        print("\n--probar: no se escribió nada.")
        return
    assert len(nuevas) == len(lineas)
    bk = CORPUS.replace("fragmentos.jsonl", f"fragmentos.backup-{datetime.datetime.now():%Y-%m-%d-%H%M}.jsonl")
    os.replace(CORPUS, bk)
    with open(CORPUS, "w", encoding="utf-8") as f:
        f.write("\n".join(nuevas) + "\n")
    print(f"\nEscrito {CORPUS} · backup en {os.path.basename(bk)}")


if __name__ == "__main__":
    main()

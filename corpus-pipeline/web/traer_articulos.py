"""Trae todas las entradas publicadas de viviragradecidos.org por la REST API pública
(`/wp-json/wp/v2/posts`) y escribe `web/articulos.jsonl` con el mismo formato que la
captura del 21/9: id, tipo, fuente, titulo, texto, resumen, url, categorias, autor_id,
fecha, idioma. El texto queda plano (sin HTML), con un salto doble entre párrafos.

Uso:
    python web/traer_articulos.py                 # escribe web/articulos.jsonl (hace backup del anterior)
    python web/traer_articulos.py --salida x.jsonl
"""
import argparse, html, json, re, shutil, sys, time, urllib.request, urllib.parse
from datetime import datetime
from pathlib import Path

BASE = "https://viviragradecidos.org/wp-json/wp/v2/"
AQUI = Path(__file__).resolve().parent


def get(path, **params):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "fva-corpus/1.0"})
    for intento in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), r.headers
        except Exception as e:  # noqa: BLE001
            if intento == 3:
                raise
            time.sleep(3 * (intento + 1))


def a_texto(h):
    """HTML a texto plano: párrafos separados por línea en blanco, sin etiquetas ni entidades."""
    h = re.sub(r"<!--.*?-->", "", h, flags=re.S)
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", h, flags=re.S | re.I)
    h = re.sub(r"<br\s*/?>", "\n", h, flags=re.I)
    h = re.sub(r"</(p|div|h[1-6]|li|blockquote|tr|figure|figcaption|section|article|ul|ol)>", "\n\n", h, flags=re.I)
    h = re.sub(r"<[^>]+>", "", h)
    t = html.unescape(h)
    # shortcodes de plugins que ya no existen (quedarían como texto) y la línea de suscripción al canal
    t = re.sub(r"\[/?[a-zA-Z_-]+(?:[ =][^\]]*)?(?:\]|%5D)", " ", t)
    t = re.sub(r"[¡!]?\s*Suscr[ií]b[ei]te a nuestro canal de You[tT]ube!?\s*Hac[ée] clic?k? (aquí|acá)\.?", " ", t, flags=re.I)
    t = t.replace("\xa0", " ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r" *\n *", "\n", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", default=str(AQUI / "articulos.jsonl"))
    args = ap.parse_args()
    salida = Path(args.salida)

    # categorías: id -> nombre
    cats = {}
    pagina = 1
    while True:
        datos, hdr = get("categories", per_page=100, page=pagina, _fields="id,name")
        for c in datos:
            cats[c["id"]] = html.unescape(c["name"])
        if pagina >= int(hdr.get("X-WP-TotalPages", "1")):
            break
        pagina += 1
    print(f"categorías: {len(cats)}", file=sys.stderr)

    # idioma de la captura anterior, por id (por si hubiera entradas en otro idioma)
    idioma_viejo = {}
    if salida.exists():
        with open(salida, encoding="utf-8") as f:
            for linea in f:
                r = json.loads(linea)
                idioma_viejo[r["id"]] = r.get("idioma", "es")

    filas = []
    pagina = 1
    while True:
        datos, hdr = get("posts", per_page=100, page=pagina, status="publish",
                         _fields="id,date,link,title,content,excerpt,categories,author")
        for p in datos:
            filas.append({
                "id": p["id"],
                "tipo": "articulo",
                "fuente": "web",
                "titulo": html.unescape(re.sub(r"<[^>]+>", "", p["title"]["rendered"])).strip(),
                "texto": a_texto(p["content"]["rendered"]),
                "resumen": a_texto(p["excerpt"]["rendered"]),
                "url": p["link"],
                "categorias": [cats.get(c, str(c)) for c in p.get("categories", [])],
                "autor_id": p.get("author"),
                "fecha": p["date"],
                "idioma": idioma_viejo.get(p["id"], "es"),
            })
        total_paginas = int(hdr.get("X-WP-TotalPages", "1"))
        print(f"página {pagina}/{total_paginas}: {len(filas)} entradas", file=sys.stderr)
        if pagina >= total_paginas:
            break
        pagina += 1

    filas.sort(key=lambda r: r["fecha"], reverse=True)
    if salida.exists():
        bk = salida.with_name(salida.stem + ".backup-" + datetime.now().strftime("%Y-%m-%d-%H%M") + salida.suffix)
        shutil.copy(salida, bk)
        print(f"backup: {bk.name}", file=sys.stderr)
    with open(salida, "w", encoding="utf-8") as f:
        for r in filas:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    vacias = [r["id"] for r in filas if len(r["texto"]) < 40]
    print(f"escritas {len(filas)} entradas en {salida.name}; con texto corto (<40): {len(vacias)} {vacias[:20]}", file=sys.stderr)


if __name__ == "__main__":
    main()

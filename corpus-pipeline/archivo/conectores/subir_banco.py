"""
subir_banco.py — Sube el banco de imágenes de Julián (carpeta con subcarpetas) a la
biblioteca de medios de WordPress, con las etiquetas del nombre de archivo (25/9).

Convención acordada el 24/9 y precisada en la reunión del 5/10: Julián arma en Drive una carpeta
con subcarpetas por formato (FB / IG / Stories) y, dentro, opcionalmente por categoría
("Brother David", "Día de la madre"…); el nombre de cada archivo empieza por las medidas y sigue
con las etiquetas separadas por guiones bajos: `1080x1080_mano_flor_naturaleza.jpg`.
Este script:
  - recorre la carpeta (y subcarpetas), toma jpg/jpeg/png/webp;
  - etiquetas = palabras del nombre + nombres de las subcarpetas;
  - formato = palabra fija que el recuadro usa para filtrar (cuadrado / vertical / historia),
    deducida de las medidas del nombre (1080x1080, 1080x1350, 1080x1920) o de la carpeta
    (fb, facebook, cuadrado → cuadrado; ig, instagram, post, vertical → vertical;
    stories, story, historia, historias → historia); se agrega como etiqueta;
  - título en WordPress = etiquetas separadas por espacio (es lo que busca el bot);
  - sube con publicar.subir_imagen_wordpress (respeta el switch: si PUBLICAR_WORDPRESS es
    apagado/simulado no sube nada);
  - anota cada subida en conectores/banco_subidas.json (ruta → id y url) para no repetir.

Uso:
    python conectores\\subir_banco.py "G:\\Mi unidad\\...\\Banco de imagenes" --probar   # lista qué haría
    python conectores\\subir_banco.py "C:\\ruta\\Banco de imagenes"                       # sube lo nuevo
La carpeta puede ser la de Drive para escritorio o una descarga local de la carpeta de Drive.
"""
import os, sys, json, re, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import publicar

REGISTRO = os.path.join(HERE, "banco_subidas.json")
EXT = {".jpg", ".jpeg", ".png", ".webp"}
IGNORAR = {"y", "de", "la", "el", "con", "en", "para", "img", "image", "foto", "photo", "final", "copia", "copy"}


# Medidas en el nombre → formato del recuadro (publicar_ui: cuadrado / vertical / historia)
MEDIDAS = {"1080x1080": "cuadrado", "1200x1200": "cuadrado", "1080x1350": "vertical", "1080x1920": "historia"}
# Nombres de carpeta → formato
CARPETAS = {"fb": "cuadrado", "facebook": "cuadrado", "cuadrado": "cuadrado", "post": "vertical",
            "ig": "vertical", "instagram": "vertical", "vertical": "vertical", "feed": "vertical",
            "stories": "historia", "story": "historia", "historia": "historia", "historias": "historia"}
FORMATOS = set(MEDIDAS.values())


def formato_de(ruta, raiz):
    """Deduce el formato por las medidas del nombre; si no, por la carpeta. None si no se sabe."""
    rel = os.path.relpath(ruta, raiz).replace("\\", "/").lower()
    m = re.search(r"(\d{3,4})\s*[x×]\s*(\d{3,4})", rel)
    if m:
        w, h = int(m.group(1)), int(m.group(2))
        f = MEDIDAS.get(f"{w}x{h}")
        if f:
            return f
        if w == h:
            return "cuadrado"
        return "historia" if h / w >= 1.6 else "vertical"
    for parte in re.split(r"[/\s_\-]+", rel):
        if parte in CARPETAS:
            return CARPETAS[parte]
    return None


def etiquetas_de(ruta, raiz):
    rel = os.path.relpath(ruta, raiz)
    partes = rel.replace("\\", "/").split("/")
    carpeta = partes[:-1]
    nombre = os.path.splitext(partes[-1])[0]
    crudo = " ".join(carpeta + [nombre])
    tokens = re.split(r"[\s_\-\.\(\)\[\],]+", crudo.lower())
    out = []
    for t in tokens:
        t = t.strip()
        if not t or t in IGNORAR or t.isdigit() or len(t) < 3:
            continue
        if re.fullmatch(r"\d{3,4}x\d{3,4}", t):      # las medidas no son etiqueta: van como formato
            continue
        if t not in out:
            out.append(t)
    f = formato_de(ruta, raiz)
    if f and f not in out:
        out.append(f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--probar", action="store_true", help="No sube: muestra qué haría")
    ap.add_argument("--quien", default="julian")
    a = ap.parse_args()
    raiz = os.path.abspath(a.carpeta)
    if not os.path.isdir(raiz):
        print("No existe la carpeta:", raiz); return 1
    reg = {}
    if os.path.exists(REGISTRO):
        reg = json.load(open(REGISTRO, encoding="utf-8"))
    cfg = publicar.Config()
    print(f"WordPress: modo {cfg.modo_wp} · {'configurado' if cfg.resumen()['wp_configurado'] else 'SIN claves'}")
    archivos = []
    for d, _, fs in os.walk(raiz):
        for f in sorted(fs):
            if os.path.splitext(f)[1].lower() in EXT:
                archivos.append(os.path.join(d, f))
    nuevos = [p for p in archivos if os.path.relpath(p, raiz) not in reg]
    print(f"{len(archivos)} imágenes · {len(archivos) - len(nuevos)} ya subidas · {len(nuevos)} nuevas")
    subidas = errores = 0
    for p in nuevos:
        rel = os.path.relpath(p, raiz)
        tags = etiquetas_de(p, raiz)
        titulo = " ".join(tags) or os.path.splitext(os.path.basename(p))[0]
        if a.probar:
            print(f"  · {rel}  →  título «{titulo}»  etiquetas {tags}")
            continue
        res = publicar.subir_imagen_wordpress(cfg, p, os.path.basename(p), titulo=titulo, etiquetas=tags,
                                              quien=a.quien, pieza="banco de imágenes")
        if res.get("url"):
            reg[rel] = {"id": res.get("id"), "url": res["url"], "titulo": titulo}
            subidas += 1
            print(f"  ✓ {rel} → {res['url']}")
            json.dump(reg, open(REGISTRO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        else:
            errores += 1
            print(f"  ✗ {rel}: {res.get('aviso')}")
    if not a.probar:
        print(f"\nSubidas {subidas} · errores {errores} · registro en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

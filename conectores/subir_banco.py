"""
subir_banco.py — Sube el banco de imágenes de Julián (carpeta con subcarpetas) a la
biblioteca de medios de WordPress, con las etiquetas del nombre de archivo (25/9).

Convención acordada el 24/9: Julián arma en Drive una carpeta con subcarpetas por formato/uso
(posteo_cuadrado, story, carrusel, fondo_frase…) y pone las etiquetas en el nombre de cada
archivo, separadas por guiones bajos o guiones: `atardecer_naturaleza_calma_cuadrado.jpg`.
Este script:
  - recorre la carpeta (y subcarpetas), toma jpg/jpeg/png/webp;
  - etiquetas = palabras del nombre + nombre de la subcarpeta;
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
        if t not in out:
            out.append(t)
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

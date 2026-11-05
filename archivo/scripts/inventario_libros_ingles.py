"""
Inventario de libros/ingles — SOLO MIDE, NO DECIDE.

Extrae el texto de cada archivo de libros/ingles/ y registra únicamente datos
verificables del propio documento. No infiere autor, ni obra, ni estado de
publicacion, ni "cual version es mejor". Esa decision se toma despues, mirando
estos numeros.

Qué mide por archivo:
  - paginas, caracteres, palabras
  - si tiene capa de texto (si da 0 chars, es escaneado y necesita OCR)
  - idioma detectado por frecuencia de palabras funcionales (es/en/de/it) + margen
  - sha1 del texto normalizado  -> duplicados EXACTOS
  - similitud Jaccard sobre 5-gramas entre todos los pares -> versiones del mismo texto
  - primeras lineas del documento (para leer el titulo real, no el del archivo)

Qué produce:
  libros/ingles/txt/<archivo>.txt     el texto extraido de cada uno
  libros/ingles/_inventario.json      todos los datos, para decidir con evidencia
  y un reporte por pantalla

Correr desde la carpeta fva-transcripcion:
    pip install pdfplumber
    python inventario_libros_ingles.py

Los .doc viejos (binarios) necesitan libreoffice o antiword; si no estan, el
script lo reporta y sigue, no inventa el contenido.
"""
import os, re, sys, json, glob, hashlib, subprocess, unicodedata
from itertools import combinations

BASE = os.path.dirname(os.path.abspath(__file__))
DIR_IN = os.path.join(BASE, "libros", "ingles")
DIR_TXT = os.path.join(DIR_IN, "txt")
OUT = os.path.join(DIR_IN, "_inventario.json")

# Palabras funcionales: son las que mas se repiten y casi no se comparten entre
# idiomas. Sirven para detectar idioma sin instalar nada ni adivinar.
STOP = {
    "es": "de la que el en y a los del se las por un para con no una su al lo como mas pero sus le ya o este si porque esta entre cuando muy sin sobre",
    "en": "the of and to in a is that it for was as with on be by not this are from at or an but have has had they you we all which their there",
    "de": "der die und in den von zu das mit sich des auf fur ist im dem nicht ein eine als auch es an werden aus er hat dass sie nach wird bei",
    "it": "di che e il la per un in una non sono mi si ma con le ha come io ci se da lo cosa questo tutto qui piu quando",
}
STOP = {k: set(v.split()) for k, v in STOP.items()}


def norm_txt(s):
    """Normaliza para comparar: sin acentos, minusculas, solo letras y espacios."""
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
    return re.sub(r"[^a-z0-9\s]+", " ", re.sub(r"\s+", " ", s)).strip()


def detectar_idioma(texto):
    """Devuelve (idioma, confianza 0-1, margen sobre el 2do). Sin adivinanzas:
    si el margen es chico, hay que mirarlo a mano."""
    pal = norm_txt(texto).split()
    if len(pal) < 50:
        return None, 0.0, 0.0
    muestra = pal[:20000]
    tot = len(muestra)
    puntajes = {k: sum(1 for w in muestra if w in v) / tot for k, v in STOP.items()}
    orden = sorted(puntajes.items(), key=lambda x: -x[1])
    (i1, p1), (_, p2) = orden[0], orden[1]
    return i1, round(p1, 4), round(p1 - p2, 4)


def shingles(texto, n=5, tope=4000):
    """Conjunto de 5-gramas de palabras. Sirve para ver si dos archivos son la
    misma obra en distinta version."""
    pal = norm_txt(texto).split()
    if len(pal) < n:
        return set()
    paso = max(1, (len(pal) - n) // tope)
    return {" ".join(pal[i:i + n]) for i in range(0, len(pal) - n, paso)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def extraer_pdf(path):
    """Texto + cantidad de paginas. pdftotext (poppler) primero porque es 20x mas
    rapido; pdfplumber de respaldo si no esta instalado."""
    try:
        r = subprocess.run(["pdftotext", "-layout", path, "-"],
                           capture_output=True, timeout=300)
        if r.returncode == 0:
            texto = r.stdout.decode("utf-8", "replace")
            paginas = texto.count("\f") + (1 if texto.strip() else 0)   # pdftotext separa paginas con \f
            return texto, paginas, "pdftotext"
    except FileNotFoundError:
        pass
    except Exception as e:
        return "", 0, f"error pdftotext: {e}"
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            paginas = [(p.extract_text() or "") for p in pdf.pages]
        return "\n".join(paginas), len(paginas), "pdfplumber"
    except ImportError:
        return "", 0, "sin extractor de pdf: instalar poppler (pdftotext) o pdfplumber"
    except Exception as e:
        return "", 0, f"error pdfplumber: {e}"


def extraer_doc(path):
    """.doc binario: libreoffice o antiword. Si no hay ninguno, lo reporta."""
    try:
        r = subprocess.run(["antiword", path], capture_output=True, timeout=300)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.decode("utf-8", "replace"), 0, "antiword"
    except Exception:
        pass
    try:
        salida = os.path.join(DIR_TXT, "_lo")
        os.makedirs(salida, exist_ok=True)
        subprocess.run(["libreoffice", "--headless", "--convert-to", "txt:Text",
                        "--outdir", salida, path], capture_output=True, timeout=600)
        cand = os.path.join(salida, os.path.splitext(os.path.basename(path))[0] + ".txt")
        if os.path.exists(cand):
            return open(cand, encoding="utf-8", errors="replace").read(), 0, "libreoffice"
    except Exception:
        pass
    return "", 0, "PENDIENTE: falta antiword o libreoffice para leer .doc"


def main():
    if not os.path.isdir(DIR_IN):
        raise SystemExit(f"No existe {DIR_IN}")
    os.makedirs(DIR_TXT, exist_ok=True)

    archivos = sorted(f for f in glob.glob(os.path.join(DIR_IN, "*"))
                      if os.path.isfile(f) and not os.path.basename(f).startswith("_"))
    if not archivos:
        raise SystemExit("No hay archivos en libros/ingles/")

    registros, textos = [], {}
    for path in archivos:
        nombre = os.path.basename(path)
        ext = os.path.splitext(nombre)[1].lower()
        if ext == ".pdf":
            texto, paginas, metodo = extraer_pdf(path)
        elif ext in (".doc", ".docx"):
            texto, paginas, metodo = extraer_doc(path)
        elif ext == ".txt":
            texto, paginas, metodo = open(path, encoding="utf-8", errors="replace").read(), 0, "txt"
        else:
            texto, paginas, metodo = "", 0, f"formato no soportado ({ext})"

        texto = re.sub(r"[ \t]+", " ", texto or "").strip()
        if texto:
            with open(os.path.join(DIR_TXT, nombre + ".txt"), "w", encoding="utf-8") as fo:
                fo.write(texto)

        idioma, conf, margen = detectar_idioma(texto)
        primeras = [l.strip() for l in texto.split("\n") if l.strip()][:8]
        registros.append({
            "archivo": nombre,
            "bytes": os.path.getsize(path),
            "metodo_extraccion": metodo,
            "paginas": paginas or None,
            "caracteres": len(texto),
            "palabras": len(texto.split()),
            "capa_de_texto": bool(texto.strip()),
            "idioma_detectado": idioma,
            "idioma_confianza": conf,
            "idioma_margen": margen,
            "sha1_texto_normalizado": hashlib.sha1(norm_txt(texto).encode()).hexdigest() if texto else None,
            "primeras_lineas": primeras,
            # se completan a mano, con evidencia, en el paso siguiente:
            "obra": None, "version_elegida": None, "nota": None,
        })
        textos[nombre] = texto
        print(f"  {nombre[:58]:58} {len(texto.split()):>7} pal  {metodo}")

    # --- duplicados exactos ---
    porhash = {}
    for r in registros:
        if r["sha1_texto_normalizado"]:
            porhash.setdefault(r["sha1_texto_normalizado"], []).append(r["archivo"])
    exactos = [v for v in porhash.values() if len(v) > 1]

    # --- versiones del mismo texto (similitud alta) ---
    sh = {n: shingles(t) for n, t in textos.items() if t}
    pares = []
    for a, b in combinations(sorted(sh), 2):
        j = jaccard(sh[a], sh[b])
        if j >= 0.10:
            pares.append({"a": a, "b": b, "jaccard": round(j, 3)})
    pares.sort(key=lambda x: -x["jaccard"])

    datos = {"carpeta": DIR_IN, "archivos": registros,
             "duplicados_exactos": exactos, "pares_similares": pares}
    with open(OUT, "w", encoding="utf-8") as fo:
        json.dump(datos, fo, ensure_ascii=False, indent=2)

    print("\n=== IDIOMA DETECTADO ===")
    for r in registros:
        marca = "" if r["idioma_margen"] >= 0.02 else "   <- margen chico, revisar a mano"
        print(f"  {r['archivo'][:52]:52} {str(r['idioma_detectado']):4} "
              f"(margen {r['idioma_margen']}){marca}")

    sin_texto = [r["archivo"] for r in registros if not r["capa_de_texto"]]
    if sin_texto:
        print("\n=== SIN CAPA DE TEXTO (escaneados: necesitan OCR) ===")
        for n in sin_texto:
            print("  " + n)

    if exactos:
        print("\n=== DUPLICADOS EXACTOS (mismo texto) ===")
        for g in exactos:
            print("  " + " == ".join(g))

    print("\n=== PARES SIMILARES (posibles versiones de la misma obra) ===")
    for p in pares[:25]:
        print(f"  {p['jaccard']:.3f}  {p['a'][:40]:40} ~ {p['b'][:40]}")
    if not pares:
        print("  (ninguno por encima de 0.10)")

    print(f"\nTexto extraido en: {DIR_TXT}")
    print(f"Inventario en:     {OUT}")
    print("\nSiguiente paso: con estos numeros se completa 'obra' y 'version_elegida'\n"
          "en el inventario. Nada se decide antes de tener el dato.")


if __name__ == "__main__":
    main()

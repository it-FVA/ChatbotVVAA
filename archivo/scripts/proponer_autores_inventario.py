"""
proponer_autores_inventario.py — Propuestas de autor/tipo para los artículos web sin autor del Inventario.

No decide nada: para cada artículo sin autor en el corpus escribe una PROPUESTA y DE DÓNDE SALE, para que
Pato acepte o corrija. Las señales, en orden:
  1. categoría del sitio con nombre de persona  -> propuesta = esa persona   (criterio de Pato: el pensador cuyas ideas trae)
  2. categoría del sitio de tipo (eventos, tienda, talleres) -> propuesta = evento / tienda / video
  3. episodio de Ecos: "Amalia Insua conversa con X"  -> propuesta = X
  4. la primera oración nombra a UN solo autor conocido -> propuesta = ese autor
  5. sin señal -> propuesta vacía; va la primera oración para que Pato decida sin abrir el link

Salida: analisis/inventario-propuestas-autor.csv (una fila por artículo sin autor, clave = URL).
Se importa como pestaña nueva del Inventario; la columna Autor no se toca.
"""
import json, re, csv, collections, os

BASE = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(BASE, "web/articulos.jsonl"), encoding="utf-8")]

# autor por URL según el corpus (lo que ya está identificado no se toca)
autor_corpus = {}
for l in open(os.path.join(BASE, "corpus/fragmentos.jsonl"), encoding="utf-8"):
    f = json.loads(l)
    if f.get("fuente") == "web":
        autor_corpus.setdefault(f.get("url"), f.get("autor"))

def cats(r):
    c = r["categorias"]
    return c if isinstance(c, list) else eval(c)

TIPO = {
    "Próximos eventos online": "evento", "Eventos online": "evento", "Actividades": "evento", "Encuentro 2015": "evento",
    "Tienda Online": "tienda",
    "Talleres grabados": "video", "Videos de prácticas": "video", "Videos TED": "video",
}
TEMAS = {"Practicando la gratitud", "Espiritualidad", "Vida en plenitud", "Comunidad y pertenencia", "Bienestar",
         "Crisis y oportunidad", "Inspiración", "Educación", "Ecos", "Gratitud", "Cuidado de la Tierra",
         "Cuentos para chicos", "Diálogo interreligioso", "Confianza plena", "Ampliar la mirada", "Vivir el presente",
         "Artículos", "Programa Presencia", "Música", "Educando a Nuestro Futuro", "Blog", "Redes Sociales",
         "Frase del día", "Gratefulness.org", "Artículos Hermano David"} | set(TIPO)

# personas = toda categoría del sitio que no es tema ni tipo (en todos los artículos, no solo los sin autor)
todas = collections.Counter(c for r in rows for c in cats(r))
personas = sorted(c for c in todas if c not in TEMAS)
# autores conocidos: personas-categoría + autores ya asignados en el corpus
conocidos = (set(personas) | {a for a in autor_corpus.values() if a}) - TEMAS
conocidos.discard("Br. David")
alias = {"Br. David": ["Hermano David", "Brother David", "Steindl-Rast"]}

def primera_oracion(t):
    t = re.sub(r"\s+", " ", (t or "").strip())
    # saltar una primera línea que sea solo un nombre (firma)
    m = re.match(r"(.{20,400}?[\.\?\!])(\s|$)", t)
    return (m.group(1) if m else t[:300]).strip()

NOMBRE = r"([A-ZÁÉÍÓÚÑ][\wáéíóúñü\.\-]+(?: (?:de |del |di |la )?[A-ZÁÉÍÓÚÑ][\wáéíóúñü\.\-]+){1,3})"
PATRONES_ECOS = [
    r"conversa(?:mos|n)? con (?:la |el |una |un )?(?:[a-záéíóú]+ ){0,2}" + NOMBRE,
    r"Amalia(?: Insua)? y " + NOMBRE,
    NOMBRE + r" y Amalia",
    r"junto a " + NOMBRE,
    r"(?:entrevista(?:mos)? a|charla con) " + NOMBRE,
    NOMBRE + r",? (?:comparte|reflexiona|nos invita|explora|nos propone)",
]
NO_INVITADO = {"Amalia Insua", "Amalia", "Ecos", "Fundación", "Vivir Agradecidos", "Insua"}

def invitado_ecos(titulo, texto):
    m = re.search(r",? con " + NOMBRE + r"\s*$", titulo)
    if m and m.group(1) not in NO_INVITADO:
        return m.group(1)
    for pat in PATRONES_ECOS:
        for m in re.finditer(pat, texto):
            n = m.group(1).strip(" .,")
            if n not in NO_INVITADO and not n.startswith("Amalia") and "Ecos" not in n:
                return n
    return ""

def proponer(r):
    cs = cats(r)
    texto = r.get("texto") or ""
    p1 = primera_oracion(texto)
    pers = [c for c in cs if c in personas]
    if pers:
        return pers[0], f"categoría del sitio: {pers[0]}", p1
    if "Ecos" in cs or texto.lstrip().startswith("En este episodio") or "En esta conversación" in texto[:200]:
        nombre = invitado_ecos(r["titulo"], texto[:700])
        if nombre:
            return nombre, "Ecos: el texto dice con quién conversa", p1
        return "", "Ecos: no dice con quién conversa en el texto", p1
    tipos = [TIPO[c] for c in cs if c in TIPO]
    if tipos:
        return tipos[0], f"categoría del sitio: {[c for c in cs if c in TIPO][0]}", p1
    if "Gratefulness.org" in cs:
        return "Gratefulness.org", "categoría del sitio: Gratefulness.org (revisar si es Br. David)", p1
    encontrados = [a for a in conocidos if a in p1]
    for a, als in alias.items():
        if any(x in p1 for x in als):
            encontrados.append(a)
    encontrados = sorted(set(encontrados))
    if len(encontrados) == 1:
        return encontrados[0], "la primera oración lo nombra", p1
    if len(encontrados) > 1:
        return "", "la primera oración nombra a varios: " + ", ".join(encontrados), p1
    return "", "sin señal", p1

sin = [r for r in rows if not autor_corpus.get(r["url"])]
out = os.path.join(BASE, "analisis/inventario-propuestas-autor.csv")
resumen = collections.Counter()
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["URL", "Título", "Categorías del sitio", "Propuesta", "De dónde sale", "Primera oración", "Aceptar (SI / corregir)"])
    for r in sorted(sin, key=lambda r: r["titulo"].lower()):
        prop, origen, p1 = proponer(r)
        resumen[origen.split(":")[0]] += 1
        w.writerow([r["url"], r["titulo"], ", ".join(cats(r)), prop, origen, p1, ""])

print(f"{len(sin)} artículos sin autor -> {out}")
for k, v in resumen.most_common():
    print(f"  {v:4d}  {k}")

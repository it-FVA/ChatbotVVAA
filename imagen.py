"""
imagen.py — Texto sobre imagen (28/9). Pieza de redes = foto del banco + frase encima + firma.

Decidido en la reunión del 28/9: lo hace el bot con una herramienta propia (Pillow), Canva no entra.
Julián arma el banco de fotos limpias; esto toma una de esas fotos y la frase de la pieza y devuelve
el JPG listo para publicar. No genera imágenes ni busca en internet.

Uso:
    from imagen import componer_imagen
    jpg_bytes = componer_imagen(foto, texto, firma="— Br. David", formato="cuadrado")

`foto` puede ser bytes, una ruta o una URL http(s). `formato`: "cuadrado" (1080×1080, IG/FB),
"vertical" (1080×1350, feed IG), "retrato" (1080×1440, 3:4, el nuevo del feed) o "historia" (1080×1920). Devuelve bytes JPEG.

Cómo compone: recorta la foto para cubrir el lienzo (sin deformar), oscurece con un degradado suave
para que el texto blanco se lea sobre cualquier fondo, elige el tamaño de letra más grande con el
que la frase entra en la caja (máx. 7 líneas), la centra, y abajo pone la firma en cursiva.
Tipografías en `fuentes/` (licencia OFL). `tipografia`: "Lora" (serif, la de siempre) o "Lato"
(sans); para sumar otra, poner el .ttf en `fuentes/` y agregarla a TIPOGRAFIAS. `posicion`: "centro"
(como siempre), "arriba" o "abajo"; el degradado oscuro acompaña a la posición. `alineacion`:
"centro" o "izquierda". (8/10, pedido de Julián tras la primera prueba real.)
(2/12, pedido de Julián) placas tipo carátula: `tamano` (tamaño del título, TAMANOS) y `subtitulo` (texto aparte debajo del título).
"""
import io
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "fuentes")

# (2/12, pedido de Julián) color del texto: para fondos muy claros, tipografía oscura. nombre → (cita, firma, sombra, aclarar el fondo)
COLORES = {
    "blanco": ((255, 255, 255), (235, 235, 235), (0, 0, 0), False),
    "azul Fundación": ((0, 50, 63), (0, 50, 63), (255, 255, 255), True),     # #00323F
    "negro": ((20, 20, 20), (40, 40, 40), (255, 255, 255), True),
}
COLOR_DEFAULT = "blanco"

FORMATOS = {
    "cuadrado": (1080, 1080),
    "vertical": (1080, 1350),
    "retrato": (1080, 1440),     # (2/12, pedido de Julián) 3:4, el formato nuevo de posteo de Instagram
    "historia": (1080, 1920),
}
# nombre visible → (archivo de la cita, archivo de la firma en cursiva)
# (15/10) Raleway es la tipografía de la Fundación (Julián la mandó; es la misma de Google Fonts, OFL).
# Es variable: el peso se elige con PESOS. Va primera = la que sale por defecto.
TIPOGRAFIAS = {
    "Raleway (Fundación)": ("Raleway-Variable.ttf", "Raleway-Italic-Variable.ttf"),
    "Lora": ("Lora-Variable.ttf", "Lato-Italic.ttf"),
    "Lato": ("Lato-Regular.ttf", "Lato-Italic.ttf"),
}
PESOS = {"normal": 400, "fina": 300, "negrita": 700}   # eje wght de las fuentes variables; Lato (fija): la negrita se simula con un trazo (2/12)
TIPOGRAFIA_DEFAULT = "Raleway (Fundación)"
# (2/12, pedido de Julián) placas tipo carátula: tamaño del título. nombre → tamaño máximo en px (None = el ajuste automático de siempre,
# 64 → 34). Con un tamaño fijo igual se achica si el texto no entra en la caja.
TAMANOS = {"automático": None, "chico": 48, "mediano": 72, "grande": 96}
TAMANO_DEFAULT = "automático"
POSICIONES = ("centro", "arriba", "abajo")
ALINEACIONES = ("centro", "izquierda")
# (13/10) Logos que Julián subió a la biblioteca de WordPress (reunión 13/10: "qué logo querés" +
# tamaño estándar por formato). nombre visible → URL. Tamaño: los apaisados ocupan el 22 % del ancho,
# los cuadrados (la flor) el 10 % del alto; margen 5 % (8 % arriba/abajo en historias, por la interfaz de IG).
LOGOS = {
    "Sin logo": None,
    "Amarillo": "https://viviragradecidos.org/wp-content/uploads/2026/10/Logo_VA_2026_amarillo_sombra.png",
    "Blanco": "https://viviragradecidos.org/wp-content/uploads/2026/10/Logo_VA_2026_boanco_sombra.png",
    "Flor amarilla": "https://viviragradecidos.org/wp-content/uploads/2026/10/Logo_VA_2026_flor_amarillo_sombra.png",
    "Flor blanca": "https://viviragradecidos.org/wp-content/uploads/2026/10/Logo_VA_2026_flor_blanco_sombra.png",
}
POSICIONES_LOGO = ("abajo derecha", "abajo izquierda", "abajo centro", "arriba derecha", "arriba izquierda", "arriba centro")
_LOGO_CACHE = {}


def _logo_png(logo):
    """logo: nombre de LOGOS, URL o bytes. Devuelve Image RGBA o None."""
    if not logo:
        return None
    src = LOGOS.get(logo, logo) if isinstance(logo, str) else logo
    if not src:
        return None
    k = src if isinstance(src, str) else hash(bytes(src))
    if k not in _LOGO_CACHE:
        _LOGO_CACHE[k] = _abrir(src, max_lado=None).convert("RGBA")
    return _LOGO_CACHE[k]


def _pegar_logo(img, logo, posicion_logo, formato):
    """Pega el logo con tamaño estándar. Devuelve (img, alto_ocupado_arriba, alto_ocupado_abajo)."""
    lg = _logo_png(logo)
    if lg is None:
        return img, 0, 0
    ancho, alto = img.size
    if lg.width / max(lg.height, 1) > 1.5:
        w = int(ancho * 0.22); h = int(lg.height * w / lg.width)
    else:
        h = int(alto * 0.10); w = int(lg.width * h / lg.height)
    lg = lg.resize((max(w, 1), max(h, 1)), Image.LANCZOS)
    mx = int(ancho * 0.05)
    my = int(alto * (0.08 if formato == "historia" else 0.05))
    pos = posicion_logo if posicion_logo in POSICIONES_LOGO else "abajo derecha"
    vert, horiz = pos.split(" ", 1)
    x = {"derecha": ancho - mx - w, "izquierda": mx, "centro": (ancho - w) // 2}[horiz]
    y = alto - my - h if vert == "abajo" else my
    img.paste(lg, (x, y), lg)
    ocupado = my + h
    return img, (ocupado if vert == "arriba" else 0), (ocupado if vert == "abajo" else 0)


def _fuente(nombre, tam, peso=400):
    ruta = os.path.join(FUENTES, nombre)
    try:
        f = ImageFont.truetype(ruta, tam)
    except OSError:
        return ImageFont.load_default()
    # Fuentes variables: la instancia por defecto puede ser "Thin" (Raleway); fijamos el peso pedido.
    try:
        if f.get_variation_axes():
            f.set_variation_by_axes([peso])
    except Exception:
        pass
    return f


def _trazo_negrita(f, peso):
    """(2/12) Grosor del trazo con el que se simula la negrita en una fuente fija (Lato no tiene Lato-Bold.ttf): 0 si la fuente es
    variable (el peso ya lo da el eje wght) o si no se pidió negrita."""
    if peso < 700:
        return 0
    try:
        if f.get_variation_axes():
            return 0
    except Exception:       # fuente fija: OSError en Pillow
        pass
    return max(1, round(f.size / 30))


# (18/11) Tope de memoria al abrir fotos: el 17/11 la API de Render (512 MB) se quedó sin memoria con una foto externa grande
# (Trello 7qfaoRhG). Una foto se baja hasta MAX_BYTES, se rechaza si tiene más de MAX_PIXELES (antes de decodificarla) y se reduce
# al decodificar a MAX_LADO por lado (los JPEG se decodifican ya chicos con `draft`; el lienzo final es de 1080 px, no se pierde nada).
MAX_BYTES = 40 * 1024 * 1024
MAX_PIXELES = 50_000_000
MAX_LADO = 2400


def _abrir(foto, max_lado=MAX_LADO):
    """Abre una foto (bytes, ruta o URL http(s)) con tope de tamaño. Devuelve una Image de a lo sumo max_lado por lado."""
    if isinstance(foto, (bytes, bytearray)):
        datos = bytes(foto)
    elif isinstance(foto, str) and foto.startswith(("http://", "https://")):
        import urllib.request
        req = urllib.request.Request(foto, headers={"User-Agent": "Mozilla/5.0 (FVA imagen.py)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            datos = r.read(MAX_BYTES + 1)
    else:
        with open(foto, "rb") as fh:
            datos = fh.read(MAX_BYTES + 1)
    if len(datos) > MAX_BYTES:
        raise ValueError(f"la foto pesa más de {MAX_BYTES // (1024 * 1024)} MB; usá una más liviana")
    img = Image.open(io.BytesIO(datos))
    w, h = img.size            # el encabezado alcanza: todavía no se decodificó
    if w * h > MAX_PIXELES:
        raise ValueError(f"la foto es demasiado grande ({w}×{h}); el tope es {MAX_PIXELES // 1_000_000} megapíxeles")
    if max_lado and max(w, h) > max_lado:
        img.thumbnail((max_lado, max_lado), Image.LANCZOS)   # JPEG: decodifica reducido (draft); PNG/WebP: reduce apenas carga
    return img


def _partir(texto, fuente, ancho_max, draw):
    """Parte el texto en líneas que entren en ancho_max con esa fuente. Respeta saltos de línea."""
    lineas = []
    for parrafo in texto.split("\n"):
        if not parrafo.strip():
            lineas.append("")
            continue
        # textwrap por cantidad de caracteres es una aproximación; después se verifica en píxeles.
        ancho_char = max(draw.textlength("n", font=fuente), 1)
        cols = max(int(ancho_max / ancho_char), 8)
        for linea in textwrap.wrap(parrafo, width=cols, break_long_words=False, break_on_hyphens=False):
            while draw.textlength(linea, font=fuente) > ancho_max and " " in linea:
                # se pasó: mover la última palabra a la línea siguiente
                cabeza, cola = linea.rsplit(" ", 1)
                lineas.append(cabeza)
                linea = cola
            lineas.append(linea)
    # (2/12) un separador suelto al final de una línea («Pará · Mirá ·» / «Respondé») se saca: el corte de línea ya separa
    for i in range(len(lineas) - 1):
        partes = lineas[i].rsplit(" ", 1)
        if len(partes) == 2 and partes[1] in _SEPARADORES and lineas[i + 1]:
            lineas[i] = partes[0]
    return lineas


_SEPARADORES = ("·", "•", "-", "–", "—", "|", "/")


def _ajustar(texto, draw, ancho_max, alto_max, fuente_nombre, tam_max=64, tam_min=34, max_lineas=9, peso=400):
    """Busca el tamaño de letra más grande con el que el texto entra en la caja."""
    for tam in range(tam_max, tam_min - 1, -2):
        f = _fuente(fuente_nombre, tam, peso)
        lineas = _partir(texto, f, ancho_max, draw)
        interlineado = int(tam * 1.32)
        alto = interlineado * len(lineas)
        if len(lineas) <= max_lineas and alto <= alto_max:
            return f, lineas, interlineado
    f = _fuente(fuente_nombre, tam_min, peso)
    lineas = _partir(texto, f, ancho_max, draw)[:max_lineas]
    if len(lineas) == max_lineas and not lineas[-1].endswith("…"):
        lineas[-1] = lineas[-1].rstrip(".,;:") + "…"
    return f, lineas, int(tam_min * 1.32)


def componer_imagen(foto, texto, firma="— Br. David", formato="cuadrado", oscurecer=0.45, calidad=90,
                    tipografia=None, posicion="centro", alineacion="centro", logo=None, posicion_logo="abajo derecha",
                    peso="normal", color=None, tamano=None, subtitulo=None):
    """Devuelve bytes JPEG: la foto recortada al formato, oscurecida (o aclarada si el texto es oscuro), con el texto y la firma.
    (2/12, pedido de Julián) placas tipo carátula: `tamano` (TAMANOS: automático | chico | mediano | grande) fija el tamaño máximo del
    título y `subtitulo` es un texto aparte debajo del título (misma tipografía sin cursiva, peso normal, 0,6× el título, mínimo 30 px);
    la firma, si hay, va debajo del subtítulo. Sin los dos, la placa sale igual que siempre."""
    tipografia = tipografia or TIPOGRAFIA_DEFAULT
    tam_max = TAMANOS.get(tamano or TAMANO_DEFAULT, None) or 64
    subtitulo = (subtitulo or "").strip()
    fill_cita, fill_firma, sombra, aclarar = COLORES.get(color or COLOR_DEFAULT, COLORES[COLOR_DEFAULT])
    wght = PESOS.get(peso, 400)
    ancho, alto = FORMATOS.get(formato, FORMATOS["cuadrado"])
    f_cita_nombre, f_firma_nombre = TIPOGRAFIAS.get(tipografia, TIPOGRAFIAS[TIPOGRAFIA_DEFAULT])
    posicion = posicion if posicion in POSICIONES else "centro"
    alineacion = alineacion if alineacion in ALINEACIONES else "centro"
    img = _abrir(foto)
    img = ImageOps.exif_transpose(img).convert("RGB")
    img = ImageOps.fit(img, (ancho, alto), method=Image.LANCZOS, centering=(0.5, 0.5))

    # Degradado: más oscuro en el centro-abajo donde va el texto, más suave arriba.
    velo = Image.new("L", (1, alto))
    for y in range(alto):
        t = y / max(alto - 1, 1)
        if posicion == "arriba":
            t = 1.0 - t   # el texto va arriba: ahí va lo más oscuro
        # 0.55·oscurecer en el extremo lejano → oscurecer pleno desde el 35% hacia el texto
        peso = oscurecer * (0.55 + 0.45 * min(t / 0.35, 1.0))
        velo.putpixel((0, y), int(255 * peso))
    velo = velo.resize((ancho, alto))
    negro = Image.new("RGB", (ancho, alto), (255, 255, 255) if aclarar else (0, 0, 0))   # (2/12) texto oscuro: se aclara el fondo
    img = Image.composite(negro, img, velo)

    img, logo_arriba, logo_abajo = _pegar_logo(img, logo, posicion_logo, formato)

    draw = ImageDraw.Draw(img)
    margen = int(ancho * 0.09)
    ancho_caja = ancho - 2 * margen
    alto_caja = int(alto * 0.62)

    texto = (texto or "").strip()
    if not texto:
        # (13/10) foto + logo, sin frase
        salida = io.BytesIO()
        img.save(salida, format="JPEG", quality=calidad, optimize=True)
        return salida.getvalue()
    # (2/12) con subtítulo, el título se ajusta en lo que queda de la caja después del subtítulo y la firma (dos o tres pasadas:
    # el tamaño del subtítulo depende del del título). Sin subtítulo, el ajuste es el de siempre.
    reservado = 0
    for _ in range(3):
        f_cita, lineas, inter = _ajustar(texto, draw, ancho_caja, max(alto_caja - reservado, int(alto * 0.15)), f_cita_nombre, tam_max=tam_max, peso=wght)
        f_firma = _fuente(f_firma_nombre, max(int(f_cita.size * 0.72), 34), 400)   # (2/12, Julián) firma más grande: era 0.55 / 26
        alto_firma = int(f_firma.size * 1.3) if firma else 0
        if subtitulo:
            f_sub = _fuente(f_cita_nombre, max(int(f_cita.size * 0.6), 30), 400)
            lineas_sub = _partir(subtitulo, f_sub, ancho_caja, draw)[:4]
            inter_sub = int(f_sub.size * 1.32)
            sep_sub = int(inter * 1.1)
            alto_sub = inter_sub * len(lineas_sub)
        else:
            f_sub, lineas_sub, inter_sub, sep_sub, alto_sub = None, [], 0, 0, 0
        sep_firma = int((inter_sub or inter) * 0.9) if firma else 0
        necesario = sep_sub + alto_sub + (sep_firma + alto_firma if subtitulo else 0)
        if not subtitulo or inter * len(lineas) + necesario <= alto_caja or necesario == reservado:
            break
        reservado = necesario
    trazo = _trazo_negrita(f_cita, wght)

    alto_texto = inter * len(lineas)
    bloque = alto_texto + sep_sub + alto_sub + sep_firma + alto_firma
    if posicion == "arriba":
        y = max(int(alto * 0.10), logo_arriba + int(alto * 0.03))
    elif posicion == "abajo":
        y = alto - bloque - max(int(alto * 0.10), logo_abajo + int(alto * 0.03))
    else:
        y = (alto - bloque) // 2 + int(alto * 0.03)

    def _x(w):
        return margen if alineacion == "izquierda" else (ancho - w) / 2

    for linea in lineas:
        w = draw.textlength(linea, font=f_cita)
        x = _x(w)
        draw.text((x + 2, y + 2), linea, font=f_cita, fill=sombra, stroke_width=trazo, stroke_fill=sombra)
        draw.text((x, y), linea, font=f_cita, fill=fill_cita, stroke_width=trazo, stroke_fill=fill_cita)
        y += inter

    if subtitulo:
        y += sep_sub
        for linea in lineas_sub:
            w = draw.textlength(linea, font=f_sub)
            x = _x(w)
            draw.text((x + 2, y + 2), linea, font=f_sub, fill=sombra)
            draw.text((x, y), linea, font=f_sub, fill=fill_cita)
            y += inter_sub

    if firma:
        y += sep_firma
        w = draw.textlength(firma, font=f_firma)
        x = _x(w)
        draw.text((x + 1, y + 1), firma, font=f_firma, fill=sombra)
        draw.text((x, y), firma, font=f_firma, fill=fill_firma)

    salida = io.BytesIO()
    img.save(salida, format="JPEG", quality=calidad, optimize=True)
    return salida.getvalue()


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("uso: python imagen.py <foto> <salida.jpg> [texto]")
        sys.exit(1)
    txt = sys.argv[3] if len(sys.argv) > 3 else "“Una vez que logres ser simultáneamente consciente de la luz y de la oscuridad, podrás mirar con nuevos ojos a todo lo que se presenta oscuro a tu alrededor.”"
    with open(sys.argv[2], "wb") as f:
        f.write(componer_imagen(sys.argv[1], txt))
    print("ok", sys.argv[2])


# ---------------- (23/10, prueba de Julián) Cabecera del newsletter ----------------
# "Que la imagen se ajuste sola al formato de la cabecera y que el título vaya encima; fondo oscuro → letra blanca,
# fondo claro → azul de la Fundación." Formato fijo 1600×500 (en el mail se ve a 600×188).
CABECERA_ANCHO, CABECERA_ALTO = 1600, 500
AZUL_FUNDACION = (0, 50, 63)       # #00323f


def _luminancia(img):
    """0 (negro) a 255 (blanco): promedio del gris de la imagen (ya recortada a la zona que importa)."""
    g = img.convert("L").resize((32, 32))
    px = list(g.getdata())
    return sum(px) / max(len(px), 1)


def componer_cabecera(foto, titulo, ancho=CABECERA_ANCHO, alto=CABECERA_ALTO, calidad=88, color=None):
    """Devuelve (bytes JPEG, "blanco"|"azul"): la foto recortada a 1600×500 con el título centrado encima.
    El color de la letra sale solo del fondo (luminancia de la franja central): oscuro → blanco, claro → azul #00323f;
    `color` lo fuerza. Sin título, devuelve la foto recortada sola."""
    img = _abrir(foto)
    img = ImageOps.exif_transpose(img).convert("RGB")
    img = ImageOps.fit(img, (ancho, alto), method=Image.LANCZOS, centering=(0.5, 0.5))
    titulo = " ".join((titulo or "").split())
    franja = img.crop((int(ancho * 0.15), int(alto * 0.2), int(ancho * 0.85), int(alto * 0.8)))
    oscuro = _luminancia(franja) < 128
    elegido = color if color in ("blanco", "azul") else ("blanco" if oscuro else "azul")
    if not titulo:
        salida = io.BytesIO()
        img.save(salida, format="JPEG", quality=calidad, optimize=True)
        return salida.getvalue(), elegido
    # un velo suave para que la letra se lea sobre fotos con mucho detalle (más oscuro o más claro según la letra)
    velo = Image.new("RGB", (ancho, alto), (0, 0, 0) if elegido == "blanco" else (255, 255, 255))
    img = Image.blend(img, velo, 0.18)
    draw = ImageDraw.Draw(img)
    f_nombre, _ = TIPOGRAFIAS[TIPOGRAFIA_DEFAULT]
    margen = int(ancho * 0.08)
    f, lineas, inter = _ajustar(titulo, draw, ancho - 2 * margen, int(alto * 0.7), f_nombre, tam_max=110, tam_min=48, max_lineas=3, peso=700)
    rgb = (255, 255, 255) if elegido == "blanco" else AZUL_FUNDACION
    y = (alto - inter * len(lineas)) // 2
    for linea in lineas:
        w = draw.textlength(linea, font=f)
        draw.text(((ancho - w) / 2, y), linea, font=f, fill=rgb)
        y += inter
    salida = io.BytesIO()
    img.save(salida, format="JPEG", quality=calidad, optimize=True)
    return salida.getvalue(), elegido


# ---------------- (14/12, weekly: Frase y Práctica del día) Placa de color ----------------
# Texto sobre fondo PLANO en vez de foto: la segunda historia de cada mañana (la práctica del día) y, más adelante, la plantilla
# «Placa de color» que pidió Beto. Misma tipografía, márgenes y logo que componer_imagen; sin degradado ni sombra (el fondo es liso).
# Fondos con nombre → hex. El azul Fundación es el de la marca (#00323F, el mismo de COLORES); «crema» y «amarillo» son provisorios
# (crema = el fondo del mail local, amarillo = el --amarillo de la web) hasta que el manual de marca los fije. Cualquier "#RRGGBB" vale.
FONDOS_PLACA = {"azul Fundación": "#00323F", "crema": "#F3EFE4", "amarillo": "#F4B43C", "blanco": "#FFFFFF", "negro": "#141414"}
FONDO_PLACA_DEFAULT = "azul Fundación"


def _rgb(color, defecto):
    """Un color como (r, g, b): nombre de FONDOS_PLACA o de COLORES (el color de la cita), "#RRGGBB" / "#RGB", o una tupla.
    Cualquier otra cosa → `defecto`."""
    if isinstance(color, (tuple, list)) and len(color) == 3:
        return tuple(int(c) for c in color)
    if isinstance(color, str):
        s = color.strip()
        if s in FONDOS_PLACA:
            s = FONDOS_PLACA[s]
        elif s in COLORES:
            return COLORES[s][0]
        s = s.lstrip("#")
        if len(s) == 3 and all(c in "0123456789abcdefABCDEF" for c in s):
            s = "".join(c * 2 for c in s)
        if len(s) == 6 and all(c in "0123456789abcdefABCDEF" for c in s):
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    return tuple(defecto)


def _es_oscuro(rgb):
    r, g, b = rgb
    return (0.299 * r + 0.587 * g + 0.114 * b) < 128


def componer_placa(texto, formato="historia", color_fondo=None, color_texto=None, logo=None, posicion_logo="abajo derecha",
                   titulo=None, firma=None, tamano=None, tipografia=None, alineacion="centro", calidad=90):
    """Devuelve bytes JPEG: `texto` centrado sobre un fondo plano, con un título chico arriba (opcional, en negrita: «Práctica del día»)
    y la firma en cursiva abajo (opcional). `formato`: "historia" (1080×1920, el de la segunda historia) o "cuadrado" (1080×1080); los
    demás de FORMATOS también valen. `color_fondo`: nombre de FONDOS_PLACA o "#RRGGBB" (azul Fundación por defecto). `color_texto`:
    nombre de COLORES/FONDOS_PLACA o hex; sin color, sale solo del fondo: oscuro → blanco, claro → azul Fundación. `logo` y
    `posicion_logo` como en componer_imagen (LOGOS / POSICIONES_LOGO). `tamano` (TAMANOS) fija el tamaño máximo del texto; igual se
    achica si no entra en la caja. Sin texto, la placa sale con el fondo y el logo solos."""
    ancho, alto = FORMATOS.get(formato, FORMATOS["historia"])
    fondo = _rgb(color_fondo, _rgb(FONDOS_PLACA[FONDO_PLACA_DEFAULT], AZUL_FUNDACION))
    fill = _rgb(color_texto, (255, 255, 255) if _es_oscuro(fondo) else AZUL_FUNDACION)
    tipografia = tipografia or TIPOGRAFIA_DEFAULT
    f_nombre, f_firma_nombre = TIPOGRAFIAS.get(tipografia, TIPOGRAFIAS[TIPOGRAFIA_DEFAULT])
    alineacion = alineacion if alineacion in ALINEACIONES else "centro"
    tam_max = TAMANOS.get(tamano or TAMANO_DEFAULT, None) or 64

    img = Image.new("RGB", (ancho, alto), fondo)
    img, logo_arriba, logo_abajo = _pegar_logo(img, logo, posicion_logo, formato)
    draw = ImageDraw.Draw(img)
    margen = int(ancho * 0.09)
    ancho_caja = ancho - 2 * margen
    alto_caja = int(alto * 0.62)

    texto = (texto or "").strip()
    titulo = " ".join((titulo or "").split())
    firma = " ".join((firma or "").split())
    if not texto:
        salida = io.BytesIO()
        img.save(salida, format="JPEG", quality=calidad, optimize=True)
        return salida.getvalue()

    # el título va en negrita, a un tamaño fijo chico (34 px en 1080 de ancho), separado del texto por un renglón suyo
    if titulo:
        f_tit = _fuente(f_nombre, max(int(ancho * 0.032), 26), 700)
        lineas_tit = _partir(titulo, f_tit, ancho_caja, draw)[:2]
        inter_tit = int(f_tit.size * 1.32)
        alto_tit = inter_tit * len(lineas_tit) + int(f_tit.size * 1.1)
    else:
        f_tit, lineas_tit, inter_tit, alto_tit = None, [], 0, 0
    # el texto se ajusta en lo que queda después del título y la firma (la firma depende del tamaño del texto: dos pasadas)
    reservado = alto_tit
    for _ in range(3):
        f_txt, lineas, inter = _ajustar(texto, draw, ancho_caja, max(alto_caja - reservado, int(alto * 0.15)), f_nombre, tam_max=tam_max, peso=400)
        f_firma = _fuente(f_firma_nombre, max(int(f_txt.size * 0.72), 34), 400) if firma else None
        sep_firma = int(inter * 0.9) if firma else 0
        alto_firma = int(f_firma.size * 1.3) if firma else 0
        necesario = alto_tit + sep_firma + alto_firma
        if inter * len(lineas) + necesario <= alto_caja or necesario == reservado:
            break
        reservado = necesario
    trazo = _trazo_negrita(f_tit, 700) if f_tit else 0

    bloque = alto_tit + inter * len(lineas) + sep_firma + alto_firma
    y = (alto - bloque) // 2 + int(alto * 0.02)
    y = max(y, logo_arriba + int(alto * 0.03))
    y = min(y, alto - bloque - max(logo_abajo + int(alto * 0.03), int(alto * 0.06)))

    def _x(w):
        return margen if alineacion == "izquierda" else (ancho - w) / 2

    for linea in lineas_tit:
        w = draw.textlength(linea, font=f_tit)
        draw.text((_x(w), y), linea, font=f_tit, fill=fill, stroke_width=trazo, stroke_fill=fill)
        y += inter_tit
    if lineas_tit:
        y += alto_tit - inter_tit * len(lineas_tit)
    for linea in lineas:
        w = draw.textlength(linea, font=f_txt)
        draw.text((_x(w), y), linea, font=f_txt, fill=fill)
        y += inter
    if firma:
        y += sep_firma
        w = draw.textlength(firma, font=f_firma)
        draw.text((_x(w), y), firma, font=f_firma, fill=fill)

    salida = io.BytesIO()
    img.save(salida, format="JPEG", quality=calidad, optimize=True)
    return salida.getvalue()

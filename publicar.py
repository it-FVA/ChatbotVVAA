"""
publicar.py — El módulo de publicación de la herramienta, con un switch por canal.

Lo usan los scripts de conectores/ hoy y la pestaña "Publicar" del chatbot mañana. Una sola implementación.

EL SWITCH — dos claves de configuración, una por canal, con cuatro valores posibles:
    PUBLICAR_WORDPRESS = "apagado" | "simulado" | "borrador" | "real"
    PUBLICAR_INSTAGRAM = "apagado" | "simulado" | "real"

    apagado   el canal no está disponible: la función devuelve un aviso y no hace nada.
    simulado  arma la pieza tal cual se mandaría, la muestra y la anota en el registro. NO llama a la API.
    borrador  (solo WordPress) crea la entrada en borrador. No se publica ni sale por newsletter.
              Una persona la publica desde el panel de WordPress: esa es la aprobación humana.
    real      publica de verdad. Instagram no tiene borradores: "real" = lo ven los seguidores.

REGLA DURA: el endpoint que publica solo se llama si el modo es exactamente "real".
Cualquier otro valor (incluida una clave mal escrita, vacía o ausente) NO publica. Ausente = "apagado".

Arranque acordado el 23/9: WordPress en "borrador", Instagram en "simulado".

De dónde lee la configuración:
    - en local: .streamlit/secrets.toml (nombre histórico; es el archivo local de secretos) o clave.env.
    - en los scripts: el entorno, cargado desde clave.env (mismo nombre de claves).
Claves de acceso: WP_SITE, WP_USER, WP_APP_PASSWORD, META_IG_TOKEN, META_IG_USER_ID.

Imágenes: Instagram no acepta archivos, pide una URL pública y baja la imagen desde ahí. Por eso toda
imagen pasa primero por la biblioteca de medios de WordPress (subir_imagen_wordpress) y esa URL sirve
para los dos canales. La imagen queda en la biblioteca con título, fecha y etiquetas: en unos meses,
eso es el banco de imágenes.

Registro: cada llamada (simulada o real) deja una línea en conectores/registro_publicaciones.jsonl,
con fecha, canal, modo, quién, y qué se mandó. No va al repo.
"""
import os, re, copy, json, base64, time, datetime, mimetypes, unicodedata, urllib.request, urllib.parse, urllib.error

import canales

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registro_publicaciones.jsonl")
# (3/11) los modos válidos de cada canal viven en canales.py (registro único); estos nombres quedan como alias
MODOS_WP, MODOS_IG, MODOS_FB, MODOS_YT, MODOS_WA = canales.MODOS_WP, canales.MODOS_RED, canales.MODOS_RED, canales.MODOS_YT, canales.MODOS_WA
YT_TOKEN_URL = "https://oauth2.googleapis.com/token"
YT_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status"
# (15/12) Versión de la Graph API: UNA sola para todo (publicar, métricas, salud). Meta retira v21.0 el 21/1/2027; v27.0 es la última estable
# (4/11/2026). Qué cambió y qué se verificó en vivo con v21, v25, v26 y v27: docs/analisis/graph-api-v25-2026-12.md.
GRAPH_VERSION = "v27.0"
IG_HOST = f"https://graph.instagram.com/{GRAPH_VERSION}"
FB_HOST = f"https://graph.facebook.com/{GRAPH_VERSION}"

# Gancho opcional: la app lo reemplaza para guardar el registro también en Supabase.
REGISTRAR_EXTRA = None


# ----------------------------------------------------------------------------- configuración


ZONA_ARGENTINA = datetime.timezone(datetime.timedelta(hours=-3))


def _fecha_local(fecha):
    """'AAAA-MM-DDTHH:MM[:SS]' (hora Argentina, sin zona) → datetime con zona -03:00.
    (29/9) Julián programó para las 12:50 y Facebook dijo "10 minutos de anticipación": el recuadro
    manda la hora local sin zona y el servidor estaba en UTC, así que 12:50 se
    tomaba como 09:50 de Argentina. Todo lo que compara fechas pasa por acá."""
    dt = datetime.datetime.fromisoformat(fecha)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZONA_ARGENTINA)
    return dt


def _ahora_local():
    return datetime.datetime.now(ZONA_ARGENTINA)


def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class Config:
    """Lee las claves de un dict o del entorno (secrets.toml / clave.env cargados por api/config.py). Nunca las imprime.
    (3/11) El modo de cada canal sale del registro canales.py: `self.modos` = {clave: modo}; `modo_wp`, `modo_ig`… son alias."""

    def __init__(self, fuente=None):
        if fuente is None:
            _cargar_env(os.path.join(BASE, "clave.env"))
            fuente = os.environ
        g = lambda k: str(fuente.get(k, "") or "").strip()
        self.modos = {}
        for c in canales.CANALES.values():
            m = g(c.variable).lower()
            if not m and c.hereda:
                m = self.modos.get(c.hereda, "")        # (2/11) home: sin PUBLICAR_HOME usa el modo de WordPress
            self.modos[c.clave] = m if m in c.modos else "apagado"    # valor desconocido, vacío o ausente = no publicar
        # YouTube: el permiso otorgado (youtube_token.json) puede venir pegado en un secret
        # (YOUTUBE_TOKEN_JSON) o como archivo al lado de clave.env. Nunca se imprime.
        self.yt_token_json = g("YOUTUBE_TOKEN_JSON")
        if not self.yt_token_json:
            for p in (os.path.join(BASE, "youtube_token.json"),
                      os.path.join(BASE, "corpus-pipeline", "youtube_token.json"),
                      os.path.join(os.path.dirname(BASE), "fva-transcripcion", "youtube_token.json")):  # la última es la ubicación histórica
                if os.path.exists(p):
                    self.yt_token_json = open(p, encoding="utf-8").read()
                    break
        self.wp_site = g("WP_SITE").replace("https://", "").replace("http://", "").strip("/")
        self.wp_user = g("WP_USER")
        self.wp_pass = g("WP_APP_PASSWORD")
        self.wpcom_client_id = g("WPCOM_CLIENT_ID")          # (8/11, Franco) app de WordPress.com para leer las estadísticas (metricas_wordpress.py)
        self.wpcom_client_secret = g("WPCOM_CLIENT_SECRET")
        self.ig_token = g("META_IG_TOKEN")
        if fuente is os.environ:       # (5/11) el token vigente vive en config.meta_ig_token (se renueva solo); META_IG_TOKEN es la semilla
            try:
                import meta_token
                self.ig_token = meta_token.token_ig_vigente() or self.ig_token
            except Exception:
                pass
        self.ig_id = g("META_IG_USER_ID")
        self.fb_page_id = g("META_FB_PAGE_ID")
        self.fb_token = g("META_FB_PAGE_TOKEN")
        # ¿están cargadas las claves que el canal necesita? (YouTube: el token puede venir de archivo)
        self.configurado = {c.clave: all(g(k) for k in c.claves) for c in canales.CANALES.values()}
        self.configurado["youtube"] = bool(self.yt_token_json)

    def modo(self, clave):
        return self.modos.get(clave, "apagado")

    def simulada(self):
        """Una copia con todos los canales en simulado (los apagados siguen apagados): lo que ve quien no publica en real."""
        c = copy.copy(self)
        c.modos = {k: ("apagado" if m == "apagado" else "simulado") for k, m in self.modos.items()}
        return c

    def resumen(self):
        r = dict(self.modos)
        r.update({"yt_configurado": self.configurado["youtube"], "wp_configurado": self.configurado["wordpress"],
                  "ig_configurado": self.configurado["instagram"], "fb_configurado": self.configurado["facebook"],
                  "configurado": dict(self.configurado)})
        return r


def _alias_modo(clave):
    return property(lambda self: self.modos.get(clave, "apagado"), lambda self, v: self.modos.__setitem__(clave, v))


for _clave, _attr in (("wordpress", "modo_wp"), ("instagram", "modo_ig"), ("facebook", "modo_fb"), ("youtube", "modo_yt"),
                      ("whatsapp", "modo_wa"), ("home", "modo_home"), ("mail", "modo_mail")):
    setattr(Config, _attr, _alias_modo(_clave))


def _fecha_futura(fecha):
    """fecha_programada (con zona, como la devuelve Supabase, o sin zona = hora Argentina) → 'AAAA-MM-DDTHH:MM:SS' en hora
    Argentina si todavía no llegó; None si ya venció o no hay fecha. Los conectores solo reciben fechas futuras (el proveedor
    programa); una pieza vencida se publica ahora (es lo que hace la cola)."""
    if not fecha:
        return None
    try:
        dt = _fecha_local(str(fecha).replace("Z", "+00:00")[:25])
    except ValueError:
        return None
    if dt <= _ahora_local():
        return None
    return dt.astimezone(ZONA_ARGENTINA).strftime("%Y-%m-%dT%H:%M:%S")


# ----------------------------------------------------------------------------- UTM (15/12, documento de Beto del 12/12)
# Todo enlace a viviragradecidos.org que sale en el texto de una pieza (y el del mail de la Frase del día, frase_mail.avanzar) lleva
# utm_source = canal, utm_medium = tipo de pieza (metricas.tipo_de_pieza), utm_campaign = nombre del Proyecto (en minúsculas y sin
# acentos; «frase_del_dia» para las automáticas; «sueltas» si no está en ninguno) y utm_content = id de la pieza. Se agregan AL PUBLICAR
# (enviar_pieza), nunca al guardar el borrador, y no se duplican si el enlace ya trae utm_. Jetpack Stats los lee por utm_content
# (metricas_wordpress.insights_utm) y la tabla de piezas de Métricas muestra las visitas que trajo cada pieza.
DOMINIO_SITIO = "viviragradecidos.org"
_RE_ENLACE_SITIO = re.compile(r"https?://(?:www\.)?viviragradecidos\.org(?:[^\s<>\"'()\[\]]*)", re.IGNORECASE)
_PUNTUACION_FINAL = ".,;:!?"


def _slug_utm(texto):
    """«Lo común nos convoca» → «lo-comun-nos-convoca»: minúsculas, sin acentos, solo letras, números y guiones."""
    s = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9_]+", "-", s.lower()).strip("-")
    return s or "sueltas"


def con_utm(texto, canal, tipo, campana=None, pieza_id=None):
    """Devuelve el texto con los utm_* en cada enlace a viviragradecidos.org. Un enlace que ya trae utm_ queda como está; la puntuación
    pegada al final del enlace («…org.», «…org,») queda afuera; si hay #ancla, los parámetros van antes."""
    if not texto or DOMINIO_SITIO not in texto.lower():
        return texto or ""
    params = {"utm_source": (canal or "").strip().lower() or "plataforma", "utm_medium": (tipo or "").strip().lower() or "pieza",
              "utm_campaign": _slug_utm(campana)}
    if pieza_id:
        params["utm_content"] = str(pieza_id)

    def reemplazo(m):
        url, cola = m.group(0), ""
        while url and url[-1] in _PUNTUACION_FINAL:
            cola, url = url[-1] + cola, url[:-1]
        if "utm_" in url.lower():
            return url + cola
        base, numeral, ancla = url.partition("#")
        return base + ("&" if "?" in base else "?") + urllib.parse.urlencode(params) + numeral + ancla + cola
    return _RE_ENLACE_SITIO.sub(reemplazo, texto)


def campana_de_pieza(pieza):
    """El nombre del Proyecto donde está la pieza (una consulta), «frase_del_dia» para las piezas de los usuarios de servicio, None si es
    suelta o no se puede saber. Nunca lanza."""
    try:
        import db
        pid = pieza.get("id")
        if pid and db.disponible():
            ub = db.proyectos.ubicaciones_de("pieza", str(pid))
            if ub:
                pr = db.proyectos.proyecto_por_id(ub[0].get("proyecto_id"))
                if pr and pr.get("nombre"):
                    return pr["nombre"]
    except Exception:
        pass
    return "frase_del_dia" if (pieza.get("usuario") or "") in ("frase_del_dia", "bot", "cola", "prueba") else None


def utm_de_pieza(pieza):
    """(canal, tipo, campaña, id) de una pieza, listos para con_utm."""
    import metricas
    return (pieza.get("canal") or "", metricas.tipo_de_pieza(pieza), campana_de_pieza(pieza), pieza.get("id"))


def texto_con_utm(pieza):
    """El texto de la pieza con los UTM en sus enlaces al sitio (sin enlaces al sitio, el mismo texto y ninguna consulta)."""
    texto = pieza.get("texto") or ""
    if DOMINIO_SITIO not in texto.lower():
        return texto
    return con_utm(texto, *utm_de_pieza(pieza))


def enviar_pieza(cfg, pieza, quien="cola"):
    """(3/11) EL despacho por canal, único: recibe la fila de `publicaciones` (o un dict con las mismas claves) y llama al conector
    que dice el registro (canales.CANALES[canal].foto o .video, según resultado.video_url). Lo usan la cola (procesar_cola.py),
    el envío directo y la aprobación (api/publicar_rutas.py). Devuelve el dict del conector: {"ok", "modo", "aviso", …}.
    (15/12) Los enlaces al sitio del texto salen con UTM (texto_con_utm); la fila guardada no cambia."""
    c = canales.canal(pieza.get("canal"))
    if not c:
        return {"ok": False, "modo": "", "aviso": f"canal desconocido: {pieza.get('canal')}"}
    pieza = dict(pieza, texto=texto_con_utm(pieza))
    res = pieza.get("resultado") or {}
    if res.get("video_url") and c.video:
        fn = c.video
    elif len([u for u in (res.get("imagenes") or []) if u]) >= 2 and c.carrusel:     # (5/11, Franco) varias fotos = carrusel
        fn = c.carrusel
    else:
        fn = c.foto
    if not fn:
        return {"ok": False, "modo": cfg.modo(c.clave), "aviso": f"{c.texto} no se publica desde la plataforma."}
    return fn(cfg, pieza, quien, _fecha_futura(pieza.get("fecha_programada")))


# ----------------------------------------------------------------------------- utilidades

def _registrar(entrada):
    entrada = {"fecha": datetime.datetime.now().isoformat(timespec="seconds"), **entrada}
    try:
        with open(REGISTRO, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entrada, ensure_ascii=False) + "\n")
    except Exception:
        pass                                   # en la nube el disco puede no ser escribible
    if REGISTRAR_EXTRA:
        try:
            REGISTRAR_EXTRA(entrada)
        except Exception:
            pass
    return entrada


def _http(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        try:
            return None, json.load(e)
        except Exception:
            return None, {"code": e.code, "message": e.read().decode("utf-8", "replace")[:300]}
    except Exception as e:
        return None, {"message": str(e)[:300]}


def _wp_headers(cfg, extra=None):
    auth = "Basic " + base64.b64encode(f"{cfg.wp_user}:{cfg.wp_pass}".encode()).decode()
    h = {"Authorization": auth, "User-Agent": "fva-herramienta/0.1"}
    h.update(extra or {})
    return h


def _wp_api(cfg, path):
    return f"https://{cfg.wp_site}/wp-json/wp/v2/{path}"


# ----------------------------------------------------------------------------- Banco de imágenes
# (24/9) El banco es la biblioteca de medios de WordPress: URL pública (Instagram la exige), una
# imagen sirve para todos los canales, y las etiquetas van en el título/alt/descripción del adjunto.
# Julián arma carpetas en Drive con etiquetas en el nombre; un script las sube acá (card Trello).

MARCA_BANCO = "banco-fva"      # (5/11) va en la descripción de lo que sube banco.py desde Drive; con ella se busca solo en el banco


def buscar_imagenes_banco(cfg, consulta, n=6, solo_banco=False, formato=None):
    """Busca imágenes en la biblioteca de medios por palabras (título, alt, descripción).
    Devuelve [{id, url, miniatura, titulo}]. Sin credenciales o sin resultados: lista vacía.
    Prueba primero la consulta entera; si no hay nada, palabra por palabra (unión).
    (5/11) solo_banco=True: a cada búsqueda se le agrega la marca `banco-fva` (el `search` de WordPress exige todas las palabras) y, si
    se pide `formato` (cuadrado / vertical / horizontal), también esa palabra; sin consulta devuelve las últimas del banco.
    (22/12) `formato` también vale sin solo_banco y va pegado a CADA búsqueda, nunca suelto: antes la ruta mandaba «juncos vertical»
    como consulta, el palabra por palabra buscaba «vertical» sola y devolvía fotos con «vertical» en el título que no eran de juncos."""
    if not cfg.wp_site:
        return []
    consulta = (consulta or "").strip()
    palabras = [p for p in consulta.replace(",", " ").split() if len(p) > 2]
    extra = " ".join(([MARCA_BANCO] if solo_banco else []) + ([formato] if formato else []))
    if extra:
        intentos = [f"{consulta} {extra}".strip()] + [f"{p} {extra}" for p in palabras] if consulta else [extra]
    else:
        intentos = [consulta] + palabras if consulta else []
    intentos = list(dict.fromkeys(intentos))        # una consulta de una sola palabra no se busca dos veces
    vistos, out = set(), []
    for q in intentos:
        if len(out) >= n:
            break
        url = _wp_api(cfg, "media") + "?" + urllib.parse.urlencode({
            "search": q, "media_type": "image", "per_page": n, "orderby": "date", "order": "desc",
            "_fields": "id,source_url,title,alt_text,media_details"})
        r, err = _http(url, headers=_wp_headers(cfg) if cfg.wp_user and cfg.wp_pass else {"User-Agent": "fva-herramienta/0.1"})
        if not r:
            continue
        for m in r:
            if m["id"] in vistos:
                continue
            vistos.add(m["id"])
            sizes = ((m.get("media_details") or {}).get("sizes") or {})
            mini = (sizes.get("medium") or sizes.get("thumbnail") or {}).get("source_url") or m["source_url"]
            out.append({"id": m["id"], "url": m["source_url"], "miniatura": mini,
                        "titulo": ((m.get("title") or {}).get("rendered") or m.get("alt_text") or "")[:80]})
            if len(out) >= n:
                break
    return out


def imagenes_recientes_banco(cfg, n=6):
    """Las últimas imágenes subidas, para cuando la búsqueda no encuentra nada."""
    return buscar_imagenes_banco(cfg, "", n) or _recientes(cfg, n)


def _recientes(cfg, n):
    if not cfg.wp_site:
        return []
    # (2/11) se piden de más y se saltan las piezas compuestas (la frase del día, las piezas ya armadas): son las últimas subidas
    # y tapaban las fotos de verdad en «Imagen» de Diseñar
    url = _wp_api(cfg, "media") + "?" + urllib.parse.urlencode({
        "media_type": "image", "per_page": min(n * 5, 60), "orderby": "date", "order": "desc",
        "_fields": "id,source_url,title,alt_text,media_details,description"})
    r, err = _http(url, headers=_wp_headers(cfg) if cfg.wp_user and cfg.wp_pass else {"User-Agent": "fva-herramienta/0.1"})
    out = []
    for m in (r or []):
        desc = ((m.get("description") or {}).get("rendered") or "") + " " + ((m.get("title") or {}).get("rendered") or "")
        if "pieza-compuesta" in desc or "frase-del-dia" in desc or "Frase del d" in desc:
            continue
        if len(out) >= n:
            break
        sizes = ((m.get("media_details") or {}).get("sizes") or {})
        mini = (sizes.get("medium") or sizes.get("thumbnail") or {}).get("source_url") or m["source_url"]
        out.append({"id": m["id"], "url": m["source_url"], "miniatura": mini,
                    "titulo": ((m.get("title") or {}).get("rendered") or m.get("alt_text") or "")[:80]})
    return out


# ----------------------------------------------------------------------------- WordPress

def subir_imagen_wordpress(cfg, ruta_o_bytes, nombre, titulo="", etiquetas=None, quien="", pieza="", banco=False):
    """
    Sube una imagen a la biblioteca de medios del sitio. Devuelve {"ok", "url", "id", "modo"}.
    En "simulado" y "apagado" no sube nada. Lo que sube queda con título, texto alternativo,
    y en la descripción: fecha, pieza y etiquetas (así se arma el banco solo).
    (5/11) banco=True (lo usa banco.py con las imágenes de la carpeta de Drive): la descripción lleva además la marca fija `banco-fva`,
    que es lo que deja buscar solo en el banco (buscar_imagenes_banco(solo_banco=True)).
    """
    modo = cfg.modo_wp
    datos = ruta_o_bytes if isinstance(ruta_o_bytes, (bytes, bytearray)) else open(ruta_o_bytes, "rb").read()
    tipo = mimetypes.guess_type(nombre)[0] or "image/jpeg"
    desc = f"Subida por la herramienta el {datetime.date.today()}" + (f" para «{pieza}»" if pieza else "") \
           + (f". Etiquetas: {', '.join(etiquetas)}" if etiquetas else "") + (f". Por {quien}" if quien else "") \
           + (f". Banco: {MARCA_BANCO}" if banco else "")
    base = {"canal": "wordpress", "accion": "subir_imagen", "modo": modo, "quien": quien,
            "nombre": nombre, "bytes": len(datos), "titulo": titulo, "etiquetas": etiquetas or []}
    if modo in ("apagado", "simulado"):
        _registrar({**base, "resultado": "no se subió (modo " + modo + ")"})
        return {"ok": modo == "simulado", "modo": modo, "url": None, "id": None,
                "aviso": "Prueba: la imagen no se subió." if modo == "simulado" else "WordPress está apagado."}
    if not (cfg.wp_site and cfg.wp_user and cfg.wp_pass):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de WordPress."}
    h = _wp_headers(cfg, {"Content-Type": tipo,
                          "Content-Disposition": f'attachment; filename="{urllib.parse.quote(nombre)}"'})
    r, err = _http(_wp_api(cfg, "media"), "POST", h, datos)
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "WordPress no aceptó la imagen: " + json.dumps(err, ensure_ascii=False)[:200]}
    # título / alt / descripción, en una segunda llamada (el POST de media no los toma bien)
    meta = json.dumps({"title": titulo or nombre, "alt_text": titulo or nombre, "description": desc}).encode()
    _http(_wp_api(cfg, f"media/{r['id']}"), "POST", _wp_headers(cfg, {"Content-Type": "application/json"}), meta)
    _registrar({**base, "resultado": "subida", "id": r["id"], "url": r.get("source_url")})
    return {"ok": True, "modo": modo, "url": r.get("source_url"), "id": r["id"]}


def subir_video_wordpress(cfg, ruta, nombre, titulo="", quien=""):
    """(5/11, Julián) Sube un mp4/mov propio (editado afuera) a la biblioteca de medios, como subir_imagen_wordpress pero desde un
    archivo en disco (pesa hasta 200 MB: se manda de a pedazos, sin leerlo entero en memoria). Content-Type video/mp4 o video/quicktime.
    En «simulado» no sube y devuelve una url simulada; en «apagado» ok=False."""
    modo = cfg.modo_wp
    tam = os.path.getsize(ruta)
    tipo = "video/quicktime" if nombre.lower().endswith(".mov") else "video/mp4"
    base = {"canal": "wordpress", "accion": "subir_video", "modo": modo, "quien": quien, "nombre": nombre, "bytes": tam, "titulo": titulo}
    if modo in ("apagado", "simulado"):
        _registrar({**base, "resultado": "no se subió (modo " + modo + ")"})
        return {"ok": modo == "simulado", "modo": modo, "id": None,
                "url": f"https://simulado.invalid/wp-content/uploads/{urllib.parse.quote(nombre)}" if modo == "simulado" else None,
                "aviso": "Prueba: el video no se subió." if modo == "simulado" else "WordPress está apagado."}
    if not (cfg.wp_site and cfg.wp_user and cfg.wp_pass):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de WordPress."}
    h = _wp_headers(cfg, {"Content-Type": tipo, "Content-Length": str(tam),
                          "Content-Disposition": f'attachment; filename="{urllib.parse.quote(nombre)}"'})
    with open(ruta, "rb") as f:
        r, err = _http(_wp_api(cfg, "media"), "POST", h, f)
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "WordPress no aceptó el video: " + json.dumps(err, ensure_ascii=False)[:200]}
    meta = json.dumps({"title": titulo or nombre, "alt_text": titulo or nombre,
                       "description": f"Video subido por {quien or 'la herramienta'} el {datetime.date.today()}"}).encode()
    _http(_wp_api(cfg, f"media/{r['id']}"), "POST", _wp_headers(cfg, {"Content-Type": "application/json"}), meta)
    _registrar({**base, "resultado": "subida", "id": r["id"], "url": r.get("source_url")})
    return {"ok": True, "modo": modo, "url": r.get("source_url"), "id": r["id"]}


def media_id_por_url(cfg, url):
    """(13/10) Busca en la biblioteca de WP el id de una imagen a partir de su URL (por nombre de archivo).
    Lo usa la cola para poner la imagen destacada en una pieza de WordPress aprobada."""
    if not (url and cfg.wp_site and cfg.wp_user and cfg.wp_pass):
        return None
    nombre = url.rsplit("/", 1)[-1]
    base = nombre.rsplit(".", 1)[0]
    try:
        r, err = _http(_wp_api(cfg, "media") + "?per_page=20&search=" + urllib.parse.quote(base),
                       "GET", _wp_headers(cfg, {}))
        for m in r or []:
            if (m.get("source_url") or "").rsplit("/", 1)[-1] == nombre:
                return m.get("id")
    except Exception:
        pass
    return None


def html_video(video_url, texto_html=""):
    """(16/10) Bloque de video de WordPress (Gutenberg) con el recorte al principio de la entrada, seguido del texto."""
    if not video_url:
        return texto_html
    return (f'<!-- wp:video --><figure class="wp-block-video"><video controls preload="metadata" src="{video_url}"></video></figure><!-- /wp:video -->\n'
            + (texto_html or ""))


def borrar_media_por_url(cfg, url, quien=""):
    """(16/10) Borra de la biblioteca de WordPress el archivo con esa URL (force=true: sin papelera; los adjuntos no la tienen).
    Devuelve (ok, aviso). Lo usa «Mis recortes» para que las pruebas no ocupen espacio."""
    mid = media_id_por_url(cfg, url)
    if not mid:
        return False, "No encontré el archivo en la biblioteca de WordPress (quizá ya estaba borrado)."
    r, err = _http(_wp_api(cfg, f"media/{mid}?force=true"), "DELETE", _wp_headers(cfg, {}))
    if r and (r.get("deleted") or r.get("id")):
        _registrar({"canal": "wordpress", "accion": "borrar_media", "id": mid, "url": url, "quien": quien, "resultado": "BORRADO"})
        return True, "Archivo borrado de WordPress."
    _registrar({"canal": "wordpress", "accion": "borrar_media", "id": mid, "url": url, "quien": quien, "resultado": "error", "error": err})
    return False, "WordPress no lo borró: " + json.dumps(err, ensure_ascii=False)[:160]


def publicar_wordpress(cfg, titulo, contenido_html, imagen_id=None, categorias=None, quien="", fecha=None):
    """
    Crea una entrada. Según el modo:
      apagado  -> no hace nada
      simulado -> devuelve la pieza armada, no llama a la API
      borrador -> crea la entrada con status=draft (no sale por newsletter)
      real     -> status=publish (sale por newsletter si el sitio lo tiene activo)
                  con `fecha` futura -> status=future: WordPress la publica solo ese día (Frase del día)
    `fecha`: "AAAA-MM-DDTHH:MM:SS" en la hora del sitio. En borrador la fecha queda guardada pero no publica.
    Devuelve {"ok", "modo", "estado", "id", "link_editar", "aviso", "pieza"}.
    """
    modo = cfg.modo_wp
    pieza = {"title": titulo, "content": contenido_html, "status": "publish" if modo == "real" else "draft"}
    if fecha:
        pieza["date"] = fecha
        if modo == "real" and _fecha_local(fecha) > _ahora_local():
            pieza["status"] = "future"
    if imagen_id:
        pieza["featured_media"] = imagen_id
    if categorias:
        pieza["categories"] = categorias
    base = {"canal": "wordpress", "accion": "entrada", "modo": modo, "quien": quien, "titulo": titulo}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "WordPress está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado", "pieza": pieza})
        return {"ok": True, "modo": modo, "estado": "simulado", "pieza": pieza,
                "aviso": "Prueba: así quedaría la entrada. No se mandó nada a WordPress."}
    if not (cfg.wp_site and cfg.wp_user and cfg.wp_pass):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de WordPress.", "pieza": pieza}
    # --- de acá para abajo se llama a la API. status sale de "draft" SOLO si modo == "real" (ver arriba).
    assert pieza["status"] in (("publish", "future") if modo == "real" else ("draft",))
    r, err = _http(_wp_api(cfg, "posts"), "POST", _wp_headers(cfg, {"Content-Type": "application/json"}),
                   json.dumps(pieza).encode())
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "WordPress no aceptó la entrada: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    link_editar = f"https://{cfg.wp_site}/wp-admin/post.php?post={r['id']}&action=edit"
    _registrar({**base, "resultado": r.get("status"), "id": r["id"], "link": r.get("link")})
    return {"ok": True, "modo": modo, "estado": r.get("status"), "id": r["id"], "link_editar": link_editar,
            "link": r.get("link"), "pieza": pieza,
            "aviso": {"draft": "Borrador creado. Se revisa y se publica desde WordPress.",
                      "future": f"PROGRAMADA para {fecha}. WordPress la publica sola ese día."}.get(r.get("status"), "PUBLICADA.")}


def publicar_frase_home(cfg, texto, autor, fecha=None, quien=""):
    """
    (2/11, reunión: Alberto) La Frase del día en la HOME de viviragradecidos.org. La sección «Frase del Día» de la home
    (página «home 2026», Elementor) lista la última entrada del tipo de contenido `frase`; antes la cargaba Maxi a mano.
    Crea esa entrada (solo texto + autor, sin imagen) por wp-json/wp/v2/frase, que existe cuando está activo el snippet
    distribucion/wordpress/frase_home_rest.php (registra el tipo «frase», que el sitio había perdido). El formato copia el de
    las 699 entradas que ya hay (título «Frase del día», texto centrado en georgia, autor en negrita). Modos de PUBLICAR_HOME
    (sin esa variable, los de PUBLICAR_WORDPRESS):
      apagado -> no hace nada · simulado -> devuelve la pieza · borrador -> status=draft (no se ve en la home) · real -> publish
      (con `fecha` futura, future: WordPress la publica sola ese día; la cola la procesa cuando vence, así que sale al momento).
    Devuelve {"ok", "modo", "estado", "id", "link", "aviso", "pieza"}.
    """
    modo = cfg.modo_home
    texto = (texto or "").strip()
    autor = (autor or "").strip() or "David Steindl-Rast"
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    titulo = "Frase del día"
    contenido = ('<p style="text-align: center;"><span style="font-family: georgia; font-size: large;">' + esc(texto) + "</span></p>\n"
                 '<p style="text-align: center;"><span style="font-family: georgia; font-size: medium;"><strong>—' + esc(autor) + "</strong></span></p>")
    pieza = {"title": titulo, "content": contenido, "excerpt": f"{esc(texto)} —{esc(autor)}", "status": "publish" if modo == "real" else "draft"}
    if fecha:
        pieza["date"] = str(fecha)[:19]
        if modo == "real" and _fecha_local(str(fecha)[:19]) > _ahora_local():
            pieza["status"] = "future"
    base = {"canal": "home", "accion": "frase", "modo": modo, "quien": quien, "titulo": titulo}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "WordPress está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado", "pieza": pieza})
        return {"ok": True, "modo": modo, "estado": "simulado", "pieza": pieza,
                "aviso": "Prueba: así quedaría la frase en la home. No se mandó nada a WordPress."}
    if not (cfg.wp_site and cfg.wp_user and cfg.wp_pass):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de WordPress.", "pieza": pieza}
    assert pieza["status"] in (("publish", "future") if modo == "real" else ("draft",))
    r, err = _http(_wp_api(cfg, "frase"), "POST", _wp_headers(cfg, {"Content-Type": "application/json"}), json.dumps(pieza).encode())
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        if (err or {}).get("code") in ("rest_no_route", "rest_type_invalid"):
            aviso = "El sitio no expone el tipo «frase» en la API: falta activar el snippet «Frase del día en la API (home)» en WordPress → Snippets (distribucion/wordpress/frase_home_rest.php)."
        else:
            aviso = "WordPress no aceptó la frase para la home: " + json.dumps(err, ensure_ascii=False)[:200]
        return {"ok": False, "modo": modo, "aviso": aviso, "pieza": pieza}
    _registrar({**base, "resultado": r.get("status"), "id": r["id"], "link": r.get("link")})
    return {"ok": True, "modo": modo, "estado": r.get("status"), "id": r["id"], "link": r.get("link"),
            "link_editar": f"https://{cfg.wp_site}/wp-admin/post.php?post={r['id']}&action=edit", "pieza": pieza,
            "aviso": {"draft": "Borrador creado en el sitio: no se ve en la home hasta publicarlo desde WordPress.",
                      "future": f"PROGRAMADA para {fecha}: WordPress la pone en la home sola ese día."}.get(r.get("status"), "PUBLICADA: ya está en la home.")}


# (15/12, documento de Beto) Texto alternativo: Instagram lo acepta hasta 1000 caracteres (alt_text del contenedor de imagen);
# Facebook no dice tope (alt_text_custom de la foto). Se corta en 1000 para los dos.
ALT_MAX = 1000


def alt_de(texto_imagen, autor=None, foto=None):
    """(15/12, documento de Beto) El texto alternativo propuesto, sin IA: «Frase de {autor}: “{frase}” sobre {foto}», con lo que haya.
    `autor` puede venir como firma («— Br. David»): se le saca la raya. Sin frase: «Foto: {foto}» si el banco describe la foto, o None.
    Verificado contra la Graph API v27 (14/12): Instagram lo acepta en POST /{ig-user-id}/media solo para imagen sola y para cada foto
    del carrusel (is_carousel_item), hasta 1000 caracteres, NO en historias ni reels; Facebook lo acepta como alt_text_custom en
    POST /{page-id}/photos (posteo, cada foto del carrusel y la foto de la historia), sin tope documentado."""
    texto = " ".join((texto_imagen or "").split())
    autor = " ".join((autor or "").split()).lstrip("—–- ").strip()
    foto = " ".join((foto or "").split())
    if not texto:
        return (f"Foto: {foto}"[:ALT_MAX]) if foto else None
    base = f"Frase de {autor}: “{texto}”" if autor else f"Frase: “{texto}”"
    if foto:
        base += f" sobre {foto}"
    return base[:ALT_MAX]


def mensaje_whatsapp(texto, autor, link=None):
    """El mensaje del grupo: la frase entre comillas, el autor y el sitio. Sin hashtags (en WhatsApp no sirven)."""
    t = (texto or "").strip()
    if t and not (t.startswith(("«", "“", '"')) or t.endswith(("»", "”", '"'))):
        t = f"«{t}»"
    partes = [t]
    if (autor or "").strip():
        partes.append(f"— {autor.strip()}")
    partes.append("")
    partes.append("Frase del día · Vivir Agradecidos")
    partes.append(link or os.environ.get("DOMINIO_WEB") or "https://viviragradecidos.org")
    return "\n".join(partes)


def publicar_whatsapp(cfg, imagen_url, texto, quien="", grupo=None):
    """
    (2/11, reunión: Alberto y Julián) La Frase del día al grupo de WhatsApp de la comunidad, PROTOTIPO. Decisión de la reunión:
    va por la cuenta común de la fundación, no por WhatsApp Business (a la escuela de Julián le bloquearon una cuenta Business por
    mandar lo mismo a muchos). Esa cuenta no tiene API: todavía no hay endpoint. Modos (PUBLICAR_WHATSAPP):
      apagado  -> no hace nada
      simulado -> arma el mensaje (imagen + texto) tal cual se mandaría y lo muestra; no manda nada
    Cuando se defina cómo mandar (teléfono con la cuenta común + automatización, o la Cloud API si se acepta Business), se suma el
    modo «real» acá sin tocar la cola ni la pantalla. Devuelve {"ok", "modo", "aviso", "pieza"}.
    """
    modo = cfg.modo_wa
    pieza = {"grupo": grupo or os.environ.get("WHATSAPP_GRUPO") or "Comunidad Vivir Agradecidos", "imagen_url": imagen_url or "", "texto": texto or ""}
    base = {"canal": "whatsapp", "accion": "grupo", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "estado": "simulado", "pieza": pieza,
                "aviso": "Prueba: así saldría en el grupo de WhatsApp. No se mandó nada: todavía no hay forma de mandar desde la cuenta común."}
    _registrar({**base, "resultado": "no se hizo nada (apagado)"})
    return {"ok": False, "modo": modo, "aviso": "WhatsApp está apagado (y todavía no tiene modo real: no hay endpoint para la cuenta común).", "pieza": pieza}


# ----------------------------------------------------------------------------- Instagram

def publicar_instagram(cfg, imagen_url, texto, quien="", historia=False, alt_text=None):
    """
    Publica una imagen con texto. Según el modo:
      apagado  -> no hace nada
      simulado -> devuelve la pieza armada (imagen + texto tal cual saldría), no llama a la API
      real     -> contenedor + media_publish. LO VEN LOS SEGUIDORES.
    historia=True (5/10): la publica como HISTORIA (media_type=STORIES, 24 h, sin caption: Instagram
    no acepta texto en historias por API; la frase va dentro de la imagen, formato 1080x1920).
    Instagram no tiene borradores. Devuelve {"ok", "modo", "id", "permalink", "aviso", "pieza"}.
    (15/12) `alt_text`: el texto alternativo de la imagen (accesibilidad), va en el contenedor del posteo (Graph API v27, hasta 1000
    caracteres); en una historia Instagram no lo acepta y no se manda (queda None en la pieza).
    """
    modo = cfg.modo_ig
    alt_text = (alt_text or "")[:ALT_MAX] or None
    if historia:
        alt_text = None
    pieza = {"image_url": imagen_url, "caption": "" if historia else texto, "historia": bool(historia), "alt_text": alt_text}
    base = {"canal": "instagram", "accion": "historia" if historia else "imagen", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Instagram está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": ("Prueba: así quedaría la historia. No se mandó nada a Instagram." if historia else
                          "Prueba: así quedaría el posteo. No se mandó nada a Instagram. "
                          "Para publicarlo hoy: bajar la imagen, copiar el texto y subirlo desde el teléfono.")}
    if modo != "real":                     # regla dura: no hay otro camino a la API
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.ig_token and cfg.ig_id):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Instagram.", "pieza": pieza}
    if not imagen_url.startswith("https://"):
        return {"ok": False, "modo": modo, "aviso": "Instagram necesita una URL pública https de la imagen.", "pieza": pieza}

    def call(path, params, method="POST"):
        params = dict(params, access_token=cfg.ig_token)
        data = urllib.parse.urlencode(params).encode()
        url = f"{IG_HOST}/{path}"
        if method == "GET":
            return _http(url + "?" + data.decode(), "GET")
        return _http(url, "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)

    params_media = {"image_url": imagen_url, "media_type": "STORIES"} if historia else {"image_url": imagen_url, "caption": texto}
    if alt_text:
        params_media["alt_text"] = alt_text
    r, err = call(f"{cfg.ig_id}/media", params_media)
    if not r:
        _registrar({**base, "resultado": "error contenedor", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Instagram no aceptó la imagen: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    cid = r["id"]
    for _ in range(12):                    # Instagram procesa la imagen; esperar a que esté lista
        s, _e = call(cid, {"fields": "status_code,status"}, "GET")
        if s and s.get("status_code") == "FINISHED":
            break
        if s and s.get("status_code") == "ERROR":
            _registrar({**base, "resultado": "error procesando", "error": s})
            return {"ok": False, "modo": modo, "aviso": "Instagram no pudo procesar la imagen: " + str(s.get("status"))[:200], "pieza": pieza}
        time.sleep(3)
    r, err = call(f"{cfg.ig_id}/media_publish", {"creation_id": cid})
    if not r:
        _registrar({**base, "resultado": "error publicar", "error": err})
        return {"ok": False, "modo": modo, "aviso": "No se pudo publicar: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    m, _e = call(r["id"], {"fields": "permalink"}, "GET")
    permalink = (m or {}).get("permalink")
    _registrar({**base, "resultado": "PUBLICADO", "id": r["id"], "permalink": permalink})
    return {"ok": True, "modo": modo, "id": r["id"], "permalink": permalink, "pieza": pieza,
            "aviso": "PUBLICADA como historia en Instagram (dura 24 h)." if historia else "PUBLICADO en Instagram."}


def publicar_instagram_carrusel(cfg, imagenes, texto, quien="", alt_text=None):
    """(5/11, Franco) Carrusel de Instagram: un posteo con varias fotos. Mismos modos que publicar_instagram.
    Lo que pide la Graph API para carruseles (en esta versión, solo imágenes):
      - de 2 a 10 elementos; todos con URL pública https (jpg; Instagram recorta al formato de la primera);
      - cada hijo es un contenedor propio: POST /{ig_id}/media con image_url e is_carousel_item=true, SIN caption;
      - el contenedor del carrusel: POST /{ig_id}/media con media_type=CAROUSEL, children (ids separados por coma) y el caption;
      - se publica con POST /{ig_id}/media_publish (creation_id = el contenedor del carrusel).
    Si algún hijo falla no se publica nada. (18/11, Franco) Las fotos ya vienen compuestas (frase, firma y logo) desde la API
    (publicar_rutas._compuestas_carrusel sube cada una a WordPress al mandar a aprobación): acá van como están.
    (15/12) `alt_text`: un texto alternativo para todas las fotos (str) o uno por foto (lista alineada a `imagenes`; None = esa foto sin
    alt): va en cada contenedor hijo (is_carousel_item), no en el contenedor del carrusel, que no lo acepta."""
    modo = cfg.modo_ig
    imagenes = [str(u).strip() for u in (imagenes or []) if str(u or "").strip()]
    alts = _alts_por_foto(alt_text, len(imagenes))
    pieza = {"imagenes": imagenes, "caption": texto, "alt_text": alts}
    base = {"canal": "instagram", "accion": "carrusel", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Instagram está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": f"Prueba: así quedaría el carrusel de {len(imagenes)} fotos. No se mandó nada a Instagram."}
    if modo != "real":
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.ig_token and cfg.ig_id):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Instagram.", "pieza": pieza}
    if not 2 <= len(imagenes) <= 10:
        return {"ok": False, "modo": modo, "aviso": "Un carrusel lleva entre 2 y 10 fotos.", "pieza": pieza}
    if not all(u.startswith("https://") for u in imagenes):
        return {"ok": False, "modo": modo, "aviso": "Instagram necesita una URL pública https de cada foto.", "pieza": pieza}

    def call(path, params, method="POST"):
        params = dict(params, access_token=cfg.ig_token)
        data = urllib.parse.urlencode(params).encode()
        url = f"{IG_HOST}/{path}"
        if method == "GET":
            return _http(url + "?" + data.decode(), "GET")
        return _http(url, "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)

    def esperar(cid, intentos):
        """'ok' | 'error' | 'tarde': espera a que Instagram termine de procesar el contenedor."""
        for _ in range(intentos):
            s, _e = call(cid, {"fields": "status_code,status"}, "GET")
            if s and s.get("status_code") == "FINISHED":
                return "ok", s
            if s and s.get("status_code") == "ERROR":
                return "error", s
            time.sleep(3)
        return "tarde", None

    hijos = []
    for i, u in enumerate(imagenes, 1):
        hijo = {"image_url": u, "is_carousel_item": "true"}
        if alts[i - 1]:
            hijo["alt_text"] = alts[i - 1]
        r, err = call(f"{cfg.ig_id}/media", hijo)
        if not r or not r.get("id"):
            _registrar({**base, "resultado": "error foto", "foto": i, "error": err})
            return {"ok": False, "modo": modo, "pieza": pieza,
                    "aviso": f"Instagram no aceptó la foto {i} de {len(imagenes)}, no se publicó nada: " + json.dumps(err, ensure_ascii=False)[:200]}
        hijos.append(r["id"])
    for i, cid in enumerate(hijos, 1):
        est, s = esperar(cid, 12)
        if est == "error":
            _registrar({**base, "resultado": "error procesando", "foto": i, "error": s})
            return {"ok": False, "modo": modo, "pieza": pieza,
                    "aviso": f"Instagram no pudo procesar la foto {i} de {len(imagenes)}, no se publicó nada: " + str(s.get("status"))[:200]}
    r, err = call(f"{cfg.ig_id}/media", {"media_type": "CAROUSEL", "children": ",".join(hijos), "caption": texto})
    if not r or not r.get("id"):
        _registrar({**base, "resultado": "error contenedor", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Instagram no aceptó el carrusel: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    cid = r["id"]
    est, s = esperar(cid, 12)
    if est == "error":
        _registrar({**base, "resultado": "error procesando", "error": s})
        return {"ok": False, "modo": modo, "pieza": pieza, "aviso": "Instagram no pudo procesar el carrusel: " + str(s.get("status"))[:200]}
    r, err = call(f"{cfg.ig_id}/media_publish", {"creation_id": cid})
    if not r:
        _registrar({**base, "resultado": "error publicar", "error": err})
        return {"ok": False, "modo": modo, "aviso": "No se pudo publicar: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    m, _e = call(r["id"], {"fields": "permalink"}, "GET")
    permalink = (m or {}).get("permalink")
    _registrar({**base, "resultado": "PUBLICADO", "id": r["id"], "permalink": permalink, "hijos": hijos})
    return {"ok": True, "modo": modo, "id": r["id"], "permalink": permalink, "pieza": pieza, "aviso": "PUBLICADO el carrusel en Instagram."}


def _alts_por_foto(alt_text, n):
    """(15/12) El alt de un carrusel como lista de n: un texto para todas, una lista (se completa con None) o nada."""
    if isinstance(alt_text, (list, tuple)):
        lista = [((a or "")[:ALT_MAX] or None) if isinstance(a, str) else None for a in alt_text]
        return (lista + [None] * n)[:n]
    alt = ((alt_text or "")[:ALT_MAX] or None) if isinstance(alt_text, str) else None
    return [alt] * n


# ----------------------------------------------------------------------------- Facebook (posteos, carruseles y, desde el 14/12, historias)

def publicar_facebook(cfg, imagen_url, texto, quien="", fecha=None, alt_text=None):
    """
    Publica en la página de Facebook de la Fundación (Graph API). Según el modo:
      apagado  -> no hace nada
      simulado -> arma la pieza y la muestra; no llama a la API
      real     -> con imagen: POST /{page}/photos (url + caption); sin imagen: POST /{page}/feed (message).
                  Con `fecha` futura (ISO): publicación PROGRAMADA por Facebook (published=false +
                  scheduled_publish_time), entre 10 minutos y 30 días. LO VEN LOS SEGUIDORES al publicarse.
    Requiere META_FB_PAGE_ID y META_FB_PAGE_TOKEN (token de página, permisos pages_manage_posts).
    (15/12) `alt_text`: el texto alternativo de la foto, va como alt_text_custom en POST /{page}/photos (Graph API v27); sin foto no hay
    dónde ponerlo.
    """
    modo = cfg.modo_fb
    alt_text = ((alt_text or "")[:ALT_MAX] or None) if imagen_url else None
    pieza = {"image_url": imagen_url, "message": texto, "fecha_programada": fecha, "alt_text": alt_text}
    base = {"canal": "facebook", "accion": "post", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Facebook está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": "Prueba: así quedaría el posteo en Facebook. No se mandó nada. "
                         "Para publicarlo hoy: copiá el texto y subilo desde la página."}
    if modo != "real":                     # regla dura
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.fb_page_id and cfg.fb_token):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Facebook (META_FB_PAGE_ID / META_FB_PAGE_TOKEN).", "pieza": pieza}

    params = {"access_token": cfg.fb_token}
    if fecha:
        try:
            ts = int(_fecha_local(fecha).timestamp())
        except Exception:
            return {"ok": False, "modo": modo, "aviso": "Fecha inválida.", "pieza": pieza}
        if ts < time.time() + 600:
            return {"ok": False, "modo": modo, "aviso": "Facebook exige programar con al menos 10 minutos de anticipación.", "pieza": pieza}
        params.update({"published": "false", "scheduled_publish_time": str(ts)})
    if imagen_url:
        if not imagen_url.startswith("https://"):
            return {"ok": False, "modo": modo, "aviso": "Facebook necesita una URL pública https de la imagen.", "pieza": pieza}
        params.update({"url": imagen_url, "caption": texto})
        if alt_text:
            params["alt_text_custom"] = alt_text
        path = f"{cfg.fb_page_id}/photos"
    else:
        params.update({"message": texto})
        path = f"{cfg.fb_page_id}/feed"
    data = urllib.parse.urlencode(params).encode()
    r, err = _http(f"{FB_HOST}/{path}", "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Facebook no aceptó el posteo: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    post_id = r.get("post_id") or r.get("id")
    _registrar({**base, "resultado": "PROGRAMADO" if fecha else "PUBLICADO", "id": post_id})
    return {"ok": True, "modo": modo, "id": post_id, "pieza": pieza,
            "permalink": f"https://www.facebook.com/{post_id}" if post_id else None,
            "aviso": (f"PROGRAMADO en Facebook para {fecha}." if fecha else "PUBLICADO en Facebook.")}


def publicar_facebook_fotos(cfg, imagenes, texto, quien="", fecha=None, alt_text=None):
    """(5/11, Franco) Carrusel de fotos en la página de Facebook: un posteo con varias fotos. Mismos modos que publicar_facebook.
    Graph API, en real:
      1) por cada foto POST /{page}/photos con `url` y published=false (la foto queda subida pero sin salir) → un id por foto;
      2) POST /{page}/feed con `message` y attached_media[0..n] = {"media_fbid": id}, un parámetro por foto.
    Con `fecha` futura el feed lleva published=false y scheduled_publish_time (10 min a 30 días), como publicar_facebook.
    Si alguna foto falla no se arma el posteo (las ya subidas quedan sin publicar en la página, no las ve nadie).
    (18/11, Franco) Las fotos ya vienen compuestas desde la API (frase, firma y logo por foto), como en Instagram.
    (15/12) `alt_text`: uno para todas o uno por foto (lista); va como alt_text_custom en cada POST /{page}/photos."""
    modo = cfg.modo_fb
    imagenes = [str(u).strip() for u in (imagenes or []) if str(u or "").strip()]
    alts = _alts_por_foto(alt_text, len(imagenes))
    pieza = {"imagenes": imagenes, "message": texto, "fecha_programada": fecha, "alt_text": alts}
    base = {"canal": "facebook", "accion": "carrusel", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Facebook está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": f"Prueba: así quedaría el posteo con {len(imagenes)} fotos en Facebook. No se mandó nada."}
    if modo != "real":
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.fb_page_id and cfg.fb_token):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Facebook (META_FB_PAGE_ID / META_FB_PAGE_TOKEN).", "pieza": pieza}
    if not 2 <= len(imagenes) <= 10:
        return {"ok": False, "modo": modo, "aviso": "Un carrusel lleva entre 2 y 10 fotos.", "pieza": pieza}
    if not all(u.startswith("https://") for u in imagenes):
        return {"ok": False, "modo": modo, "aviso": "Facebook necesita una URL pública https de cada foto.", "pieza": pieza}
    ts = None
    if fecha:
        try:
            ts = int(_fecha_local(fecha).timestamp())
        except Exception:
            return {"ok": False, "modo": modo, "aviso": "Fecha inválida.", "pieza": pieza}
        if ts < time.time() + 600:
            return {"ok": False, "modo": modo, "aviso": "Facebook exige programar con al menos 10 minutos de anticipación.", "pieza": pieza}
    cab = {"Content-Type": "application/x-www-form-urlencoded"}
    ids = []
    for i, u in enumerate(imagenes, 1):
        foto = {"access_token": cfg.fb_token, "url": u, "published": "false"}
        if alts[i - 1]:
            foto["alt_text_custom"] = alts[i - 1]
        data = urllib.parse.urlencode(foto).encode()
        r, err = _http(f"{FB_HOST}/{cfg.fb_page_id}/photos", "POST", cab, data)
        if not r or not r.get("id"):
            _registrar({**base, "resultado": "error foto", "foto": i, "error": err})
            return {"ok": False, "modo": modo, "pieza": pieza,
                    "aviso": f"Facebook no aceptó la foto {i} de {len(imagenes)}, no se publicó nada: " + json.dumps(err, ensure_ascii=False)[:200]}
        ids.append(r["id"])
    params = {"access_token": cfg.fb_token, "message": texto}
    for i, fid in enumerate(ids):
        params[f"attached_media[{i}]"] = json.dumps({"media_fbid": fid})
    if ts:
        params.update({"published": "false", "scheduled_publish_time": str(ts)})
    r, err = _http(f"{FB_HOST}/{cfg.fb_page_id}/feed", "POST", cab, urllib.parse.urlencode(params).encode())
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Facebook no aceptó el posteo: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    post_id = r.get("post_id") or r.get("id")
    _registrar({**base, "resultado": "PROGRAMADO" if fecha else "PUBLICADO", "id": post_id, "fotos": ids})
    return {"ok": True, "modo": modo, "id": post_id, "pieza": pieza,
            "permalink": f"https://www.facebook.com/{post_id}" if post_id else None,
            "aviso": (f"PROGRAMADO en Facebook para {fecha}." if fecha else "PUBLICADO en Facebook.")}


def _sin_token(err, cfg):
    """El error de Meta como texto corto, sin el token de la página (Meta a veces lo repite en el mensaje)."""
    t = json.dumps(err, ensure_ascii=False)
    return (t.replace(cfg.fb_token, "***") if cfg.fb_token else t)[:200]


def _fb_form(cfg, path, params):
    """POST de formulario a la Graph API de la página con el token. Devuelve (json, error)."""
    data = urllib.parse.urlencode(dict(params, access_token=cfg.fb_token)).encode()
    return _http(f"{FB_HOST}/{path}", "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)


def _fb_url_historia(cfg, post_id):
    """La URL de la historia recién publicada, si Facebook la lista (GET /{page}/stories trae `url` solo mientras está publicada)."""
    q = urllib.parse.urlencode({"access_token": cfg.fb_token, "fields": "post_id,url", "limit": "10"})
    r, _e = _http(f"{FB_HOST}/{cfg.fb_page_id}/stories?{q}", "GET")
    for h in (r or {}).get("data") or []:
        if str(h.get("post_id")) == str(post_id) and h.get("url"):
            return h["url"]
    return None


def _fb_historia_preambulo(cfg, pieza, base, que, url):
    """Lo común a las dos historias de Facebook: modos, claves y URL https. Devuelve el dict de salida si hay que cortar, o None."""
    modo = base["modo"]
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Facebook está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza, "aviso": f"Prueba: así quedaría la historia{que} en Facebook. No se mandó nada."}
    if modo != "real":                     # regla dura
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.fb_page_id and cfg.fb_token):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Facebook (META_FB_PAGE_ID / META_FB_PAGE_TOKEN).", "pieza": pieza}
    if not (url or "").startswith("https://"):
        return {"ok": False, "modo": modo, "aviso": f"Facebook necesita una URL pública https de{' la imagen' if not que else 'l video'}.", "pieza": pieza}
    if pieza.get("fecha_programada"):
        return {"ok": False, "modo": modo, "pieza": pieza,
                "aviso": "Facebook no programa historias (la Page Stories API no tiene scheduled_publish_time): la cola la publica a su hora."}
    return None


def publicar_facebook_historia(cfg, imagen_url, quien="", fecha=None, alt_text=None):
    """(14/12, weekly: Frase y Práctica del día) HISTORIA de foto en la página de Facebook (Page Stories API; dura 24 h; sin texto: la API
    no acepta caption en historias, la frase va dentro de la imagen, formato 1080×1920). Mismos modos que publicar_facebook.
    En real, dos llamadas (docs/analisis/facebook-historias-api-2026-12.md):
      1) POST /{page}/photos con `url` y published=false → la foto queda subida sin salir (Facebook la borra a las 24 h si no se usa);
      2) POST /{page}/photo_stories con photo_id → {"success": true, "post_id"}: ese post_id es el id de la historia, el que lee
         metricas_meta.insights_historia_facebook (las métricas duran meses, no 24 h como en Instagram).
    Facebook NO programa historias (no hay scheduled_publish_time): con `fecha` futura devuelve error; la cola la publica a su hora.
    Permisos: pages_manage_posts + pages_read_engagement (+ pages_show_list), los mismos del token de página de los posteos.
    (15/12) `alt_text`: la foto de la historia se sube por el mismo POST /{page}/photos, que acepta alt_text_custom: va ahí."""
    modo = cfg.modo_fb
    alt_text = (alt_text or "")[:ALT_MAX] or None
    pieza = {"image_url": imagen_url, "historia": True, "fecha_programada": fecha, "alt_text": alt_text}
    base = {"canal": "facebook", "accion": "historia", "modo": modo, "quien": quien, "pieza": pieza}
    corte = _fb_historia_preambulo(cfg, pieza, base, "", imagen_url)
    if corte:
        return corte
    foto = {"url": imagen_url, "published": "false"}
    if alt_text:
        foto["alt_text_custom"] = alt_text
    r, err = _fb_form(cfg, f"{cfg.fb_page_id}/photos", foto)
    if not r or not r.get("id"):
        _registrar({**base, "resultado": "error foto", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Facebook no aceptó la foto de la historia: " + _sin_token(err, cfg), "pieza": pieza}
    foto_id = r["id"]
    r, err = _fb_form(cfg, f"{cfg.fb_page_id}/photo_stories", {"photo_id": foto_id})
    if not r or not r.get("post_id"):
        _registrar({**base, "resultado": "error publicar", "error": err, "foto": foto_id})
        return {"ok": False, "modo": modo, "aviso": "Facebook no publicó la historia: " + _sin_token(err or r, cfg), "pieza": pieza}
    post_id = str(r["post_id"])
    permalink = _fb_url_historia(cfg, post_id)
    _registrar({**base, "resultado": "PUBLICADO", "id": post_id, "foto": foto_id, "permalink": permalink})
    return {"ok": True, "modo": modo, "id": post_id, "permalink": permalink, "pieza": pieza,
            "aviso": "PUBLICADA como historia en Facebook (dura 24 h)."}


def publicar_facebook_historia_video(cfg, video_url, quien="", fecha=None):
    """(14/12) HISTORIA de video en la página de Facebook (Page Stories API, mp4 9:16 de 3 a 60 s). Mismos modos que publicar_facebook.
    En real, tres pasos (todos documentados en docs/analisis/facebook-historias-api-2026-12.md, SIN probar en vivo todavía):
      1) POST /{page}/video_stories con upload_phase=start → {video_id, upload_url};
      2) POST a upload_url (rupload.facebook.com) con las cabeceras Authorization: OAuth <token> y file_url: <URL del video>;
      3) POST /{page}/video_stories con video_id y upload_phase=finish → {"success": true, "post_id"}.
    Facebook procesa el video después del finish: la historia aparece unos minutos más tarde. No se programa (igual que la de foto)."""
    modo = cfg.modo_fb
    pieza = {"video_url": video_url, "historia": True, "fecha_programada": fecha}
    base = {"canal": "facebook", "accion": "historia-video", "modo": modo, "quien": quien, "pieza": pieza}
    corte = _fb_historia_preambulo(cfg, pieza, base, " con el video", video_url)
    if corte:
        return corte
    r, err = _fb_form(cfg, f"{cfg.fb_page_id}/video_stories", {"upload_phase": "start"})
    if not r or not (r.get("video_id") and r.get("upload_url")):
        _registrar({**base, "resultado": "error start", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Facebook no abrió la subida del video: " + _sin_token(err or r, cfg), "pieza": pieza}
    video_id, upload_url = str(r["video_id"]), str(r["upload_url"])
    if not upload_url.startswith("https://rupload.facebook.com/"):
        _registrar({**base, "resultado": "error start", "error": "upload_url inesperada"})
        return {"ok": False, "modo": modo, "aviso": "Facebook devolvió una URL de subida que no es de rupload.facebook.com; no se mandó el video.", "pieza": pieza}
    r, err = _http(upload_url, "POST", {"Authorization": f"OAuth {cfg.fb_token}", "file_url": video_url}, b"")
    if not r or not r.get("success"):
        _registrar({**base, "resultado": "error subida", "error": err or r, "video": video_id})
        return {"ok": False, "modo": modo, "aviso": "Facebook no pudo tomar el video desde WordPress: " + _sin_token(err or r, cfg), "pieza": pieza}
    r, err = _fb_form(cfg, f"{cfg.fb_page_id}/video_stories", {"video_id": video_id, "upload_phase": "finish"})
    if not r or not r.get("post_id"):
        _registrar({**base, "resultado": "error publicar", "error": err or r, "video": video_id})
        return {"ok": False, "modo": modo, "aviso": "Facebook no publicó la historia con el video: " + _sin_token(err or r, cfg), "pieza": pieza}
    post_id = str(r["post_id"])
    _registrar({**base, "resultado": "PUBLICADO", "id": post_id, "video": video_id})
    return {"ok": True, "modo": modo, "id": post_id, "permalink": None, "pieza": pieza,
            "aviso": "PUBLICADA como historia en Facebook (dura 24 h; Facebook termina de procesar el video en unos minutos)."}


# ----------------------------------------------------------------------------- uso desde la terminal

if __name__ == "__main__":
    cfg = Config()
    print("Modos activos:", json.dumps(cfg.resumen(), ensure_ascii=False))
    print("Registro:", REGISTRO)


# ----------------------------------------------------------------------------- YouTube (25/9)

def _yt_access_token(cfg):
    """Cambia el refresh_token guardado por un access_token vigente (1 h). Sin librerías de Google."""
    try:
        t = json.loads(cfg.yt_token_json)
    except Exception:
        return None, {"message": "YOUTUBE_TOKEN_JSON / youtube_token.json no es un JSON válido"}
    data = urllib.parse.urlencode({"client_id": t.get("client_id"), "client_secret": t.get("client_secret"),
                                   "refresh_token": t.get("refresh_token"), "grant_type": "refresh_token"}).encode()
    r, err = _http(YT_TOKEN_URL, "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)
    if not r or not r.get("access_token"):
        return None, err or r
    return r["access_token"], None


def publicar_youtube(cfg, video_bytes, titulo, descripcion, quien="", fecha=None, etiquetas=None, nombre_archivo="video.mp4"):
    """Sube un video al canal. Modos:
       apagado  -> nada
       simulado -> arma la ficha (título, descripción) y la muestra; no sube
       privado  -> sube el video como PRIVADO (se revisa y se publica desde YouTube Studio)
       real     -> sube como PÚBLICO; con fecha futura lo deja privado con publishAt (YouTube lo publica solo)
    (12/11) Google confirmó al cerrar la revisión de cumplimiento que la API no fuerza «privado»: lo que se pide es lo que queda
    (probado el 12/11 con herramientas/youtube_probar.py: «unlisted» respetado)."""
    modo = cfg.modo_yt
    pieza = {"title": (titulo or "")[:100], "description": (descripcion or "")[:5000],
             "tags": list(etiquetas or [])[:20], "fecha_programada": fecha}
    base = {"canal": "youtube", "accion": "video", "modo": modo, "quien": quien, "titulo": pieza["title"],
            "archivo": nombre_archivo, "bytes": len(video_bytes or b"")}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "YouTube está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado", "pieza": pieza})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": "Prueba: así quedaría la ficha del video en YouTube. No se subió nada."}
    if modo not in ("privado", "real"):
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se sube.", "pieza": pieza}
    if not cfg.yt_token_json:
        return {"ok": False, "modo": modo, "aviso": "Falta el permiso de YouTube (YOUTUBE_TOKEN_JSON o youtube_token.json).", "pieza": pieza}
    if not video_bytes:
        return {"ok": False, "modo": modo, "aviso": "Falta el archivo de video.", "pieza": pieza}
    if not pieza["title"]:
        return {"ok": False, "modo": modo, "aviso": "YouTube exige un título.", "pieza": pieza}
    token, err = _yt_access_token(cfg)
    if not token:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "No pude renovar el permiso de YouTube: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False}
    if modo == "real":
        if fecha:
            try:
                dt = _fecha_local(fecha)
                status["publishAt"] = dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            except Exception:
                return {"ok": False, "modo": modo, "aviso": "Fecha inválida.", "pieza": pieza}
        else:
            status["privacyStatus"] = "public"
    meta = {"snippet": {"title": pieza["title"], "description": pieza["description"], "tags": pieza["tags"],
                        "categoryId": "22"}, "status": status}
    mime = mimetypes.guess_type(nombre_archivo)[0] or "video/mp4"
    # 1) abrir la sesión de subida reanudable
    req = urllib.request.Request(YT_UPLOAD_URL, data=json.dumps(meta).encode("utf-8"), method="POST", headers={
        "Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8",
        "X-Upload-Content-Type": mime, "X-Upload-Content-Length": str(len(video_bytes))})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            upload_url = r.headers.get("Location")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", "replace")[:300]
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "YouTube no abrió la subida: " + err, "pieza": pieza}
    if not upload_url:
        return {"ok": False, "modo": modo, "aviso": "YouTube no devolvió la URL de subida.", "pieza": pieza}
    # 2) mandar los bytes
    req2 = urllib.request.Request(upload_url, data=video_bytes, method="PUT",
                                  headers={"Content-Type": mime, "Content-Length": str(len(video_bytes))})
    try:
        with urllib.request.urlopen(req2, timeout=900) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", "replace")[:300]
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "YouTube rechazó el video: " + err, "pieza": pieza}
    vid = res.get("id")
    estado = (res.get("status") or {}).get("privacyStatus")
    link = f"https://www.youtube.com/watch?v={vid}" if vid else None
    _registrar({**base, "resultado": "SUBIDO", "id": vid, "privacidad": estado, "link": link, "pieza": pieza})
    aviso = {"private": "Subido como PRIVADO: revisalo y publicalo desde YouTube Studio.",
             "public": "Subido y PÚBLICO.", "unlisted": "Subido como no listado."}.get(estado, f"Subido ({estado}).")
    if status.get("publishAt"):
        aviso = f"Subido y programado: YouTube lo publica solo el {fecha[:16].replace('T', ' ')}."
    return {"ok": True, "modo": modo, "id": vid, "link": link, "privacidad": estado, "pieza": pieza, "aviso": aviso}


# ----------------------------------------------------------------------------- Video: reels, historias y videos de página (16/10)
# Los recortes exactos (clips) ya están en la biblioteca de WordPress con URL pública https: Instagram y
# Facebook los toman por URL, igual que las fotos. YouTube necesita los bytes: se bajan de esa URL.

def bajar_bytes(url, timeout=300):
    """Baja un archivo (el mp4 del recorte en WordPress) y devuelve los bytes, o (None, error)."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "fva-bot"}), timeout=timeout) as r:
            return r.read(), None
    except Exception as e:
        return None, str(e)[:200]


def publicar_instagram_video(cfg, video_url, texto, quien="", historia=False, cover_url=None):
    """Publica un video como REEL (sale en el feed y en Reels) o como HISTORIA (24 h, sin caption).
    Mismos modos que publicar_instagram. Instagram procesa el video del lado de ellos: se espera hasta ~4 min.
    (14/12) cover_url: la portada del reel (JPEG público; la elegida en «Mis recortes» o el cuadro del medio de la tira, la manda
    canales._instagram_video). En historia no se usa."""
    modo = cfg.modo_ig
    pieza = {"video_url": video_url, "caption": "" if historia else texto, "historia": bool(historia), "cover_url": None if historia else cover_url}
    base = {"canal": "instagram", "accion": "historia-video" if historia else "reel", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Instagram está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": ("Prueba: así quedaría la historia con el video. No se mandó nada a Instagram." if historia else
                          "Prueba: así quedaría el reel. No se mandó nada a Instagram.")}
    if modo != "real":
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.ig_token and cfg.ig_id):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Instagram.", "pieza": pieza}
    if not (video_url or "").startswith("https://"):
        return {"ok": False, "modo": modo, "aviso": "Instagram necesita una URL pública https del video.", "pieza": pieza}

    def call(path, params, method="POST"):
        params = dict(params, access_token=cfg.ig_token)
        data = urllib.parse.urlencode(params).encode()
        url = f"{IG_HOST}/{path}"
        if method == "GET":
            return _http(url + "?" + data.decode(), "GET")
        return _http(url, "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)

    params_media = ({"media_type": "STORIES", "video_url": video_url} if historia else
                    {"media_type": "REELS", "video_url": video_url, "caption": texto, "share_to_feed": "true"})
    if cover_url and not historia:
        params_media["cover_url"] = cover_url      # (14/12) la portada del reel; Meta la recorta a 9:16 si hace falta
    r, err = call(f"{cfg.ig_id}/media", params_media)
    if not r:
        _registrar({**base, "resultado": "error contenedor", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Instagram no aceptó el video: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    cid = r["id"]
    listo = False
    for _ in range(48):                    # hasta ~4 minutos: Instagram transcodifica el video
        s, _e = call(cid, {"fields": "status_code,status"}, "GET")
        if s and s.get("status_code") == "FINISHED":
            listo = True
            break
        if s and s.get("status_code") == "ERROR":
            _registrar({**base, "resultado": "error procesando", "error": s})
            return {"ok": False, "modo": modo, "aviso": "Instagram no pudo procesar el video: " + str(s.get("status"))[:200], "pieza": pieza}
        time.sleep(5)
    if not listo:
        _registrar({**base, "resultado": "timeout procesando"})
        return {"ok": False, "modo": modo, "aviso": "Instagram tardó demasiado en procesar el video. Probá de nuevo en unos minutos.", "pieza": pieza}
    r, err = call(f"{cfg.ig_id}/media_publish", {"creation_id": cid})
    if not r:
        _registrar({**base, "resultado": "error publicar", "error": err})
        return {"ok": False, "modo": modo, "aviso": "No se pudo publicar: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    m, _e = call(r["id"], {"fields": "permalink"}, "GET")
    permalink = (m or {}).get("permalink")
    _registrar({**base, "resultado": "PUBLICADO", "id": r["id"], "permalink": permalink})
    return {"ok": True, "modo": modo, "id": r["id"], "permalink": permalink, "pieza": pieza,
            "aviso": "PUBLICADA como historia en Instagram (dura 24 h)." if historia else "PUBLICADO como reel en Instagram."}


def publicar_facebook_video(cfg, video_url, texto, quien="", fecha=None, titulo=""):
    """Sube un video a la página de Facebook por URL (POST /{page}/videos, file_url). Con `fecha` futura
    queda programado por Facebook (10 min a 30 días). Mismos modos que publicar_facebook."""
    modo = cfg.modo_fb
    pieza = {"video_url": video_url, "message": texto, "fecha_programada": fecha}
    base = {"canal": "facebook", "accion": "video", "modo": modo, "quien": quien, "pieza": pieza}
    if modo == "apagado":
        _registrar({**base, "resultado": "no se hizo nada (apagado)"})
        return {"ok": False, "modo": modo, "aviso": "Facebook está apagado.", "pieza": pieza}
    if modo == "simulado":
        _registrar({**base, "resultado": "simulado"})
        return {"ok": True, "modo": modo, "pieza": pieza,
                "aviso": "Prueba: así quedaría el video en Facebook. No se mandó nada."}
    if modo != "real":
        return {"ok": False, "modo": modo, "aviso": "Modo desconocido; no se publica.", "pieza": pieza}
    if not (cfg.fb_page_id and cfg.fb_token):
        return {"ok": False, "modo": modo, "aviso": "Faltan las claves de Facebook (META_FB_PAGE_ID / META_FB_PAGE_TOKEN).", "pieza": pieza}
    if not (video_url or "").startswith("https://"):
        return {"ok": False, "modo": modo, "aviso": "Facebook necesita una URL pública https del video.", "pieza": pieza}
    params = {"access_token": cfg.fb_token, "file_url": video_url, "description": texto}
    if titulo:
        params["title"] = titulo[:100]
    if fecha:
        try:
            ts = int(_fecha_local(fecha).timestamp())
        except Exception:
            return {"ok": False, "modo": modo, "aviso": "Fecha inválida.", "pieza": pieza}
        if ts < time.time() + 600:
            return {"ok": False, "modo": modo, "aviso": "Facebook exige programar con al menos 10 minutos de anticipación.", "pieza": pieza}
        params.update({"published": "false", "scheduled_publish_time": str(ts)})
    data = urllib.parse.urlencode(params).encode()
    r, err = _http(f"{FB_HOST}/{cfg.fb_page_id}/videos", "POST", {"Content-Type": "application/x-www-form-urlencoded"}, data)
    if not r:
        _registrar({**base, "resultado": "error", "error": err})
        return {"ok": False, "modo": modo, "aviso": "Facebook no aceptó el video: " + json.dumps(err, ensure_ascii=False)[:200], "pieza": pieza}
    vid = r.get("id")
    _registrar({**base, "resultado": "PROGRAMADO" if fecha else "PUBLICADO", "id": vid})
    return {"ok": True, "modo": modo, "id": vid, "pieza": pieza,
            "permalink": f"https://www.facebook.com/{cfg.fb_page_id}/videos/{vid}" if vid else None,
            "aviso": (f"PROGRAMADO en Facebook para {fecha}." if fecha else "PUBLICADO el video en Facebook (puede tardar unos minutos en procesarse).")}

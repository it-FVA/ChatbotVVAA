"""
metricas.py — Métricas de campañas y canales (8/11, Franco; pedido de Beto: «que la app sea el centro de métricas de evolución de
campañas»). Contrato con la web: web/maquetas/metricas-contrato.md. Las rutas viven en api/metricas_rutas.py; el HTTP contra Meta,
en metricas_meta.py (Instagram y Facebook), metricas_youtube.py (YouTube, 8/11), metricas_wordpress.py (el sitio, WordPress.com, 8/11) y
metricas_google_ads.py (la cuenta Google Ad Grants, 16/12); el asesor de campañas con IA, en metricas_asesor.py; la tabla, en db/metricas.py (migración 20261108_1200_metricas.sql).

Dos preguntas, dos mitades:
  1. «Cuánto hicimos» sale de nuestra base, sin APIs: campanas(periodo) cruza proyectos + proyecto_items (tipo «pieza» →
     publicaciones.id) + publicaciones + la última métrica de cada pieza (de la API o cargada a mano; si hay las dos, la de la API).
  2. «Cuánto llegó» depende de cada plataforma: canales_estado(cfg) arma una tarjeta por canal (Instagram, Facebook, YouTube y el sitio por API;
     el mail por Perfit (8/11), Google Ads por su API (16/12, solo la cuenta: no publica piezas) y WhatsApp con enlace a la plataforma y carga a mano);
     capturar(cfg) pide los números a Meta, Google, WordPress.com, Perfit y Google Ads y los guarda.

  GRUPO_ESTADO / grupo_de(estado)   el único lugar donde se agrupan los estados de una pieza (publicada, programada, en_aprobacion…)
  CLAVES_NORMALIZADAS               las claves de números que acepta la carga a mano y que usa la API
  campanas(periodo)                 GET /admin/metricas/campanas
  canales_estado(cfg)               GET /admin/metricas/canales
  capturar(cfg, por)                POST /admin/metricas/actualizar (cuenta de 28 días + cada pieza real publicada en los últimos 60)
  capturar_si_toca(cfg)             lo llama procesar_cola.py al final de cada pasada: captura si pasó más de 1 hora (nunca lanza)
  validar_manual / guardar_manual   PUT /admin/metricas/manual

Reglas de la casa: nada inventado (lo que una plataforma no da, no está: ni un 0); nunca se guarda ni se imprime un token; los
textos para la persona van en rioplatense y sin jerga («la conexión con Instagram», no «el token»).
Las fechas son en hora Argentina (UTC-3), como api/admin_rutas.py (cuyo `periodo()` se importa recién cuando se necesita, para que
la cola no cargue FastAPI).
"""
import os, re, datetime as dt

import db

ZONA_AR = dt.timezone(dt.timedelta(hours=-3))      # igual que api.admin_rutas.ZONA_AR

# (8/11) Único lugar donde se define a qué grupo pertenece cada estado de una pieza. Cualquier otro estado → «prueba».
GRUPO_ESTADO = {
    "publicada": "publicada",
    "pendiente": "programada", "lista": "programada", "procesando": "programada",
    "enviando": "saliendo",              # (12/11, Franco) el mail que sale en tandas: ya no es «programada», está saliendo
    "a_aprobar": "en_aprobacion",
    "borrador": "borrador",
    "simulada": "prueba", "prueba": "prueba", "registrada": "prueba",
    "cancelada": "cancelada",            # (12/11, Franco) cancelada a propósito: no es «no salió» ni cuenta como hecha
    "rechazada": "no_salio", "error": "no_salio",
}
GRUPOS = ("publicada", "saliendo", "programada", "en_aprobacion", "borrador", "prueba", "cancelada", "no_salio")

CLAVES_NORMALIZADAS = ("alcance", "vistas", "me_gusta", "comentarios", "guardados", "compartidos", "clics", "interacciones",
                       "seguidores", "seguidores_nuevos", "visitas", "visitantes", "enviados", "aperturas", "respuestas",
                       "enviados_frase", "lista_contactos", "minutos_vistos", "envios_frase",       # (12/11, Franco) las cuatro, nuevas
                       "impresiones", "conversiones")                                                # (16/12, Franco) Google Ads

# Los canales de la pantalla, en este orden. «sitio» junta home + wordpress. (16/12) google_ads: la cuenta de Ad Grants, sin piezas.
CLAVES_CANAL = ("instagram", "facebook", "youtube", "mail", "sitio", "google_ads", "whatsapp")
URL_META = "https://business.facebook.com/latest/insights/overview"
DIAS_CUENTA = 28            # ventana de los números de la cuenta
DIAS_PIEZAS = 60            # hasta cuándo atrás se piden los números de cada pieza
HORAS_ENTRE_CAPTURAS = 1    # capturar_si_toca
CLAVE_ULTIMA_CAPTURA = "metricas_ultima_captura"


def grupo_de(estado):
    return GRUPO_ESTADO.get((estado or "").strip().lower(), "prueba")


def _ahora():
    return dt.datetime.now(dt.timezone.utc)


def _iso(d):
    return d.isoformat(timespec="seconds")


def _fecha(valor):
    if not valor:
        return None
    try:
        d = dt.datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def fecha_efectiva(p):
    """La fecha que cuenta para el período: procesado_en, si no fecha_programada, si no creado."""
    return p.get("procesado_en") or p.get("fecha_programada") or p.get("creado")


def _en_periodo(iso, periodo):
    d = _fecha(iso)
    if not d:
        return False
    s = d.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return periodo["desde"] <= s and (not periodo.get("hasta") or s < periodo["hasta"])


def _res(p):
    r = p.get("resultado")
    return r if isinstance(r, dict) else {}


def _ultimo(p):
    u = _res(p).get("ultimo")
    return u if isinstance(u, dict) else {}


def id_plataforma(p):
    """El id que Instagram o Facebook le dieron a la pieza al publicarla: resultado.ultimo.id, si no resultado.id."""
    i = _ultimo(p).get("id") or _res(p).get("id")
    return str(i) if i else None


def _ver_url(p):
    u, r = _ultimo(p), _res(p)
    return u.get("permalink") or u.get("link") or r.get("permalink") or r.get("link") or None


def _formato(p):
    r = _res(p)
    f = r.get("formato")
    if f in ("historia", "cuadrado", "reel", "carrusel"):
        return f
    if r.get("video_url"):
        return "reel"
    if isinstance(r.get("imagenes"), list) and len(r["imagenes"]) >= 2:
        return "carrusel"
    return None


def _numeros(fila):
    """Solo los números normalizados de una fila de metricas (sin crudo ni errores)."""
    datos = (fila or {}).get("datos") or {}
    return {k: datos[k] for k in CLAVES_NORMALIZADAS if isinstance(datos.get(k), (int, float)) and not isinstance(datos.get(k), bool)}


def _por_canal_vacio():
    return {g: 0 for g in GRUPOS}


def _canal_texto(clave):
    try:
        import canales
        c = canales.canal(clave)
        return c.texto if c else (clave or "")
    except Exception:       # pragma: no cover
        return clave or ""


# ---------------- campañas ----------------
def _chunks(xs, n):
    xs = list(xs)
    return [xs[i:i + n] for i in range(0, len(xs), n)]


def _es_numero(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def tasa_cabecera(m):
    """(15/12, documento de Beto del 12/12) La métrica de cabecera de una pieza: guardados + compartidos por cada 100 personas alcanzadas,
    con un decimal. None si la pieza no tiene alcance (o es 0) o no tiene ni guardados ni compartidos: nunca un número inventado."""
    if not isinstance(m, dict):
        return None
    a, g, c = m.get("alcance"), m.get("guardados"), m.get("compartidos")
    if not _es_numero(a) or a <= 0 or (not _es_numero(g) and not _es_numero(c)):
        return None
    return round(((g if _es_numero(g) else 0) + (c if _es_numero(c) else 0)) * 100 / a, 1)


def _promedio(valores):
    v = [x for x in valores if _es_numero(x)]
    return round(sum(v) / len(v), 1) if v else None


def metricas_de_piezas(ids):
    """{id de pieza: {numeros…, tasa_cabecera, fuente, capturado}} con la última de la API o, si no hay, la última cargada a mano.
    (15/12) `tasa_cabecera` (guardados + compartidos por 100 de alcance) viaja con los números; None si no se puede calcular."""
    out = {}
    for tanda in _chunks(sorted({str(i) for i in ids}), 40):     # la lista va en la URL: de a 40 ids
        # (16/12) la última CON números: una historia de Instagram vencida devuelve insights vacíos y esa captura pisaba a la buena
        # («44 piezas publicadas sin métricas» en la apertura del asesor del 14/12 eran historias vencidas con números guardados horas antes)
        api = db.ultimas_metricas("pieza", refs=tanda, fuente="api", vale=lambda f: bool(_numeros(f)))
        man = db.ultimas_metricas("pieza", refs=tanda, fuente="manual")
        for ref in tanda:
            fila = api.get((ref, "api")) or man.get((ref, "manual"))
            if fila and _numeros(fila):
                nums = _numeros(fila)
                out[ref] = dict(nums, tasa_cabecera=tasa_cabecera(nums), fuente=fila.get("fuente"), capturado=fila.get("capturado"))
    return out


def agregado_de(piezas):
    """(15/12, Beto) Lo que suman las piezas publicadas con números de una campaña: cuántas tienen números, alcance, guardados y compartidos
    (sumas de las que traen cada número) y el promedio de la tasa de cabecera de las piezas que la tienen. None si ninguna tiene números."""
    # (16/12, Franco) una pieza con todos los números en cero (Facebook devuelve alcance 0 cuando no puede leer el posteo) no cuenta como
    # «con números»: estaba bajando a 0 el alcance promedio de las sueltas contra el que se compara cada campaña
    con = [p["metricas"] for p in piezas if p.get("estado_grupo") == "publicada" and isinstance(p.get("metricas"), dict)
           and any(_es_numero(v) and v > 0 for v in p["metricas"].values())]
    if not con:
        return None
    suma = lambda k: (sum(m[k] for m in con if _es_numero(m.get(k))) if any(_es_numero(m.get(k)) for m in con) else None)
    return {"piezas": len(con), "alcance": suma("alcance"), "guardados": suma("guardados"), "compartidos": suma("compartidos"),
            "alcance_promedio": _promedio([m.get("alcance") for m in con]), "tasa_cabecera": _promedio([m.get("tasa_cabecera") for m in con])}


def _armar_campana(proyecto, piezas, comparacion=None):
    por_canal, por_estado = {}, _por_canal_vacio()
    for p in piezas:
        por_canal.setdefault(p["canal"], _por_canal_vacio())[p["estado_grupo"]] += 1
        por_estado[p["estado_grupo"]] += 1
    fechas = [p["fecha"] for p in piezas if p["fecha"]]
    base = {"id": proyecto.get("id"), "nombre": proyecto.get("nombre"), "emoji": proyecto.get("emoji"), "color": proyecto.get("color"),
            "dueno": proyecto.get("dueno"), "creado": proyecto.get("creado"),
            "descripcion": (proyecto.get("descripcion") or "").strip() or None,      # (12/11, Franco) la del Proyecto; null si no tiene
            # (15/12, Beto) la campaña como objeto: el objetivo tal como se escribió antes de arrancar, y sus fechas
            "objetivo": (proyecto.get("objetivo") or "").strip() or None, "inicio": proyecto.get("inicio") or None, "fin": proyecto.get("fin") or None}
    return dict(base, piezas_total=len(piezas), por_canal=por_canal, por_estado=por_estado,
                primera=min(fechas) if fechas else None, ultima=max(fechas) if fechas else None,
                agregado=agregado_de(piezas), comparacion=comparacion,
                piezas=sorted(piezas, key=lambda p: p["fecha"] or "", reverse=True))


DESCRIPCION_FRASE = "La plataforma la arma y la manda sola cada día: historia de Instagram y mail"
FRASE_DEL_DIA = {"id": "frase_del_dia", "nombre": "Frase del día (automática)", "emoji": "📅", "color": None, "dueno": None, "creado": None,
                 "descripcion": DESCRIPCION_FRASE}
GRUPOS_HECHAS = ("publicada", "saliendo", "programada", "en_aprobacion")      # lo que cuenta como «hecho» en los totales (8/11, Franco)
CLAVE_EXCLUIR = "metricas_excluir_usuarios"


def usuarios_excluidos():
    """Los usuarios cuyas piezas no cuentan en Métricas (config metricas_excluir_usuarios; vacía por defecto). Nunca lanza."""
    try:
        v = db.obtener_config(CLAVE_EXCLUIR, [])
    except Exception:
        return set()
    return {str(u) for u in v if u} if isinstance(v, list) else set()


def campanas(periodo):
    """La respuesta de GET /campanas. `periodo` es el dict de api.admin_rutas.periodo() (desde/hasta ISO UTC).
    (8/11, Franco) Las piezas de los usuarios de metricas_excluir_usuarios no entran en nada. Las piezas de los usuarios de servicio
    (frase_del_dia, bot, cola, prueba) que no están en ningún Proyecto forman la campaña virtual «Frase del día (automática)», que va
    después de las reales y antes de «Sin campaña». Los totales suman solo publicada + programada + en_aprobacion."""
    from api.admin_rutas import SERVICIO           # recién acá: la cola no carga FastAPI
    vacia = {"id": "sueltas", "nombre": "Sin campaña", "emoji": None, "color": None, "dueno": None, "creado": None}
    excluidos = usuarios_excluidos()
    pubs = [p for p in db.publicaciones_para_metricas(periodo["desde"]) if _en_periodo(fecha_efectiva(p), periodo) and p.get("usuario") not in excluidos]
    items = db.piezas_de_proyectos()
    proyecto_de = {}
    for it in items:                                   # una pieza vive en una sola carpeta; si hubiera dos, vale la primera
        proyecto_de.setdefault(str(it.get("item_id")), str(it.get("proyecto_id")))
    mets = metricas_de_piezas([p["id"] for p in pubs])
    piezas_de = {}
    for p in pubs:
        pid = str(p["id"])
        estado = p.get("estado")
        pieza = {"id": pid, "canal": p.get("canal"), "canal_texto": _canal_texto(p.get("canal")), "titulo": p.get("titulo") or "",
                 "estado": estado, "estado_grupo": grupo_de(estado), "fecha": fecha_efectiva(p), "ver_url": _ver_url(p),
                 "formato": _formato(p), "usuario": p.get("usuario"), "modo": p.get("modo"), "metricas": mets.get(pid)}
        clave = proyecto_de.get(pid) or ("frase_del_dia" if p.get("usuario") in SERVICIO else "sueltas")
        piezas_de.setdefault(clave, []).append(pieza)
    ids_proyecto = {v for v in proyecto_de.values()}
    proyectos = db.proyectos.proyectos_por_ids(ids_proyecto) if ids_proyecto else []
    # (15/12, Beto) las sueltas van primero: su agregado es la vara contra la que se compara cada campaña («piezas comunes del mismo período»)
    sueltas = _armar_campana(vacia, piezas_de.get("sueltas", []))
    camps = [_armar_campana(pr, piezas_de.get(str(pr["id"]), []), comparacion=sueltas["agregado"]) for pr in proyectos]
    camps.sort(key=lambda c: (c["ultima"] or "", c["nombre"] or ""), reverse=True)
    if piezas_de.get("frase_del_dia"):
        camps.append(_armar_campana(FRASE_DEL_DIA, piezas_de["frase_del_dia"], comparacion=sueltas["agregado"]))
    todas = [p for c in camps + [sueltas] for p in c["piezas"]]
    totales = {"piezas": sum(1 for p in todas if p["estado_grupo"] in GRUPOS_HECHAS), **{g: sum(1 for p in todas if p["estado_grupo"] == g) for g in GRUPOS}, "por_canal": {}}
    for p in todas:
        if p["estado_grupo"] in GRUPOS_HECHAS:
            totales["por_canal"][p["canal"]] = totales["por_canal"].get(p["canal"], 0) + 1
    return {"periodo": periodo, "campanas": camps, "sueltas": sueltas, "totales": totales}


# ---------------- canales ----------------
_NOTAS = {
    "mail": ("no_hay", "No hay conexión con Perfit configurada en el servidor; los reportes se ven en la plataforma."),
    "sitio": ("no_hay", "WordPress.com pide autorizar una app propia para leer las estadísticas; por ahora, el enlace."),
    "google_ads": ("no_hay", "No hay conexión con Google Ads configurada en el servidor; los números se ven en Google Ads."),      # (16/12)
    "whatsapp": ("no_hay", "WhatsApp no da métricas de grupos."),
}


def _enlace(clave, cfg):
    if clave in ("instagram", "facebook"):
        return URL_META, "Ver en Meta Business Suite"
    if clave == "youtube":
        return "https://studio.youtube.com/", "Abrir YouTube Studio"
    if clave == "mail":
        return "https://app.myperfit.com/", "Ver en Perfit"
    if clave == "sitio":
        site = getattr(cfg, "wp_site", "") or ""
        return (f"https://wordpress.com/stats/day/{site}" if site else "https://wordpress.com/stats/"), "Ver en WordPress.com"
    if clave == "google_ads":
        import metricas_google_ads as mg
        return mg.URL_PANEL, "Ver en Google Ads"
    return None, None


def _estado_api_meta(clave, configurado, fila):
    """('disponible'|'sin_permiso'|'error'|'pendiente', nota) de Instagram o Facebook, según la última captura por API."""
    import metricas_meta
    nombre = "Instagram" if clave == "instagram" else "Facebook"
    if not configurado:
        return "error", f"Falta la conexión con {nombre} en el servidor."
    if not fila:
        return "pendiente", "Todavía no se pidieron los números: tocá «Actualizar»."
    datos = fila.get("datos") or {}
    errores = datos.get("errores") or []
    if any(metricas_meta.es_error_de_permiso(e) for e in errores):
        return "sin_permiso", next(e for e in errores if metricas_meta.es_error_de_permiso(e))
    if errores and not _numeros(fila):
        return "error", errores[0]
    return "disponible", (f"Algo no se pudo traer: {errores[0]}" if errores else "")


def _estado_api_youtube(configurado, fila):
    """('disponible'|'sin_permiso'|'error'|'pendiente', nota) de YouTube, según la última captura por API."""
    import metricas_youtube
    if not configurado:
        return "error", "Falta la conexión con YouTube en el servidor."
    if not fila:
        return "pendiente", "Todavía no se pidieron los números: tocá «Actualizar»."
    errores = (fila.get("datos") or {}).get("errores") or []
    if any(metricas_youtube.es_error_de_scope(e) for e in errores):
        return "sin_permiso", next(e for e in errores if metricas_youtube.es_error_de_scope(e))
    if errores and not _numeros(fila):
        return "error", errores[0]
    return "disponible", (f"Algo no se pudo traer: {errores[0]}" if errores else "")


def _estado_api_mail(fuente_env, fila):
    """('disponible'|'pendiente'|'error'|'no_hay', nota) del mail (Perfit, 8/11, Franco): 'no_hay' solo si no hay clave; con clave y sin
    captura 'pendiente'; si la última captura no trajo números, 'error'."""
    import metricas_perfit as mp
    if not mp.hay_clave(fuente_env):
        return _NOTAS["mail"]
    if not fila:
        return "pendiente", "Todavía no se pidieron los números: tocá «Actualizar»."
    errores = (fila.get("datos") or {}).get("errores") or []
    if errores and not _numeros(fila):
        return "error", errores[0]
    return "disponible", (f"Algo no se pudo traer: {errores[0]}" if errores else "")


def _estado_api_google_ads(fuente_env, fila):
    """('disponible'|'pendiente'|'error'|'no_hay', nota) de Google Ads (16/12, Franco), como el mail: 'no_hay' solo si faltan las variables
    GOOGLE_ADS_*; con ellas y sin captura 'pendiente'; si la última captura no trajo números (Google rechazó la conexión u otro error), 'error'."""
    import metricas_google_ads as mg
    if not mg.hay_credenciales(fuente_env):
        return _NOTAS["google_ads"]
    if not fila:
        return "pendiente", "Todavía no se pidieron los números: tocá «Actualizar»."
    errores = (fila.get("datos") or {}).get("errores") or []
    if errores and not _numeros(fila):
        return "error", errores[0]
    return "disponible", (f"Algo no se pudo traer: {errores[0]}" if errores else "")


RUTA_CONECTAR_SITIO = "/admin/metricas/wordpress/autorizar"      # (8/11, Franco) la web navega acá (redirige a WordPress.com)


def _estado_api_sitio(cfg, fila):
    """(estado, nota, conectado, conectar_url) del sitio (8/11, Franco). 'disponible' con token y números en la última captura;
    'pendiente' si hay app registrada pero falta conectar (o conectado y sin captura); 'no_hay' sin app; 'error' lo demás."""
    import metricas_wordpress as mw
    tok = mw.token_guardado()
    app = bool(getattr(cfg, "wpcom_client_id", "") and getattr(cfg, "wpcom_client_secret", ""))
    url = RUTA_CONECTAR_SITIO if app else None
    if not tok:
        if app:
            return "pendiente", mw.TEXTO_SIN_TOKEN, False, url
        return _NOTAS["sitio"][0], _NOTAS["sitio"][1], False, None
    if not fila:
        return "pendiente", "Todavía no se pidieron los números: tocá «Actualizar».", True, url
    errores = (fila.get("datos") or {}).get("errores") or []
    if any(mw.es_error_de_conexion(e) for e in errores):
        return "error", next(e for e in errores if mw.es_error_de_conexion(e)), True, url
    if errores and not _numeros(fila):
        return "error", errores[0], True, url
    return "disponible", (f"Algo no se pudo traer: {errores[0]}" if errores else ""), True, url


def _fila_publica(f, con_nota=False):
    if not f:
        return None
    r = {"datos": f.get("datos") or {}, "periodo_desde": f.get("periodo_desde"), "periodo_hasta": f.get("periodo_hasta"),
         "capturado": f.get("capturado"), "fuente": f.get("fuente")}
    if con_nota:
        r.update(nota=f.get("nota"), por=f.get("por"))
    return r


VENTANA_ANTERIOR = (40, 20)        # (12/11, Franco) el «período anterior» es la captura de entre 40 y 20 días antes de la última (la más cercana a 28)


def _anterior(clave, ultima):
    """(12/11, Franco) La captura por API más cercana a DIAS_CUENTA días antes de la última, con solo los números normalizados; None si no hay
    (o si la base falla: la comparación es un extra y no tumba la tarjeta)."""
    c = _fecha((ultima or {}).get("capturado"))
    if not c:
        return None
    try:
        f = db.captura_cerca_de("canal", clave, c - dt.timedelta(days=DIAS_CUENTA),
                                desde=c - dt.timedelta(days=VENTANA_ANTERIOR[0]), hasta=c - dt.timedelta(days=VENTANA_ANTERIOR[1]))
    except Exception:
        return None
    nums = _numeros(f) if f else {}
    if not nums:
        return None
    return {"datos": nums, "periodo_desde": f.get("periodo_desde"), "periodo_hasta": f.get("periodo_hasta"), "capturado": f.get("capturado")}


def _cociente(a, b):
    """a / b con 3 decimales; None si falta alguno o b no es positivo (nunca un número inventado)."""
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b)) or b <= 0:
        return None
    return round(a / b, 3)


def _credito_usado(d):
    """(16/12, Franco) {credito_usado: usado_usd / tope_usd (fracción, 4 decimales)} del crédito mensual de Ad Grants; vacío si la lectura no trajo `credito_mes`
    (así las capturas viejas siguen devolviendo las tres tasas de antes)."""
    c = d.get("credito_mes") if isinstance(d.get("credito_mes"), dict) else {}
    if _es_numero(c.get("usado_usd")) and _es_numero(c.get("tope_usd")) and c["tope_usd"] > 0:
        return {"credito_usado": round(c["usado_usd"] / c["tope_usd"], 4)}
    return {}


def _tasas(clave, ultima):
    """(12/11, Franco) Las tasas del canal a partir de la última captura por API (floats de 3 decimales o null).
    alcance_sobre_seguidores y interacciones_sobre_alcance (Instagram, Facebook, YouTube); aperturas_sobre_enviados y clics_sobre_enviados
    (mail, solo con los enviados de las campañas de Perfit: no con los de la Frase del día); visitas_por_dia (sitio).
    (16/12) Google Ads: ctr y ctr_7d (clics sobre impresiones, de `ad_grants`; Ad Grants exige 5 %), conversiones_sobre_clics y credito_usado
    (usado / tope del crédito mensual de Ad Grants, de `credito_mes`; solo si la lectura lo trajo)."""
    d = (ultima or {}).get("datos") or {}
    if clave == "google_ads":
        ag = d.get("ad_grants") if isinstance(d.get("ad_grants"), dict) else {}
        return {"ctr": ag.get("ctr_28d") if _es_numero(ag.get("ctr_28d")) else None, "ctr_7d": ag.get("ctr_7d") if _es_numero(ag.get("ctr_7d")) else None,
                "conversiones_sobre_clics": _cociente(d.get("conversiones"), d.get("clics")),
                **_credito_usado(d)}
    if clave in ("instagram", "facebook", "youtube"):
        return {"alcance_sobre_seguidores": _cociente(d.get("alcance"), d.get("seguidores")),
                "interacciones_sobre_alcance": _cociente(d.get("interacciones"), d.get("alcance"))}
    if clave == "mail":
        return {"aperturas_sobre_enviados": _cociente(d.get("aperturas"), d.get("enviados")),
                "clics_sobre_enviados": _cociente(d.get("clics"), d.get("enviados"))}
    if clave == "sitio":
        dias = (d.get("crudo") or {}).get("periodo_dias")
        if not isinstance(dias, (int, float)) or isinstance(dias, bool) or dias <= 0:
            try:
                dias = (dt.date.fromisoformat(str(ultima["periodo_hasta"])[:10]) - dt.date.fromisoformat(str(ultima["periodo_desde"])[:10])).days
            except (KeyError, TypeError, ValueError):
                dias = DIAS_CUENTA
        return {"visitas_por_dia": _cociente(d.get("visitas"), dias)}
    return {}


# ---------------- piezas y serie de cada canal (12/11, Franco: Métricas v4, tarjetas que cuentan algo) ----------------
CANALES_DE_PUBLICACION = {"instagram": ("instagram",), "facebook": ("facebook",), "youtube": ("youtube",),
                          "mail": ("mail", "newsletter"), "sitio": ("wordpress", "home")}      # clave de la tarjeta → canales de publicaciones.canal
ULTIMAS_PIEZAS = 3
RANKING_MEJOR = ("alcance", "vistas", "aperturas")       # la mejor pieza: por alcance; si ninguna lo tiene, por vistas; si no, por aperturas (mail)


def serie(ref, dias):
    """(12/11, Franco) GET /serie: [{dia: 'AAAA-MM-DD' (hora Argentina), datos: {números normalizados}}], de la más vieja a la más nueva, un punto por día
    (la última captura por API de cada día). Cada punto es el total de los 28 días que terminaban ese día, no el de un solo día."""
    out = []
    for f in db.serie_canal(ref, dias):
        c, nums = _fecha(f.get("capturado")), _numeros(f)
        if c and nums:
            out.append({"dia": c.astimezone(ZONA_AR).date().isoformat(), "datos": nums})
    return out


def _pieza_de_canal(p, mets, campana):
    return {"id": str(p["id"]), "titulo": p.get("titulo") or "", "formato": "newsletter" if p.get("canal") == "newsletter" else _formato(p),
            "fecha": fecha_efectiva(p), "campana": campana, "ver_url": _ver_url(p), "metricas": mets.get(str(p["id"]))}


def piezas_por_canal():
    """(12/11, Franco) {clave de canal: {"ultimas_piezas": [hasta 3], "mejor_pieza": pieza | None}} para las tarjetas de canal.
    Las piezas son las publicadas (estado «publicada») de los últimos DIAS_PIEZAS días, de cualquier campaña o sin campaña, sin las de
    metricas_excluir_usuarios. «Las últimas» son las más recientes; «la mejor» sale de las de los últimos DIAS_CUENTA días con números (ver RANKING_MEJOR).
    Mail: la Frase del día y los newsletters. Los newsletters no traen números (se pegan a mano en Perfit y no guardan el id de campaña)."""
    from api.admin_rutas import SERVICIO           # recién acá: la cola no carga FastAPI
    ahora = _ahora()
    desde = ahora - dt.timedelta(days=DIAS_PIEZAS)
    excluidos = usuarios_excluidos()
    pubs = []
    for p in db.publicaciones_para_metricas(_iso(desde)):
        d = _fecha(fecha_efectiva(p))
        if p.get("estado") == "publicada" and p.get("usuario") not in excluidos and d and d >= desde:
            pubs.append((d, p))
    pubs.sort(key=lambda x: x[0], reverse=True)
    corte = ahora - dt.timedelta(days=DIAS_CUENTA)
    por_clave = {c: [(d, p) for d, p in pubs if p.get("canal") in canales] for c, canales in CANALES_DE_PUBLICACION.items()}
    ids = {str(p["id"]) for lista in por_clave.values() for i, (d, p) in enumerate(lista) if d >= corte or i < ULTIMAS_PIEZAS}
    mets = metricas_de_piezas(ids)
    elegidas, mejores, tasas = {}, {}, {}
    for clave, lista in por_clave.items():
        elegidas[clave] = [p for d, p in lista[:ULTIMAS_PIEZAS]]
        candidatas = [p for d, p in lista if d >= corte and mets.get(str(p["id"]))]
        # (15/12, Beto) la tasa de cabecera del canal: promedio de la de sus piezas de los últimos 28 días que la tienen; None si ninguna
        tasas[clave] = _promedio([mets[str(p["id"])].get("tasa_cabecera") for p in candidatas])
        mejores[clave] = None
        for k in RANKING_MEJOR:
            con = [p for p in candidatas if (mets[str(p["id"])].get(k) or 0) > 0]
            if con:
                mejores[clave] = max(con, key=lambda p: mets[str(p["id"])][k])
                break
    usadas = {str(p["id"]): p for ps in elegidas.values() for p in ps} | {str(p["id"]): p for p in mejores.values() if p}
    proyecto_de = {}
    for it in db.piezas_de_proyectos():
        if str(it.get("item_id")) in usadas:
            proyecto_de.setdefault(str(it["item_id"]), str(it.get("proyecto_id")))
    nombres = {str(pr["id"]): pr.get("nombre") for pr in (db.proyectos.proyectos_por_ids(set(proyecto_de.values())) if proyecto_de else [])}

    def campana(p):
        pid = str(p["id"])
        if proyecto_de.get(pid):
            return nombres.get(proyecto_de[pid])
        return FRASE_DEL_DIA["nombre"] if p.get("usuario") in SERVICIO else None

    return {c: {"ultimas_piezas": [_pieza_de_canal(p, mets, campana(p)) for p in elegidas[c]],
                "mejor_pieza": _pieza_de_canal(mejores[c], mets, campana(mejores[c])) if mejores[c] else None,
                "tasa_cabecera": tasas[c]} for c in por_clave}


def _piezas_por_canal_seguro():
    """Las piezas son un extra de la tarjeta: si la base falla, la tarjeta sale igual sin ellas."""
    try:
        return piezas_por_canal()
    except Exception:
        return {}


# ---------------- (14/12, Beto en la weekly) cuántas piezas salieron por tipo en cada canal ----------------
# Tarjeta → tipos que muestra la tablita, en este orden (con cero incluido, para que se vea que no salió ninguno).
TIPOS_DE_CANAL = {"instagram": ("historia", "posteo", "carrusel", "reel"), "facebook": ("posteo", "carrusel", "historia"), "youtube": ("video",),
                  "mail": ("frase", "newsletter"), "sitio": ("entrada", "home"), "whatsapp": ("mensaje",)}
TEXTO_TIPO = {"historia": "historias", "posteo": "posteos", "carrusel": "carruseles", "reel": "reels", "video": "videos",
              "frase": "mails de la Frase del día", "newsletter": "newsletters", "entrada": "entradas del blog", "home": "frase en la portada",
              "mensaje": "mensajes"}
_TARJETA_DE_CANAL = {canal: clave for clave, canales in {**CANALES_DE_PUBLICACION, "whatsapp": ("whatsapp",)}.items() for canal in canales}


def tipo_de_pieza(p):
    """El tipo de una pieza para la tablita: por el canal (mail → frase, newsletter, wordpress → entrada, home, youtube → video, whatsapp → mensaje)
    y, en Instagram y Facebook, por cómo la despacha publicar.enviar_pieza: resultado.formato historia → historia; video_url → reel;
    dos o más imágenes → carrusel; lo demás es un posteo (cuadrado, vertical, retrato o sin formato)."""
    canal = (p.get("canal") or "").strip().lower()
    fijo = {"mail": "frase", "newsletter": "newsletter", "wordpress": "entrada", "home": "home", "youtube": "video", "whatsapp": "mensaje"}
    if canal in fijo:
        return fijo[canal]
    r = _res(p)
    if r.get("formato") == "historia":
        return "historia"
    if r.get("video_url"):
        return "reel"
    imagenes = r.get("imagenes")
    if isinstance(imagenes, list) and len([u for u in imagenes if u]) >= 2:
        return "carrusel"
    return "posteo"


def piezas_por_tipo(periodo):
    """{clave de tarjeta: [{"tipo", "texto", "cantidad"}]} con las piezas que salieron de verdad en el período: estado del grupo «publicada»,
    modo real (las simuladas no), de cualquier usuario menos los de metricas_excluir_usuarios. La Frase del día cuenta como una más."""
    excluidos = usuarios_excluidos()
    cuenta = {clave: {t: 0 for t in tipos} for clave, tipos in TIPOS_DE_CANAL.items()}
    for p in db.publicaciones_para_metricas(periodo["desde"]):
        if grupo_de(p.get("estado")) != "publicada" or (p.get("modo") or "real") != "real" or p.get("usuario") in excluidos:
            continue
        if not _en_periodo(fecha_efectiva(p), periodo):
            continue
        clave = _TARJETA_DE_CANAL.get((p.get("canal") or "").strip().lower())
        if clave:
            t = tipo_de_pieza(p)
            cuenta[clave][t] = cuenta[clave].get(t, 0) + 1
    return {clave: [{"tipo": t, "texto": TEXTO_TIPO.get(t, t), "cantidad": n} for t, n in d.items()] for clave, d in cuenta.items()}


# ---------------- (15/12, documento de Beto del 12/12, aprobado por Franco el 14/12) atributos de la pieza, para los cortes ----------------
# Se derivan solos de lo que la pieza ya guarda (nada se carga a mano) y quedan en publicaciones.atributos (jsonb) al capturar las
# métricas; la pasada única para lo publicado desde el 8/11 es pasada_atributos(). Claves:
#   plantilla   id de la plantilla (resultado.plantilla_id) o «sin plantilla»
#   tipo        el de tipo_de_pieza: historia, posteo, carrusel, reel, video, frase, newsletter, entrada, home, mensaje
#   formato     cuadrado, vertical, historia, reel o carrusel (lo que haya); null si no se sabe
#   fondo       «placa» (texto sobre color plano: la práctica del día) o «foto»; «video» o «sin imagen» si no hay foto
#   autor       el autor de la frase si la pieza vino de una frase (Br. David u otro); null si no
#   tema        frases.tema de esa frase; null si no tiene o la pieza no vino de una frase
#   largo       el texto en tramos: «hasta 10», «11 a 20» o «más de 20» palabras (y `palabras`, el número)
#   hora        la hora de salida en Argentina (0 a 23)
#   campana     nombre del Proyecto donde está la pieza; «Frase del día (automática)» para los usuarios de servicio; null si es suelta
#   campana_id  id del Proyecto, «frase_del_dia» o «sueltas»
#   canal       publicaciones.canal
SIN_PLANTILLA = "sin plantilla"
TRAMOS_LARGO = ("hasta 10", "11 a 20", "más de 20")
DESDE_ATRIBUTOS = "2026-11-08T00:00:00Z"       # desde cuándo hay métricas por pieza: la pasada única cubre desde acá
_CLAVES_ATRIBUTOS = ("plantilla", "tipo", "formato", "fondo", "autor", "tema", "largo", "palabras", "hora", "campana", "campana_id", "canal")


def tramo_largo(texto):
    """(palabras, tramo) del texto de la pieza: hasta 10, 11 a 20 o más de 20 palabras."""
    n = len((texto or "").split())
    return n, (TRAMOS_LARGO[0] if n <= 10 else TRAMOS_LARGO[1] if n <= 20 else TRAMOS_LARGO[2])


def _formato_atributo(p):
    r = _res(p)
    if r.get("formato") in ("historia", "cuadrado", "vertical", "reel", "carrusel"):
        return r["formato"]
    f = _formato(p)
    if f:
        return f
    pieza = r.get("pieza") if isinstance(r.get("pieza"), dict) else {}
    return pieza.get("fmt") if pieza.get("fmt") in ("historia", "cuadrado", "vertical") else None


def _fondo(p):
    r = _res(p)
    if r.get("practica"):
        return "placa"          # (14/12) la práctica del día va sobre una placa de color plano (imagen.componer_placa)
    if p.get("imagen_url") or [u for u in (r.get("imagenes") or []) if u]:
        return "foto"
    return "video" if r.get("video_url") else "sin imagen"


def atributos_de(p, frase=None, campana_id=None, campana=None):
    """Los atributos de una pieza (ver arriba). `frase` es la fila de frases si la pieza vino de una (resultado.frase_id);
    `campana_id` y `campana` los resuelve derivar_atributos. Determinista: con los mismos datos da el mismo dict."""
    r = _res(p)
    d = _fecha(fecha_efectiva(p))
    palabras, largo = tramo_largo(p.get("texto"))
    de_frase = bool(r.get("frase_id") or r.get("frase_del_dia"))
    frase = frase if isinstance(frase, dict) else {}
    autor = ((frase.get("autor") or r.get("autor") or "Br. David").strip() or "Br. David") if de_frase else None
    return {"plantilla": str(r.get("plantilla_id")) if r.get("plantilla_id") else SIN_PLANTILLA, "tipo": tipo_de_pieza(p),
            "formato": _formato_atributo(p), "fondo": _fondo(p), "autor": autor,
            "tema": ((frase.get("tema") or "").strip() or None) if de_frase else None,
            "largo": largo, "palabras": palabras, "hora": d.astimezone(ZONA_AR).hour if d else None,
            "campana": campana, "campana_id": campana_id, "canal": p.get("canal")}


def _frases_por_id(ids):
    """{id: {autor, tema}} de esas frases, de a 40 por consulta. Nunca lanza: sin base, vacío."""
    out = {}
    for tanda in _chunks(sorted({str(i) for i in ids if i}), 40):
        try:
            for f in db.consulta("frases", {"id": ("in", tanda)}, "id,autor,tema"):
                out[str(f.get("id"))] = f
        except Exception:
            pass
    return out


def derivar_atributos(pubs):
    """{id de pieza: atributos} de esas piezas, con las frases y los Proyectos leídos en pocas consultas."""
    from api.admin_rutas import SERVICIO           # recién acá: la cola no carga FastAPI
    pubs = list(pubs)
    frases = _frases_por_id([_res(p).get("frase_id") for p in pubs])
    ids = {str(p["id"]) for p in pubs}
    proyecto_de = {}
    for it in db.piezas_de_proyectos():
        if str(it.get("item_id")) in ids:
            proyecto_de.setdefault(str(it["item_id"]), str(it.get("proyecto_id")))
    nombres = {str(pr["id"]): pr.get("nombre") for pr in (db.proyectos.proyectos_por_ids(set(proyecto_de.values())) if proyecto_de else [])}
    out = {}
    for p in pubs:
        pid = str(p["id"])
        if proyecto_de.get(pid):
            cid, nombre = proyecto_de[pid], nombres.get(proyecto_de[pid])
        elif p.get("usuario") in SERVICIO:
            cid, nombre = "frase_del_dia", FRASE_DEL_DIA["nombre"]
        else:
            cid, nombre = "sueltas", None
        out[pid] = atributos_de(p, frases.get(str(_res(p).get("frase_id"))), cid, nombre)
    return out


def _mismos_atributos(a, b):
    return all((a or {}).get(k) == (b or {}).get(k) for k in _CLAVES_ATRIBUTOS)


def actualizar_atributos(pubs):
    """Deriva y guarda los atributos de esas piezas (solo las que cambiaron o no los tenían). Devuelve cuántas guardó. Nunca lanza:
    los atributos son un extra de la captura y no la tumban."""
    try:
        nuevos = derivar_atributos(pubs)
    except Exception as e:
        print(f"métricas: no pude derivar los atributos: {type(e).__name__}: {str(e)[:120]}")
        return 0
    n = 0
    for p in pubs:
        a = nuevos.get(str(p["id"]))
        if not a or _mismos_atributos(a, p.get("atributos") if isinstance(p.get("atributos"), dict) else None):
            continue
        try:
            db.guardar_atributos(p["id"], dict(a, derivado=_iso(_ahora())))
            n += 1
        except Exception as e:
            print(f"métricas: no pude guardar los atributos de {p['id']}: {type(e).__name__}: {str(e)[:120]}")
    return n


def _publicadas_de_verdad(desde_iso, periodo=None):
    """Las piezas que salieron de verdad: grupo «publicada», modo real (YouTube también privado), sin los usuarios excluidos; con `periodo`,
    solo las de ese período (fecha efectiva)."""
    excluidos = usuarios_excluidos()
    desde = _fecha(desde_iso)
    out = []
    for p in db.publicaciones_para_metricas(desde_iso):
        modos = ("real", "privado") if p.get("canal") == "youtube" else ("real",)
        if grupo_de(p.get("estado")) != "publicada" or (p.get("modo") or "real") not in modos or p.get("usuario") in excluidos:
            continue
        d = _fecha(fecha_efectiva(p))
        if (desde and d and d < desde) or (periodo and not _en_periodo(fecha_efectiva(p), periodo)):
            continue
        out.append(p)
    return out


def _atributos_al_capturar(ahora):
    """(15/12) En cada captura, los atributos de todo lo publicado de verdad en los últimos DIAS_PIEZAS días (no solo de las piezas que se
    van a leer: una historia de hace dos días ya no se lee pero sí tiene atributos). Nunca lanza."""
    try:
        return actualizar_atributos(_publicadas_de_verdad(_iso(ahora - dt.timedelta(days=DIAS_PIEZAS))))
    except Exception as e:
        print(f"métricas: no pude derivar los atributos: {type(e).__name__}: {str(e)[:120]}")
        return 0


def pasada_atributos(desde_iso=DESDE_ATRIBUTOS):
    """La pasada única (y repetible): deriva los atributos de todo lo publicado de verdad desde `desde_iso`. Devuelve (piezas, guardadas)."""
    pubs = _publicadas_de_verdad(desde_iso)
    return len(pubs), actualizar_atributos(pubs)


def _visitas_por_utm():
    """(15/12) {id de pieza: vistas del sitio que llegaron por enlaces con utm_content = ese id}, de la última captura del sitio
    (crudo.utm_content, ver metricas_wordpress.insights_utm). Vacío si no hay captura o el sitio no lo dio."""
    try:
        f = db.ultimas_metricas("canal", refs=["sitio"], fuente="api").get(("sitio", "api")) or {}
        u = ((f.get("datos") or {}).get("crudo") or {}).get("utm_content")
        return {str(k): int(v) for k, v in u.items() if _es_numero(v)} if isinstance(u, dict) else {}
    except Exception:
        return {}


def tabla_piezas(periodo):
    """(15/12, Beto) GET /piezas: una fila por pieza publicada de verdad en el período, con sus atributos (los guardados; si una no los tiene,
    se derivan al vuelo), sus números, la tasa de cabecera y las visitas al sitio que llegaron por su utm_content. Ordenadas por fecha, la
    más nueva primero; la web las reordena por la columna que se toque."""
    pubs = _publicadas_de_verdad(periodo["desde"], periodo)
    mets = metricas_de_piezas([p["id"] for p in pubs])
    sin = [p for p in pubs if not isinstance(p.get("atributos"), dict)]
    derivados = derivar_atributos(sin) if sin else {}
    visitas = _visitas_por_utm()
    filas = []
    for p in pubs:
        pid = str(p["id"])
        a = p["atributos"] if isinstance(p.get("atributos"), dict) else derivados.get(pid) or {}
        m = mets.get(pid)
        filas.append({"id": pid, "titulo": p.get("titulo") or "", "canal": p.get("canal"), "canal_texto": _canal_texto(p.get("canal")),
                      "fecha": fecha_efectiva(p), "ver_url": _ver_url(p), "atributos": {k: a.get(k) for k in _CLAVES_ATRIBUTOS},
                      "metricas": m, "tasa_cabecera": (m or {}).get("tasa_cabecera"), "visitas_sitio": visitas.get(pid)})
    filas.sort(key=lambda f: f["fecha"] or "", reverse=True)
    return {"periodo": periodo, "piezas": filas, "tasa_promedio": _promedio([f["tasa_cabecera"] for f in filas])}


def _periodo_defecto():
    return {"tipo": "dias", "dias": DIAS_CUENTA, "desde": _iso(_ahora() - dt.timedelta(days=DIAS_CUENTA)), "hasta": None, "texto": f"últimos {DIAS_CUENTA} días"}


def _piezas_por_tipo_seguro(periodo):
    """La tablita es un extra de la tarjeta: si la base falla, la tarjeta sale igual sin ella."""
    try:
        return piezas_por_tipo(periodo)
    except Exception:
        return {}


def canales_estado(cfg, periodo=None):
    """La respuesta de GET /canales: los seis canales siempre, en orden, con la última captura por API y la última carga a mano.
    (14/12) `periodo` (api.admin_rutas.periodo) es el de la tablita de piezas por tipo; sin él, los últimos DIAS_CUENTA días."""
    periodo = periodo or _periodo_defecto()
    api = db.ultimas_metricas("canal", refs=list(CLAVES_CANAL), fuente="api")
    man = db.ultimas_metricas("canal", refs=list(CLAVES_CANAL), fuente="manual")
    modo = lambda c: cfg.modo(c)
    piezas = _piezas_por_canal_seguro()
    tipos = _piezas_por_tipo_seguro(periodo)
    out, actualizado = [], None
    for clave in CLAVES_CANAL:
        fa, fm = api.get((clave, "api")), man.get((clave, "manual"))
        conectado, conectar_url = False, None
        if clave in ("instagram", "facebook", "youtube"):
            if clave == "youtube":
                estado, nota = _estado_api_youtube(cfg.configurado.get(clave, False), fa)
            else:
                estado, nota = _estado_api_meta(clave, cfg.configurado.get(clave, False), fa)
            texto, icono, mod = _canal_texto(clave), ("pelicula" if clave == "youtube" else clave), modo(clave)
            configurado = bool(cfg.configurado.get(clave))
        else:
            if clave == "sitio":
                estado, nota, conectado, conectar_url = _estado_api_sitio(cfg, fa)
            elif clave == "mail":
                (estado, nota), conectado, conectar_url = _estado_api_mail(os.environ, fa), False, None
            elif clave == "google_ads":            # (16/12) la cuenta de Ad Grants: credenciales por variables de entorno, como el mail
                (estado, nota), conectado, conectar_url = _estado_api_google_ads(os.environ, fa), False, None
            else:
                (estado, nota), conectado, conectar_url = _NOTAS[clave], False, None
            texto = {"sitio": "Sitio web", "mail": "Mail (Newsletter y Frase del día)", "google_ads": "Google Ads"}.get(clave) or _canal_texto(clave)
            icono = {"mail": "sobre", "sitio": "casa", "whatsapp": "celular", "google_ads": "megafono"}[clave]
            mod = modo("wordpress" if clave == "sitio" else clave)
            if clave == "google_ads":
                import metricas_google_ads as mg
                mod, configurado = "lectura", mg.hay_credenciales(os.environ)         # no publica: solo se lee
            else:
                configurado = bool(cfg.configurado.get("wordpress" if clave == "sitio" else clave))
        url, url_texto = _enlace(clave, cfg)
        if fa and fa.get("capturado") and (actualizado is None or fa["capturado"] > actualizado):
            actualizado = fa["capturado"]
        out.append({"clave": clave, "texto": texto, "icono": icono, "modo": mod, "configurado": configurado, "api": estado,
                    "nota_api": nota, "enlace": url, "enlace_texto": url_texto, "conectado": conectado, "conectar_url": conectar_url, "ultima": _fila_publica(fa),
                    "manual": _fila_publica(fm, con_nota=True), "anterior": _anterior(clave, fa) if fa else None,
                    # (15/12, Beto) cabecera_por_100_alcance: guardados + compartidos por 100 de alcance, promedio de las piezas de 28 días (Instagram y Facebook)
                    "tasas": dict(_tasas(clave, fa) if fa else {}, **({"cabecera_por_100_alcance": piezas.get(clave, {}).get("tasa_cabecera")}
                                                                      if clave in ("instagram", "facebook") else {})),
                    "ultimas_piezas": piezas.get(clave, {}).get("ultimas_piezas", []), "mejor_pieza": piezas.get(clave, {}).get("mejor_pieza"),
                    "piezas_por_tipo": tipos.get(clave, [])})
    return {"actualizado": actualizado, "periodo": periodo, "canales": out}


# ---------------- carga a mano ----------------
def validar_manual(ambito, ref, canal, desde, hasta, datos):
    """Valida el PUT /manual. Devuelve (canal, datos_limpios) o levanta ValueError con el texto para la persona."""
    if ambito not in ("canal", "pieza"):
        raise ValueError("El ámbito tiene que ser «canal» o «pieza».")
    if not (ref or "").strip():
        raise ValueError("Falta decir a qué canal o pieza corresponden los números.")
    if ambito == "canal" and ref not in CLAVES_CANAL:
        raise ValueError(f"Canal desconocido: {ref}. Los posibles son {', '.join(CLAVES_CANAL)}.")
    if not isinstance(datos, dict) or not datos:
        raise ValueError("Cargá al menos un número.")
    limpios = {}
    for k, v in datos.items():
        if k not in CLAVES_NORMALIZADAS:
            raise ValueError(f"«{k}» no es un dato que se pueda anotar. Los posibles son {', '.join(CLAVES_NORMALIZADAS)}.")
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:
            raise ValueError(f"«{k}» tiene que ser un número entero, 0 o más.")
        limpios[k] = v
    for etiqueta, f in (("desde", desde), ("hasta", hasta)):
        if f is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(f)):
            raise ValueError(f"La fecha «{etiqueta}» tiene que ser AAAA-MM-DD.")
    if desde and hasta and str(desde) > str(hasta):
        raise ValueError("La fecha «desde» no puede ser posterior a «hasta».")
    return (ref if ambito == "canal" else canal), limpios


def guardar_manual(usuario, ambito, ref, canal, desde, hasta, datos, nota):
    """Guarda la carga a mano (fuente 'manual') y devuelve la fila. Levanta ValueError si algo no está bien."""
    canal, limpios = validar_manual(ambito, ref, canal, desde, hasta, datos)
    if ambito == "pieza":
        pub = db.publicacion_por_id(ref)
        if not pub:
            raise ValueError("No existe esa pieza.")
        canal = pub.get("canal")
    fila = {"ambito": ambito, "ref": ref, "canal": canal, "fuente": "manual", "periodo_desde": desde or None, "periodo_hasta": hasta or None,
            "datos": limpios, "nota": (nota or "").strip() or None, "por": usuario}
    return db.guardar_metrica(fila)


# ---------------- captura por API ----------------
def _captura_canal(cfg, clave, por, todas, ahora, desde_pub):
    """Cuenta + piezas de un canal de Meta. Devuelve {"ok", "piezas", "error"}; nunca lanza."""
    import metricas_meta as mm
    nombre = "Instagram" if clave == "instagram" else "Facebook"
    try:
        if clave == "instagram":
            cuenta = mm.insights_cuenta_instagram(cfg, DIAS_CUENTA)
        else:
            cuenta = mm.insights_pagina_facebook(cfg, DIAS_CUENTA)
        hoy = ahora.astimezone(ZONA_AR).date()
        db.guardar_metrica({"ambito": "canal", "ref": clave, "canal": clave, "fuente": "api",
                            "periodo_desde": (hoy - dt.timedelta(days=DIAS_CUENTA)).isoformat(), "periodo_hasta": hoy.isoformat(),
                            "datos": cuenta, "por": por})
        errores = cuenta.get("errores") or []
        permiso = [e for e in errores if mm.es_error_de_permiso(e)]
        hay_numeros = bool(_numeros({"datos": cuenta}))
        if permiso:
            return {"ok": False, "piezas": 0, "error": permiso[0]}
        if errores and not hay_numeros:
            return {"ok": False, "piezas": 0, "error": errores[0]}
        # (8/11, visto en vivo) una pieza que Meta rechaza (borrada, de otra cuenta, vencida) NO frena a las demás: se guarda con su
        # error y se sigue. El permiso de verdad se detecta arriba, a nivel cuenta; acá solo se informa si ninguna pieza dio números.
        n, con_numeros, perm_pieza = 0, 0, None
        mias = [p for p in desde_pub if p.get("canal") == clave]
        # (16/12) lo que ya tiene números: una captura que vuelve vacía (historia vencida, Meta sin datos por un rato) no la pisa
        con_previos = {}
        for tanda in _chunks([str(p["id"]) for p in mias], 40):
            con_previos.update(db.ultimas_metricas("pieza", refs=tanda, fuente="api", vale=lambda f: bool(_numeros(f))))
        for p in mias:
            historia = _formato(p) == "historia"
            res = (mm.insights_pieza_instagram(cfg, id_plataforma(p), historia=historia) if clave == "instagram"
                   else mm.insights_historia_facebook(cfg, id_plataforma(p)) if historia      # (14/12) la historia de página tiene sus métricas propias
                   else mm.insights_posteo_facebook(cfg, id_plataforma(p)))
            if _numeros({"datos": res}) or (str(p["id"]), "api") not in con_previos:
                db.guardar_metrica({"ambito": "pieza", "ref": str(p["id"]), "canal": clave, "fuente": "api", "datos": res, "por": por})
            n += 1
            if _numeros({"datos": res}):
                con_numeros += 1
            elif perm_pieza is None:
                perm_pieza = next((e for e in res.get("errores") or [] if mm.es_error_de_permiso(e)), None)
        if perm_pieza and n and not con_numeros:
            return {"ok": False, "piezas": 0, "error": perm_pieza}
        return {"ok": True, "piezas": con_numeros, "error": None}
    except Exception as e:      # nunca un 500 por un error de Meta o de la base
        return {"ok": False, "piezas": 0, "error": f"No pude traer los números de {nombre}: {type(e).__name__}: {mm._limpiar(str(e), getattr(cfg, 'ig_token', ''), getattr(cfg, 'fb_token', ''))[:160]}"}


def _captura_youtube(cfg, por, ahora, desde_pub):
    """Canal + videos de YouTube (8/11). Devuelve {"ok", "piezas", "error"}; nunca lanza. Si falta el permiso de Analytics el canal y los
    videos igual se guardan con lo que dio la Data API (vistas, me gusta, comentarios) y `error` dice qué hacer."""
    import metricas_youtube as my
    secretos = my._secretos(cfg)
    try:
        cuenta = my.insights_canal_youtube(cfg, DIAS_CUENTA)
        hoy = ahora.astimezone(ZONA_AR).date()
        db.guardar_metrica({"ambito": "canal", "ref": "youtube", "canal": "youtube", "fuente": "api",
                            "periodo_desde": (hoy - dt.timedelta(days=DIAS_CUENTA)).isoformat(), "periodo_hasta": hoy.isoformat(),
                            "datos": cuenta, "por": por})
        errores = cuenta.get("errores") or []
        sin_scope = next((e for e in errores if my.es_error_de_scope(e)), None)
        if errores and not _numeros({"datos": cuenta}):
            return {"ok": False, "piezas": 0, "error": sin_scope or errores[0]}
        n, con_numeros, otro = 0, 0, None
        for p in desde_pub:
            if p.get("canal") != "youtube":
                continue
            res = my.insights_video_youtube(cfg, id_plataforma(p), analytics=not sin_scope)
            db.guardar_metrica({"ambito": "pieza", "ref": str(p["id"]), "canal": "youtube", "fuente": "api", "datos": res, "por": por})
            n += 1
            if _numeros({"datos": res}):
                con_numeros += 1
            sin_scope = sin_scope or next((e for e in res.get("errores") or [] if my.es_error_de_scope(e)), None)
            otro = otro or next((e for e in res.get("errores") or [] if not my.es_error_de_scope(e)), None)
        if sin_scope:
            return {"ok": False, "piezas": con_numeros, "error": sin_scope}
        if n and not con_numeros:
            return {"ok": False, "piezas": 0, "error": otro}
        return {"ok": True, "piezas": con_numeros, "error": None}
    except Exception as e:      # nunca un 500 por un error de Google o de la base
        return {"ok": False, "piezas": 0, "error": f"No pude traer los números de YouTube: {type(e).__name__}: {my._limpiar(str(e), secretos)[:160]}"}


def _captura_sitio(cfg, por, ahora, desde_pub):
    """El sitio (WordPress.com, 8/11): cuenta de 28 días + entradas de WordPress publicadas. Devuelve {"ok", "piezas", "error"}; nunca lanza.
    Solo necesita el token guardado (no la app): así también corre en la cola, que no tiene WPCOM_CLIENT_*."""
    import metricas_wordpress as mw
    tok = None
    try:
        tok = mw.token_guardado()
        if not tok:
            app = bool(getattr(cfg, "wpcom_client_id", "") and getattr(cfg, "wpcom_client_secret", ""))
            return {"ok": False, "piezas": 0, "error": mw.TEXTO_SIN_TOKEN if app else mw.TEXTO_SIN_APP}
        t = tok["access_token"]
        site = getattr(cfg, "wp_site", "") or tok.get("blog_id") or ""
        cuenta = mw.insights_sitio(t, site, DIAS_CUENTA)
        # (15/12) las visitas que llegaron por enlaces con utm_content = id de la pieza (Jetpack Stats, los últimos DIAS_PIEZAS días): quedan en
        # crudo.utm_content de la captura del sitio y la tabla de piezas las muestra por pieza. Si el sitio no las da, se anota y se sigue.
        utm, err_utm = mw.insights_utm(t, site, DIAS_PIEZAS)
        if utm is not None:
            cuenta.setdefault("crudo", {})["utm_content"] = utm
        elif err_utm:
            cuenta.setdefault("crudo", {})["utm_error"] = err_utm        # no va a `errores`: un UTM que falla no es «el sitio no se pudo leer»
        hoy = ahora.astimezone(ZONA_AR).date()
        db.guardar_metrica({"ambito": "canal", "ref": "sitio", "canal": "sitio", "fuente": "api",
                            "periodo_desde": (hoy - dt.timedelta(days=DIAS_CUENTA)).isoformat(), "periodo_hasta": hoy.isoformat(),
                            "datos": cuenta, "por": por})
        errores = cuenta.get("errores") or []
        conexion = next((e for e in errores if mw.es_error_de_conexion(e)), None)
        if conexion:
            return {"ok": False, "piezas": 0, "error": conexion}
        if errores and not _numeros({"datos": cuenta}):
            return {"ok": False, "piezas": 0, "error": errores[0]}
        n, con_numeros, otro = 0, 0, None
        for p in desde_pub:
            if p.get("canal") != "wordpress":
                continue
            res = mw.insights_entrada(t, site, id_plataforma(p), DIAS_PIEZAS)
            db.guardar_metrica({"ambito": "pieza", "ref": str(p["id"]), "canal": "wordpress", "fuente": "api", "datos": res, "por": por})
            n += 1
            if _numeros({"datos": res}):
                con_numeros += 1
            otro = otro or next(iter(res.get("errores") or []), None)
        if n and not con_numeros:
            return {"ok": False, "piezas": 0, "error": otro}
        return {"ok": True, "piezas": con_numeros, "error": None}
    except Exception as e:      # nunca un 500 por un error de WordPress.com o de la base
        return {"ok": False, "piezas": 0, "error": f"No pude traer los números del sitio: {type(e).__name__}: {mw._limpiar(str(e), mw._secretos(cfg, (tok or {}).get('access_token')))[:160]}"}


def _enviados_de_frase(desde_pub, ahora, res_por_pieza):
    """(12/11, Franco) Los mails de la Frase del día enviados en los últimos DIAS_CUENTA días: la suma de `enviados` de cada pieza `mail`
    real y publicada del período. Las piezas que se acaban de leer traen su número fresco (`res_por_pieza`); las que la pasada de la cola
    salteó usan su última captura por API. None si no se pudo (nunca un 0 inventado); 0 solo si en el período no hubo ninguna pieza."""
    desde = ahora - dt.timedelta(days=DIAS_CUENTA)
    piezas = [p for p in db.publicaciones_para_metricas(_iso(desde - dt.timedelta(days=1)))
              if p.get("canal") == "mail" and p.get("estado") == "publicada" and p.get("modo") == "real"
              and (d := _fecha(fecha_efectiva(p))) and desde <= d <= ahora]
    if not piezas:
        return 0
    previas = {}
    for tanda in _chunks([str(p["id"]) for p in piezas if str(p["id"]) not in res_por_pieza], 40):
        previas.update(db.ultimas_metricas("pieza", refs=tanda, fuente="api"))
    total, con_numero = 0, 0
    for p in piezas:
        pid = str(p["id"])
        datos = res_por_pieza.get(pid) or (previas.get((pid, "api")) or {}).get("datos") or {}
        n = datos.get("enviados")
        if isinstance(n, (int, float)) and not isinstance(n, bool):
            total, con_numero = total + int(n), con_numero + 1
    return total if con_numero else None


def _envios_de_frase(desde_pub, ahora):
    """(12/11, Franco) Cuántos ENVÍOS diarios de la Frase del día hubo en el período (días en que salió el mail): el número que se entiende
    («8 envíos a 2.2 mil personas»), al lado del total de correos, que hacía ruido (18.867 contra una lista de 2.223)."""
    desde = ahora - dt.timedelta(days=DIAS_CUENTA)
    return sum(1 for p in db.publicaciones_para_metricas(_iso(desde - dt.timedelta(days=1)))
               if p.get("canal") == "mail" and p.get("estado") == "publicada" and p.get("modo") == "real"
               and (d := _fecha(fecha_efectiva(p))) and desde <= d <= ahora)


def _captura_mail(por, ahora, desde_pub, fuente_env=None):
    """El mail (Perfit, 8/11, Franco): cuenta de 28 días + las piezas `mail` (Frase del día) publicadas, con el conteo de envíos de frase_envios.
    Devuelve {"ok", "piezas", "error"}; nunca lanza. Las piezas `newsletter` no se leen por pieza: se pegan a mano en Perfit y no guardan el id de campaña.
    (12/11, Franco) A `datos` de la cuenta se suman `enviados_frase` (mails de la Frase del día enviados en el período, de nuestro registro) y
    `lista_contactos` (contactos activos de la lista de la Frase del día en Perfit): la tarjeta no puede decir «0 enviados» mientras la Frase
    manda miles por día. Si alguno no se pudo traer, no está y `errores` lo dice."""
    import metricas_perfit as mp
    env = os.environ if fuente_env is None else fuente_env
    try:
        if not mp.hay_clave(env):
            return {"ok": False, "piezas": 0, "error": mp.TEXTO_SIN_CLAVE}
        cuenta = mp.insights_cuenta_mail(env, DIAS_CUENTA, ahora)
        errores = cuenta.get("errores") or []
        clave = next((e for e in errores if mp.es_error_de_clave(e)), None)
        hoy = ahora.astimezone(ZONA_AR).date()
        fila = {"ambito": "canal", "ref": "mail", "canal": "mail", "fuente": "api",
                "periodo_desde": (hoy - dt.timedelta(days=DIAS_CUENTA)).isoformat(), "periodo_hasta": hoy.isoformat(), "por": por}
        if clave:
            db.guardar_metrica(dict(fila, datos=cuenta))
            return {"ok": False, "piezas": 0, "error": clave}
        n, con_numeros, res_por_pieza = 0, 0, {}
        for p in desde_pub:
            if p.get("canal") != "mail":
                continue
            res = mp.insights_frase_mail(db, p["id"])
            db.guardar_metrica({"ambito": "pieza", "ref": str(p["id"]), "canal": "mail", "fuente": "api", "datos": res, "por": por})
            res_por_pieza[str(p["id"])] = res
            n += 1
            if _numeros({"datos": res}):
                con_numeros += 1
        try:
            enviados_frase = _enviados_de_frase(desde_pub, ahora, res_por_pieza)
        except Exception as e:
            enviados_frase = None
            errores.append(f"No pude sumar los mails de la Frase del día: {type(e).__name__}")
        if enviados_frase is not None:
            cuenta["enviados_frase"] = enviados_frase
            try:
                cuenta["envios_frase"] = _envios_de_frase(desde_pub, ahora)
            except Exception:
                pass
        contactos, err_lista = mp.contactos_lista_frase(env)
        if contactos is not None:
            cuenta["lista_contactos"] = contactos
        elif err_lista:
            errores.append(err_lista)
        cuenta["errores"] = errores
        db.guardar_metrica(dict(fila, datos=cuenta))
        if errores and not _numeros({"datos": cuenta}):
            return {"ok": False, "piezas": 0, "error": errores[0]}
        return {"ok": True, "piezas": con_numeros, "error": None}
    except Exception as e:      # nunca un 500 por un error de Perfit o de la base
        return {"ok": False, "piezas": 0, "error": f"No pude traer los números del mail: {type(e).__name__}: {mp._limpiar(str(e), env)[:160]}"}


def _captura_google_ads(por, ahora, fuente_env=None):
    """(16/12, Franco) La cuenta Google Ad Grants: una sola fila de canal (28 días + los últimos 7, por campaña y conversiones por acción; ver
    metricas_google_ads.insights_cuenta_google_ads). No hay piezas: los anuncios no salen de la app. Devuelve {"ok", "piezas", "error"}; nunca lanza.
    Sin credenciales (o sin la librería) no se guarda nada: la tarjeta dice «no_hay» y la cola no llena la tabla de errores cada hora."""
    import metricas_google_ads as mg
    env = os.environ if fuente_env is None else fuente_env
    try:
        if not mg.hay_credenciales(env):
            return {"ok": False, "piezas": 0, "error": mg.TEXTO_SIN_CREDENCIALES}
        cuenta = mg.insights_cuenta_google_ads(env, DIAS_CUENTA, ahora)
        errores = cuenta.get("errores") or []
        if any(e == mg.TEXTO_SIN_LIBRERIA for e in errores):
            return {"ok": False, "piezas": 0, "error": mg.TEXTO_SIN_LIBRERIA}
        hoy = ahora.astimezone(ZONA_AR).date()
        db.guardar_metrica({"ambito": "canal", "ref": "google_ads", "canal": "google_ads", "fuente": "api",
                            "periodo_desde": (hoy - dt.timedelta(days=DIAS_CUENTA)).isoformat(), "periodo_hasta": hoy.isoformat(),
                            "datos": cuenta, "por": por})
        conexion = next((e for e in errores if mg.es_error_de_conexion(e)), None)
        if conexion:
            return {"ok": False, "piezas": 0, "error": conexion}
        for d in mg.guardia_ctr(env, ahora):       # (22/12, Franco) campañas a prueba: si rinden por debajo del piso, se detienen solas y se avisa
            try:
                import avisos
                porque = ("rendía demasiado poco para seguir" if d["motivo"] == "piso" else
                          f"la cuenta entera bajó a {d['cuenta_ctr'] * 100:.1f} % y esta campaña era la que la arrastraba")
                avisos._mandar("Google Ads: una campaña se detuvo sola",
                               f"«{d['campana']}» juntó {d['impresiones']} impresiones y {d['clics']} clics desde el {d['desde'][8:]}/{d['desde'][5:7]} "
                               f"({d['ctr'] * 100:.1f} % de clics): {porque}. La plataforma la detuvo para cuidar el 5 % que pide Google. "
                               "No hace falta hacer nada: queda en pausa hasta que se revise.", [])
            except Exception:
                pass
        if errores and not _numeros({"datos": cuenta}):
            return {"ok": False, "piezas": 0, "error": errores[0]}
        return {"ok": True, "piezas": 0, "error": None}
    except Exception as e:      # nunca un 500 por un error de Google o de la base
        return {"ok": False, "piezas": 0, "error": f"No pude traer los números de Google Ads: {type(e).__name__}: {mg._limpiar(str(e), env)[:160]}"}


def _piezas_a_capturar(todas, ahora):
    """Las publicadas en modo real de los últimos DIAS_PIEZAS días con id de la plataforma. Sin `todas` (la pasada de la cola)
    se saltean las que ya se capturaron hace menos de 20 h, salvo las historias de Instagram (vencen a las 24 h: se piden cada hora mientras duren)."""
    desde = _iso(ahora - dt.timedelta(days=DIAS_PIEZAS))
    cand = []
    for p in db.publicaciones_para_metricas(desde):
        modos = ("real", "privado") if p.get("canal") == "youtube" else ("real",)       # YouTube sube en privado hasta la auditoría
        if p.get("estado") != "publicada" or p.get("modo") not in modos or p.get("canal") not in ("instagram", "facebook", "youtube", "wordpress", "mail"):
            continue
        d = _fecha(fecha_efectiva(p))
        if (p.get("canal") != "mail" and not id_plataforma(p)) or not d or d < ahora - dt.timedelta(days=DIAS_PIEZAS):
            continue
        if _formato(p) == "historia" and p.get("canal") == "instagram" and d < ahora - dt.timedelta(hours=26):
            continue                                            # Instagram ya borró sus métricas (14/12: las de Facebook duran meses)
        cand.append(p)
    if todas:
        return cand
    previas = {}
    for tanda in _chunks([str(p["id"]) for p in cand], 40):
        previas.update(db.ultimas_metricas("pieza", refs=tanda, fuente="api"))
    out = []
    for p in cand:
        f = previas.get((str(p["id"]), "api"))
        c = _fecha(f.get("capturado")) if f else None
        if (_formato(p) == "historia" and p.get("canal") == "instagram") or not c or c < ahora - dt.timedelta(hours=20):
            out.append(p)
    return out


def capturar(cfg, por="api", todas=True):
    """Pide a Instagram, Facebook, YouTube, WordPress.com, Perfit (mail) y Google Ads los números (cuenta de 28 días + cada pieza real publicada en los últimos 60)
    y los guarda con fuente 'api'. Devuelve {"capturado", "instagram": {ok, piezas, error}, "facebook": {…}, "youtube": {…}, "sitio": {…}, "mail": {…}, "google_ads": {…}}.
    No lanza por errores de las plataformas."""
    ahora = _ahora()
    try:
        cand = _piezas_a_capturar(todas, ahora)
    except Exception:
        cand = []
    res = {"capturado": _iso(ahora), "atributos": _atributos_al_capturar(ahora)}      # (15/12) los atributos se derivan al capturar, sin carga manual
    for clave in ("instagram", "facebook"):
        hay = bool(cfg.ig_token and cfg.ig_id) if clave == "instagram" else bool(cfg.fb_token and cfg.fb_page_id)
        res[clave] = (_captura_canal(cfg, clave, por, todas, ahora, cand) if hay else
                      {"ok": False, "piezas": 0, "error": f"Falta la conexión con {'Instagram' if clave == 'instagram' else 'Facebook'} en el servidor."})
    res["youtube"] = (_captura_youtube(cfg, por, ahora, cand) if getattr(cfg, "yt_token_json", "") else
                      {"ok": False, "piezas": 0, "error": "Falta la conexión con YouTube en el servidor."})
    res["sitio"] = _captura_sitio(cfg, por, ahora, cand)
    res["mail"] = _captura_mail(por, ahora, cand)
    res["google_ads"] = _captura_google_ads(por, ahora)          # (16/12) solo la cuenta: no hay piezas
    return res


def capturar_si_toca(cfg):
    """Lo llama procesar_cola.py: captura si pasó más de 1 hora desde la última (config metricas_ultima_captura). Nunca lanza.
    Devuelve el resultado de capturar() o None si no tocaba. Marca la hora aunque falle, para no insistir cada 15 minutos."""
    try:
        if not db.disponible():
            return None
        ahora = _ahora()
        ult = _fecha(db.obtener_config(CLAVE_ULTIMA_CAPTURA))
        if ult and ahora - ult < dt.timedelta(hours=HORAS_ENTRE_CAPTURAS):
            return None
        try:
            return capturar(cfg, por="cola", todas=False)
        finally:
            db.guardar_config(CLAVE_ULTIMA_CAPTURA, _iso(ahora), "cola")
    except Exception as e:      # (12/11) se dice en el log de la cola: antes se tragaba y nadie se enteró de que no capturaba
        print(f"métricas: no pude capturar: {type(e).__name__}: {str(e)[:160]}")
        return None


# ---------------- lo que funcionó (para el chat) ----------------
MAX_CARACTERES_MODELO = 1500        # tope del texto que ve el modelo del chat
DIAS_QUE_FUNCIONO = 90
_ALIAS_CANAL = {"newsletter": "mail", "mail": "mail", "wordpress": "sitio", "home": "sitio", "sitio": "sitio"}


def _canal_clave(c):
    c = (c or "").strip().lower()
    return _ALIAS_CANAL.get(c, c)


def _dia_ar(iso):
    d = _fecha(iso)
    if not d:
        return "?"
    a = d.astimezone(ZONA_AR)
    return f"{a.day}/{a.month}"


def _origen(fuente):
    return "desde la plataforma" if fuente == "api" else "anotado a mano"


def _clave_orden(m):
    """Mayor alcance primero; las que no tienen alcance van después, por vistas; después por interacciones."""
    for tier, k in ((2, "alcance"), (1, "vistas"), (0, "interacciones")):
        if isinstance(m.get(k), (int, float)):
            return (tier, m[k])
    return (-1, 0)


def _periodo_de_canal(f, dias_api=DIAS_CUENTA):
    if f.get("fuente") == "manual" and f.get("periodo_desde"):
        if f.get("periodo_hasta"):
            return f"{_dia_ar(f['periodo_desde'])} al {_dia_ar(f['periodo_hasta'])}"
        return f"desde el {_dia_ar(f['periodo_desde'])}"
    return f"últimos {dias_api} días"


def que_funciono(cfg, canal=None, formato=None, campana=None, dias=DIAS_QUE_FUNCIONO, tope=5):
    """(8/11, Beto) Lo que Métricas sabe de cómo rindieron las piezas publicadas, compacto y serializable, para que el chat lo use.
    Reutiliza campanas() y canales_estado(): mismas fuentes, mismas exclusiones de usuarios. «mejores» son solo piezas `publicada`
    con números (de la plataforma o anotados a mano); las de prueba o que no salieron nunca llevan alcance. Nada inventado:
    lo que falta queda en `sin_datos`. Puede levantar RuntimeError si la base falla (el que llama lo traduce)."""
    try:
        dias = max(1, min(int(dias or DIAS_QUE_FUNCIONO), 365))
    except (TypeError, ValueError):
        dias = DIAS_QUE_FUNCIONO
    desde = (_ahora() - dt.timedelta(days=dias)).strftime("%Y-%m-%dT%H:%M:%SZ")
    periodo = {"tipo": "dias", "dias": dias, "desde": desde, "hasta": None, "texto": f"últimos {dias} días"}
    ck = _canal_clave(canal) if canal else None
    data = campanas(periodo)
    buscado = " ".join((campana or "").lower().split())
    camps, todas = [], []
    for c in data["campanas"] + [data["sueltas"]]:
        if buscado and buscado not in " ".join((c.get("nombre") or "").lower().split()):
            continue
        piezas = [p for p in c["piezas"] if (not ck or _canal_clave(p["canal"]) == ck) and (not formato or p.get("formato") == formato)]
        hechas = [p for p in piezas if p["estado_grupo"] in GRUPOS_HECHAS]
        if not hechas:
            continue
        por_canal = {}
        for p in hechas:
            por_canal[p["canal_texto"]] = por_canal.get(p["canal_texto"], 0) + 1
        camps.append({"nombre": c.get("nombre"), "piezas_hechas": len(hechas), "por_canal": por_canal})
        todas += [dict(p, _campana=c.get("nombre")) for p in piezas]
    pub = [p for p in todas if p["estado_grupo"] == "publicada"]
    con = sorted([p for p in pub if p.get("metricas")], key=lambda p: _clave_orden(p["metricas"]), reverse=True)
    mejores = []
    for p in con[:max(int(tope), 0)]:
        m = p["metricas"]
        mejores.append({"titulo": p.get("titulo") or "", "canal": p["canal_texto"], "formato": p.get("formato"), "fecha": p.get("fecha"),
                        "campana": p["_campana"], "metricas": {k: m[k] for k in CLAVES_NORMALIZADAS if k in m},
                        "fuente": _origen(m.get("fuente")), "ver_url": p.get("ver_url")})
    sin = []
    if not pub:
        sin.append("No hay piezas publicadas en el período" + (" con ese filtro" if (ck or formato or campana) else ""))
    else:
        canales_con = {p["canal_texto"] for p in con}
        for nombre in sorted({p["canal_texto"] for p in pub} - canales_con):
            sin.append(f"{nombre}: ninguna pieza publicada tiene números")
        faltan = sum(1 for p in pub if not p.get("metricas") and p["canal_texto"] in canales_con)
        if faltan:
            sin.append(f"{faltan} {'pieza publicada' if faltan == 1 else 'piezas publicadas'} sin números")
    canales = []
    try:
        for c in (canales_estado(cfg)["canales"] if cfg is not None else []):
            if ck and _canal_clave(c["clave"]) != ck:
                continue
            f = c.get("ultima") or c.get("manual")
            if not f:
                sin.append(f"{c['texto']}: sin números de la cuenta")
                continue
            nums = _numeros(f)
            if not nums:
                continue
            canales.append(dict({k: nums[k] for k in ("alcance", "vistas", "interacciones", "seguidores") if k in nums}, canal=c["texto"],
                                fuente=_origen(f.get("fuente")), periodo=_periodo_de_canal(f)))
    except RuntimeError:
        raise
    except Exception:
        sin.append("Los números de las cuentas no se pudieron leer")
    return {"periodo": periodo["texto"], "desde": _dia_ar(desde), "campanas": camps, "mejores": mejores, "canales": canales, "sin_datos": sin}


def _nums_texto(m):
    return ", ".join(f"{k.replace('_', ' ')} {m[k]}" for k in CLAVES_NORMALIZADAS if k in m)


def texto_para_el_modelo(d, tope=MAX_CARACTERES_MODELO):
    """El resultado de la herramienta que_funciono, en texto compacto (≤ `tope` caracteres): cada número con su fuente y su período.
    Si no entra todo, se recorta de lo menos importante (canales, campañas, piezas del final) y se avisa."""
    cab = f"MÉTRICAS REALES (período: {d['periodo']}, desde el {d['desde']}). Usá solo estos números, con su fuente; no inventes otros."
    bloques = [("Mejores piezas publicadas:", [
                   f"- {_dia_ar(m['fecha'])} · {m['canal']}" + (f" · {m['formato']}" if m.get("formato") else "")
                   + f" · «{(m['titulo'] or 'sin título')[:60]}» (campaña {m['campana']}): {_nums_texto(m['metricas'])} [{m['fuente']}]"
                   for m in d["mejores"]]),
               ("Campañas:", [f"- {c['nombre']}: {c['piezas_hechas']} piezas ({', '.join(f'{k} {v}' for k, v in c['por_canal'].items())})"
                              for c in d["campanas"][:6]]),
               ("Cuentas:", [f"- {c['canal']}: {_nums_texto(c)} [{c['fuente']}, {c['periodo']}]" for c in d["canales"]]),
               ("Falta:", [f"- {s}" for s in d["sin_datos"]])]
    if not d["mejores"] and not d["canales"]:
        bloques = bloques[-1:]
        cab += "\nNo hay números para apoyarse: decilo y recomendá solo con la guía de canales."
    salida, pie = [cab], "(recortado)"
    for titulo, lineas in bloques:
        if not lineas:
            continue
        salida.append(titulo)
        for ln in lineas:
            if len("\n".join(salida + [ln, pie])) > tope:
                salida.append(pie)
                return "\n".join(salida)[:tope]
            salida.append(ln)
    return "\n".join(salida)[:tope]


if __name__ == "__main__":
    # (15/12) `python metricas.py --atributos [desde ISO]`: la pasada única de atributos sobre lo publicado de verdad (desde el 8/11 por defecto).
    import sys
    from procesar_cola import _cargar_config_local
    _cargar_config_local()
    if "--atributos" in sys.argv:
        desde = next((a for a in sys.argv[1:] if a != "--atributos"), DESDE_ATRIBUTOS)
        if not db.disponible():
            print("Sin Supabase no hay piezas que mirar.")
            sys.exit(1)
        total, guardadas = pasada_atributos(desde)
        print(f"atributos: {total} piezas publicadas desde {desde[:10]}, {guardadas} guardadas (las demás ya los tenían iguales)")
    else:
        print("Uso: python metricas.py --atributos [desde ISO]")

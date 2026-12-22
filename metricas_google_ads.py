"""
metricas_google_ads.py — Los números de la cuenta Google Ad Grants de la Fundación («Live Grateful», 590-193-2947), leídos por la
Google Ads API (16/12, Franco: la cuenta se puso a punto ese día y la app pasa a leerla). Contrato: web/maquetas/metricas-contrato.md.
Misma forma que metricas_perfit.py: SOLO habla con Google, no toca la base (eso lo hace metricas.py).

    insights_cuenta_google_ads(fuente_env, dias=28, ahora=None)   la cuenta: últimos `dias` días y últimos 7, por campaña y las conversiones por acción
    hay_credenciales(fuente_env)                                   ¿están las cinco variables GOOGLE_ADS_*?
    es_error_de_conexion(texto)                                    ¿el texto de `errores` es «sin credenciales» o «Google rechazó la conexión»?

Devuelve el dict NORMALIZADO del contrato (la clave está SOLO si Google dio el número: nunca un 0 inventado):

    {"impresiones", "clics", "conversiones"   (los últimos `dias` días; `conversiones` puede traer decimales: Google las reparte),
     "costo_usd"                              (cost_micros / 1.000.000; en Ad Grants siempre 0, se guarda igual),
     "ultimos_7d": {impresiones, clics, ctr, conversiones, costo_usd},
     "campanas": [{id, nombre, estado (activa | pausada | quitada | desconocido), impresiones, clics, ctr, costo_usd, conversiones, ultimos_7d}],
     "conversiones_por_accion": {nombre de la acción: conversiones}      (los últimos `dias` días),
     "ad_grants": {"ctr_7d", "ctr_28d", "cumple_5"}   Google Ad Grants exige CTR ≥ 5 % mensual: `cumple_5` es ctr_28d ≥ 0,05 (null si no hay CTR),
     "credito_mes": {"usado_usd", "tope_usd", "clics", "dia", "dias_mes", "proyeccion_usd"}   (16/12, Franco) cuánto del crédito mensual de Ad Grants
                    (TOPE_AD_GRANTS_USD, no se acumula) se gastó en el mes calendario en curso (zona de Buenos Aires); la proyección es usado / día * días del mes,
     "meses": [{"mes": "2026-06", "costo_usd", "clics", "impresiones"}]   (16/12, Franco) los 6 meses cerrados y el actual, de más viejo a más nuevo,
     "crudo": {periodo, periodo_7d, customer_id, version_api},
     "errores": [textos en castellano]}

Los CTR son fracciones con 4 decimales (0.058 = 5,8 %), calculados como clics / impresiones (lo mismo que metrics.ctr de Google).

Credenciales, todas por variables de entorno (`fuente_env`, un dict como os.environ), ninguna en el repo:
    GOOGLE_ADS_DEVELOPER_TOKEN   opcional desde el 9/9/2026 (Google los retiró; el acceso lo da el proyecto de Cloud del cliente OAuth)
    GOOGLE_ADS_CLIENT_ID         cliente OAuth «aplicación de escritorio» del proyecto de Google Cloud de la Fundación
    GOOGLE_ADS_CLIENT_SECRET
    GOOGLE_ADS_REFRESH_TOKEN     el refresh token de franco@ para ese cliente (scope https://www.googleapis.com/auth/adwords)
    GOOGLE_ADS_CUSTOMER_ID       590-193-2947 (con o sin guiones). La cuenta no cuelga de un MCC: no hay login_customer_id.
La librería oficial `google-ads` (requirements.txt) se importa recién al usarla: sin credenciales ni se carga, y si falta en el servidor
el canal lo dice en `errores` en vez de tumbar la captura. Los secretos nunca van a `crudo` ni a `errores`.

GAQL (https://developers.google.com/google-ads/api/docs/query/overview), tres consultas por período (28 y 7 días, hasta ayer) y dos más (16/12):
    cuenta       SELECT metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions FROM customer WHERE segments.date BETWEEN …
    campañas     lo mismo FROM campaign, con campaign.id, campaign.name y campaign.status (sin las quitadas)
    conversiones SELECT segments.conversion_action_name, metrics.conversions FROM customer WHERE segments.date BETWEEN … (solo el período largo)
    crédito      SELECT metrics.cost_micros, metrics.clicks, metrics.impressions FROM customer WHERE segments.date DURING THIS_MONTH
    meses        SELECT segments.month, metrics.cost_micros, metrics.clicks, metrics.impressions FROM customer WHERE segments.date BETWEEN <1.º de hace 6 meses> AND <hoy>

OJO — SIN CONFIRMAR EN VIVO (acá no hay credenciales todavía): la forma de las filas sale de la documentación de Google y de la librería.
Lo primero que conviene mirar en la primera captura real: que `campaign.status` llegue como enum con `.name` y que la cuenta devuelva una
fila aunque no haya habido impresiones.
"""
import datetime as dt

# (16/12, Franco) Google retiró los tokens de desarrollador el 9/9/2026: el nivel de acceso va atado al proyecto de Google Cloud del cliente
# OAuth (Explorer aprobado para chabot-vvaa-1). GOOGLE_ADS_DEVELOPER_TOKEN queda opcional, solo se manda si está.
VARIABLES = ("GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN", "GOOGLE_ADS_CUSTOMER_ID")
SECRETAS = ("GOOGLE_ADS_DEVELOPER_TOKEN", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN")
DIAS_CORTO = 7
# (16/12, Franco) Tope mensual del programa Ad Grants: US$ 10.000 por mes calendario (US$ 329 por día), lo regala Google y no se acumula.
# Si Google lo cambia, se cambia acá.
TOPE_AD_GRANTS_USD = 10000
MESES_ATRAS = 6                  # cuántos meses cerrados se leen además del actual
ZONA_AR = dt.timezone(dt.timedelta(hours=-3))      # America/Buenos_Aires (sin horario de verano); igual que metricas.ZONA_AR
UMBRAL_AD_GRANTS = 0.05          # CTR mensual mínimo que exige Google Ad Grants
MAX_CAMPANAS = 50                # cuántas campañas van en la captura (hoy corren 11)
URL_PANEL = "https://ads.google.com/aw/overview"

TEXTO_SIN_CREDENCIALES = "No hay conexión con Google Ads configurada en el servidor."
TEXTO_SIN_LIBRERIA = "Falta la librería google-ads en el servidor (requirements.txt): la API no puede leer Google Ads."
TEXTO_RECHAZO = "Google Ads rechazó la conexión"

ESTADO_CAMPANA = {"ENABLED": "activa", "PAUSED": "pausada", "REMOVED": "quitada"}
ESTADO_NUMERO = {2: "ENABLED", 3: "PAUSED", 4: "REMOVED"}       # CampaignStatusEnum: proto-plus a veces devuelve el número pelado (visto el 16/12 con la librería 35.2.0)


# ---------------- credenciales ----------------
def _g(fuente_env, k):
    return str((fuente_env or {}).get(k, "") or "").strip()


def hay_credenciales(fuente_env):
    return all(_g(fuente_env, k) for k in VARIABLES)


def customer_id(fuente_env):
    """«590-193-2947» → «5901932947»: la API quiere solo dígitos."""
    return "".join(ch for ch in _g(fuente_env, "GOOGLE_ADS_CUSTOMER_ID") if ch.isdigit())


def es_error_de_conexion(texto):
    t = str(texto)
    return t.startswith(TEXTO_RECHAZO) or t.startswith(TEXTO_SIN_CREDENCIALES) or t.startswith(TEXTO_SIN_LIBRERIA)


def _limpiar(texto, fuente_env):
    t = str(texto)
    for k in SECRETAS:
        s = _g(fuente_env, k)
        if s:
            t = t.replace(s, "***")
    return t


def cliente(fuente_env):
    """El GoogleAdsClient armado desde las variables de entorno. Levanta ImportError si falta la librería. OJO: load_from_dict ya renueva el
    access token (una llamada a Google): un client_id o refresh_token malos revientan acá, no en la primera consulta."""
    from google.ads.googleads.client import GoogleAdsClient
    cfg = {"client_id": _g(fuente_env, "GOOGLE_ADS_CLIENT_ID"),
           "client_secret": _g(fuente_env, "GOOGLE_ADS_CLIENT_SECRET"),
           "refresh_token": _g(fuente_env, "GOOGLE_ADS_REFRESH_TOKEN"),
           "use_proto_plus": True}
    if _g(fuente_env, "GOOGLE_ADS_DEVELOPER_TOKEN"):      # ya no hace falta (ver VARIABLES); si está, se respeta
        cfg["developer_token"] = _g(fuente_env, "GOOGLE_ADS_DEVELOPER_TOKEN")
    return GoogleAdsClient.load_from_dict(cfg)


# ---------------- helpers ----------------
def _entero(v):
    if isinstance(v, bool) or v is None:
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def _decimal(v, n=2):
    """Float con `n` decimales; entero si es entero (3.0 → 3). None si no es número."""
    if isinstance(v, bool) or v is None:
        return None
    try:
        x = round(float(v), n)
    except (TypeError, ValueError):
        return None
    return int(x) if x == int(x) else x


def _usd(micros):
    m = _entero(micros)
    return _decimal(m / 1_000_000, 2) if m is not None else None


def _ctr(clics, impresiones):
    """clics / impresiones con 4 decimales; None si falta alguno o no hubo impresiones (nunca un número inventado)."""
    if clics is None or not impresiones or impresiones < 0:
        return None
    return round(clics / impresiones, 4)


def _nombre_estado(v):
    """campaign.status llega como enum (proto-plus) con `.name`, como número pelado o como texto: se bancan los tres."""
    if isinstance(v, int) and not isinstance(v, bool) and not hasattr(v, "name"):
        return ESTADO_CAMPANA.get(ESTADO_NUMERO.get(v, ""), "desconocido")
    n = getattr(v, "name", None) or str(v or "")
    n = n.rsplit(".", 1)[-1].upper()
    if n.isdigit():
        n = ESTADO_NUMERO.get(int(n), "")
    return ESTADO_CAMPANA.get(n, "desconocido")


def _metricas_de(fila):
    """{impresiones, clics, ctr, costo_usd, conversiones} de una fila GAQL (solo las claves con número)."""
    m = getattr(fila, "metrics", None)
    imp, cl = _entero(getattr(m, "impressions", None)), _entero(getattr(m, "clicks", None))
    out = {"impresiones": imp, "clics": cl, "ctr": _ctr(cl, imp), "costo_usd": _usd(getattr(m, "cost_micros", None)),
           "conversiones": _decimal(getattr(m, "conversions", None), 1)}
    return {k: v for k, v in out.items() if v is not None}


def _texto_error(e, fuente_env):
    """El texto en castellano de un error de la librería o de Google, sin secretos. Un rechazo de credenciales o de acceso empieza con TEXTO_RECHAZO."""
    nombre = type(e).__name__
    mensajes = []
    failure = getattr(e, "failure", None)           # GoogleAdsException: failure.errors[*].message y error_code
    for err in (getattr(failure, "errors", None) or []):
        msg = " ".join(str(getattr(err, "message", "") or "").split())
        cod = str(getattr(err, "error_code", "") or "").strip()
        mensajes.append(f"{msg} [{cod}]" if cod else msg)
    detalle = "; ".join(m for m in mensajes if m) or " ".join(str(e).split())
    detalle = _limpiar(detalle, fuente_env)[:240]
    bajo = (nombre + " " + detalle).lower()
    if "refresherror" in bajo or "invalid_grant" in bajo or "invalid_client" in bajo or "unauthenticated" in bajo:
        return f"{TEXTO_RECHAZO}: hay que revisar GOOGLE_ADS_CLIENT_ID, GOOGLE_ADS_CLIENT_SECRET y GOOGLE_ADS_REFRESH_TOKEN ({detalle})."
    if "developer_token" in bajo or "developer token" in bajo:
        return f"{TEXTO_RECHAZO}: el token de desarrollador no sirve o no está aprobado ({detalle})."
    if "permission_denied" in bajo or "user_permission_denied" in bajo or "customer_not_found" in bajo or "not_ads_user" in bajo:
        return f"{TEXTO_RECHAZO}: la cuenta que autorizó no tiene acceso a la cuenta de Ads ({detalle})."
    if "quota" in bajo or "resource_exhausted" in bajo:
        return "Google agotó la cuota diaria de lecturas de Google Ads: se reinicia solo al día siguiente."
    return f"Google Ads no respondió bien: {nombre}: {detalle}"


def _version_api(cli):
    """La versión de la API que usa el cliente (la de la librería si no se pidió otra: v26 con google-ads 35.2.0)."""
    v = getattr(cli, "version", None)
    if v:
        return str(v)
    try:
        from google.ads.googleads import client as _c
        return str(getattr(_c, "_DEFAULT_VERSION", None) or "la de la librería")
    except Exception:
        return "la de la librería"


def _consultar(cli, cid, gaql):
    """Las filas de una consulta GAQL (lista). GoogleAdsService.search pagina solo."""
    return list(cli.get_service("GoogleAdsService").search(customer_id=cid, query=gaql))


def _periodo(ahora, dias):
    """(desde, hasta) en fechas: los `dias` días que terminan AYER (UTC); el día de hoy en Google siempre viene incompleto."""
    hasta = (ahora or dt.datetime.now(dt.timezone.utc)).date() - dt.timedelta(days=1)
    return hasta - dt.timedelta(days=int(dias) - 1), hasta


def _entre(d, h):
    return f"segments.date BETWEEN '{d.isoformat()}' AND '{h.isoformat()}'"


GAQL_CUENTA = "SELECT metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions FROM customer WHERE {entre}"
GAQL_CAMPANAS = ("SELECT campaign.id, campaign.name, campaign.status, metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions "
                 "FROM campaign WHERE {entre} AND campaign.status != 'REMOVED' ORDER BY metrics.impressions DESC LIMIT {limite}")
GAQL_CREDITO = "SELECT metrics.cost_micros, metrics.clicks, metrics.impressions FROM customer WHERE segments.date DURING THIS_MONTH"
GAQL_MESES = "SELECT segments.month, metrics.cost_micros, metrics.clicks, metrics.impressions FROM customer WHERE {entre}"
GAQL_CONVERSIONES = ("SELECT segments.conversion_action_name, metrics.conversions FROM customer "
                     "WHERE {entre} AND metrics.conversions > 0 ORDER BY metrics.conversions DESC")

def _hoy_ar(ahora):
    return (ahora or dt.datetime.now(dt.timezone.utc)).astimezone(ZONA_AR).date()


def _primero_de_hace(hoy, meses):
    """El día 1 del mes que está `meses` meses antes del de `hoy`."""
    n = hoy.year * 12 + hoy.month - 1 - int(meses)
    return dt.date(n // 12, n % 12 + 1, 1)


def _credito_del_mes(filas, hoy):
    """(16/12, Franco) {usado_usd, tope_usd, clics, dia, dias_mes, proyeccion_usd} del mes en curso. Con DURING THIS_MONTH Google devuelve una fila
    (o ninguna si no hubo nada): se suman por si vinieran partidas. El día y los días del mes son los de Buenos Aires."""
    micros = clics = 0
    for f in filas:
        m = getattr(f, "metrics", None)
        micros += _entero(getattr(m, "cost_micros", None)) or 0
        clics += _entero(getattr(m, "clicks", None)) or 0
    usado = round(micros / 1_000_000, 2)
    dias_mes = (_primero_de_hace(hoy, -1) - dt.timedelta(days=1)).day
    out = {"usado_usd": usado, "tope_usd": TOPE_AD_GRANTS_USD, "clics": clics, "dia": hoy.day, "dias_mes": dias_mes}
    if hoy.day > 0:
        out["proyeccion_usd"] = round(usado / hoy.day * dias_mes)
    return out


def _meses(filas):
    """(16/12, Franco) [{mes: «2026-06», costo_usd, clics, impresiones}] de más viejo a más nuevo; segments.month llega como «2026-06-01»."""
    por = {}
    for f in filas:
        mes = str(getattr(getattr(f, "segments", None), "month", "") or "")[:7]
        if len(mes) != 7:
            continue
        m = getattr(f, "metrics", None)
        x = por.setdefault(mes, {"mes": mes, "micros": 0, "clics": 0, "impresiones": 0})
        x["micros"] += _entero(getattr(m, "cost_micros", None)) or 0
        x["clics"] += _entero(getattr(m, "clicks", None)) or 0
        x["impresiones"] += _entero(getattr(m, "impressions", None)) or 0
    return [{"mes": k, "costo_usd": round(v["micros"] / 1_000_000), "clics": v["clics"], "impresiones": v["impresiones"]} for k, v in sorted(por.items())]


# ---------------- la cuenta ----------------
def insights_cuenta_google_ads(fuente_env, dias=28, ahora=None):
    """La cuenta de Ad Grants: los últimos `dias` días (los números normalizados) y los últimos 7 (`ultimos_7d`), por campaña y las
    conversiones por acción, más `ad_grants` con los dos CTR y si cumple el 5 %. Nunca lanza: lo que falla queda en `errores`."""
    errores, crudo = [], {}
    if not hay_credenciales(fuente_env):
        return _salida({}, crudo, [TEXTO_SIN_CREDENCIALES])
    try:
        cli = cliente(fuente_env)
    except ImportError:
        return _salida({}, crudo, [TEXTO_SIN_LIBRERIA])
    except Exception as e:
        return _salida({}, crudo, [_texto_error(e, fuente_env)])
    cid = customer_id(fuente_env)
    d28, h = _periodo(ahora, dias)
    d7, _ = _periodo(ahora, DIAS_CORTO)
    crudo.update(periodo={"desde": d28.isoformat(), "hasta": h.isoformat()}, periodo_7d={"desde": d7.isoformat(), "hasta": h.isoformat()},
                 customer_id=cid, version_api=_version_api(cli))
    normal, corto, campanas, por_id = {}, {}, [], {}
    for etiqueta, (d, destino) in (("largo", (d28, normal)), ("corto", (d7, corto))):
        try:
            filas = _consultar(cli, cid, GAQL_CUENTA.format(entre=_entre(d, h)))
            if filas:
                destino.update(_metricas_de(filas[0]))
            else:
                crudo[f"cuenta_{etiqueta}"] = "sin filas: Google no devolvió la cuenta para ese período"
        except Exception as e:
            errores.append(_texto_error(e, fuente_env))
            if es_error_de_conexion(errores[-1]):
                return _salida({}, crudo, errores)          # sin conexión no tiene sentido seguir preguntando
        try:
            for f in _consultar(cli, cid, GAQL_CAMPANAS.format(entre=_entre(d, h), limite=MAX_CAMPANAS)):
                c = getattr(f, "campaign", None)
                cid_c = str(getattr(c, "id", "") or "")
                if etiqueta == "largo":
                    fila = {"id": cid_c, "nombre": str(getattr(c, "name", "") or ""), "estado": _nombre_estado(getattr(c, "status", None))}
                    fila.update(_metricas_de(f))
                    campanas.append(fila)
                    por_id[cid_c] = fila
                elif cid_c in por_id:
                    por_id[cid_c]["ultimos_7d"] = _metricas_de(f)
        except Exception as e:
            errores.append(f"No pude leer las campañas ({DIAS_CORTO if etiqueta == 'corto' else dias} días): " + _texto_error(e, fuente_env))
    acciones = {}
    try:
        for f in _consultar(cli, cid, GAQL_CONVERSIONES.format(entre=_entre(d28, h))):
            nombre = str(getattr(getattr(f, "segments", None), "conversion_action_name", "") or "").strip() or "(sin nombre)"
            n = _decimal(getattr(getattr(f, "metrics", None), "conversions", None), 1)
            if n is not None:
                acciones[nombre] = _decimal(acciones.get(nombre, 0) + n, 1)
    except Exception as e:
        errores.append("No pude leer las conversiones por acción: " + _texto_error(e, fuente_env))
    hoy = _hoy_ar(ahora)
    credito, meses = None, []
    try:
        credito = _credito_del_mes(_consultar(cli, cid, GAQL_CREDITO), hoy)
    except Exception as e:
        errores.append("No pude leer el crédito del mes: " + _texto_error(e, fuente_env))
    try:
        meses = _meses(_consultar(cli, cid, GAQL_MESES.format(entre=_entre(_primero_de_hace(hoy, MESES_ATRAS), hoy))))
    except Exception as e:
        errores.append("No pude leer los meses anteriores: " + _texto_error(e, fuente_env))
    ctr_28, ctr_7 = normal.pop("ctr", None), corto.get("ctr")
    salida = {k: normal.get(k) for k in ("impresiones", "clics", "conversiones", "costo_usd")}
    extra = {"ultimos_7d": corto, "campanas": campanas, "conversiones_por_accion": acciones,
             "ad_grants": {"ctr_7d": ctr_7, "ctr_28d": ctr_28, "cumple_5": (ctr_28 >= UMBRAL_AD_GRANTS) if ctr_28 is not None else None}}
    if credito is not None:
        extra["credito_mes"] = credito
    if meses:
        extra["meses"] = meses
    return _salida(salida, crudo, errores, extra)


# ---------------- guardia de CTR (22/12, Franco) ----------------
# Campañas que se prenden a prueba y que nadie va a mirar por un tiempo (Franco está afuera del 24/12 al 18/1). Ad Grants exige 5 % de clics
# por mes EN LA CUENTA: lo que importa no es cuánto rinde la campaña sola sino si arrastra a la cuenta. Regla, una vez que la campaña juntó
# «impresiones_min» desde «desde»:
#   · si su CTR está por debajo de «piso», se detiene (no hay nada que rescatar);
#   · si el CTR de la CUENTA desde esa fecha cayó por debajo de «cuenta_min» y la campaña rinde menos que la cuenta, se detiene (es la que arrastra);
#   · si no, sigue: Argentina corre todo lo que la cuenta aguanta.
# Solo detiene (es reversible y va para el lado seguro); nunca prende ni cambia otra cosa. Avisa por Slack (ver metricas._captura_google_ads).
GUARDIA = ({"campana": "Trafico a la web AR", "desde": "2026-12-22", "impresiones_min": 300, "piso": 0.015, "cuenta_min": 0.052},)


def _pausar_campana(cli, cid, campana_id):
    from google.api_core import protobuf_helpers
    op = cli.get_type("CampaignOperation")
    op.update.resource_name = f"customers/{cid}/campaigns/{campana_id}"
    op.update.status = cli.enums.CampaignStatusEnum.PAUSED
    cli.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))
    cli.get_service("CampaignService").mutate_campaigns(customer_id=cid, operations=[op])


def guardia_ctr(fuente_env, ahora=None, reglas=GUARDIA):
    """Aplica GUARDIA. Devuelve las campañas que detuvo: [{"campana", "impresiones", "clics", "ctr", "cuenta_ctr", "motivo", "desde"}]. Nunca lanza."""
    detenidas = []
    try:
        if not reglas or not hay_credenciales(fuente_env):
            return detenidas
        hoy = _hoy_ar(ahora or dt.datetime.now(dt.timezone.utc))
        vigentes = [r for r in reglas if dt.date.fromisoformat(r["desde"]) <= hoy]
        if not vigentes:
            return detenidas
        cli, cid = cliente(fuente_env), customer_id(fuente_env)
        for r in vigentes:
            nombre, entre = r["campana"].replace("'", ""), f"segments.date BETWEEN '{r['desde']}' AND '{hoy.isoformat()}'"
            filas = _consultar(cli, cid, "SELECT campaign.id, campaign.name, campaign.status, metrics.impressions, metrics.clicks FROM campaign "
                                         f"WHERE campaign.name = '{nombre}' AND {entre}")
            for f in filas:
                if getattr(f.campaign, "name", None) != r["campana"] or _nombre_estado(f.campaign.status) != ESTADO_CAMPANA["ENABLED"]:
                    continue
                imp, clics = _entero(f.metrics.impressions) or 0, _entero(f.metrics.clicks) or 0
                if imp < r["impresiones_min"]:
                    continue
                ctr, cuenta_ctr, motivo = clics / imp, None, None
                if ctr < r["piso"]:
                    motivo = "piso"
                else:
                    cu = _consultar(cli, cid, f"SELECT metrics.impressions, metrics.clicks FROM customer WHERE {entre}")
                    ci, cc = sum(_entero(x.metrics.impressions) or 0 for x in cu), sum(_entero(x.metrics.clicks) or 0 for x in cu)
                    cuenta_ctr = cc / ci if ci else None
                    if cuenta_ctr is not None and cuenta_ctr < r["cuenta_min"] and ctr < cuenta_ctr:
                        motivo = "cuenta"
                if not motivo:
                    continue
                _pausar_campana(cli, cid, f.campaign.id)
                detenidas.append({"campana": r["campana"], "impresiones": imp, "clics": clics, "ctr": round(ctr, 4),
                                  "cuenta_ctr": round(cuenta_ctr, 4) if cuenta_ctr is not None else None, "motivo": motivo, "desde": r["desde"]})
    except Exception:      # la guardia nunca rompe la captura: si Google no responde, se vuelve a intentar en la próxima hora
        pass
    return detenidas


def _salida(normal, crudo, errores, extra=None):
    out = {k: v for k, v in normal.items() if v is not None}
    out.update(extra or {})
    out["crudo"] = crudo
    out["errores"] = errores
    return out


if __name__ == "__main__":
    # (16/12) `python metricas_google_ads.py`: una lectura de prueba con las variables del entorno local (clave.env o secrets.toml), sin guardar nada.
    import json, os
    from procesar_cola import _cargar_config_local
    _cargar_config_local()
    r = insights_cuenta_google_ads(os.environ)
    print(json.dumps(r, ensure_ascii=False, indent=1, default=str))

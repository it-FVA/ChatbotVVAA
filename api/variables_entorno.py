"""(3/11) Lista ÚNICA de las variables de entorno del proyecto. De acá salen:
  - el bloque `envVars` de render.yaml (la API),
  - el bloque `env` de .github/workflows/cola.yml (la cola),
  - el chequeo «variables» de /salud/servicios (cuáles faltan en el entorno de la API).
Para agregar una variable: una entrada en VARIABLES y `python api/generar_config.py` (regenera los dos YAML).
El Blueprint de Render NO sincroniza las variables: las que no tienen `valor` (y las que cambian) hay que cargarlas a mano
en el panel; el chequeo de Salud avisa cuáles faltan.

Campos:
  nombre    el nombre de la variable
  valor     valor NO secreto que va escrito en render.yaml (None = se carga a mano en el panel)
  secreto   True = el valor no se escribe en ningún archivo del repo
  api       True = la usa la API (render.yaml)
  cola      None = la cola no la usa | "secret" = viene de los secrets del repo en GitHub | "valor" = el mismo `valor` fijo
  requerida True = si falta en la API, /salud/servicios avisa
  generar   True = Render genera el valor (generateValue)
  nota      comentario que va arriba de la variable en los YAML
"""

SECRET = "secret"
VALOR = "valor"


def _v(nombre, valor=None, *, secreto=False, api=True, cola=None, requerida=None, generar=False, nota=""):
    if requerida is None:
        requerida = api and (secreto or valor is not None or generar)
    return {"nombre": nombre, "valor": valor, "secreto": secreto, "api": api, "cola": cola, "requerida": requerida,
            "generar": generar, "nota": nota}


VARIABLES = [
    # --- Base: IA y datos ---
    _v("OPENAI_API_KEY", secreto=True),
    _v("SUPABASE_URL", secreto=True, cola=SECRET),
    _v("SUPABASE_KEY", secreto=True, cola=False, nota="(5/11) Solo la API (Render). La cola y recortar-pendientes usan la clave acotada del rol cola."),
    _v("SUPABASE_KEY_COLA", secreto=True, api=False, cola=SECRET,
       nota="(3/11) Clave acotada de la cola (rol de Postgres «cola»: api/migraciones/manual_cola_rol.sql). db/_cliente.py la usa en vez de SUPABASE_KEY. (5/11) Cargada en GitHub y verificada: la cola corre con ella."),
    _v("ASISTENTE_MODELO", "gpt-5.6-sol", nota="(21/10) Configuración NO secreta, administrada desde acá."),
    _v("VECTORES", "supabase", cola=False, requerida=False, nota="(5/11) local = embeddings .npy en memoria; supabase = pgvector (match_fragmentos_varios). En Render va supabase desde el 5/11 (decisión de Franco, opción A de la revisión)."),
    _v("BUSQUEDA_HIBRIDA", "1"),
    _v("LIMPIEZA_EXTRA", "1"),
    _v("RERANK_CANDIDATOS", "50"),
    _v("RERANK_CHARS", "400"),
    _v("RERANK_MODO", "fusion"),
    _v("EXPANSION_CONSULTA", "0"),
    _v("CONCEPTOS_URL", "https://docs.google.com/spreadsheets/d/e/2PACX-1vSxLDWgltMTAH6-Nu8rVB0e0QM6PgwvemkKEN78rOq7Bk0qyL-895nQ9zjzrPhvF9JNHy082O4DtN8X/pub?gid=528104219&single=true&output=csv"),
    _v("DISTINCIONES_URL", "https://docs.google.com/spreadsheets/d/e/2PACX-1vSxLDWgltMTAH6-Nu8rVB0e0QM6PgwvemkKEN78rOq7Bk0qyL-895nQ9zjzrPhvF9JNHy082O4DtN8X/pub?gid=222457179&single=true&output=csv"),
    _v("DATOS_FIJOS_URL", "https://docs.google.com/spreadsheets/d/1wEqeXh0bl46GrXxTmDOWZF2UR-HAThkVpJSsL59aJ6Y/export?format=csv&gid=1440840633", requerida=False,
       nota="(22/12) Planilla «Datos fijos de la Fundación (chatbot)», pestaña Datos, leída como CSV (compartida para leer con el link). El chat la suma a la consigna y la relee cada 10 minutos; si falla, usa datos_fijos.md del repo. No hace falta cargarla en el panel: api/config.py usa este valor si falta."),
    # --- Sesión, web y accesos ---
    _v("COOKIE_SEGURA", "1"),
    _v("COOKIE_SAMESITE", "none"),
    _v("CORS_ORIGENES", "https://chatbot-vvaa.vercel.app"),
    _v("WEB_URL", "https://chatbot-vvaa.vercel.app", cola=VALOR),
    _v("SESION_SECRETO", generar=True),
    _v("API_URL_PUBLICA", "https://fva-api.onrender.com", requerida=False, nota="(8/11, Franco) Dirección pública de esta API. La usa el «Conectar con WordPress.com» de Métricas para armar la redirect URL (<esto>/admin/metricas/wordpress/callback), que tiene que ser idéntica a la registrada en developer.wordpress.com/apps. Sin ella se usa la del pedido."),
    _v("GOOGLE_CLIENT_ID", "975482475680-o1clpt1idim34dormtuecg58knnga3ol.apps.googleusercontent.com"),
    _v("DOMINIO_FVA", "viviragradecidos.org"),
    # --- Salud ---
    _v("SALUD_TOKEN", secreto=True, requerida=False, nota="Token para consultar /salud/servicios desde un monitor externo sin sesión (?token= o X-Salud-Token)."),
    _v("MEMORIA_LIMITE_MB", "512", nota="Límite de memoria del plan (MB), para la fila «memoria» de /salud/servicios (aviso al 80 %, error al 95 %)."),
    _v("META_IG_TOKEN_VENCE", "2026-11-22", nota="(22/10, salud) Vencimiento de la semilla META_IG_TOKEN; desde el 5/11 el token se renueva solo y el vencimiento vigente queda en config.meta_ig_token."),
    # --- Canales: modo de cada uno (apagado | simulado | borrador | real; YouTube: privado) ---
    _v("PUBLICAR_WORDPRESS", "real", cola=SECRET, nota="(2/11, Franco) real: el aprobador publica la entrada de verdad desde la plataforma (o la programa)."),
    _v("PUBLICAR_WHATSAPP", "simulado", cola=VALOR, nota="(2/11) prototipo: apagado | simulado (no hay modo real todavía)."),
    _v("PUBLICAR_HOME", "real", cola=VALOR, nota="(2/11) la frase del día en la home del sitio (canal «home»): borrador | real."),
    _v("PUBLICAR_INSTAGRAM", "real", cola=SECRET),
    _v("PUBLICAR_FACEBOOK", "real", cola=SECRET),
    _v("PUBLICAR_YOUTUBE", "privado", cola=SECRET),
    _v("PUBLICAR_MAIL", "simulado", cola=SECRET, nota="(26/10) Frase del día por mail con Perfit (perfit.py): apagado | simulado | real."),
    # --- WordPress ---
    _v("WP_SITE", "viviragradecidos.org", cola=SECRET),
    _v("WP_USER", "adminviviragradecidos", cola=SECRET),
    _v("WP_APP_PASSWORD", secreto=True, cola=SECRET),
    _v("WPCOM_CLIENT_ID", requerida=False, valor=None, nota="(8/11, Franco) Estadísticas del sitio en Métricas: app registrada por Franco en developer.wordpress.com/apps (tipo Web). Redirect URL = <API>/admin/metricas/wordpress/callback (https://fva-api.onrender.com/admin/metricas/wordpress/callback). Es el «Client ID»: no es secreto, pero se carga a mano."),
    _v("WPCOM_CLIENT_SECRET", secreto=True, requerida=False, nota="(8/11, Franco) El «Client Secret» de esa misma app de WordPress.com. Con las dos variables aparece el botón «Conectar con WordPress.com» en Métricas."),
    # --- Meta, YouTube, Drive ---
    _v("META_IG_USER_ID", "17841406237571284", cola=SECRET),
    _v("META_FB_PAGE_ID", "267335090073960", cola=SECRET),
    _v("META_IG_TOKEN", secreto=True, cola=SECRET),
    _v("META_FB_PAGE_TOKEN", secreto=True, cola=SECRET),
    _v("YOUTUBE_TOKEN_JSON", secreto=True, cola=SECRET),
    _v("DRIVE_TOKEN_JSON", secreto=True, cola=SECRET, nota="(5/11) La cola también lee Drive: sincroniza el banco de imágenes (banco.py)."),
    # --- Perfit (mail de la frase) ---
    _v("PERFIT_API_KEY", secreto=True, cola=SECRET),
    _v("PERFIT_CUENTA", "viviragradecido", cola=VALOR, nota="Nombre de la cuenta en Perfit (no es secreto; verificado el 26/10)."),
    _v("PERFIT_TRIGGER_URL", secreto=True, cola=SECRET),
    _v("PERFIT_LISTA_FRASE", secreto=True, cola=SECRET),
    # --- Google Ads (16/12, Franco): la cuenta Google Ad Grants «Live Grateful» 590-193-2947 leída por la Google Ads API en Métricas (metricas_google_ads.py). Las cinco, o el canal figura «no conectado»; ninguna se escribe en el repo ---
    _v("GOOGLE_ADS_DEVELOPER_TOKEN", secreto=True, requerida=False, cola=SECRET, nota="(16/12) Token de desarrollador del Centro de API de Google Ads (acceso básico alcanza para leer una cuenta propia)."),
    _v("GOOGLE_ADS_CLIENT_ID", requerida=False, cola=SECRET, nota="(16/12) Cliente OAuth «aplicación de escritorio» del proyecto de Google Cloud de la Fundación. No es secreto, pero se carga a mano."),
    _v("GOOGLE_ADS_CLIENT_SECRET", secreto=True, requerida=False, cola=SECRET),
    _v("GOOGLE_ADS_REFRESH_TOKEN", secreto=True, requerida=False, cola=SECRET, nota="(16/12) Refresh token de franco@ para ese cliente (scope https://www.googleapis.com/auth/adwords)."),
    _v("GOOGLE_ADS_CUSTOMER_ID", requerida=False, cola=SECRET, nota="(16/12) 590-193-2947 (con o sin guiones). La cuenta no cuelga de un MCC. Se carga a mano para que el canal se prenda solo cuando estén las cinco."),
    # --- Avisos al equipo (avisos.py): opcionales, alcanza con Slack o con SMTP ---
    _v("SLACK_WEBHOOK_URL", secreto=True, cola=SECRET, requerida=False, nota="(2/11) Avisos al equipo: Incoming Webhook del canal (desde el 1/12, #app-vvaa-alertas), y/o las SMTP_* (Google Workspace: smtp.gmail.com + contraseña de aplicación). (22/12) También la cola: sin ella no salían los avisos de pieza publicada o fallida ni los diarios."),
    _v("SMTP_HOST", requerida=False),
    _v("SMTP_PORT", requerida=False),
    _v("SMTP_USER", requerida=False),
    _v("SMTP_PASS", secreto=True, requerida=False),
    _v("AVISOS_DESDE", requerida=False),
]


def de_api():
    return [v for v in VARIABLES if v["api"]]


def de_cola():
    return [v for v in VARIABLES if v["cola"]]


def requeridas():
    return [v["nombre"] for v in VARIABLES if v["api"] and v["requerida"]]


def faltantes(entorno):
    """Nombres de las variables requeridas de la API que no están (o están vacías) en `entorno` (dict, p. ej. os.environ)."""
    return [n for n in requeridas() if not str(entorno.get(n, "") or "").strip()]

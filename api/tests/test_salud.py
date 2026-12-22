"""Pruebas de api/salud.py sin red: _get (HTTP), la llamada a OpenAI y db.* se reemplazan con mocks."""
import os, json, time, datetime as dt

import pytest

import db
import api.salud as salud
from api import variables_entorno, generar_config

AHORA = dt.datetime.now(dt.timezone.utc)


def _iso(d):
    return d.isoformat(timespec="seconds")


def _respuestas(mapa):
    """Un _get falso: busca la primera clave contenida en la URL; devuelve (estado, cuerpo, ms)."""
    llamadas = []

    def _get(url, headers=None, timeout=8, method="GET", data=None):
        llamadas.append(url)
        for clave, (st, cuerpo) in mapa.items():
            if clave in url:
                return st, cuerpo if isinstance(cuerpo, str) else json.dumps(cuerpo), 12
        return 0, "URLError: sin mock para " + url, 5
    _get.llamadas = llamadas
    return _get


def _corrida(hace_min, conclusion="success", status="completed"):
    return {"workflow_runs": [{"status": status, "conclusion": conclusion, "event": "schedule", "html_url": "https://github.com/x",
                               "run_started_at": _iso(AHORA - dt.timedelta(minutes=hace_min)), "updated_at": _iso(AHORA)}]}


@pytest.fixture
def mundo(monkeypatch):
    """Todo sano: Supabase, OpenAI, WordPress, Meta (IG vence en 30 días; FB sin vencimiento), Google, GitHub, web."""
    salud._CACHE.clear()
    monkeypatch.setenv("SUPABASE_URL", "https://x.supabase.co")
    monkeypatch.setenv("SUPABASE_KEY", "k")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("WP_SITE", "viviragradecidos.org")
    monkeypatch.setenv("WP_USER", "admin")
    monkeypatch.setenv("WP_APP_PASSWORD", "abcd")
    monkeypatch.setenv("META_IG_TOKEN", "IGABtoken")
    monkeypatch.setenv("META_IG_TOKEN_VENCE", (AHORA + dt.timedelta(days=30)).date().isoformat())
    monkeypatch.setenv("META_FB_PAGE_TOKEN", "FBTOKEN")
    monkeypatch.setenv("DRIVE_TOKEN_JSON", json.dumps({"client_id": "c", "client_secret": "s", "refresh_token": "r", "scopes": ["drive.readonly"]}))
    monkeypatch.setenv("YOUTUBE_TOKEN_JSON", json.dumps({"client_id": "c", "client_secret": "s", "refresh_token": "r2"}))
    for v, val in (("GOOGLE_ADS_CLIENT_ID", "c"), ("GOOGLE_ADS_CLIENT_SECRET", "s"), ("GOOGLE_ADS_REFRESH_TOKEN", "r3"), ("GOOGLE_ADS_CUSTOMER_ID", "5901932947")):
        monkeypatch.setenv(v, val)
    monkeypatch.setenv("CORS_ORIGENES", "https://chatbot-vvaa.vercel.app")
    monkeypatch.delenv("SALUD_TOKEN", raising=False)
    monkeypatch.setattr(variables_entorno, "faltantes", lambda entorno: [])      # el chequeo de variables tiene sus pruebas aparte
    vence_ig = int((AHORA + dt.timedelta(days=30)).timestamp())
    mapa = {
        "viviragradecidos.org/wp-json/wp/v2/users/me": (200, {"slug": "admin", "roles": ["administrator"]}),
        "viviragradecidos.org/wp-json/": (200, {"name": "Vivir Agradecidos"}),
        "graph.instagram.com/v27.0/me": (200, {"id": "396", "username": "vivir.agradecidos"}),
        "input_token=EAAIGTOKEN": (200, {"data": {"is_valid": True, "expires_at": vence_ig, "type": "USER", "scopes": ["instagram_basic"]}}),
        "input_token=FBTOKEN": (200, {"data": {"is_valid": True, "expires_at": 0, "type": "PAGE", "scopes": ["pages_manage_posts"]}}),
        "oauth2.googleapis.com/token": (200, {"access_token": "ya29", "scope": "drive"}),
        "workflows/cola.yml/runs": (200, _corrida(10)),
        "workflows/recortar_pendientes.yml/runs": (200, _corrida(20)),
        "chatbot-vvaa.vercel.app": (200, "<html>"),
    }
    monkeypatch.setattr(salud, "_get", _respuestas(mapa))
    monkeypatch.setattr(salud, "_openai_modelo", lambda modelo: {"id": modelo})
    historial, guardadas = [], []
    config = {"frase_activa": True, "frase_imagen": "https://foto.jpg"}
    hoy = salud._hoy_argentina()
    frases = {hoy.isoformat(): {"fecha": hoy.isoformat(), "texto": "La gratitud es la llave", "autor": "Br. David", "estado": "programada"},
              (hoy + dt.timedelta(days=1)).isoformat(): {"fecha": (hoy + dt.timedelta(days=1)).isoformat(), "texto": "Mañana", "autor": "X", "estado": "programada"}}
    monkeypatch.setattr(db, "_req", lambda method, params="", body=None, tabla="conversaciones": [])
    monkeypatch.setattr(db, "listar_pendientes", lambda vencidas=False, limite=50: [])
    monkeypatch.setattr(db, "clips_pedidos_antes", lambda iso: [])
    monkeypatch.setattr(db, "obtener_config", lambda clave, defecto=None: config.get(clave, defecto))
    monkeypatch.setattr(db, "frase_del_dia", lambda fecha: frases.get(str(fecha)))
    monkeypatch.setattr(db, "listar_salud", lambda limite=100: list(historial))
    monkeypatch.setattr(db, "guardar_salud", lambda estado, detalle: guardadas.append({"estado": estado, "detalle": detalle}) or [])
    return {"mapa": mapa, "config": config, "frases": frases, "historial": historial, "guardadas": guardadas}


def _estados(informe):
    return {c["nombre"]: c["estado"] for c in informe["chequeos"]}


def test_salud_compatible(cliente):
    d = cliente.get("/salud").json()
    for k in ("ok", "corpus_fragmentos", "corpus_cargado", "supabase", "modelo", "login_google", "google_client_id", "dominio_fva",
              "procedencia_excepciones"):
        assert k in d
    assert d["version"] and d["arranque"] and d["vectores"] == "local"


def test_servicios_solo_admin(cliente, mundo, monkeypatch):
    assert cliente.get("/salud/servicios").status_code == 401
    assert cliente.get("/salud/historial").status_code == 401
    cliente.post("/login", json={"usuario": "lizzie", "clave": "clave-lizzie"})      # no es admin
    assert cliente.get("/salud/servicios").status_code == 403
    # token de monitoreo: sin SALUD_TOKEN configurado no vale; con él, sí (query o cabecera)
    assert cliente.get("/salud/servicios?token=abc").status_code == 403
    monkeypatch.setenv("SALUD_TOKEN", "abc")
    assert cliente.get("/salud/servicios?token=otro&guardar=0").status_code == 403
    r = cliente.get("/salud/servicios?token=abc&guardar=0")
    assert r.status_code == 200 and r.json()["consultado_por"] == "monitor"
    assert cliente.get("/salud/servicios?guardar=0", headers={"X-Salud-Token": "abc"}).status_code == 200


def test_todo_sano(logueado, mundo):
    r = logueado.get("/salud/servicios")
    assert r.status_code == 200, r.text
    d = r.json()
    est = _estados(d)
    assert len(d["chequeos"]) == len(salud.CHEQUEOS)
    # el corpus no está cargado en los tests: la fila api avisa; todo lo demás ok
    assert est.pop("api") == "aviso"
    assert set(est.values()) == {"ok"}, est
    assert d["estado"] == "aviso" and d["consultado_por"] == "franco"
    ig = next(c for c in d["chequeos"] if c["nombre"] == "instagram")
    assert "@vivir.agradecidos" in ig["detalle"] and "Vence el" in ig["detalle"] and ig["vence"]
    fb = next(c for c in d["chequeos"] if c["nombre"] == "facebook")
    assert "sin vencimiento" in fb["detalle"]
    fr = next(c for c in d["chequeos"] if c["nombre"] == "frase_del_dia")
    assert "La gratitud es la llave" in fr["detalle"] and fr["hoy"]["con_foto"] is False
    mem = next(c for c in d["chequeos"] if c["nombre"] == "memoria")
    assert mem["rss_mb"] > 0 and mem["limite_mb"] == 512
    # se guardó una fila resumida en salud_historial
    assert len(mundo["guardadas"]) == 1
    g = mundo["guardadas"][0]
    assert g["estado"] == "aviso" and {c["nombre"] for c in g["detalle"]["chequeos"]} == set(est) | {"api"}


def test_meta_por_vencer_y_vencido(mundo, monkeypatch):
    """Un token de Facebook Login (EAA…) en META_IG_TOKEN va por debug_token, como el de la página."""
    monkeypatch.setenv("META_IG_TOKEN", "EAAIGTOKEN")
    salud._CACHE.clear()
    assert salud._chequear_instagram()["estado"] == "ok"
    pronto = int((AHORA + dt.timedelta(days=5)).timestamp())
    mundo["mapa"]["input_token=EAAIGTOKEN"] = (200, {"data": {"is_valid": True, "expires_at": pronto, "type": "USER", "scopes": []}})
    salud._CACHE.clear()
    r = salud._chequear_instagram()
    assert r["estado"] == "aviso" and "Vence en" in r["que_hacer"]
    mundo["mapa"]["input_token=EAAIGTOKEN"] = (200, {"data": {"is_valid": False}})
    salud._CACHE.clear()
    assert salud._chequear_instagram()["estado"] == "error"
    mundo["mapa"]["input_token=EAAIGTOKEN"] = (400, {"error": {"message": "Invalid OAuth access token."}})
    salud._CACHE.clear()
    r = salud._chequear_instagram()
    assert r["estado"] == "error" and "Invalid OAuth" in r["detalle"]
    monkeypatch.delenv("META_IG_TOKEN")
    assert salud._chequear_instagram()["estado"] == "aviso"


def test_instagram_login(mundo, monkeypatch):
    """Token IG… (Instagram Login, el de producción): /me para la validez, META_IG_TOKEN_VENCE para el vencimiento."""
    salud._CACHE.clear()
    assert salud._chequear_instagram()["estado"] == "ok"
    monkeypatch.setenv("META_IG_TOKEN_VENCE", (AHORA + dt.timedelta(days=10)).date().isoformat())
    salud._CACHE.clear()
    r = salud._chequear_instagram()
    assert r["estado"] == "aviso" and "Vence en" in r["que_hacer"]
    monkeypatch.setenv("META_IG_TOKEN_VENCE", (AHORA + dt.timedelta(days=3)).date().isoformat())     # (5/11) menos de 7 días: rojo
    salud._CACHE.clear()
    assert salud._chequear_instagram()["estado"] == "error"
    monkeypatch.setenv("META_IG_TOKEN_VENCE", "2026-01-01")
    salud._CACHE.clear()
    assert salud._chequear_instagram()["estado"] == "error"
    monkeypatch.delenv("META_IG_TOKEN_VENCE")
    salud._CACHE.clear()
    r = salud._chequear_instagram()
    assert r["estado"] == "error" and "renovar-token" in r["que_hacer"]     # (5/11) sin vencimiento conocido: rojo
    mundo["mapa"]["graph.instagram.com/v27.0/me"] = (400, {"error": {"message": "Invalid OAuth access token - Cannot parse access token", "type": "OAuthException"}})
    salud._CACHE.clear()
    r = salud._chequear_instagram()
    assert r["estado"] == "error" and "Cannot parse" in r["detalle"]


def test_cache_openai_y_meta(mundo):
    salud._CACHE.clear()
    a = salud._chequear_openai()
    b = salud._chequear_openai()
    assert a["estado"] == "ok" and b.get("cacheado") is True
    salud._chequear_facebook()
    n = len(salud._get.llamadas)
    assert salud._chequear_facebook()["cacheado"] is True and len(salud._get.llamadas) == n


def test_openai_falla(mundo, monkeypatch):
    salud._CACHE.clear()

    def _rompe(modelo):
        raise RuntimeError("Error code: 401 - Incorrect API key provided")
    monkeypatch.setattr(salud, "_openai_modelo", _rompe)
    r = salud._chequear_openai()
    assert r["estado"] == "error" and "clave" in r["que_hacer"]
    monkeypatch.delenv("OPENAI_API_KEY")
    assert "Falta" in salud._chequear_openai()["detalle"]


def test_google_rechaza(mundo):
    mundo["mapa"]["oauth2.googleapis.com/token"] = (400, {"error": "invalid_grant", "error_description": "Token has been expired or revoked."})
    salud._CACHE.clear()
    r = salud._chequear_drive()
    assert r["estado"] == "error" and "autorizar_drive.py" in r["que_hacer"] and "invalid_grant" in r["detalle"]
    r = salud._chequear_youtube()
    assert r["estado"] == "error" and "autorizar_youtube.py" in r["que_hacer"]


def test_wordpress(mundo, monkeypatch):
    assert salud._chequear_wordpress()["estado"] == "ok"
    mundo["mapa"]["viviragradecidos.org/wp-json/wp/v2/users/me"] = (401, {"code": "rest_not_logged_in"})
    r = salud._chequear_wordpress()
    assert r["estado"] == "error" and "Application Passwords" in r["que_hacer"]
    monkeypatch.delenv("WP_APP_PASSWORD")
    assert salud._chequear_wordpress()["estado"] == "aviso"
    mundo["mapa"]["viviragradecidos.org/wp-json/"] = (503, "mantenimiento")
    assert salud._chequear_wordpress()["estado"] == "error"


def test_cola_vieja_fallida_y_piezas(mundo, monkeypatch):
    mundo["mapa"]["workflows/cola.yml/runs"] = (200, _corrida(90))
    salud._CACHE.clear()
    r = salud._chequear_cola()
    assert r["estado"] == "aviso" and "hace 90 min" in r["detalle"] and r["pendientes_vencidas"] == 0
    mundo["mapa"]["workflows/cola.yml/runs"] = (200, _corrida(5, conclusion="failure"))
    salud._CACHE.clear()
    r = salud._chequear_cola()
    assert r["estado"] == "aviso" and "failure" in r["detalle"] and "log" in r["que_hacer"]
    mundo["mapa"]["workflows/cola.yml/runs"] = (200, _corrida(3, status="in_progress", conclusion=None))
    salud._CACHE.clear()
    assert salud._chequear_cola()["estado"] == "ok"
    # corrida reciente y OK pero una pieza pendiente que debía salir hace 2 h
    mundo["mapa"]["workflows/cola.yml/runs"] = (200, _corrida(4))
    salud._CACHE.clear()
    monkeypatch.setattr(db, "listar_pendientes", lambda vencidas=False, limite=50: [{"id": "p1", "fecha_programada": _iso(AHORA - dt.timedelta(hours=2))},
                                                                                  {"id": "p2", "fecha_programada": _iso(AHORA - dt.timedelta(minutes=5))}])
    r = salud._chequear_cola()
    assert r["estado"] == "aviso" and r["pendientes_vencidas"] == 1 and "120 min" in r["detalle"]
    # GitHub sin acceso (límite de 60/h): aviso, no error
    mundo["mapa"]["workflows/cola.yml/runs"] = (403, "rate limit exceeded")
    salud._CACHE.clear()
    assert "No pude leer GitHub" in salud._chequear_cola()["detalle"]


def test_recortes_pedidos_viejos(mundo, monkeypatch):
    monkeypatch.setattr(db, "clips_pedidos_antes", lambda iso: [{"id": "c1", "titulo": "Charla sobre la gratitud", "video_id": "abc"}])
    r = salud._chequear_recortes()
    assert r["estado"] == "aviso" and r["clips_pedidos_viejos"] == 1 and "Charla sobre la gratitud" in r["detalle"]


def test_frase_del_dia(mundo):
    mundo["config"]["frase_activa"] = False
    assert salud._chequear_frase()["estado"] == "ok"
    mundo["config"]["frase_activa"] = True
    mundo["config"]["frase_imagen"] = ""
    r = salud._chequear_frase()
    assert r["estado"] == "aviso" and "foto por defecto" in r["detalle"]
    mundo["config"]["frase_imagen"] = "https://foto.jpg"
    mundo["frases"].clear()
    r = salud._chequear_frase()
    assert r["estado"] == "aviso" and "hoy no tiene frase" in r["detalle"] and "mañana no tiene frase" in r["detalle"]


def test_web_y_memoria(mundo, monkeypatch):
    assert salud._chequear_web()["estado"] == "ok"
    mundo["mapa"]["chatbot-vvaa.vercel.app"] = (500, "boom")
    assert salud._chequear_web()["estado"] == "error"
    monkeypatch.setenv("CORS_ORIGENES", "")
    assert salud._chequear_web()["estado"] == "aviso"
    monkeypatch.setenv("MEMORIA_LIMITE_MB", "1")
    assert salud._chequear_memoria()["estado"] == "error"
    monkeypatch.setattr(salud, "_rss_mb", lambda: 420.0)
    monkeypatch.setenv("MEMORIA_LIMITE_MB", "512")
    r = salud._chequear_memoria()
    assert r["estado"] == "aviso" and r["porcentaje"] == 82


def test_supabase_sin_credenciales(mundo, monkeypatch):
    monkeypatch.delenv("SUPABASE_URL")
    assert salud._chequear_supabase()["estado"] == "error"


def test_chequeo_que_se_cuelga(mundo, monkeypatch):
    def _lento():
        raise TimeoutError("se colgó")
    monkeypatch.setattr(salud, "CHEQUEOS", [_lento, salud._chequear_memoria])
    inf = salud.correr()
    assert inf["estado"] == "error" and inf["chequeos"][0]["estado"] == "error" and inf["chequeos"][0]["nombre"] == "_lento"


def test_desde_cuando(mundo):
    """El «desde» es la corrida más vieja de la racha actual con el mismo estado."""
    ahora = salud._iso(AHORA)
    informe = {"creado": ahora, "chequeos": [{"nombre": "openai", "estado": "error"}, {"nombre": "web", "estado": "ok"}, {"nombre": "drive", "estado": "aviso"}]}
    historial = [
        {"creado": "2026-10-22T09:00:00+00:00", "detalle": {"chequeos": [{"nombre": "openai", "estado": "error"}, {"nombre": "drive", "estado": "ok"}]}},
        {"creado": "2026-10-22T08:00:00+00:00", "detalle": {"chequeos": [{"nombre": "openai", "estado": "error"}]}},
        {"creado": "2026-10-22T07:00:00+00:00", "detalle": {"chequeos": [{"nombre": "openai", "estado": "ok"}]}},
        {"creado": "2026-10-22T06:00:00+00:00", "detalle": {"chequeos": [{"nombre": "openai", "estado": "error"}]}},
    ]
    salud.desde_cuando(informe, historial)
    assert informe["chequeos"][0]["desde"] == "2026-10-22T08:00:00+00:00"
    assert "desde" not in informe["chequeos"][1]
    assert informe["chequeos"][2]["desde"] == ahora          # drive estaba ok en la corrida anterior: empieza ahora


def test_historial_endpoint(logueado, mundo):
    mundo["historial"].append({"id": 1, "creado": "2026-10-22T05:00:00+00:00", "estado": "ok", "detalle": {}})
    r = logueado.get("/salud/historial?limite=5")
    assert r.status_code == 200 and r.json()[0]["id"] == 1
    r = logueado.get("/salud/servicios").json()
    api = next(c for c in r["chequeos"] if c["nombre"] == "api")
    assert api["estado"] == "aviso" and api["desde"] == r["creado"]       # la fila previa (detalle {}) no tenía 'api' en aviso: la racha empieza ahora


def test_variables_avisa_cuales_faltan(monkeypatch):
    for n in variables_entorno.requeridas():
        monkeypatch.setenv(n, "x")
    assert salud._chequear_variables()["estado"] == "ok"
    monkeypatch.delenv("OPENAI_API_KEY")
    monkeypatch.setenv("WP_USER", "")
    r = salud._chequear_variables()
    assert r["estado"] == "aviso" and r["faltan"] == ["OPENAI_API_KEY", "WP_USER"] and "OPENAI_API_KEY" in r["detalle"]


def test_render_y_cola_salen_de_la_lista_unica():
    """render.yaml y cola.yml se generan de api/variables_entorno.py: si alguien editó uno a mano o cambió la lista sin regenerar, falla."""
    desactualizados = [r for r, (a, n) in generar_config.generar().items() if a != n]
    assert not desactualizados, "Correr python api/generar_config.py (desactualizados: %s)" % desactualizados


def test_la_cola_recibe_slack_y_la_url_de_la_web():
    """(22/12) La cola manda los avisos de pieza publicada o fallida y los diarios (avisos.py): sin SLACK_WEBHOOK_URL en su
    paso no salía ninguno (visto en la corrida del 22/12: «→ publicada» sin la línea «aviso:»)."""
    assert {"SLACK_WEBHOOK_URL", "WEB_URL"} <= {v["nombre"] for v in variables_entorno.de_cola()}


def test_la_imagen_copia_los_datos_que_abre_el_nucleo():
    """(22/12) procedencia.json no estaba en el COPY del Dockerfile y nucleo ignoraba en silencio que faltara: las
    excepciones de autoría no llegaban a Render."""
    raiz = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    docker = open(os.path.join(raiz, "api", "Dockerfile"), encoding="utf-8").read()
    for archivo in ("fragmentos.jsonl", "fragmentos_openai.npy", "datos_fijos.md", "procedencia.json"):
        assert archivo in docker, archivo


def test_procedencia_cuenta_las_excepciones_aplicadas(tmp_path, monkeypatch, capsys):
    """(22/12) /salud muestra cuántas excepciones de procedencia.json se aplicaron: 0 con corpus cargado delata que falta."""
    import nucleo
    monkeypatch.setattr(nucleo, "PROCEDENCIA_EXCEPCIONES", None)
    monkeypatch.setattr(nucleo, "HERE", str(tmp_path))
    frs = [{"fragmento_id": "x:1", "autor": "Br. David"}, {"fragmento_id": "x:2", "autor": "Br. David"}]
    nucleo._anotar_procedencia(frs)
    assert nucleo.PROCEDENCIA_EXCEPCIONES == 0 and "procedencia.json" in capsys.readouterr().out
    (tmp_path / "procedencia.json").write_text(json.dumps({"x:1": {"procedencia": "tercero", "autor_real": "Otra persona"}}), encoding="utf-8")
    nucleo._anotar_procedencia(frs)
    assert nucleo.PROCEDENCIA_EXCEPCIONES == 1
    assert frs[0]["procedencia"] == "tercero" and frs[0]["autor_real"] == "Otra persona" and frs[1]["procedencia"] != "tercero"


def test_motivo_arranque_distingue_deploy_de_reinicio():
    """(18/11) El aviso de arranque dice si fue deploy (commit distinto) o reinicio solo (mismo commit)."""
    from api.salud import motivo_arranque
    assert motivo_arranque(None, None)[0] == "sin dato"
    assert motivo_arranque("2e7d56b", None)[0] == "commit 2e7d56b"
    assert motivo_arranque("2e7d56b", "82225ab")[0].startswith("deploy")
    assert motivo_arranque("2e7d56b", "2e7d56b")[0].startswith("reinicio sin deploy")


def test_avisar_arranque_calla_el_deploy_y_avisa_el_reinicio(monkeypatch):
    """(18/11, Franco) Un deploy es esperado: no va a Slack. El reinicio sin deploy, el primer arranque con commit y el «sin dato» sí."""
    monkeypatch.setenv("SLACK_WEBHOOK_URL", "https://hooks.slack.test/abc")
    monkeypatch.delenv("AVISAR_ARRANQUE", raising=False)
    import avisos
    mandados = []
    monkeypatch.setattr(avisos, "_slack", lambda texto: mandados.append(texto) or True)
    assert salud._avisar_arranque("2026-11-18T10:00:00Z", "2e7d56b", "82225ab") is False and mandados == []
    assert salud._avisar_arranque("2026-11-18T10:00:00Z", "2e7d56b", "2e7d56b") is True
    assert "reinicio sin deploy, commit 2e7d56b" in mandados[-1] and "El arranque anterior fue el 18/11 07:00" in mandados[-1]
    assert salud._avisar_arranque(None, None, None) is True and "sin dato" in mandados[-1]
    assert salud._avisar_arranque(None, "2e7d56b", None) is True and "commit 2e7d56b" in mandados[-1]
    assert len(mandados) == 3


def test_salud_no_espera_a_perfit(monkeypatch):
    """(25/11) /salud es el health check de Render (5 s de tope): la prueba de Perfit va en un hilo y en caché, nunca en línea."""
    import threading
    from api import salud as s
    llamadas, listo = [], threading.Event()

    def lenta(fuente=None):
        llamadas.append(1)
        listo.set()
        return {"modo": "api", "faltan": [], "lista": {"id": 1, "nombre": "Frase", "activos": 7}, "error": None,
                "api_ok": True, "listas": 184}
    import perfit
    monkeypatch.setattr(perfit, "probar_conexion", lenta)
    monkeypatch.setitem(s._mail_cache, "valor", None)
    monkeypatch.setitem(s._mail_cache, "hasta", 0.0)
    monkeypatch.setitem(s._mail_cache, "corriendo", False)

    primero = s._mail_publico()          # primera vez: pendiente, y dispara el hilo
    assert primero["api_perfit"] == "pendiente"
    assert listo.wait(5)
    for _ in range(50):                               # el hilo guarda enseguida después de probar
        if s._mail_cache["valor"] is not None:
            break
        time.sleep(0.02)
    segundo = s._mail_publico()                     # dentro de la caché: el resultado real, sin volver a llamar
    assert segundo["api_perfit"] == "ok" and segundo["lista"] == "Frase" and segundo["activos"] == 7
    assert len(llamadas) == 1
    s._mail_publico(ahora=time.time() + s.MAIL_CACHE_SEG + 1)  # vencida: devuelve lo último y refresca en el hilo
    for _ in range(100):
        if len(llamadas) == 2:
            break
        time.sleep(0.02)
    assert len(llamadas) == 2


def test_google_ads_sin_variables_avisa_y_rechazo_es_error(logueado, mundo, monkeypatch):
    """(16/12) Google Ads: sin las variables avisa (Métricas no lee); con el refresh token rechazado es error y dice cómo reautorizar."""
    monkeypatch.delenv("GOOGLE_ADS_REFRESH_TOKEN", raising=False)
    salud._CACHE.clear()
    d = logueado.get("/salud/servicios?guardar=0").json()
    g = next(c for c in d["chequeos"] if c["nombre"] == "google_ads")
    assert g["estado"] == "aviso" and "GOOGLE_ADS_REFRESH_TOKEN" in g["detalle"]
    monkeypatch.setenv("GOOGLE_ADS_REFRESH_TOKEN", "r3")
    mundo["mapa"]["oauth2.googleapis.com/token"] = (400, {"error": "invalid_grant", "error_description": "Token has been expired or revoked."})
    salud._CACHE.clear()
    d = logueado.get("/salud/servicios?guardar=0").json()
    g = next(c for c in d["chequeos"] if c["nombre"] == "google_ads")
    assert g["estado"] == "error" and "google_ads_token.py" in g["que_hacer"]

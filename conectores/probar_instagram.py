"""
probar_instagram.py — Prueba mínima del conector de Instagram (card "Conectores" de Trello).

Dos pasos, separados a propósito:
  python conectores/probar_instagram.py               -> solo pregunta "¿quién soy?" (no publica nada)
  python conectores/probar_instagram.py --publicar    -> sube UNA imagen de prueba con el texto "Prueba técnica — borrar"

Lee de clave.env (o del entorno):
  META_IG_TOKEN     token de acceso generado en Meta for Developers para @vivir.agradecidos
  META_IG_USER_ID   id de la cuenta de Instagram (el que muestra la pantalla de tokens)

Qué verifica el paso 1: que el token sirve, a qué cuenta pertenece y qué permisos tiene.
Si responde @vivir.agradecidos, la hipótesis "modo Desarrollo alcanza para publicar en cuenta propia" queda confirmada.

La imagen de prueba tiene que estar en una URL pública (Instagram la descarga desde ahí). Se usa el logo de
viviragradecidos.org si no se pasa --imagen. No se sube nada del disco.

Nada de esto toca WhatsApp ni la app en producción.
"""
import os, sys, json, time, argparse, urllib.request, urllib.parse, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_cargar_env(os.path.join(BASE, "clave.env"))
TOKEN = os.environ.get("META_IG_TOKEN")
IG_ID = os.environ.get("META_IG_USER_ID")
if not TOKEN or not IG_ID:
    raise SystemExit("Faltan META_IG_TOKEN y/o META_IG_USER_ID en clave.env. No se hace nada.")

# Instagram API con "Instagram Login" usa graph.instagram.com; con "Facebook Login" usa graph.facebook.com.
# Probamos primero uno y si no, el otro; el script dice cuál respondió.
HOSTS = ["https://graph.instagram.com/v21.0", "https://graph.facebook.com/v21.0"]


def call(host, path, params=None, method="GET"):
    params = dict(params or {})
    params["access_token"] = TOKEN
    data = urllib.parse.urlencode(params).encode()
    url = f"{host}/{path}"
    req = urllib.request.Request(url + ("?" + data.decode() if method == "GET" else ""),
                                 data=None if method == "GET" else data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        try:
            return None, json.load(e)
        except Exception:
            return None, {"error": {"message": e.read().decode("utf-8", "replace")[:300], "code": e.code}}


def quien_soy():
    for host in HOSTS:
        d, err = call(host, IG_ID, {"fields": "id,username,name,account_type,media_count"})
        if d:
            print(f"OK vía {host}")
            print("  cuenta:", json.dumps(d, ensure_ascii=False))
            return host
        print(f"  {host}: {err['error'].get('message', err)[:200]}")
    return None


def publicar(host, imagen_url, texto):
    # Paso 1: contenedor. Paso 2: publicar. Es el flujo oficial de Content Publishing.
    d, err = call(host, f"{IG_ID}/media", {"image_url": imagen_url, "caption": texto}, method="POST")
    if not d:
        raise SystemExit("No se pudo crear el contenedor: " + json.dumps(err, ensure_ascii=False))
    cid = d["id"]
    print("  contenedor creado:", cid)
    for _ in range(10):                      # Instagram procesa la imagen; esperar hasta que esté lista
        s, _e = call(host, cid, {"fields": "status_code,status"})
        if s and s.get("status_code") == "FINISHED":
            break
        time.sleep(3)
    d, err = call(host, f"{IG_ID}/media_publish", {"creation_id": cid}, method="POST")
    if not d:
        raise SystemExit("No se pudo publicar: " + json.dumps(err, ensure_ascii=False))
    print("  PUBLICADO. id del post:", d["id"])
    m, _e = call(host, d["id"], {"fields": "permalink,timestamp"})
    if m:
        print("  link:", m.get("permalink"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publicar", action="store_true")
    ap.add_argument("--imagen", default="https://viviragradecidos.org/wp-content/uploads/2020/05/logo-vivir-agradecidos.png",
                    help="URL pública de la imagen de prueba")
    ap.add_argument("--texto", default="Prueba técnica del conector — borrar")
    a = ap.parse_args()

    print("Paso 1: ¿quién soy?")
    host = quien_soy()
    if not host:
        raise SystemExit("\nEl token no respondió en ninguno de los dos hosts. Copiar el mensaje de error de arriba al chat (sin el token).")
    if not a.publicar:
        print("\nListo. Para publicar la imagen de prueba: --publicar")
        return
    print("\nPaso 2: publicar imagen de prueba")
    print("  imagen:", a.imagen)
    print("  texto :", a.texto)
    if input("  ¿Confirmás? (escribí SI) ").strip() != "SI":
        raise SystemExit("Cancelado.")
    publicar(host, a.imagen, a.texto)
    print("\nBorrala desde la app de Instagram cuando la veas.")


if __name__ == "__main__":
    main()

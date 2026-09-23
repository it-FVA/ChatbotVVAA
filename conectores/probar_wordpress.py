"""
probar_wordpress.py — Prueba mínima del conector de WordPress (card "Conectores" de Trello).

Dos pasos, separados a propósito:
  python conectores/probar_wordpress.py              -> solo pregunta "¿quién soy?" (no escribe nada)
  python conectores/probar_wordpress.py --borrador   -> crea UNA entrada en BORRADOR, "Prueba técnica — borrar"

Lee de clave.env (o del entorno):
  WP_SITE            dominio del sitio (viviragradecidos.org)
  WP_USER            nombre de usuario de WordPress
  WP_APP_PASSWORD    contraseña de aplicación (Usuarios > Perfil > Contraseñas de aplicación), con espacios o sin ellos

Qué verifica el paso 1: que la clave sirve, con qué usuario entra y qué puede hacer (capacidades).
Paso 2: un borrador NO se publica ni sale por el newsletter de WordPress.com. Se ve en Entradas > Borradores y se borra ahí.
Publicar de verdad queda para más adelante, con una categoría de prueba.

Nada de esto toca WhatsApp ni la app en producción.
"""
import os, sys, json, base64, argparse, urllib.request, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _cargar_env(path):
    if os.path.exists(path):
        for ln in open(path, encoding="utf-8"):
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_cargar_env(os.path.join(BASE, "clave.env"))
SITE = (os.environ.get("WP_SITE") or "").replace("https://", "").replace("http://", "").strip("/")
USER = os.environ.get("WP_USER")
PASS = os.environ.get("WP_APP_PASSWORD")
if not SITE or not USER or not PASS:
    raise SystemExit("Faltan WP_SITE, WP_USER y/o WP_APP_PASSWORD en clave.env. No se hace nada.")

API = f"https://{SITE}/wp-json/wp/v2"
AUTH = "Basic " + base64.b64encode(f"{USER}:{PASS}".encode()).decode()


def call(path, body=None, method="GET"):
    req = urllib.request.Request(f"{API}/{path}",
                                 data=None if body is None else json.dumps(body).encode(),
                                 method=method,
                                 headers={"Authorization": AUTH, "Content-Type": "application/json",
                                          "User-Agent": "fva-conector/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r), None
    except urllib.error.HTTPError as e:
        try:
            return None, json.load(e)
        except Exception:
            return None, {"code": e.code, "message": e.read().decode("utf-8", "replace")[:300]}


def quien_soy():
    d, err = call("users/me?context=edit")
    if not d:
        print("  error:", json.dumps(err, ensure_ascii=False)[:300])
        return None
    caps = d.get("capabilities", {})
    print(f"  usuario : {d.get('username')}  (id {d.get('id')}, {d.get('name')})")
    print(f"  roles   : {', '.join(d.get('roles', []))}")
    print("  puede   :", ", ".join(c for c in ("edit_posts", "publish_posts", "upload_files", "manage_categories") if caps.get(c)))
    return d


def crear_borrador(titulo, texto):
    d, err = call("posts", {"title": titulo, "content": texto, "status": "draft"}, method="POST")
    if not d:
        raise SystemExit("No se pudo crear el borrador: " + json.dumps(err, ensure_ascii=False))
    print("  BORRADOR creado. id:", d["id"], " estado:", d["status"])
    print("  verlo/borrarlo:", f"https://{SITE}/wp-admin/post.php?post={d['id']}&action=edit")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--borrador", action="store_true")
    ap.add_argument("--titulo", default="Prueba técnica del conector — borrar")
    ap.add_argument("--texto", default="<p>Entrada de prueba creada por el conector de FVA. Se puede borrar.</p>")
    a = ap.parse_args()

    print("Paso 1: ¿quién soy?")
    if not quien_soy():
        raise SystemExit("\nLa clave no respondió. Copiar el mensaje de error de arriba al chat (sin la clave).")
    if not a.borrador:
        print("\nListo. Para crear la entrada de prueba en borrador: --borrador")
        return
    print("\nPaso 2: crear borrador (no se publica, no sale por newsletter)")
    print("  título:", a.titulo)
    if input("  ¿Confirmás? (escribí SI) ").strip() != "SI":
        raise SystemExit("Cancelado.")
    crear_borrador(a.titulo, a.texto)
    print("\nBorralo desde Entradas > Borradores cuando lo veas.")


if __name__ == "__main__":
    main()

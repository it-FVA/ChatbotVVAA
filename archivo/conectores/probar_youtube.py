"""
probar_youtube.py — YouTube, paso 1: autorizar y leer el canal (25/9).

Qué hace:
  1. Lee client_secret_youtube.json (cliente OAuth "App de escritorio" del proyecto de Google Cloud
     "Vivir Agradecidos publicacion", creado el 24/9 con la cuenta del canal).
  2. La PRIMERA vez abre el navegador para que autorices con la cuenta del canal
     (webviviragradecidos@gmail.com). Google va a avisar que la app "no está verificada":
     es normal (está en modo Prueba); Avanzado → Ir a Herramienta de publicacion FVA → Permitir.
  3. Guarda el permiso en youtube_token.json (fuera de git) y no vuelve a pedirlo.
  4. Muestra el nombre del canal, suscriptores y cantidad de videos. NO sube nada.

Permiso que pide: youtube.upload (subir videos) + youtube.readonly (leer el canal).
Un video subido por API con la app en modo Prueba queda PRIVADO hasta que Google verifique
la app; para empezar está bien (se revisa y se publica desde YouTube Studio).

Uso:
    pip install google-auth-oauthlib google-api-python-client
    python conectores\\probar_youtube.py
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERE)
CLIENTE = os.path.join(RAIZ, "client_secret_youtube.json")
TOKEN = os.path.join(RAIZ, "youtube_token.json")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.readonly"]


def credenciales():
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
    except ImportError:
        print("Faltan librerías. Corré:  pip install google-auth-oauthlib google-api-python-client")
        sys.exit(1)
    if not os.path.exists(CLIENTE):
        print(f"No encuentro {CLIENTE}. Descargá el JSON del cliente OAuth y guardalo con ese nombre.")
        sys.exit(1)
    creds = None
    if os.path.exists(TOKEN):
        creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        print("Se abre el navegador: autorizá con la cuenta del canal (webviviragradecidos@gmail.com).")
        flow = InstalledAppFlow.from_client_secrets_file(CLIENTE, SCOPES)
        creds = flow.run_local_server(port=0, prompt="consent")
    with open(TOKEN, "w", encoding="utf-8") as f:
        f.write(creds.to_json())
    return creds


def main():
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=credenciales())
    r = yt.channels().list(part="snippet,statistics", mine=True).execute()
    items = r.get("items") or []
    if not items:
        print("La cuenta autorizada no tiene canal. ¿Autorizaste con la cuenta correcta?")
        return 1
    c = items[0]
    s = c.get("statistics", {})
    print("Canal:        ", c["snippet"]["title"])
    print("ID:           ", c["id"])
    print("Suscriptores: ", s.get("subscriberCount"), " | videos:", s.get("videoCount"), " | vistas:", s.get("viewCount"))
    print("Permiso guardado en", TOKEN, "(no va al repo).")
    print("Listo: el conector puede subir videos (quedan privados hasta verificar la app).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

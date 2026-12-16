"""(16/12, Franco) Consigue el GOOGLE_ADS_REFRESH_TOKEN una sola vez, con el flujo de escritorio de Google.

Antes hace falta, en el proyecto de Google Cloud de la Fundación: la Google Ads API habilitada y un cliente OAuth
de tipo «aplicación de escritorio». Con su id y su secreto:

    python herramientas/google_ads_token.py --client-id XXXX.apps.googleusercontent.com --client-secret YYYY

Abre el navegador, pide iniciar sesión con franco@ de la Fundación y aceptar el permiso de Google Ads, y al final
imprime las tres líneas para pegar en Render y en los secrets del repo. No guarda nada en disco.
"""

from __future__ import annotations

import argparse
import os
import sys

ALCANCE = "https://www.googleapis.com/auth/adwords"


def _cargar_clave_env() -> None:
    """Lee ~/.fva/clave.env (fuera del repo y de Drive) sin pisar variables ya puestas."""
    ruta = os.path.join(os.path.expanduser("~"), ".fva", "clave.env")
    if not os.path.exists(ruta):
        return
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            k, v = linea.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def main() -> int:
    _cargar_clave_env()
    p = argparse.ArgumentParser(description="Genera el refresh token de la Google Ads API (flujo de escritorio).")
    p.add_argument("--client-id", default=os.environ.get("GOOGLE_ADS_CLIENT_ID"))
    p.add_argument("--client-secret", default=os.environ.get("GOOGLE_ADS_CLIENT_SECRET"))
    a = p.parse_args()
    if not a.client_id or not a.client_secret:
        print("Faltan --client-id y --client-secret (o las variables GOOGLE_ADS_CLIENT_ID / GOOGLE_ADS_CLIENT_SECRET).")
        return 2
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("Falta google-auth-oauthlib: pip install google-auth-oauthlib")
        return 2
    flujo = InstalledAppFlow.from_client_config(
        {
            "installed": {
                "client_id": a.client_id,
                "client_secret": a.client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": ["http://localhost"],
            }
        },
        scopes=[ALCANCE],
    )
    # access_type offline + prompt consent: sin eso Google no devuelve refresh token la segunda vez.
    cred = flujo.run_local_server(port=0, access_type="offline", prompt="consent", open_browser=True)
    if not cred.refresh_token:
        print("Google no devolvió refresh token. Revocá el acceso de la app en myaccount.google.com/permissions y volvé a correrlo.")
        return 1
    print("\nPegá esto en Render (fva-api) y en los secrets del repo (cola):\n")
    print(f"GOOGLE_ADS_CLIENT_ID={a.client_id}")
    print(f"GOOGLE_ADS_CLIENT_SECRET={a.client_secret}")
    print(f"GOOGLE_ADS_REFRESH_TOKEN={cred.refresh_token}")
    print("GOOGLE_ADS_CUSTOMER_ID=5901932947")
    print("\nNo hace falta GOOGLE_ADS_DEVELOPER_TOKEN: desde el 9/9/2026 el acceso lo da el proyecto de Google Cloud del cliente.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

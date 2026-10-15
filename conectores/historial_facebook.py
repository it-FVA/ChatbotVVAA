"""
HISTORIAL DE FACEBOOK CON ALCANCE (15/10, pedido de Beto).

Baja todos los posteos de la página de Vivir Agradecidos (desde 2015) con texto, foto, link,
reacciones por tipo, comentarios, compartidos, vistas y clics, a un CSV. Con eso Julián elige las
fotos que mejor funcionaron para el banco, y se ve qué tipo de contenido tuvo más alcance.

Permisos: el token de página tiene que tener pages_read_user_content y read_insights (desde el 15/10).
Métricas de insights que Meta todavía devuelve por posteo (las de "impressions" fueron dadas de baja):
post_media_view (vistas), post_clicks, post_reactions_by_type_total, post_video_views.

Uso (desde fva-transcripcion, con el token en ChatbotVVAA/.streamlit/secrets.toml):
    python conectores/historial_facebook.py                 # todo
    python conectores/historial_facebook.py --desde 2017    # solo desde ese año
Salida: analisis/facebook-historial-<fecha>.csv
"""
import os, sys, csv, json, argparse, datetime, tomllib
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
SECRETS = os.path.join(HERE, "..", "..", "ChatbotVVAA", ".streamlit", "secrets.toml")
API = "https://graph.facebook.com/v21.0"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", type=int, default=2010)
    ap.add_argument("--hasta", default="", help="YYYY-MM-DD: solo posteos anteriores a esa fecha (para retomar una bajada cortada)")
    ap.add_argument("--salida", default="")
    a = ap.parse_args()
    s = tomllib.load(open(SECRETS, "rb"))
    tok, pid = s["META_FB_PAGE_TOKEN"], s["META_FB_PAGE_ID"]
    out = a.salida or os.path.join(HERE, "..", "analisis", f"facebook-historial-{datetime.date.today().isoformat()}.csv")
    campos = ["fecha", "tipo", "texto", "foto", "link", "vistas", "clics", "reacciones", "me_gusta", "me_encanta",
              "comentarios", "compartidos", "video_vistas", "id"]
    url = f"{API}/{pid}/posts"
    params = {"access_token": tok, "limit": 100,
              "fields": "id,created_time,message,full_picture,permalink_url,status_type,shares,"
                        "comments.summary(true).limit(0),reactions.summary(true).limit(0),"
                        "insights.metric(post_media_view,post_clicks,post_reactions_by_type_total,post_video_views)"}
    if a.hasta:
        params["until"] = a.hasta
    n = 0
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        while url:
            r = requests.get(url, params=params, timeout=60).json()
            if "error" in r:
                print("ERROR:", r["error"].get("message"))
                break
            params = None   # las páginas siguientes vienen con todo en la URL
            for p in r.get("data", []):
                fecha = p.get("created_time", "")[:10]
                if int(fecha[:4] or 0) < a.desde:
                    url = None
                    break
                ins = {d["name"]: (d.get("values") or [{}])[0].get("value") for d in (p.get("insights") or {}).get("data", [])}
                rx = ins.get("post_reactions_by_type_total") or {}
                w.writerow({"fecha": fecha, "tipo": p.get("status_type", ""), "texto": (p.get("message") or "").replace("\n", " ")[:500],
                            "foto": p.get("full_picture", ""), "link": p.get("permalink_url", ""),
                            "vistas": ins.get("post_media_view", ""), "clics": ins.get("post_clicks", ""),
                            "reacciones": (p.get("reactions") or {}).get("summary", {}).get("total_count", ""),
                            "me_gusta": rx.get("like", ""), "me_encanta": rx.get("love", ""),
                            "comentarios": (p.get("comments") or {}).get("summary", {}).get("total_count", ""),
                            "compartidos": (p.get("shares") or {}).get("count", ""),
                            "video_vistas": ins.get("post_video_views", ""), "id": p.get("id", "")})
                n += 1
            if url:
                url = (r.get("paging") or {}).get("next")
            print(f"  {n} posteos…", end="\r")
    print(f"\n{n} posteos → {out}")


if __name__ == "__main__":
    main()

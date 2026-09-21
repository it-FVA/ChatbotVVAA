"""
Dispara el envío de la "Frase del día" por MyPerfit vía Custom Trigger.

NO contiene secretos. La URL secreta del webhook se lee de una variable de entorno:
    PERFIT_TRIGGER_URL   -> URL que da MyPerfit al activar Integraciones > Custom Triggers
    PERFIT_TRIGGER_KEY   -> (opcional) trigger_key del Automation. Por defecto: frase_del_dia_corpus
    PERFIT_TEST_CONTACT  -> (opcional) email de prueba por defecto

Uso (simple, sin guiones):
    # Windows (una vez por terminal):  set PERFIT_TRIGGER_URL=<url secreta del webhook>
    python enviar_frase_del_dia.py vos@ejemplo.com        (frase de hoy)
    python enviar_frase_del_dia.py vos@ejemplo.com 3      (forzar la frase del día 3)
    python enviar_frase_del_dia.py a@x.com,b@y.com        (varios destinos)
"""
import os, sys, json, argparse, datetime, urllib.request, urllib.error

BASE = os.path.dirname(os.path.abspath(__file__))
FRASES = os.path.join(BASE, "frases.json")
URL = os.environ.get("PERFIT_TRIGGER_URL")
TRIGGER_KEY = os.environ.get("PERFIT_TRIGGER_KEY", "frase_del_dia_corpus")
SITE = "https://viviragradecidos.org"
DIAS = ["lunes","martes","miércoles","jueves","viernes","sábado","domingo"]
MESES = ["","enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]

def fecha_larga(iso):
    try:
        d = datetime.date.fromisoformat(iso)
        return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month]} de {d.year}"
    except Exception:
        return iso or ""

def elegir(frases, dia=None, fecha=None):
    if dia:
        return frases[(dia - 1) % len(frases)]
    hoy = fecha or datetime.date.today().isoformat()
    for f in frases:
        if f.get("fecha") == hoy:
            return f
    return frases[datetime.date.today().toordinal() % len(frases)]

def disparar(contacto, fr):
    payload = {
        "trigger_key": TRIGGER_KEY,
        "contact": contacto,
        "context": {
            "frase": fr["texto"],
            "autor": fr.get("autor", "Br. David"),
            "fuente": fr.get("fuente", ""),
            "url": fr.get("url") or SITE,
            "fecha": fecha_larga(fr.get("fecha", "")),
        },
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(URL, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "ignore")

def main():
    ap = argparse.ArgumentParser(description="Dispara la Frase del día por MyPerfit (Custom Trigger).")
    ap.add_argument("destino", nargs="?", default=None, help="email destino (o varios separados por coma)")
    ap.add_argument("dia_pos", nargs="?", type=int, default=None, help="día 1..7 (opcional)")
    ap.add_argument("--contacto", default=None, help="alternativa al email posicional")
    ap.add_argument("--dia", type=int, default=None, help="forzar la frase N (1..7)")
    ap.add_argument("--fecha", default=None, help="usar la frase de esa fecha YYYY-MM-DD")
    a = ap.parse_args()

    if not URL:
        sys.exit("ERROR: falta la variable de entorno PERFIT_TRIGGER_URL (URL del webhook de Custom Triggers).")
    frases = json.load(open(FRASES, encoding="utf-8"))
    dia = a.dia if a.dia is not None else a.dia_pos
    fr = elegir(frases, dia, a.fecha)
    contacto_arg = a.contacto or a.destino
    destinatarios = [c.strip() for c in (contacto_arg or os.environ.get("PERFIT_TEST_CONTACT", "")).split(",") if c.strip()]
    if not destinatarios:
        sys.exit("ERROR: indicá --contacto email@dominio.com (o seteá PERFIT_TEST_CONTACT).")

    print(f'Frase elegida: "{fr["texto"]}"  — {fr.get("autor")}')
    print(f'Fuente: {fr.get("fuente")}  ·  trigger_key: {TRIGGER_KEY}')
    for c in destinatarios:
        try:
            st, body = disparar(c, fr)
            print(f"  ✓ {c}: HTTP {st} {body[:120]}")
        except urllib.error.HTTPError as e:
            detalle = e.read().decode("utf-8", "ignore")[:180]
            if e.code == 429:
                print(f"  ! {c}: 429 too many requests (límite: 200 eventos/hora). {detalle}")
            else:
                print(f"  ✗ {c}: ERROR {e.code} {detalle}")
        except Exception as e:
            print(f"  ✗ {c}: ERROR {e}")

if __name__ == "__main__":
    main()

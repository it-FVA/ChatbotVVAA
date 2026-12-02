"""
perfit_depurar.py — Depuración de la base de contactos de Perfit, SOLO LECTURA (27/11/2026, pedido de Julián en la reunión con Adri).

Qué hace (todo con GET; no crea, borra ni modifica nada en Perfit):
  1. Baja todos los contactos de la cuenta (id y mail; ~4 min para 28.000) y cuenta cuántos hay en cada estado
     (activos, rebotados, desuscriptos, quejas, inactivos) con filter[state].
  2. Revisa cada mail SIN red:
     - sintaxis inválida (espacios, dos arrobas, sin punto en el dominio, caracteres raros);
     - dominio mal escrito (gmial.com, hotmial.com, gmail.con, yahoo.cm…): se compara con los dominios conocidos y se propone la corrección;
     - direcciones de rol (info@, admin@, ventas@, noreply@…), que no son una persona;
     - dominios descartables (mailinator, yopmail…);
     - duplicados: Perfit no admite dos contactos con el mismo mail, pero sí «juan.perez@gmail.com» y «juanperez@gmail.com» o
       «juan+algo@gmail.com», que Gmail entrega a la misma casilla. Se marcan como posible misma persona.
  3. Con --detalle, para los contactos marcados (y solo para esos) pide GET /contacts/{id} y suma: estado, nombre y apellido
     con la normalización propuesta (mayúsculas iniciales, sin espacios de más) y teléfono normalizado (solo dígitos, con +).
     Cada detalle tarda ~0,9 s: para 500 marcados son ~8 min. --detalle-todos lo hace para la cuenta entera (~7 h).
Escribe en esta carpeta: perfit-depuracion-<fecha>.csv (una fila por contacto con algo que revisar: id, mail, problema,
propuesta, detalle) y perfit-depuracion-<fecha>-resumen.json (solo conteos, sin mails). El CSV TIENE mails: queda fuera del
repo (.gitignore) y no se comparte por Slack ni Drive sin decidirlo. En pantalla solo salen conteos.

Cómo correrlo (desde fva-transcripcion):
    python analisis/perfit_depurar.py                 # la cuenta entera, sin detalle (~5 min)
    python analisis/perfit_depurar.py --muestra 2000  # los primeros 2.000 contactos, para probar
    python analisis/perfit_depurar.py --detalle       # además baja el detalle de los marcados (estado, nombre, teléfono)
    python analisis/perfit_depurar.py --detalle-todos # detalle de todos (~7 h): nombres y teléfonos de toda la base
Claves: PERFIT_API_KEY y PERFIT_CUENTA, como perfit_listas.py (secrets.toml de %USERPROFILE%\\.fva). Usa perfit._req del
repo ChatbotVVAA (carpeta hermana) y los helpers de perfit_listas.py.

Qué se haría después, CON aprobación y por fuera de este script: corregir los dominios mal escritos (PUT /contacts/{id}),
dar de baja los inválidos, los de rol y los descartables (DELETE o estado inactivo), y limpiar rebotados / bajas / quejas
por lista con la acción Clean de la API de listas. Nada de eso está acá.
"""
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import perfit_listas as pl      # noqa: E402  (_get con reintentos, contactos_de paginado; carga perfit y secretos del repo hermano)

# ---------------- Reglas ----------------
DOMINIOS_CONOCIDOS = [
    "gmail.com", "hotmail.com", "hotmail.com.ar", "hotmail.es", "yahoo.com", "yahoo.com.ar", "yahoo.es", "yahoo.com.mx",
    "outlook.com", "outlook.es", "outlook.com.ar", "live.com", "live.com.ar", "msn.com", "icloud.com", "me.com", "mac.com",
    "aol.com", "protonmail.com", "proton.me", "fibertel.com.ar", "speedy.com.ar", "arnet.com.ar", "ciudad.com.ar",
    "uolsinectis.com.ar", "yahoo.com.br", "terra.com.ar", "gmx.com", "ymail.com", "rocketmail.com",
    # países vecinos y Europa: existen, no son errores de «hotmail.com» (la primera corrida marcó hotmail.cl)
    "hotmail.cl", "outlook.cl", "yahoo.cl", "live.cl", "gmail.cl", "hotmail.com.mx", "outlook.com.mx", "live.com.mx",
    "hotmail.com.br", "outlook.com.br", "yahoo.com.co", "hotmail.es", "hotmail.it", "hotmail.fr", "hotmail.de", "hotmail.co.uk",
    "yahoo.co.uk", "yahoo.de", "yahoo.fr", "yahoo.it", "gmx.de", "gmx.net", "web.de", "outlook.de", "outlook.fr", "outlook.it",
]
# Errores que no están a distancia 1 o 2 de nada conocido pero se ven seguido
DOMINIOS_TIPICOS = {"gmail.con": "gmail.com", "gmail.co": "gmail.com", "gmail.om": "gmail.com", "gmail.cm": "gmail.com",
                    "gmail.comm": "gmail.com", "gmail.com.ar": "gmail.com", "gamil.com": "gmail.com", "gmial.com": "gmail.com",
                    "gnail.com": "gmail.com", "gmai.com": "gmail.com", "hotmial.com": "hotmail.com", "hotmai.com": "hotmail.com",
                    "hotmal.com": "hotmail.com", "homail.com": "hotmail.com", "hotmail.con": "hotmail.com", "hotmil.com": "hotmail.com",
                    "yaho.com": "yahoo.com", "yahoo.con": "yahoo.com", "outlok.com": "outlook.com", "outlook.con": "outlook.com"}
TLD_MAL = {".con": ".com", ".cm": ".com", ".comm": ".com", ".co,": ".com", ".om": ".com", ".vom": ".com", ".cpm": ".com", ".xom": ".com"}
ROL = {"info", "informacion", "información", "admin", "administracion", "administración", "contacto", "contact", "ventas", "sales",
       "noreply", "no-reply", "no_reply", "donotreply", "soporte", "support", "comercial", "prensa", "press", "rrhh", "recepcion",
       "recepción", "secretaria", "secretaría", "webmaster", "postmaster", "hostmaster", "marketing", "comunicacion", "comunicación",
       "hola", "hello", "consultas", "consulta", "oficina", "office", "mail", "email", "correo", "web", "newsletter", "facturacion",
       "facturación", "compras", "pedidos", "reservas", "turnos", "institucional", "fundacion", "fundación", "direccion", "dirección",
       "escuela", "colegio", "biblioteca", "parroquia", "secretaria", "sec", "adm", "cobranzas", "tesoreria", "tesorería"}
DESCARTABLES = {"mailinator.com", "yopmail.com", "guerrillamail.com", "10minutemail.com", "temp-mail.org", "trashmail.com",
                "sharklasers.com", "getnada.com", "dispostable.com", "maildrop.cc", "tempmail.com", "throwawaymail.com",
                "fakeinbox.com", "mailnesia.com", "emailondeck.com"}
MAIL_RE = re.compile(r"^[a-z0-9!#$%&'*+/=?^_`{|}~.-]+@[a-z0-9-]+(\.[a-z0-9-]+)+$")
CASILLA_UNICA = {"gmail.com", "googlemail.com"}      # Gmail ignora los puntos y lo que sigue a «+»


def _sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn")


def _dist(a, b):
    """Distancia de edición (Levenshtein), para dominios cortos."""
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def dominio_corregido(dominio):
    """Si el dominio parece un error de tipeo de uno conocido, devuelve el conocido; si no, None."""
    if dominio in DOMINIOS_CONOCIDOS:
        return None
    if dominio in DOMINIOS_TIPICOS:
        return DOMINIOS_TIPICOS[dominio]
    for mal, bien in TLD_MAL.items():
        if dominio.endswith(mal):
            cand = dominio[: -len(mal)] + bien
            if cand in DOMINIOS_CONOCIDOS:
                return cand
    mejor, dmin = None, 99
    for d in DOMINIOS_CONOCIDOS:
        x = _dist(dominio, d)
        if x < dmin:
            mejor, dmin = d, x
    # distancia 1 siempre; distancia 2 solo si el dominio es largo (evita confundir dominios cortos legítimos)
    if dmin == 1 or (dmin == 2 and len(dominio) >= 9 and mejor.split(".")[0][:3] == dominio[:3]):
        return mejor
    return None


def clave_casilla(local, dominio):
    """La casilla real detrás del mail: en Gmail sin puntos ni sufijo +; en el resto, el mail en minúsculas."""
    if dominio in CASILLA_UNICA:
        return local.split("+", 1)[0].replace(".", "") + "@gmail.com"
    return f"{local.split('+', 1)[0]}@{dominio}"


def revisar_mail(email):
    """Devuelve lista de (problema, propuesta, detalle) para un mail; vacía si está bien."""
    out = []
    crudo = email or ""
    e = crudo.strip().lower()
    if e != crudo:
        out.append(("espacios o mayúsculas", "normalizar", e))
    if e.count("@") != 1:
        out.append(("sintaxis inválida", "dar de baja", "sin arroba o con más de una"))
        return out
    local, dominio = e.split("@")
    if not local or not dominio or "." not in dominio or not MAIL_RE.match(e):
        out.append(("sintaxis inválida", "dar de baja", "caracteres no válidos o dominio sin punto"))
        return out
    if dominio in DESCARTABLES:
        out.append(("mail descartable", "dar de baja", dominio))
    corr = dominio_corregido(dominio)
    if corr:
        out.append(("dominio mal escrito", "corregir a", f"{local}@{corr}"))
    if local in ROL or local.split(".")[0] in ROL:
        out.append(("dirección de rol", "revisar: no es una persona", local))
    return out


# ---------------- Detalle (solo con --detalle) ----------------
def _nombre_normal(s):
    s = re.sub(r"\s+", " ", (s or "").strip())
    if not s:
        return ""
    if s.isupper() or s.islower():
        partes = []
        for p in s.lower().split(" "):
            partes.append("-".join(x[:1].upper() + x[1:] for x in p.split("-")) if p not in ("de", "del", "la", "las", "los", "y", "van", "von", "da", "di") else p)
        return " ".join(partes)
    return s


def _telefono_normal(s):
    d = re.sub(r"[^\d+]", "", s or "")
    if not d:
        return ""
    if d.startswith("00"):
        d = "+" + d[2:]
    d = "+" + d.lstrip("+") if d.startswith("+") else d
    return d


def detalle_de(cid):
    r = pl._get(f"/contacts/{cid}")
    return r.get("data") or r


def revisar_detalle(d):
    """(problema, propuesta, detalle) a partir del detalle de un contacto: estado, nombre, teléfono."""
    out = []
    estado = (d.get("state") or "").lower()
    if estado and estado not in ("active", "activo"):
        out.append((f"estado {estado}", "marcar / limpiar por lista", d.get("inactivated") or ""))
    for campo in ("firstName", "lastName"):
        v = d.get(campo) or ""
        n = _nombre_normal(v)
        if v and n != v:
            out.append((f"{campo} mal escrito", "normalizar a", n))
    for cf in (d.get("customFields") or []):
        nombre = _sin_tildes(str(cf.get("name") or cf.get("label") or "")).lower()
        if "tel" in nombre or "phone" in nombre or "cel" in nombre or "whatsapp" in nombre:
            v = str(cf.get("value") or "")
            t = _telefono_normal(v)
            if v and t != v:
                out.append(("teléfono con formato", "normalizar a", t))
            if v and len(re.sub(r"\D", "", v)) < 8:
                out.append(("teléfono incompleto", "revisar", v))
    return out


# ---------------- Programa ----------------
def main():
    args = sys.argv[1:]
    tope = int(args[args.index("--muestra") + 1]) if "--muestra" in args else None
    con_detalle = "--detalle" in args or "--detalle-todos" in args
    detalle_todos = "--detalle-todos" in args
    sello = dt.date.today().isoformat()
    t0 = time.time()
    pl.secretos.cargar_al_entorno(avisar=True)
    if not (os.environ.get("PERFIT_API_KEY") or "").strip() or not (os.environ.get("PERFIT_CUENTA") or "").strip():
        print(r"Faltan PERFIT_API_KEY o PERFIT_CUENTA (entorno o %USERPROFILE%\.fva\secrets.toml).")
        return 1

    print("Bajando contactos de la cuenta (id y mail)…")
    contactos, claves, total = pl.contactos_de(None, tope=tope)
    print(f"  {len(contactos)} bajados de {total} en {time.time() - t0:.0f} s. Campos del listado: {sorted(claves)}")

    print("Contando por estado (filter[state])…")
    estados = {}
    for st in ("active", "bounced", "unsubscribed", "complaint", "inactive", "invalid", "pending"):
        try:
            r = pl._get("/contacts", {"offset": 0, "limit": 1, "filter[state]": st})
            n = int((r.get("paging") or {}).get("total") or 0)
            estados[st] = n if n < total else "no existe ese estado (Perfit devuelve la cuenta entera)"
        except Exception as e:
            estados[st] = f"? ({str(e)[:40]})"
    print("  " + " · ".join(f"{k}={v}" for k, v in estados.items()))

    print("Revisando mails…")
    filas, por_problema = [], {}
    casillas = {}
    for c in contactos:
        email = c.get("email") or ""
        for prob, prop, det in revisar_mail(email):
            filas.append({"id": c.get("id"), "email": email, "problema": prob, "propuesta": prop, "detalle": det})
            por_problema[prob] = por_problema.get(prob, 0) + 1
        e = email.strip().lower()
        if e.count("@") == 1:
            local, dominio = e.split("@")
            casillas.setdefault(clave_casilla(local, dominio), []).append((c.get("id"), email))
    dup = 0
    for k, lst in casillas.items():
        if len(lst) > 1:
            dup += 1
            for cid, email in lst:
                filas.append({"id": cid, "email": email, "problema": "posible misma persona", "propuesta": "revisar: unificar",
                              "detalle": f"casilla {k} · {len(lst)} contactos"})
    por_problema["posible misma persona (grupos)"] = dup
    marcados = sorted({f["id"] for f in filas})
    print(f"  {len(filas)} observaciones en {len(marcados)} contactos: " + " · ".join(f"{k}={v}" for k, v in por_problema.items()))

    detalles = 0
    if con_detalle:
        ids = [c.get("id") for c in contactos] if detalle_todos else marcados
        print(f"Bajando el detalle de {len(ids)} contactos (~{len(ids) * 0.9 / 60:.0f} min)…")
        mail_de = {c.get("id"): c.get("email") for c in contactos}
        for i, cid in enumerate(ids, 1):
            try:
                d = detalle_de(cid)
            except Exception as e:
                filas.append({"id": cid, "email": mail_de.get(cid, ""), "problema": "detalle no disponible", "propuesta": "reintentar", "detalle": str(e)[:80]})
                continue
            detalles += 1
            for prob, prop, det in revisar_detalle(d):
                filas.append({"id": cid, "email": mail_de.get(cid, ""), "problema": prob, "propuesta": prop, "detalle": det})
                por_problema[prob] = por_problema.get(prob, 0) + 1
            if i % 100 == 0:
                print(f"  {i}/{len(ids)}")

    filas.sort(key=lambda f: (f["problema"], str(f["email"])))
    csv_path = os.path.join(AQUI, f"perfit-depuracion-{sello}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "email", "problema", "propuesta", "detalle"], delimiter=";")
        w.writeheader()
        w.writerows(filas)
    resumen = {"fecha": sello, "contactos_en_cuenta": total, "contactos_revisados": len(contactos), "muestra": tope,
               "estados": estados, "observaciones": len(filas), "contactos_marcados": len(set(f["id"] for f in filas)),
               "por_problema": por_problema, "detalles_bajados": detalles, "segundos": round(time.time() - t0),
               "nota": "Solo lectura: nada se modificó en Perfit. El CSV con mails queda local (no va al repo)."}
    json_path = os.path.join(AQUI, f"perfit-depuracion-{sello}-resumen.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(resumen, fh, ensure_ascii=False, indent=2)
    print(f"\nEscrito: {csv_path} (con mails: no va al repo)\n         {json_path}\nListo en {time.time() - t0:.0f} s. Nada se modificó en Perfit.")


if __name__ == "__main__":
    main()

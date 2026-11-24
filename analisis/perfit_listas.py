"""
perfit_listas.py — Inventario de las listas de Perfit, SOLO LECTURA (24/11/2026, reunión con Adri sobre las listas).

Qué hace (todo con GET; no crea, borra, fusiona ni modifica nada en Perfit):
  1. Baja todas las listas de la cuenta (id, nombre, fecha de creación, activos, totales).
  2. Para cada lista baja sus contactos (todos los estados) y arma, en memoria, qué mails están en qué listas.
     Con eso calcula, por lista, cuántos contactos están SOLO en esa lista y cuántos se repiten en otras, y el total
     de contactos únicos de la cuenta.
  3. Clasifica cada lista por el nombre (reglas de palabras, abajo) en las familias acordadas y propone qué hacer con ella:
     conservar · fusionar en «Total» · archivar. La clasificación es automática y hay que revisarla en la reunión.
  4. Prueba el export de contactos: qué campos trae el listado (GET /contacts) y el detalle (GET /contacts/{id}), y cuánto
     tarda bajar la cuenta entera.
Escribe en esta carpeta: perfit-listas-<fecha>.csv (una fila por lista) y perfit-listas-<fecha>.json (resumen, tiempos,
campos vistos). NUNCA escribe mails ni nombres de personas: solo conteos y nombres de listas. La clave no se imprime.

Cómo correrlo (desde fva-transcripcion):
    python analisis/perfit_listas.py              # inventario completo
    python analisis/perfit_listas.py --solo-listas # solo el listado de listas (sin bajar contactos)
    python analisis/perfit_listas.py --muestra 5   # baja los contactos de 5 listas nada más, para probar
    python analisis/perfit_listas.py --detalle 50  # además mide cuánto tarda GET /contacts/{id} en 50 contactos (para estimar la bajada completa)
Claves: PERFIT_API_KEY y PERFIT_CUENTA en el entorno o en %USERPROFILE%\\.fva\\secrets.toml (las carga secretos.py de
ChatbotVVAA, que tiene que estar en la carpeta hermana ../ChatbotVVAA). Usa perfit._req del mismo repo.
Fuente de la API: developers.myperfit.com (Contacts API: GET /{cuenta}/{namespace} y /{id}; paginación offset/limit).
"""
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
CHATBOT = os.path.normpath(os.path.join(AQUI, "..", "..", "ChatbotVVAA"))
sys.path.insert(0, CHATBOT)
import perfit      # noqa: E402  (conector del proyecto: _req pone el Bearer y nunca imprime la clave)
import secretos    # noqa: E402

PAGINA = 1000          # se pide así; si Perfit devuelve menos, se pagina con lo que dé
PAUSA = 0.15           # segundos entre pedidos, para no provocar 503/429
REINTENTOS = 4

# ---------------- Clasificación por nombre ----------------
# Orden importa: la primera familia cuyo patrón coincide gana. Patrones sobre el nombre sin tildes, en minúsculas.
FAMILIAS = [
    ("segmento automático de Perfit", r"^(contactos (sin actividad|inutilizables|con actividad|nuevos)|compradores - \d)"),
    ("frase del día", r"frase"),
    ("histórico/copia completa", r"todos los contactos|historic|unificad|aperturas|lectores de mails|activos 9/2023|listado mails|^lista cck$|prueba"),
    ("docentes/Presencia", r"presencia|\bppe\b|\bpvc\b|docente|certificad|sos vos|escuela|educaci|bienestar en red|jujuy|comunidad pp|aprende|^a_|^b_|vaovao"),
    ("campaña de donación", r"donante|donaci|donacion|\bdona\b|campa(n|ñ)a (confiar|detenernos|responder)"),
    ("producto o tienda", r"tienda|comprador|woocommerce|libro|grabad|asincr|customtriggers"),
    ("newsletter", r"boletin|newsletter|circulo de gratitud|ecos"),
    ("equipo", r"equipo|colaboradores|operaciones va|facilitador"),
    ("evento o retiro", r"retiro|evento|taller|zoom|follow|inscript|yuimaaru|noche de la gratitud|mes de la gratitud|ronda|club|yoga|pausa|constelacion|grehan|cosecha|intensamente|envejecer|estres|streaming|anfitrion|espiral|padrenuestro|danzar|musica del silencio|fuerza vital|hijo|abuelos|huella|poder|gratitud|encuentro|curso|seminario|jornada|conferencia|charla|retreat|workshop|camino|meditaci|respirar"),
]
ANIO_RE = re.compile(r"(20[12]\d)")


def _sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower().strip()


def clasificar(lista, hoy):
    """Devuelve (familia, propuesta, criterio). Familias del modelo: evento o retiro pasado · campaña de donación · producto o
    tienda · docentes/Presencia · frase del día · newsletter · histórico/copia completa · otra. Propuestas: conservar ·
    fusionar en «Total» · archivar."""
    nombre = _sin_tildes(lista.get("name"))
    total = int(lista.get("totalContacts") or 0)
    creada = (lista.get("created") or "")[:10]
    anio_nombre = ANIO_RE.search(nombre)
    anio = int(anio_nombre.group(1)) if anio_nombre else (int(creada[:4]) if creada[:4].isdigit() else None)
    familia = "otra"
    for fam, patron in FAMILIAS:
        if re.search(patron, nombre):
            familia = fam
            break
    if familia == "evento o retiro":
        familia = "evento o retiro pasado" if (anio or 0) <= hoy.year - 1 else "otra"
        if familia == "otra":
            return familia, "conservar", f"evento vigente ({anio}): revisar al terminar"
    if familia == "segmento automático de Perfit":
        return "otra", "conservar", "segmento automático: lo mantiene Perfit, no se puede borrar"
    if familia == "equipo":
        return "otra", "conservar", "lista interna del equipo: unificar en una sola"
    if total <= 1 and familia not in ("frase del día",):
        return familia, "archivar", f"{total} contacto(s): no hace falta una lista"
    if familia == "frase del día":
        return familia, "conservar", "maestra «Frase del día» (la activa: Frases del Dia-activos; las demás, fusionar en esa)"
    if familia == "newsletter":
        return familia, "fusionar en «Total»", "destinatarios del newsletter: van a la maestra Total"
    if familia == "histórico/copia completa":
        return familia, "fusionar en «Total»", "copia o segmento viejo: sus contactos ya están en la base; después archivar"
    if familia == "docentes/Presencia":
        return familia, "archivar", "otro programa que comparte la cuenta: decidir con Beto si Presencia sigue en Perfit"
    if familia == "campaña de donación":
        if "oct/2026" in nombre or "2026" in nombre:
            return familia, "conservar", "depuración de Julián (2026): segmento vivo de donantes"
        return familia, "fusionar en «Total»", "donantes partidos por mes o monto (viejos): ya existe DONANTES OCT/2026"
    if familia == "producto o tienda":
        if "integraci" in (lista.get("description") or "").lower() or nombre.startswith("contactos de tienda nube") or nombre.startswith("compradores de tienda nube"):
            return familia, "conservar", "lista de la integración de Tiendanube"
        return familia, "fusionar en «Total»", "compradores: van a la maestra Total (si se quiere segmentar, un interés, no una lista)"
    if familia == "evento o retiro pasado":
        return familia, "fusionar en «Total»", f"evento pasado ({anio}): sus contactos van a Total y la lista se archiva"
    return familia, "revisar", "no se pudo clasificar por el nombre: preguntar a Adri"


# ---------------- API ----------------
def _get(ruta, params=None):
    q = ("?" + urllib.parse.urlencode(params)) if params else ""
    ultimo = None
    for i in range(REINTENTOS):
        try:
            r = perfit._req("GET", ruta + q, timeout=120)
            time.sleep(PAUSA)
            return r
        except RuntimeError as e:
            ultimo = e
            if any(c in str(e) for c in (" 429 ", " 503 ", " 502 ", " 504 ")):
                time.sleep(5 * (i + 1))
                continue
            raise
    raise ultimo


def contactos_de(lista_id=None, limite=PAGINA, tope=None):
    """Baja los contactos (todos los estados) de una lista, o de la cuenta si lista_id es None. Devuelve (lista de dicts, claves vistas)."""
    out, offset, claves = [], 0, set()
    while True:
        params = {"offset": offset, "limit": limite, "sortby": "id", "sortdir": "asc"}
        if lista_id is not None:
            params["filter[list]"] = lista_id
        r = _get("/contacts", params)
        datos = r.get("data") or []
        for c in datos:
            claves.update(c.keys())
        out.extend(datos)
        pag = r.get("paging") or {}
        total = int(pag.get("total") or 0)
        offset += len(datos)
        if not datos or offset >= total or (tope and offset >= tope):
            return out, claves, total
        if limite != len(datos) and len(datos) < limite:
            limite = len(datos)   # Perfit recortó la página: seguir con ese tamaño


def main():
    secretos.cargar_al_entorno(avisar=True)
    if not (os.environ.get("PERFIT_API_KEY") or "").strip() or not (os.environ.get("PERFIT_CUENTA") or "").strip():
        print("Faltan PERFIT_API_KEY o PERFIT_CUENTA (entorno o %USERPROFILE%\\.fva\\secrets.toml). No se hizo nada.")
        return 1
    solo_listas = "--solo-listas" in sys.argv
    muestra = int(sys.argv[sys.argv.index("--muestra") + 1]) if "--muestra" in sys.argv else None
    hoy = dt.date.today()
    sello = hoy.isoformat()
    resumen = {"fecha": dt.datetime.now().isoformat(timespec="seconds"), "cuenta": os.environ.get("PERFIT_CUENTA"),
               "solo_lectura": True, "pedidos_http": 0, "tiempos_seg": {}, "campos": {}, "avisos": []}

    t0 = time.time()
    listas = perfit.listas()
    resumen["tiempos_seg"]["listas"] = round(time.time() - t0, 1)
    resumen["listas_total"] = len(listas)
    if listas:
        resumen["campos"]["lista (GET /lists)"] = sorted(listas[0].keys())
    print(f"{len(listas)} listas en la cuenta ({resumen['tiempos_seg']['listas']} s)")

    # Qué trae un contacto: el listado y el detalle (solo las CLAVES, nunca los valores)
    t0 = time.time()
    r = _get("/contacts", {"offset": 0, "limit": 1})
    total_cuenta = int((r.get("paging") or {}).get("total") or 0)
    resumen["contactos_total_segun_perfit"] = total_cuenta
    d0 = (r.get("data") or [{}])[0]
    resumen["campos"]["contacto en el listado (GET /contacts)"] = sorted(d0.keys())
    if d0.get("id") is not None:
        det = _get(f"/contacts/{d0['id']}")
        dd = det.get("data") or {}
        resumen["campos"]["contacto en el detalle (GET /contacts/{id})"] = sorted(dd.keys())
        resumen["campos"]["tipos del detalle"] = {k: type(v).__name__ for k, v in dd.items()}
    resumen["tiempos_seg"]["prueba_campos"] = round(time.time() - t0, 1)
    # ¿Cuánto tardaría bajar el detalle (nombre, estado, listas, alta) de TODA la cuenta? Se mide con una muestra de ids.
    n_det = int(sys.argv[sys.argv.index("--detalle") + 1]) if "--detalle" in sys.argv else 0
    if n_det:
        ids = [c.get("id") for c in (_get("/contacts", {"offset": 0, "limit": n_det}).get("data") or []) if c.get("id") is not None]
        t0 = time.time()
        for cid in ids:
            _get(f"/contacts/{cid}")
        por_contacto = (time.time() - t0) / max(len(ids), 1)
        resumen["detalle_muestra"] = {"contactos": len(ids), "seg_por_contacto": round(por_contacto, 3),
                                      "horas_estimadas_cuenta_entera": round(por_contacto * total_cuenta / 3600, 2)}
        print(f"  detalle: {len(ids)} contactos en {round(por_contacto*len(ids),1)} s -> {resumen['detalle_muestra']['horas_estimadas_cuenta_entera']} h para {total_cuenta}")
    for k, v in resumen["campos"].items():
        print(f"  {k}: {v}")
    print(f"  contactos en la cuenta según paging.total: {total_cuenta}")

    filas = []
    if solo_listas:
        for l in listas:
            fam, prop, crit = clasificar(l, hoy)
            filas.append({"id": l.get("id"), "nombre": l.get("name"), "creada": (l.get("created") or "")[:10],
                          "activos": l.get("activeContacts"), "totales": l.get("totalContacts"), "bajados": "", "solo_en_esta": "",
                          "en_otras": "", "familia": fam, "propuesta": prop, "criterio": crit})
    else:
        # Bajar la cuenta entera una vez (prueba de export: cuánto tarda) y por lista (para la pertenencia)
        t0 = time.time()
        todos, claves, _ = contactos_de(None)
        resumen["tiempos_seg"]["export_cuenta_entera"] = round(time.time() - t0, 1)
        resumen["contactos_bajados_cuenta"] = len(todos)
        resumen["contactos_unicos_por_email"] = len({(c.get("email") or "").lower() for c in todos if c.get("email")})
        estados = {}
        for c in todos:
            estados[str(c.get("state"))] = estados.get(str(c.get("state")), 0) + 1
        resumen["contactos_por_estado"] = estados
        print(f"  cuenta entera: {len(todos)} contactos en {resumen['tiempos_seg']['export_cuenta_entera']} s; estados: {estados}")

        pertenencia = {}     # email -> set(ids de lista)
        bajados = {}
        t0 = time.time()
        objetivo = listas[:muestra] if muestra else listas
        for i, l in enumerate(objetivo, 1):
            lid = l.get("id")
            cs, _, tot = contactos_de(lid)
            bajados[lid] = len(cs)
            for c in cs:
                e = (c.get("email") or "").lower()
                if e:
                    pertenencia.setdefault(e, set()).add(lid)
            print(f"  [{i}/{len(objetivo)}] {l.get('name')!r}: {len(cs)} contactos (Perfit dice total {l.get('totalContacts')}, paging {tot})")
        resumen["tiempos_seg"]["contactos_por_lista"] = round(time.time() - t0, 1)
        resumen["contactos_unicos_en_listas"] = len(pertenencia)
        sin_lista = {(c.get("email") or "").lower() for c in todos if c.get("email")} - set(pertenencia)
        resumen["contactos_sin_ninguna_lista"] = len(sin_lista)
        for l in listas:
            lid = l.get("id")
            fam, prop, crit = clasificar(l, hoy)
            solo = sum(1 for e, s in pertenencia.items() if lid in s and len(s) == 1)
            repetidos = sum(1 for e, s in pertenencia.items() if lid in s and len(s) > 1)
            filas.append({"id": lid, "nombre": l.get("name"), "creada": (l.get("created") or "")[:10],
                          "activos": l.get("activeContacts"), "totales": l.get("totalContacts"), "bajados": bajados.get(lid, ""),
                          "solo_en_esta": solo if lid in bajados else "", "en_otras": repetidos if lid in bajados else "",
                          "familia": fam, "propuesta": prop, "criterio": crit})

    por_familia, por_propuesta = {}, {}
    for f in filas:
        por_familia[f["familia"]] = por_familia.get(f["familia"], 0) + 1
        por_propuesta[f["propuesta"]] = por_propuesta.get(f["propuesta"], 0) + 1
    resumen["listas_por_familia"] = por_familia
    resumen["listas_por_propuesta"] = por_propuesta

    csv_path = os.path.join(AQUI, f"perfit-listas-{sello}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()), delimiter=";")
        w.writeheader()
        w.writerows(sorted(filas, key=lambda f: -(int(f["totales"] or 0))))
    json_path = os.path.join(AQUI, f"perfit-listas-{sello}.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(resumen, fh, ensure_ascii=False, indent=2)
    print(f"\nEscrito: {csv_path}\n         {json_path}")
    print(json.dumps({k: v for k, v in resumen.items() if k != "campos"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

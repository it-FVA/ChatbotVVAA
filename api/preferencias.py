"""Preferencias del chat por persona (2/12, pedido de Franco). Reemplazan al interruptor «Solo Br. David» por un panel de parámetros
que el modelo aplica en cada mensaje. Viven en `usuarios.preferencias` (jsonb parcial; migración 20261202_1714_preferencias_chat) y la
web las lee y guarda con GET/PUT /chat/preferencias (api/chat_rutas.py).

El contrato con la web es fijo: las 10 claves de PREFERENCIAS_DEFECTO y sus valores permitidos (OPCIONES). La web implementa el panel
en paralelo con este mismo contrato: no cambiar claves ni valores sin avisar.

Qué hace cada cosa:
  normalizar(d)            completa con los defaults y valida (ValueError con mensaje claro si un valor no está permitido)
  popes()                  los demás autores del corpus («los popes», palabra de Beto): autores con >= 100 fragmentos que no sean
                           palabra de Br. David, ordenados por cantidad; con caché mientras el corpus cargado sea el mismo
  opciones()               lo que la web necesita para el panel: popes, canales, listas de valores y una explicación por clave
  nota_para_el_modelo(p)   el system adicional «PREFERENCIAS DE ESTA PERSONA»: solo lo que no es default, con instrucciones concretas
  de(usuario)              las preferencias guardadas de esa persona, ya normalizadas (sin base: los defaults)
La aplicación en el chat está en api/chat.py (generar) y en nucleo.buscar (filtro `autores`).
"""
import logging

import nucleo
import db

log = logging.getLogger("api")

MIN_FRAGMENTOS_POPE = 100     # un autor entra en la lista de popes con al menos estos fragmentos en el corpus

PREFERENCIAS_DEFECTO = {
    "solo_david": False,        # solo palabra de Br. David (el filtro de procedencia del 13/11)
    "autores": [],              # nombres de popes permitidos (los demás autores del corpus); [] = todos. Se ignora si solo_david
    "citas": "textuales",       # "textuales" | "adaptadas"
    "idioma_citas": "original", # "original" | "es" | "en" | "de"
    "canal_defecto": "",        # "" | uno de nucleo.CANALES_CHAT
    "largo": "normal",          # "corto" | "normal" | "largo"
    "fuentes": "siempre",       # "siempre" | "a_pedido" (la web decide si muestra las tarjetas; la API no cambia)
    "pregunta_final": False,    # cerrar cada pieza con una pregunta que interpele
    "hashtags": "proponer",     # "proponer" | "nunca"
    "modo_campana": False,      # preferir proponer_campana cuando se piden varias piezas
}

# Valores permitidos de cada clave con lista cerrada (los booleanos y `autores` se validan aparte).
OPCIONES = {
    "citas": ["textuales", "adaptadas"],
    "idiomas_citas": ["original", "es", "en", "de"],
    "largos": ["corto", "normal", "largo"],
    "fuentes": ["siempre", "a_pedido"],
    "hashtags": ["proponer", "nunca"],
}
_LISTA_DE = {"citas": "citas", "idioma_citas": "idiomas_citas", "largo": "largos", "fuentes": "fuentes", "hashtags": "hashtags"}
_BOOLEANAS = ("solo_david", "pregunta_final", "modo_campana")

# Una línea por clave, en castellano, para el modal de la web.
EXPLICACIONES = {
    "solo_david": "Buscar solo palabra de Br. David (directa, en coautoría o citada). Apagado: también los demás autores del corpus.",
    "autores": "Con el filtro de Br. David apagado, de qué otros autores (los popes) puede traer material; vacío es todos.",
    "citas": "Textuales: las citas van exactas, entre comillas. Adaptadas: puede adaptarlas al formato y lo aclara.",
    "idioma_citas": "Dejar cada cita en su idioma original o traducirla al español, inglés o alemán manteniendo la referencia.",
    "canal_defecto": "El canal que toma la pieza cuando no decís ninguno (vacío: el recuadro lo pregunta).",
    "largo": "Cuánto desarrolla cada respuesta: corto va a lo esencial, largo desarrolla completo.",
    "fuentes": "Siempre: las tarjetas de fuentes se muestran debajo de cada respuesta. A pedido: solo cuando las pedís.",
    "pregunta_final": "Cerrar cada pieza con una pregunta que interpele a quien la lee.",
    "hashtags": "Proponer hashtags en Instagram y Facebook, o no proponerlos nunca.",
    "modo_campana": "Cuando pedís varias piezas, armarlas como campaña (un proyecto con una pieza por canal).",
}

_NOMBRES_IDIOMA = {"es": "español", "en": "inglés", "de": "alemán"}


# ---------------- Normalización y validación ----------------
def _error(clave, valor, permitidos):
    lista = ", ".join(f"«{p}»" if p != "" else "vacío" for p in permitidos)
    return ValueError(f"El valor {valor!r} no sirve para «{clave}»; puede ser {lista}.")


def normalizar(d, autores_validos=None, estricto=False):
    """Las 10 claves completas: lo que viene en `d` validado, lo demás con el default. Las claves desconocidas se ignoran.
    ValueError (mensaje claro, para el 400 de la ruta) si un valor no está permitido.
    autores_validos: nombres de popes admitidos; con estricto=True un nombre desconocido es error, si no se descarta en silencio
    (un autor que bajó de los 100 fragmentos no rompe las preferencias guardadas). None = no se controlan los nombres."""
    d = dict(d or {})
    out = dict(PREFERENCIAS_DEFECTO)
    out["autores"] = []
    for k in _BOOLEANAS:
        if k in d and d[k] is not None:
            if not isinstance(d[k], bool):
                raise _error(k, d[k], ["true", "false"])
            out[k] = d[k]
    for k, lista in _LISTA_DE.items():
        if k in d and d[k] is not None:
            v = str(d[k]).strip().lower()
            if v not in OPCIONES[lista]:
                raise _error(k, d[k], OPCIONES[lista])
            out[k] = v
    if d.get("canal_defecto") is not None and "canal_defecto" in d:
        v = str(d["canal_defecto"]).strip().lower()
        if v not in nucleo.CANALES_CHAT + [""]:
            raise _error("canal_defecto", d["canal_defecto"], [""] + nucleo.CANALES_CHAT)
        out["canal_defecto"] = v
    if d.get("autores") is not None and "autores" in d:
        if not isinstance(d["autores"], (list, tuple)) or not all(isinstance(a, str) for a in d["autores"]):
            raise ValueError("«autores» tiene que ser una lista de nombres (los de la lista de popes).")
        nombres = []
        for a in d["autores"]:
            a = " ".join(a.split())
            if not a or a in nombres:
                continue
            if autores_validos is not None and a not in autores_validos:
                if estricto:
                    raise ValueError(f"El autor «{a}» no está en la lista de popes del corpus.")
                continue
            nombres.append(a)
        out["autores"] = nombres
    return out


# ---------------- Popes: los demás autores del corpus ----------------
_POPES = {"frs": None, "lista": []}


# (3/12, Franco) Cómo se muestra un pope cuando el nombre del corpus queda corto. El valor que se guarda sigue siendo `nombre`.
ETIQUETAS_POPES = {"León XIV": "Papa León XIV"}


def popes():
    """[{nombre, fragmentos}] de los autores del corpus con >= MIN_FRAGMENTOS_POPE fragmentos que NO son palabra de Br. David
    (nucleo._es_de_david: directa, coautoría, cita o mixta quedan afuera; también «sin autor»), ordenados por fragmentos desc y
    nombre. Caché mientras nucleo._FRS sea la misma lista (en la API el corpus se carga una vez al arrancar). Sin corpus: []."""
    try:
        frs = nucleo._FRS if nucleo._FRS is not None else nucleo.cargar()[0]
    except Exception as e:
        log.warning("popes: no pude cargar el corpus: %s", e)
        return []
    if frs is _POPES["frs"]:
        return list(_POPES["lista"])
    conteo = {}
    for f in frs:
        if nucleo._es_de_david(f):
            continue
        a = " ".join((f.get("autor") or "").split())
        if not a or a == "—" or "institucional" in a.lower():   # (2/12) la voz institucional no es un pope: no se ofrece
            continue
        conteo[a] = conteo.get(a, 0) + 1
    lista = [{"nombre": a, "fragmentos": n, **({"etiqueta": ETIQUETAS_POPES[a]} if a in ETIQUETAS_POPES else {})}
             for a, n in conteo.items() if n >= MIN_FRAGMENTOS_POPE]
    lista.sort(key=lambda x: (-x["fragmentos"], x["nombre"].lower()))
    _POPES["frs"], _POPES["lista"] = frs, lista
    return list(lista)


def nombres_popes():
    return [p["nombre"] for p in popes()]


def opciones():
    """Lo que la web necesita para el panel (la parte `opciones` de GET /chat/preferencias)."""
    return {"autores": popes(), "canales": list(nucleo.CANALES_CHAT), "idiomas_citas": list(OPCIONES["idiomas_citas"]),
            "largos": list(OPCIONES["largos"]), "citas": list(OPCIONES["citas"]), "fuentes": list(OPCIONES["fuentes"]),
            "hashtags": list(OPCIONES["hashtags"]), "explicaciones": dict(EXPLICACIONES)}


# ---------------- Lo que ve el modelo ----------------
def nota_para_el_modelo(p):
    """El system adicional con las preferencias que NO son default, como instrucciones concretas. "" si todo es default.
    No cubre solo_david (el chat ya inserta su propio system y fuerza el filtro en buscar_material) ni fuentes (es de la web)."""
    p = normalizar(p)
    lineas = []
    if p["autores"] and not p["solo_david"]:
        lineas.append("- Autores: la persona eligió trabajar con la palabra de Br. David y de " + ", ".join(p["autores"])
                      + "; el material que recibas ya viene filtrado así. No busques ni cites a otros autores y, si no hay material, decilo.")
    if p["citas"] == "adaptadas":
        lineas.append("- Citas adaptadas: podés adaptar una cita al formato o al largo de la pieza (recortarla, cambiar una palabra para que "
                      "cierre), siempre fiel al sentido, y lo aclarás en la misma pieza o respuesta («cita adaptada»). Nunca inventes una cita.")
    # (citas textuales es el default y ya es la regla general del system: no se repite acá)
    if p["idioma_citas"] != "original":
        lineas.append(f"- Idioma de las citas: traducí cada cita al {_NOMBRES_IDIOMA[p['idioma_citas']]} manteniendo la referencia "
                      "(autor y fuente) y aclarando en una palabra que es traducción; podés dejar el original aparte si ayuda.")
    if p["largo"] == "corto":
        lineas.append("- Largo corto: respondé con lo esencial en pocas líneas (una idea, una cita, una fuente); sin introducciones ni cierres largos.")
    elif p["largo"] == "largo":
        lineas.append("- Largo largo: desarrollá completo, con contexto, varias citas con fuente y un cierre; no te quedes en lo esencial.")
    if p["pregunta_final"]:
        lineas.append("- Pregunta final: toda pieza (posteo, frase, entrada, newsletter) termina con una pregunta que interpele a quien la lee.")
    if p["hashtags"] == "nunca":
        lineas.append("- Hashtags: no propongas hashtags en ninguna pieza; dejá el campo hashtags vacío en proponer_publicacion y proponer_campana.")
    if p["modo_campana"]:
        lineas.append("- Modo campaña: cuando pidan varias piezas (más de una, o para varios canales), armalas con proponer_campana y no con "
                      "proponer_publicacion una por una; si no dijeron cuántas piezas ni para qué canales, preguntalo antes.")
    if p["canal_defecto"]:
        lineas.append(f"- Canal por defecto: si la persona no dice el canal, la pieza va a {p['canal_defecto']} (pasalo así en proponer_publicacion).")
    if not lineas:
        return ""
    return "PREFERENCIAS DE ESTA PERSONA (las eligió en su panel; cumplilas en cada respuesta):\n" + "\n".join(lineas)


# ---------------- Las de una persona ----------------
def de(usuario):
    """Las preferencias guardadas de la persona, normalizadas y con los popes que ya no existen descartados. Sin base o con error: los defaults."""
    try:
        guardadas = db.preferencias_de(usuario)
    except Exception as e:
        log.warning("preferencias de %s: %s", usuario, e)
        guardadas = {}
    try:
        return normalizar(guardadas, autores_validos=nombres_popes() if guardadas.get("autores") else None)
    except ValueError as e:        # algo guardado a mano que ya no vale: no frena el chat
        log.warning("preferencias de %s inválidas (%s): se usan los defaults", usuario, e)
        return normalizar({})

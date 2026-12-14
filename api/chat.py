"""Chat con streaming, sobre el cerebro (nucleo.py) sin modificarlo.

Qué hace: lo mismo que nucleo.responder_con_pieza (la función que usa el chat), paso por paso:
  1. arma los mensajes (system_msg, nota de idioma, material ya encontrado en la charla),
  2. primera llamada al modelo con las mismas herramientas (nucleo.TOOLS): buscar_material,
     proponer_publicacion, pedir_recorte, estado_recortes, analizar_corpus,
  3. ejecuta las herramientas con nucleo._ejecutar_tool (mismas redes de seguridad: autor pedido, duración),
  4. segunda llamada al modelo, PERO con stream=True: el texto sale a medida que llega.
y va emitiendo eventos: estado → fuentes (tarjetas) → pieza → campana → texto (deltas) → fin.

NOTA DE MANTENIMIENTO: los pasos 1-3 están copiados de nucleo.responder_con_pieza (versión del 21/10) porque
en esta fase nucleo.py no se toca. Si esa función cambia, cambiar acá también; el plan (fase 2) prevé
compararlas con el set dorado y, después, que nucleo tenga su propia versión con streaming.

Quién pide (firma los recortes que pide el bot y el uso de OpenAI): el usuario viaja como parámetro a nucleo._ejecutar_tool y,
para las llamadas al modelo, como ContextVar (`with nucleo.como(usuario)`). (3/11) Hasta el 3/11 era una variable global de
nucleo bajo un candado, así que las herramientas de todas las personas corrían de a una.
"""
import json, re, logging

import nucleo
import db
from . import campana as _campana   # (8/11, Beto) modo campaña: Proyecto + un borrador por canal
from . import preferencias as _prefs   # (2/12, Franco) preferencias del panel del chat, aplicadas en cada mensaje

log = logging.getLogger("api")


# ---------------- Tarjetas (lo que hoy dibuja app.render_mats) ----------------
def _citadas(mats, texto):
    """(16/10) Qué tarjetas citó el bot (el título aparece en el texto)."""
    t = (texto or "").lower()
    out = set()
    for i, r in enumerate(mats):
        tit = (r.get("titulo") or "").strip().lower()
        if len(tit) >= 12 and tit[:40] in t:
            out.add(i)
    return out


def tarjetas(mats, idioma="es", texto=""):
    """Las fuentes como JSON para la interfaz: campos de nucleo + traducción (en/de) + estado de los recortes
    por tramo (horizontal/vertical, como los botones de recorte) + si fue citada en la respuesta."""
    mats = mats or []
    trads = []
    if idioma in ("en", "de"):
        try:
            trads = nucleo.traducir_tarjetas(mats, idioma)
        except Exception:
            trads = []
    clips = []
    try:
        clips = db.clips_de([r.get("doc") for r in mats if r.get("fuente") == "youtube" and r.get("inicio_ms") is not None])
    except Exception:
        clips = []
    por_tramo = {(c["video_id"], int(c["inicio_ms"]), int(c["fin_ms"]), c["formato"]): c for c in clips}
    cit = _citadas(mats, texto)
    out = []
    for n, r in enumerate(mats):
        t = {k: r.get(k) for k in ("tag", "titulo", "texto", "autor", "fuente", "url", "doc", "score",
                                   "inicio_ms", "fin_ms", "pagina", "ir", "procedencia", "autor_real", "nota")}
        t["citada"] = n in cit
        tr = trads[n] if n < len(trads) else {}
        t["traduccion"] = tr or None
        if r.get("fuente") == "youtube" and r.get("inicio_ms") is not None and r.get("fin_ms"):
            ini, fin = int(r["inicio_ms"]), int(r["fin_ms"])
            t["recortes"] = {f: ({"id": c["id"], "estado": c.get("estado"), "url": c.get("url"), "error": c.get("error")}
                                 if (c := por_tramo.get((r.get("doc"), ini, fin, f))) else None)
                             for f in ("horizontal", "vertical")}
        out.append(t)
    return out


# ---------------- Segunda llamada con streaming ----------------
def _chat_stream(cl, messages, max_tokens=None, temperature=None, reasoning_effort="none"):
    """Igual que nucleo._chat (mismos reintentos y misma memoria de parámetros no soportados, compartida
    con nucleo), pero con stream=True. Devuelve el iterador de chunks de OpenAI."""
    modelo = nucleo._modelo()
    while True:
        skip = nucleo._param_no_soportado.get(modelo, set())
        kwargs = {"model": modelo, "messages": messages, "stream": True}
        if reasoning_effort is not None and "reasoning_effort" not in skip:
            kwargs["reasoning_effort"] = reasoning_effort
        if temperature is not None and "temperature" not in skip:
            kwargs["temperature"] = temperature
        if max_tokens is not None:
            nombre = "max_tokens" if modelo in nucleo._usa_max_tokens_viejo else "max_completion_tokens"
            kwargs[nombre] = max_tokens
        try:
            return cl.chat.completions.create(**kwargs)
        except Exception as e:
            s = str(e)
            bad = None
            for pat in (r"Unsupported parameter: '([^']+)'", r"Unsupported value: '([^']+)'", r"'param': '([^']+)'"):
                mm = re.search(pat, s)
                if mm:
                    bad = mm.group(1)
                    break
            if bad == "max_completion_tokens":
                nucleo._usa_max_tokens_viejo.add(modelo)
                continue
            if bad == "max_tokens":
                nucleo._usa_max_tokens_viejo.discard(modelo)
                continue
            if bad and bad not in skip:
                skip = set(skip)
                skip.add(bad)
                nucleo._param_no_soportado[modelo] = skip
                continue
            raise


def _deltas(stream):
    for chunk in stream:
        try:
            d = chunk.choices[0].delta.content
        except (AttributeError, IndexError):
            d = None
        if d:
            yield d


# ---------------- El generador de eventos ----------------
def historial_de(mensajes):
    """Antes de llamar a nucleo: role, content y mats de cada mensaje guardado."""
    return [{"role": m.get("role", "user"), "content": m.get("content", ""), "mats": m.get("mats")}
            for m in (mensajes or [])]


def generar(historial, idioma=None, usuario="", solo_david=False, prefs=None):
    """Generador de eventos (nombre, datos). Réplica de nucleo.responder_con_pieza con la segunda llamada en streaming.
    idioma: 'en'/'de' agrega la nota de cuenta; None o 'es' no.
    solo_david (13/11): filtro «solo Br. David» prendido por la persona (compatibilidad: True pisa la preferencia guardada).
    prefs (2/12, Franco): las preferencias del panel (api/preferencias.py, ya normalizadas o parciales): un system adicional con lo
    que no es default, el filtro solo_david / autores (popes) en buscar_material, el canal por defecto y «hashtags nunca» en las piezas."""
    prefs = _prefs.normalizar(prefs)
    if solo_david:
        prefs["solo_david"] = True
    solo_david = prefs["solo_david"]
    mensajes = [{"role": "system", "content": nucleo.system_msg()}] + [
        {"role": m["role"], "content": m["content"]} for m in historial]
    if idioma in nucleo._NOTA_IDIOMA:
        mensajes.insert(1, {"role": "system", "content": nucleo._NOTA_IDIOMA[idioma]})
    nota_prefs = _prefs.nota_para_el_modelo(prefs)
    if nota_prefs:
        mensajes.insert(1, {"role": "system", "content": nota_prefs})
    if solo_david:
        mensajes.insert(1, {"role": "system", "content": "La persona activó el filtro «solo Br. David»: todo el material que recibas es palabra de Br. David (directa, en coautoría, citada o mezclada con un tercero). No busques facilitadores y, si no hay material, decilo."})
    prev_mats = None
    for m in reversed(historial):
        if m.get("role") == "assistant" and m.get("mats"):
            prev_mats = m["mats"]
            break
    usuarios = [m["content"] for m in historial if m["role"] == "user"]
    otra = bool(usuarios) and nucleo.pide_otra(usuarios[-1])    # (15/12, Julián) «otra»: DISTINTA de todo lo ya mostrado
    if otra and prev_mats:
        nota = nucleo.nota_ya_mostrado(historial)
        mensajes.append({"role": "system", "content": nucleo.NOTA_OTRA + ("\n" + nota if nota else "")})
    elif prev_mats:
        try:
            ref = nucleo.contexto(prev_mats).replace(
                "MATERIAL DISPONIBLE (usá solo esto):",
                "MATERIAL YA ENCONTRADO en esta conversación (real, citalo tal cual "
                "sin volver a buscar si alcanza para lo que se pide):")
            mensajes.append({"role": "system", "content": ref})
        except Exception:
            pass
    query = usuarios[-1] if usuarios else ""
    autor_hint = None
    for _m in reversed(usuarios):
        if re.search(r"\b(cualquier|cualquiera|todos|todas|no importa)\b", _m.lower()):
            break
        _a = nucleo._detectar_autor(_m)
        if _a:
            autor_hint = _a
            break
    dur_hint = nucleo._detectar_duracion_max(" ".join(usuarios[-2:]))
    mostrar, pieza, campana = [], None, None
    cl = nucleo._get_client()
    yield "estado", {"texto": "pensando"}
    try:
        with nucleo.como(usuario):
            resp = nucleo._chat(cl, mensajes, tools=nucleo.TOOLS, tool_choice="auto", temperature=0.5, max_tokens=2500)
    except Exception as e:
        yield "texto", {"delta": f"Error llamando al modelo: {e}"}
        yield "fin", {"texto": f"Error llamando al modelo: {e}", "mats": [], "pieza": None, "campana": None, "query": query}
        return
    msg = resp.choices[0].message
    if not msg.tool_calls:
        texto = msg.content or ""
        yield "texto", {"delta": texto}
        yield "fin", {"texto": texto, "mats": [], "pieza": None, "campana": None, "query": query}
        return
    mensajes.append({"role": "assistant", "content": msg.content or "",
                     "tool_calls": [{"id": tc.id, "type": "function",
                                     "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                                    for tc in msg.tool_calls]})
    for tc in msg.tool_calls:
        try:
            args = json.loads(tc.function.arguments or "{}")
        except Exception:
            args = {}
        if tc.function.name == "buscar_material":
            if args.get("consulta"):
                query = args["consulta"]
            if autor_hint and not args.get("autor"):
                args["autor"] = autor_hint
            if dur_hint and not args.get("max_seg"):
                args["max_seg"] = dur_hint
            if solo_david:
                args["solo_david"] = True
            elif prefs["autores"]:
                args["autores"] = list(prefs["autores"])     # (2/12) popes elegidos: nucleo.buscar deja pasar a Br. David y a esos
            if otra or args.get("distinta"):
                args["excluir_fragmentos"] = nucleo.claves_mostradas(historial)     # (15/12, Julián) lo ya mostrado queda afuera
        elif tc.function.name == "proponer_publicacion":
            if not (args.get("canal") or "").strip() and prefs["canal_defecto"]:
                args["canal"] = prefs["canal_defecto"]      # (2/12) la persona no dijo canal: el de su panel
            if prefs["hashtags"] == "nunca":
                args["hashtags"] = ""
        elif tc.function.name == "proponer_campana" and prefs["hashtags"] == "nunca":
            for p in (args.get("piezas") or []):
                if isinstance(p, dict):
                    p["hashtags"] = ""
        yield "estado", {"texto": "buscando" if tc.function.name in ("buscar_material", "analizar_corpus") else "trabajando",
                         "herramienta": tc.function.name}
        with nucleo.como(usuario):      # sin candado: cada persona ejecuta sus herramientas en su propio hilo
            texto_tool, res = nucleo._ejecutar_tool(tc.function.name, args, usuario=usuario)
        if isinstance(res, dict) and res.get("__pieza__"):
            pieza = res["__pieza__"]
        elif isinstance(res, dict) and res.get("__campana__"):
            # (8/11, Beto) una sola campaña por respuesta; si la base falla, el modelo recibe el motivo y se lo cuenta a la persona
            if campana is None:
                with nucleo.como(usuario):
                    campana, texto_tool = _campana.crear(usuario, res["__campana__"])
            else:
                texto_tool = "Ya se guardó una campaña en esta respuesta."
        elif res:
            mostrar = res
        mensajes.append({"role": "tool", "tool_call_id": tc.id, "content": texto_tool})
    if mostrar:
        yield "fuentes", {"tarjetas": tarjetas(mostrar, idioma or "es")}
    if pieza:
        yield "pieza", pieza
    if campana:
        yield "campana", campana
    partes = []
    try:   # (sin nucleo.como: un `with` que abarca un yield se cierra en otro hilo; esta llamada en streaming no registra uso)
        for d in _deltas(_chat_stream(cl, mensajes, temperature=0.5, max_tokens=1300)):
            partes.append(d)
            yield "texto", {"delta": d}
    except Exception as e:
        partes = [f"Error llamando al modelo: {e}"]
        yield "texto", {"delta": partes[0]}
    texto = "".join(partes)
    yield "fin", {"texto": texto, "mats": mostrar, "pieza": pieza, "campana": campana, "query": query}


def responder(historial, idioma=None, usuario="", solo_david=False, prefs=None):
    """Sin streaming: consume el generador y devuelve lo mismo que nucleo.responder_con_pieza + los eventos."""
    fin = None
    for nombre, datos in generar(historial, idioma, usuario, solo_david, prefs=prefs):
        if nombre == "fin":
            fin = datos
    return fin or {"texto": "", "mats": [], "pieza": None, "campana": None, "query": ""}

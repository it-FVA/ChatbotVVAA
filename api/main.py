"""API HTTP del asistente de contenido · Vivir Agradecidos (fase 0, 21/10/2026).

Correr en local (desde la raíz del repo):   uvicorn api.main:app --reload
Documentación interactiva:                  http://127.0.0.1:8000/docs

Fase 0: login, sesión, chat con streaming y lecturas. Fase 1 (21/10, noche; api/recortes.py): «Mis recortes» con el editor
visual (editar, borrar, estilo por defecto). No publica ni aprueba todavía (fases 2 y 3 del plan
analisis/plan-interfaz-propia-2026-10.md, ahora en docs/analisis/). (La app de Streamlit se dio de baja el 2/11.)
"""
import os, json, logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from . import config, auth, roles as _roles, chat as _chat, campana as _campana, preferencias as _prefs

log = logging.getLogger("api")
config.cargar()                      # variables de entorno (y secrets.toml en local) ANTES de importar nucleo/db
import nucleo                        # noqa: E402
import db                            # noqa: E402


@asynccontextmanager
async def _vida(app):
    """El corpus (fragmentos.jsonl + embeddings) se carga UNA vez al arrancar y queda en memoria del proceso."""
    if os.environ.get("API_CARGAR_CORPUS", "1") != "0":
        frs, _ = nucleo.cargar()
        log.info("Corpus cargado: %d fragmentos", len(frs))
    if os.environ.get("API_PAPELERA", "1") != "0":
        _papelera_periodica()
    yield


def _papelera_periodica():
    """(5/11) La papelera de conversaciones (borrado definitivo a los 30 días) se vacía desde la API, al arrancar y una vez por día,
    en un hilo aparte. Antes lo hacía la cola; con la clave acotada la cola no borra `conversaciones` a propósito."""
    import threading, time

    def correr():
        while True:
            try:
                n = db.vaciar_papelera_vencida()
                if n:
                    log.info("papelera: %d conversaciones borradas definitivamente (más de %d días)", n, db.PAPELERA_DIAS)
            except Exception as e:
                log.warning("papelera: no pude vaciar: %s", e)
            time.sleep(24 * 3600)

    threading.Thread(target=correr, name="papelera", daemon=True).start()


app = FastAPI(title="Asistente · Vivir Agradecidos", version="0.2 (fase 1)", lifespan=_vida)

# (21/10, despliegue) La web en Vercel y la API en Render son dominios distintos: CORS con credenciales para los
# orígenes de CORS_ORIGENES (separados por coma). En local no se define y no hace falta (proxy de Vite).
_ORIGENES = [o.strip() for o in os.environ.get("CORS_ORIGENES", "").split(",") if o.strip()]
if _ORIGENES:
    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(CORSMiddleware, allow_origins=_ORIGENES, allow_credentials=True,
                       allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(Exception)
async def _error_inesperado(request: Request, exc: Exception):
    """(3/11) Toda excepción no prevista: se registra con el traceback y la web recibe un JSON con `detail` legible en vez
    del «Internal Server Error» pelado. Responde con los encabezados de CORS a mano: este handler corre por fuera del middleware."""
    log.exception("Error no controlado en %s %s", request.method, request.url.path)
    if isinstance(exc, RuntimeError) and str(exc).startswith("Supabase"):
        detalle = "No pude hablar con la base de datos (Supabase). Probá de nuevo en un momento; si sigue, avisá a Administración."
    else:
        detalle = f"Error inesperado en el servidor ({type(exc).__name__}). Probá de nuevo; si sigue, avisá a Administración con la hora."
    resp = JSONResponse({"detail": detalle}, status_code=500)
    origen = request.headers.get("origin")
    if origen and origen in _ORIGENES:
        resp.headers["Access-Control-Allow-Origin"] = origen
        resp.headers["Access-Control-Allow-Credentials"] = "true"
        resp.headers["Vary"] = "Origin"
    return resp


from . import recortes as _recortes   # noqa: E402  (importa db: va después de config.cargar())
from . import cuentas as _cuentas     # noqa: E402  (22/10: usuarios, lista blanca, administración)
app.include_router(_recortes.router)
from . import chat_rutas as _chat_rutas   # noqa: E402  (22/10, fase 2: renombrar/borrar conversaciones, descargas, pedir recorte, pieza a borrador/aprobación)
app.include_router(_chat_rutas.router)
app.include_router(_cuentas.router)
from . import salud as _salud          # noqa: E402
app.include_router(_salud.router)
from . import publicar_rutas as _pub   # noqa: E402  (22/10, fase 3: Publicar, Mis publicaciones, Aprobación; va después de chat_rutas por /publicaciones/modos)
app.include_router(_pub.router)
from . import admin_rutas as _admin_rutas   # noqa: E402  (22/10: Dashboard, Servicios y costos, Configuración de Administración)
app.include_router(_admin_rutas.router)
from . import metricas_rutas as _metricas_rutas   # noqa: E402  (8/11, Franco: pestaña Métricas de Administración, campañas y canales)
app.include_router(_metricas_rutas.router)
from . import proyectos as _proyectos   # noqa: E402  (22/10: carpetas colaborativas, compartir, «compartidos conmigo»)
app.include_router(_proyectos.router)
from . import newsletter_rutas as _newsletter   # noqa: E402  (22/10: el editor de Newsletter en la web)
app.include_router(_newsletter.router)
from . import frases as _frases                 # noqa: E402  (22/10: el calendario de la Frase del día en la web; 3/11: paquete api/frases/)
app.include_router(_frases.router)
from . import presencia_rutas as _presencia   # noqa: E402  (5/11: quién está mirando o editando una pieza o un recorte)
app.include_router(_presencia.router)
from . import plantillas_rutas as _plantillas   # noqa: E402  (14/12: plantillas de campaña; va después de publicar_rutas por /publicaciones/{id}/…)
app.include_router(_plantillas.router)


# ---------------- Modelos de entrada ----------------
class Login(BaseModel):
    usuario: str
    clave: str


class LoginGoogle(BaseModel):
    id_token: str


class Mensaje(BaseModel):
    texto: str
    stream: bool = False
    solo_david: Optional[bool] = None   # (13/11) filtro «solo Br. David». (2/12) Ahora vive en las preferencias de la persona
                                        # (GET/PUT /chat/preferencias); si viene acá, pisa la guardada solo para este mensaje.


# ---------------- Salud: GET /salud, /salud/servicios y /salud/historial viven en api/salud.py (22/10) ----------------


# ---------------- Login y sesión ----------------
@app.post("/login")
def login(datos: Login, resp: Response):
    """Usuario y contraseña contra la tabla `usuarios` (hash bcrypt). Es la única fuente de cuentas (3/11)."""
    if not _cuentas.tabla_disponible():
        raise HTTPException(503, "No puedo verificar la contraseña: falta la conexión con la base de usuarios (Supabase).")
    r = auth.login_clave(datos.usuario, datos.clave)
    if not r:
        raise HTTPException(401, "Usuario o contraseña incorrectos.")
    db.marcar_login(r["id"])
    auth.emitir(resp, r["usuario"], "clave")
    return auth.yo({"usuario": r["usuario"], "origen": "clave"})


@app.post("/login/google")
def login_google(datos: LoginGoogle, resp: Response):
    email = auth.verificar_google(datos.id_token)
    fila, ok, rol_tabla, motivo = auth.admitir_google(email)
    if not ok:
        raise HTTPException(403, f"La cuenta {email} no está habilitada: no es del dominio de la Fundación ni está en la lista blanca. Pedile a un admin que la agregue.")
    usuario = fila["usuario"] if fila else email
    if fila:
        db.marcar_login(fila["id"])
    auth.emitir(resp, usuario, "google", rol_tabla)
    return dict(auth.yo({"usuario": usuario, "origen": "google", "rol_tabla": rol_tabla}), admitido_por=motivo)


@app.post("/logout")
def logout(resp: Response):
    auth.cerrar(resp)
    return {"ok": True}


@app.get("/yo")
def yo(s=Depends(auth.sesion)):
    return auth.yo(s)


# ---------------- Conversaciones ----------------
@app.get("/conversaciones")
def conversaciones(usuario=Depends(auth.usuario_actual)):
    """Como la barra lateral: [{id, titulo, actualizado}], más recientes primero, sin la papelera."""
    if not db.disponible():
        return []
    return db.listar_conversaciones(usuario)


@app.get("/conversaciones/{cid}")
def conversacion(cid: str, usuario=Depends(auth.usuario_actual), s=Depends(auth.sesion)):
    if not db.disponible():
        raise HTTPException(503, "Sin Supabase: no hay conversaciones guardadas.")
    r = _proyectos.conversacion_accesible(cid, usuario)      # (22/10) propia, o compartida conmigo (directo o por un proyecto)
    if not r:
        raise HTTPException(404, "No existe esa conversación (o no es tuya).")
    c, permiso = r
    c["compartida"] = None if permiso == "dueño" else {"por": c.get("usuario"), "permiso": permiso}
    c["mensajes"] = db.normalizar(c.get("mensajes"))
    idioma = config.idioma(usuario)
    for m in c["mensajes"]:
        if m.get("mats"):
            m["tarjetas"] = _chat.tarjetas(m["mats"], idioma, m.get("content", ""))
    return c


def _guardar(usuario, cid, titulo, mensajes):
    """Como app.guardar: crea (con título de nucleo.titular) o actualiza. Devuelve (id, titulo)."""
    if not mensajes or not db.disponible():
        return cid, titulo
    try:
        if cid:
            db.actualizar_conversacion(cid, titulo or "Conversación", mensajes)
            return cid, titulo
        titulo = nucleo.titular(mensajes)
        return db.crear_conversacion(usuario, titulo, mensajes), titulo
    except Exception as e:
        log.warning("No pude guardar la conversación: %s", e)
        return cid, titulo


def _sse(nombre, datos):
    return f"event: {nombre}\ndata: {json.dumps(datos, ensure_ascii=False)}\n\n"


@app.post("/conversaciones/{cid}/mensajes")
def mensaje(cid: str, datos: Mensaje, request: Request, usuario=Depends(auth.usuario_actual)):
    """Manda un mensaje. cid = 'nueva' abre una conversación nueva. Con stream=true (o Accept: text/event-stream)
    responde Server-Sent Events: estado → fuentes → pieza → campana → texto (deltas) → fin {conversacion_id, titulo, mensaje}.
    Sin streaming, responde el JSON del evento fin."""
    texto = (datos.texto or "").strip()
    if not texto:
        raise HTTPException(400, "Falta el texto.")
    idioma = config.idioma(usuario)
    conv_id, titulo, mensajes = None, None, []
    if cid != "nueva":
        if not db.disponible():
            raise HTTPException(503, "Sin Supabase: no hay conversaciones guardadas.")
        r = _proyectos.conversacion_accesible(cid, usuario, editar=True)   # (22/10) compartida con permiso «editar» también
        if not r:
            raise HTTPException(404, "No existe esa conversación (o no es tuya, ni la tenés para editar).")
        c = r[0]
        conv_id, titulo, mensajes = c["id"], c.get("titulo"), db.normalizar(c.get("mensajes"))
    # (8/10) si el último mensaje de la persona es el mismo, no se duplica
    ultimo = mensajes[-1] if mensajes else None
    if not (ultimo and ultimo.get("role") == "user" and " ".join(ultimo.get("content", "").split()) == " ".join(texto.split())):
        mensajes.append({"role": "user", "content": texto})
    historial = _chat.historial_de(mensajes)
    nota = idioma if idioma != "es" else None
    prefs = _prefs.de(usuario)                 # (2/12, Franco) las preferencias del panel, aplicadas en cada mensaje
    if datos.solo_david is not None:
        prefs["solo_david"] = bool(datos.solo_david)

    def _cerrar(fin):
        m = {"role": "assistant", "content": fin["texto"], "mats": fin["mats"], "pieza": fin["pieza"]}
        if fin.get("campana"):
            m["campana"] = fin["campana"]      # (8/11) se guarda como la pieza: al reabrir la conversación se ve la campaña
        mensajes.append(m)
        nuevo_id, nuevo_titulo = _guardar(usuario, conv_id, titulo, mensajes)
        if fin.get("campana"):
            _campana.agregar_conversacion(usuario, fin["campana"]["proyecto_id"], nuevo_id)
        return {"conversacion_id": nuevo_id, "titulo": nuevo_titulo, "texto": fin["texto"], "pieza": fin["pieza"],
                "campana": fin.get("campana"),
                "query": fin["query"], "tarjetas": _chat.tarjetas(fin["mats"], idioma, fin["texto"]),
                "mensaje": m}

    quiere_sse = datos.stream or "text/event-stream" in (request.headers.get("accept") or "")
    if not quiere_sse:
        return _cerrar(_chat.responder(historial, nota, usuario, prefs=prefs))

    def _eventos():
        yield _sse("inicio", {"conversacion_id": conv_id, "titulo": titulo})
        try:
            for nombre, d in _chat.generar(historial, nota, usuario, prefs=prefs):
                if nombre == "fin":
                    yield _sse("fin", _cerrar(d))
                else:
                    yield _sse(nombre, d)
        except Exception as e:
            log.exception("chat")
            yield _sse("error", {"detalle": str(e)})

    return StreamingResponse(_eventos(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ---------------- Mis publicaciones (los recortes están en api/recortes.py desde la fase 1) ----------------
GRUPOS = {"Pendientes": ("a_aprobar",), "Aprobadas": ("pendiente", "procesando", "programada"),
          "Publicadas": ("publicada", "PUBLICADO", "draft", "lista"), "Borradores": ("borrador",),
          "Rechazadas": ("rechazada", "cancelada"), "Pruebas": ("prueba", "simulada", "simulado")}


@app.get("/publicaciones")
def publicaciones(request: Request, todos: bool = False, equipo: bool = False, usuario=Depends(auth.usuario_actual)):
    """Como «Mis publicaciones»: las piezas de la persona con las solapas
    por estado. todos=1 (solo aprobadores): el registro completo (Panel admin → Registro)."""
    if todos:
        auth.aprobador(request)
        return {"piezas": [_pub.decorar(p) for p in db.listar_registro()] if db.disponible() else [], "grupos": GRUPOS}
    if not db.disponible():
        return {"piezas": [], "grupos": GRUPOS, "solapas": {}}
    if equipo:
        # (2/11) «Del equipo»: lo que otras personas compartieron; solo lectura (sin retomar ni eliminar).
        # (27/11, Franco) y además todo lo que el equipo mandó a aprobar, lo aprobado y lo publicado (db.VISIBLES_EQUIPO).
        otras = []
        for p in db.listar_del_equipo(usuario):
            p = _pub.decorar(p)
            p["propio"], p["retomable"], p["eliminable"], p["puede_compartir"], p["retirable"] = False, False, False, False, False
            otras.append(p)
        return {"piezas": otras, "grupos": GRUPOS, "solapas": {"Todas": [p["id"] for p in otras]}, "eliminables": []}
    # (22/10) sin subidas; (18/11, Franco) sin las pruebas que ya tienen su pieza real (resultado.reemplazada_por): una sola fila por pieza
    mias = [_pub.decorar(p) for p in db.listar_mias(usuario)
            if p.get("estado") != "subida" and not (p.get("estado") == "prueba" and (p.get("resultado") or {}).get("reemplazada_por"))]
    for p in mias:
        p["propio"], p["puede_compartir"] = True, True
    solapas = {"Todas": [p["id"] for p in mias]}
    for n, estados in GRUPOS.items():
        solapas[n] = [p["id"] for p in mias if p.get("estado") in estados]
    return {"piezas": mias, "grupos": GRUPOS, "solapas": solapas, "eliminables": list(db.ELIMINABLES)}


# ---------------- Autorizados (login con Google) ----------------
@app.get("/autorizados")
def autorizados(usuario=Depends(auth.aprobador)):
    """Lista de emails autorizados fuera del dominio (solo lectura por ahora; el alta desde el panel es de otra fase)."""
    if not db.disponible():
        return []
    try:
        return db.listar_autorizados()
    except RuntimeError as e:
        if "autorizados" in str(e):
            raise HTTPException(503, "Falta crear la tabla autorizados en Supabase (api/migraciones/000_esquema_base.sql (tabla autorizados)).")
        raise

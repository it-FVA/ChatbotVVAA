"""(14/12, weekly: plantillas de campaña) Rutas de las plantillas: un diseño base con nombre por campaña, con casi todo fijo y pocas
variables. Lógica en api/plantillas.py; tabla en db/plantillas.py (api/migraciones/20261214_2000_plantillas.sql).

Rutas (todas con sesión):
  GET    /plantillas?proyecto_id=&todas=1       las activas (todas, con todas=1: solo aprobadores y admins), con el nombre de la campaña
  GET    /plantillas/variables                  las variables posibles y las listas de valores (para la pantalla de administración)
  GET    /plantillas/proyectos                  (aprobadores y admins) todas las campañas, para elegir a cuál pertenece una plantilla
  GET    /plantillas/{id}                       una
  POST   /plantillas                            (aprobadores y admins) {nombre, descripcion?, proyecto_id?, canales?, parametros, variables?, por_defecto?}
  POST   /plantillas/desde-pieza/{pid}          (aprobadores y admins) «Guardar como plantilla»: los parámetros salen de la pieza
  PATCH  /plantillas/{id}                       (aprobadores y admins) editar valores; por_defecto=true desmarca a las demás de la campaña
  DELETE /plantillas/{id}                       (aprobadores y admins) desactiva (no borra: las piezas la siguen nombrando)
  POST   /publicaciones/{pid}/aplicar-plantilla {plantilla_id}: recompone la pieza con los valores fijos conservando foto, texto y fecha.
                                                La dueña o quien la puede editar. En una pieza a aprobar o aprobada, además vuelve a
                                                subir la imagen compuesta (es lo que publica la cola).
"""
import datetime
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from . import auth
from . import plantillas as pl
from . import publicar_rutas as pr
from .pieza import Pieza
import db      # noqa: E402

log = logging.getLogger("api")
router = APIRouter(tags=["plantillas"])

# Estados en los que se le puede cambiar el diseño a una pieza. Lo que ya salió (o está saliendo) no.
APLICABLES = ("borrador", "prueba", "rechazada", "cancelada", "a_aprobar", "pendiente")
# En estos la cola publica imagen_url tal cual: hay que volver a componer y subir.
RECOMPONER = ("a_aprobar", "pendiente")


class PlantillaNueva(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    proyecto_id: Optional[str] = None
    canales: Optional[list[str]] = None
    parametros: dict = {}
    variables: Optional[list[str]] = None
    por_defecto: bool = False


class PlantillaCambios(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    proyecto_id: Optional[str] = None       # "" = general (sin campaña)
    canales: Optional[list[str]] = None
    parametros: Optional[dict] = None
    variables: Optional[list[str]] = None
    por_defecto: Optional[bool] = None
    activa: Optional[bool] = None


class DesdePieza(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    proyecto_id: Optional[str] = None       # sin campaña: la carpeta donde está la pieza, si está en una
    canales: Optional[list[str]] = None
    variables: Optional[list[str]] = None
    por_defecto: bool = False


class AplicarPlantilla(BaseModel):
    plantilla_id: str


def _ahora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _db_ok():
    if not db.disponible():
        raise HTTPException(503, "Sin Supabase: las plantillas no están disponibles.")


def _plantilla(pid, activa=True):
    _db_ok()
    try:
        fila = db.obtener_plantilla(pid)
    except RuntimeError as e:
        txt = str(e)
        if "does not exist" in txt or "PGRST205" in txt or "Supabase 404" in txt:
            raise HTTPException(503, "Falta correr la migración api/migraciones/20261214_2000_plantillas.sql en Supabase.")
        raise HTTPException(503, f"No pude hablar con Supabase: {txt[:160]}")
    if not fila:
        raise HTTPException(404, "No existe esa plantilla.")
    if activa and not fila.get("activa", True):
        raise HTTPException(409, "Esa plantilla está desactivada.")
    return fila


def _nombre(n):
    n = " ".join((n or "").split())
    if not n:
        raise HTTPException(400, "La plantilla necesita un nombre.")
    if len(n) > pl.NOMBRE_MAX:
        raise HTTPException(400, f"El nombre tiene como máximo {pl.NOMBRE_MAX} caracteres.")
    return n


def _proyecto(pid):
    """El proyecto (campaña) si existe, o 404. None si no se eligió campaña."""
    pid = (pid or "").strip()
    if not pid:
        return None
    from .proyectos import proyecto_por_id
    p = proyecto_por_id(pid)
    if not p:
        raise HTTPException(404, "No existe esa campaña (proyecto).")
    return p


def _proyectos_por_id(filas):
    ids = {str(f.get("proyecto_id")) for f in filas if f.get("proyecto_id")}
    if not ids:
        return {}
    try:
        from .proyectos import proyectos_por_ids
        return {str(p["id"]): p for p in proyectos_por_ids(ids)}
    except Exception as e:
        log.warning("plantillas: no pude leer las campañas: %s", e)
        return {}


def _desmarcar_otras(proyecto_id, salvo):
    """Una sola plantilla por defecto por campaña."""
    if not proyecto_id:
        return
    for otra in db.plantillas_por_defecto_de(proyecto_id):
        if str(otra["id"]) != str(salvo):
            db.actualizar_plantilla(otra["id"], {"por_defecto": False})


# ---------------- Listar ----------------
@router.get("/plantillas")
def listar(request: Request, proyecto_id: str = "", todas: int = 0):
    usuario, rol = pr._rol(request)
    _db_ok()
    if todas and not (rol.get("aprueba") or rol.get("admin")):
        todas = 0
    try:
        filas = db.listar_plantillas(solo_activas=not todas, proyecto_id=proyecto_id or None)
    except RuntimeError as e:
        raise HTTPException(503, f"No pude leer las plantillas: {str(e)[:160]}")
    por_id = _proyectos_por_id(filas)
    return {"plantillas": [pl.publica(f, por_id) for f in filas], "variables": pl.VARIABLES}


@router.get("/plantillas/variables")
def variables(usuario=Depends(auth.usuario_actual)):
    import imagen
    return {"variables": pl.VARIABLES, "variables_defecto": list(pl.VARIABLES_DEFECTO), "canales": list(pl.CANALES_PERMITIDOS),
            "claves": list(pl.CLAVES_PARAMETROS),
            "opciones": {"formato": [k for k in imagen.FORMATOS if k != "historia"], "tipografia": list(imagen.TIPOGRAFIAS), "peso": list(imagen.PESOS),
                         "tamano": list(imagen.TAMANOS), "color": list(imagen.COLORES), "posicion": list(imagen.POSICIONES),
                         "alineacion": list(imagen.ALINEACIONES), "logo": list(imagen.LOGOS), "posicion_logo": list(imagen.POSICIONES_LOGO),
                         "encuadre": list(imagen.ENCUADRES)},     # (15/12, Beto) encuadre; el acercamiento es un número (1 a acercamiento_max)
            "acercamiento_max": imagen.ACERCAMIENTO_MAX}


@router.get("/plantillas/proyectos")
def proyectos_para_plantillas(usuario=Depends(auth.aprobador_o_admin)):
    """Todas las campañas (de cualquier persona), para elegir a cuál pertenece una plantilla. Solo id, nombre y dueño."""
    _db_ok()
    try:
        filas = db.consulta("proyectos", {}, "id,nombre,dueno,padre_id,emoji", order="nombre.asc")
    except RuntimeError as e:
        raise HTTPException(503, f"No pude leer las campañas: {str(e)[:160]}")
    return {"proyectos": filas}


@router.get("/plantillas/{pid}")
def una(pid: str, usuario=Depends(auth.usuario_actual)):
    fila = _plantilla(pid, activa=False)
    return pl.publica(fila, _proyectos_por_id([fila]))


# ---------------- Crear y editar ----------------
def _crear(fila, usuario):
    fila = dict(fila, creado_por=usuario, creado=_ahora(), actualizado=_ahora())
    try:
        nueva = db.crear_plantilla(fila)
    except RuntimeError as e:
        txt = str(e)
        if "does not exist" in txt or "PGRST205" in txt or "Supabase 404" in txt:
            raise HTTPException(503, "Falta correr la migración api/migraciones/20261214_2000_plantillas.sql en Supabase.")
        raise HTTPException(503, f"No pude guardar la plantilla: {txt[:160]}")
    if not nueva:
        raise HTTPException(503, "No pude guardar la plantilla.")
    if nueva.get("por_defecto") and nueva.get("proyecto_id"):
        _desmarcar_otras(nueva["proyecto_id"], nueva["id"])
    return pl.publica(nueva, _proyectos_por_id([nueva]))


@router.post("/plantillas")
def crear(datos: PlantillaNueva, usuario=Depends(auth.aprobador_o_admin)):
    _db_ok()
    proyecto = _proyecto(datos.proyecto_id)
    fila = {"nombre": _nombre(datos.nombre), "descripcion": (datos.descripcion or "").strip() or None,
            "proyecto_id": proyecto["id"] if proyecto else None,
            "canales": pl.validar_canales(datos.canales or list(pl.CANALES_PERMITIDOS)),
            "parametros": pl.validar_parametros(datos.parametros or {}),
            "variables": pl.validar_variables(datos.variables if datos.variables is not None else list(pl.VARIABLES_DEFECTO)),
            "por_defecto": bool(datos.por_defecto and proyecto), "activa": True}
    return _crear(fila, usuario)


@router.post("/plantillas/desde-pieza/{pid}")
def desde_pieza(pid: str, datos: DesdePieza, request: Request):
    """«Guardar como plantilla» desde una pieza ya diseñada: sus valores de diseño pasan a ser los fijos de la plantilla nueva."""
    usuario, rol = pr._rol(request)
    if not (rol.get("aprueba") or rol.get("admin")):
        raise HTTPException(403, "Solo para quienes aprueban o administran.")
    fila = pr._fila(pid)
    if not pr.permiso_pieza(fila, usuario, rol):
        raise HTTPException(403, "Esa pieza es de otra persona y no está compartida con vos.")
    p = Pieza.desde_fila(fila, pr._fecha_hora_de_iso)
    canal = p.canal_clave()
    if canal not in pl.CANALES_PERMITIDOS:
        raise HTTPException(400, "Las plantillas salen de una pieza de Instagram o Facebook (foto con diseño).")
    if p.video_url:
        raise HTTPException(400, "Esa pieza es de video: las plantillas fijan el diseño de la foto.")
    proyecto_id = (datos.proyecto_id or "").strip()
    if not proyecto_id:
        try:   # la carpeta donde está la pieza, si está en una
            from .proyectos import ubicaciones_de
            ubic = ubicaciones_de("pieza", str(fila["id"]))
            proyecto_id = ubic[0]["proyecto_id"] if ubic else ""
        except Exception:
            proyecto_id = ""
    proyecto = _proyecto(proyecto_id)
    nueva = {"nombre": _nombre(datos.nombre), "descripcion": (datos.descripcion or "").strip() or None,
             "proyecto_id": proyecto["id"] if proyecto else None,
             "canales": pl.validar_canales(datos.canales or list(pl.CANALES_PERMITIDOS)),
             "parametros": pl.parametros_de_pieza(p, canal),
             "variables": pl.validar_variables(datos.variables if datos.variables is not None else list(pl.VARIABLES_DEFECTO)),
             "por_defecto": bool(datos.por_defecto and proyecto), "activa": True}
    out = _crear(nueva, usuario)
    out["desde_pieza"] = str(fila["id"])
    return out


@router.patch("/plantillas/{pid}")
def editar(pid: str, datos: PlantillaCambios, usuario=Depends(auth.aprobador_o_admin)):
    fila = _plantilla(pid, activa=False)
    cambios = {}
    if datos.nombre is not None:
        cambios["nombre"] = _nombre(datos.nombre)
    if datos.descripcion is not None:
        cambios["descripcion"] = datos.descripcion.strip() or None
    if datos.proyecto_id is not None:
        proyecto = _proyecto(datos.proyecto_id)
        cambios["proyecto_id"] = proyecto["id"] if proyecto else None
    if datos.canales is not None:
        cambios["canales"] = pl.validar_canales(datos.canales)
    if datos.parametros is not None:
        cambios["parametros"] = pl.validar_parametros(datos.parametros)
    if datos.variables is not None:
        cambios["variables"] = pl.validar_variables(datos.variables)
    if datos.activa is not None:
        cambios["activa"] = bool(datos.activa)
        if not datos.activa:
            cambios["por_defecto"] = False
    if datos.por_defecto is not None:
        cambios["por_defecto"] = bool(datos.por_defecto)
    proyecto_final = cambios.get("proyecto_id", fila.get("proyecto_id"))
    if cambios.get("por_defecto") and not proyecto_final:
        raise HTTPException(400, "Para ser la plantilla por defecto tiene que pertenecer a una campaña.")
    if "proyecto_id" in cambios and cambios["proyecto_id"] != fila.get("proyecto_id") and "por_defecto" not in cambios:
        cambios["por_defecto"] = False      # al cambiar de campaña deja de ser la de la anterior
    if not cambios:
        return pl.publica(fila, _proyectos_por_id([fila]))
    nueva = db.actualizar_plantilla(fila["id"], cambios) or dict(fila, **cambios)
    if nueva.get("por_defecto") and nueva.get("proyecto_id"):
        _desmarcar_otras(nueva["proyecto_id"], nueva["id"])
    return pl.publica(nueva, _proyectos_por_id([nueva]))


@router.delete("/plantillas/{pid}")
def desactivar(pid: str, usuario=Depends(auth.aprobador_o_admin)):
    """No se borra: las piezas que la usaron la siguen nombrando (resultado.plantilla_id). Queda inactiva y sin «por defecto»."""
    fila = _plantilla(pid, activa=False)
    db.actualizar_plantilla(fila["id"], {"activa": False, "por_defecto": False})
    return {"ok": True, "id": str(fila["id"]), "activa": False}


# ---------------- Aplicar a una pieza ----------------
def plantilla_sugerida_para(fila):
    """(14/12) Para GET /publicaciones/{id}: si la pieza no tiene plantilla y está en una campaña con plantilla por defecto, {id, nombre}.
    Diseñar la propone sola al retomar la pieza."""
    res = fila.get("resultado") or {}
    if res.get("plantilla_id") or (res.get("pieza") or {}).get("plantilla_id") or res.get("video_url"):
        return None
    if (fila.get("canal") or "").lower() not in pl.CANALES_PERMITIDOS:
        return None
    try:
        from .proyectos import ubicaciones_de
        for u in ubicaciones_de("pieza", str(fila.get("id"))):
            for p in db.plantillas_por_defecto_de(u["proyecto_id"]):
                if (fila.get("canal") or "").lower() in [str(c).lower() for c in (p.get("canales") or [])]:
                    return {"id": str(p["id"]), "nombre": p.get("nombre")}
    except Exception as e:
        log.warning("plantilla_sugerida_para: %s", e)
    return None


@router.post("/publicaciones/{pid}/aplicar-plantilla")
def aplicar_a_pieza(pid: str, datos: AplicarPlantilla, request: Request):
    """Recompone una pieza existente con los valores fijos de la plantilla, conservando foto, texto, frase y fecha. Guarda qué
    plantilla se usó (resultado.plantilla_id). En una pieza a aprobar o aprobada vuelve a subir la imagen compuesta a WordPress,
    porque es la que publica la cola; en un borrador la composición se hace al mandarla, como siempre."""
    usuario, rol = pr._rol(request)
    fila = pr._fila(pid)
    if pr.permiso_pieza(fila, usuario, rol) not in ("dueño", "editar"):
        raise HTTPException(403, "Esa pieza es de otra persona y no la podés editar.")
    estado = fila.get("estado")
    if estado not in APLICABLES:
        raise HTTPException(409, f"La pieza está «{pr.ESTADO_TXT.get(estado, estado)}»: ya no se le cambia el diseño.")
    plantilla = _plantilla(datos.plantilla_id)
    p = Pieza.desde_fila(fila, pr._fecha_hora_de_iso)
    if p.video_url:
        raise HTTPException(400, "Esa pieza es de video: las plantillas fijan el diseño de la foto.")
    canal = p.canal_clave()
    pl.aplicar(p, plantilla, canal)
    p.aplicar_carrusel(canal, estricto=False)
    fecha_iso = p.fecha_iso()
    res = dict(fila.get("resultado") or {})
    res["pieza"] = p.a_borrador(canal, fecha_iso)
    res["plantilla_id"] = str(plantilla["id"])
    res["plantilla_aplicada_por"] = usuario
    res["plantilla_aplicada_en"] = _ahora()
    res["guardado_en"] = _ahora()                          # (5/11) versión: la pantalla que la tenía abierta se entera
    if fila.get("usuario") != usuario:
        res.update(editada_por=usuario, editada_en=_ahora())
    campos = {"resultado": res}
    avisos = []
    if estado in RECOMPONER:
        imagen_url = (p.imagen_url or "").strip() or None
        compuesta, diseno = pr._compuesta_de(p, canal, avisos)
        compuestas, diseno_c = pr._compuestas_carrusel(p, canal, avisos)
        diseno = diseno or diseno_c
        imagenes = p.imagenes
        texto = fila.get("texto") or ""
        if compuesta is not None:
            url = pr._subir_compuesta(pr._cfg_real(), compuesta, p.titulo or "", texto, usuario, avisos)
            if url:
                imagen_url = url
        if compuestas:
            imagenes = pr._subir_carrusel(pr._cfg_real(), p, compuestas, p.titulo or "", texto, usuario, avisos)
            imagen_url = imagenes[0]
        campos["imagen_url"] = imagen_url
        res["texto_imagen"] = p.texto_imagen or None
        res["formato"] = (diseno or {}).get("formato") or res.get("formato")
        res["imagenes"] = imagenes
    else:
        res["imagenes"] = p.imagenes or None
        campos["imagen_url"] = (p.imagen_url or "").strip() or None
    try:
        db.actualizar_publicacion(pid, campos)
    except Exception as e:
        raise HTTPException(503, f"No pude guardar la pieza: {e}")
    nueva = pr.decorar(db.obtener_publicacion(pid) or dict(fila, **campos))
    nueva["pieza"] = pr.pieza_de_fila(nueva)
    return {"ok": True, "id": str(pid), "plantilla_id": str(plantilla["id"]), "plantilla_nombre": plantilla.get("nombre"), "avisos": avisos,
            "recompuesta": estado in RECOMPONER, "pieza": nueva,
            "mensaje": f"Plantilla «{plantilla.get('nombre')}» aplicada." + (" La imagen se volvió a componer y subir." if estado in RECOMPONER else " El diseño se aplica al mandarla.")}

"""Recortes (fase 1 del plan de interfaz propia, 21/10 noche): lo que la pantalla «Mis recortes» de la web y su editor visual
necesitan. Lógica de negocio de los recortes (validaciones del tramo, qué va a
clips.edicion, la nota, qué se puede borrar y quién), sin inventar otra; si cambia una regla allá, cambiarla acá.

Además: `edicion["segmentos"]` = [[a_ms, b_ms], ...] absolutos del original, los pedazos del tramo que se
conservan (partir + sacar del medio, editor visual); la cola (procesar_clips.py) los aplica con recortar_clip.cortar(segmentos=).
(22/10) La lista va EN EL ORDEN DE SALIDA: el editor deja mover los pedazos, y si el orden no es el del original la cola los pega en
ese orden. Validaciones: sin solapamiento entre pedazos, cada uno de al menos 0,5 s, el total entre 2 s y 3 min; si cambian los
pedazos y había subtítulos corregidos, se descartan con aviso (misma regla que al cambiar el tramo).

Rutas (todas con sesión):
  GET    /recortes                     mis recortes · ?equipo=1 los listos de otras personas QUE ELLAS COMPARTIERON · ?todos=1 (aprobadores) todos
  POST   /recortes/{id}/compartir      {compartido: bool} el dueño lo comparte con el equipo o deja de hacerlo (2/11, Franco)
  GET    /recortes/opciones            tipografías, tamaños, colores, fondos, posiciones (recortar_clip) + estilo por defecto
  GET    /recortes/estilo-defecto      config clips_estilo (normalizado)      · PUT (solo admins) lo cambia
  GET    /recortes/{id}                un recorte con líneas de subtítulo, estilo actual y permisos
  POST   /recortes/{id}/edicion        guarda clips.edicion y vuelve el pedido a 'pedido' (= «🔁 Regenerar el recorte»)
  DELETE /recortes/{id}                borra el archivo de WordPress y la fila (= «🗑 Borrar»)
  GET    /recortes/{id}/usos           piezas que usan ese video (aviso antes de borrar)
  POST   /recortes/{id}/reintentar     (aprobadores) un recorte en error vuelve a 'pedido' (= «↻ Reintentar»)
  POST   /recortes/subir               (5/11, Julián) un video propio (mp4/mov, hasta 200 MB) entra como un recorte más
  GET    /recortes/{id}/descargar      (3/11, pedido de Julián) el mp4 del recorte como archivo para bajar (se edita afuera, p. ej. Premiere)
  POST   /recortes/{id}/portada        (14/12) {url} elige la portada del reel entre los cuadros de la tira (null = ninguna: vale el del medio)
  POST   /recortes/{id}/portada/subir  (14/12) una imagen propia (jpg/png, hasta 5 MB) como portada: se sube a WordPress y queda elegida

(14/12, documento de Beto del 12/12) `edicion["encuadre"]` = {"modo": "completo" | "recorte", "x": 0..100} (solo vertical): qué parte
del cuadro horizontal se conserva al pasar a 9:16 (recortar_clip.filtro_vertical). La cola deja en clips.cuadros la tira de cuadros
del video terminado y, en vertical, un cuadro horizontal de muestra; la portada elegida va a clips.portada_url y canales.py la manda
como cover_url al publicar el reel.
"""
import io, os, datetime, logging, re, tempfile, uuid
from typing import Any, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel

from . import auth, presencia_rutas as _presencia
import db                      # noqa: E402  (api/__init__ pone la raíz del repo en sys.path)
import publicar                # noqa: E402
import recortar_clip as rc     # noqa: E402

log = logging.getLogger("api")
router = APIRouter(prefix="/recortes", tags=["recortes"])

MIN_MS, MAX_MS = 2000, 180000          # el tramo tiene que durar entre 2 s y 3 min
MIN_PEDAZO_MS = 500                    # (22/10) cada pedazo conservado dura al menos medio segundo
MAX_SUBIDA_MB = 200                    # (5/11) tope de «Subir un video»
MAX_PORTADA_MB = 5                     # (14/12) tope de la imagen propia de portada
TIPOS_VIDEO = {"video/mp4": ".mp4", "video/quicktime": ".mov"}
TIPOS_PORTADA = ("image/jpeg", "image/png", "image/webp")
PREFIJO_SUBIDO = "subido:"
ESTADOS = {"listo": "listo", "pedido": "en proceso", "error": "error"}


# ---------------- Modelos de entrada ----------------
class Linea(BaseModel):
    inicio: str          # 'HH:MM:SS,mmm' (como lo devuelve leer_srt; los tiempos no se editan)
    fin: str
    texto: str = ""


class Edicion(BaseModel):
    """Lo que la persona cambió en el editor. Las claves que no vienen no se tocan."""
    inicio_ms: Optional[int] = None
    fin_ms: Optional[int] = None
    segmentos: Optional[list[list[int]]] = None   # [[a_ms, b_ms], ...] absolutos, EN ORDEN DE SALIDA: los pedazos que se conservan; [] = ninguno (todo el tramo)
    lineas: Optional[list[Linea]] = None          # subtítulos por línea (vertical); si viene, manda sobre `srt`
    srt: Optional[str] = None                     # o el SRT entero
    estilo: Optional[dict] = None
    quitar_pausas: Optional[bool] = None
    encuadre: Optional[Any] = None                # (14/12, solo vertical) {"modo", "x"}, o "izquierda"/"centro"/"derecha"/"completo", o un porcentaje
    descartar_srt: bool = True                    # si cambió el tramo y había subtítulos corregidos: descartarlos y rearmarlos
    version: Optional[str] = None                 # (5/11) la que la pantalla cargó (edicion.guardado_en): si otra persona guardó después, 409


class EstiloDefecto(BaseModel):
    estilo: dict


# ---------------- Helpers ----------------
def _sesion_y_rol(request: Request):
    s = auth.sesion(request)
    r = auth.rol_sesion(s)        # (22/10) el rol sale de la tabla usuarios si la persona está ahí (antes: solo las listas de secrets)
    return s["usuario"], r["aprueba"]


def _cargar(cid):
    if not db.disponible():
        raise HTTPException(503, "Sin Supabase: no hay recortes.")
    c = db.obtener_clip(cid)
    if not c:
        raise HTTPException(404, "No existe ese recorte.")
    return c


def _propio(c, usuario):
    return c.get("pedido_por") in (usuario, "bot")


def _edita_por_proyecto(c, usuario):
    """(4/11, Franco: «seguir editándola de manera colaborativa no está funcionando, incluso aunque tengas permisos de edición»)
    Quien tiene el recorte en un proyecto con permiso «editar» (directo o heredado) también lo edita."""
    from .proyectos import permiso_por_proyectos
    return permiso_por_proyectos("recorte", c.get("id"), usuario) == "editar"


def _puede_cambiar(c, usuario, aprueba):
    """Quién puede editar o elegir la portada: quien lo pidió, un aprobador o quien lo tiene en una carpeta con permiso de edición."""
    return _propio(c, usuario) or aprueba or _edita_por_proyecto(c, usuario)


def _tira(c):
    return list(((c.get("cuadros") or {}).get("tira")) or [])


def portada_para_publicar(c):
    """(14/12) La portada que va como cover_url del reel: la elegida o, si no eligieron, el cuadro del medio de la tira. None sin tira."""
    tira = _tira(c)
    return c.get("portada_url") or (tira[len(tira) // 2] if tira else None)


def _estilo_defecto_equipo():
    try:
        return db.obtener_config("clips_estilo")
    except Exception as e:
        log.warning("No pude leer clips_estilo: %s", e)
        return None


def _decorar(c, usuario, aprueba):
    """Campos derivados que dibuja la pantalla."""
    propio = _propio(c, usuario)
    listo = c.get("estado") == "listo" and bool(c.get("url"))
    e = c.get("edicion") or {}
    c["propio"] = propio
    c["puede_editar"] = (propio or aprueba) and listo          # «✏️ Editar recorte» solo en un recorte listo y propio (o aprobador)
    c["puede_borrar"] = propio or aprueba                     # en «Del equipo» no se borra lo ajeno
    c["compartido"] = bool(c.get("compartido"))               # (2/11) lo compartió su dueño con el equipo
    c["puede_compartir"] = propio and listo                   # solo el dueño, y solo un recorte listo
    c["regenerando"] = c.get("estado") == "pedido" and bool(e) and bool(c.get("url"))
    c["estado_texto"] = "regenerando con los cambios" if c["regenerando"] else ESTADOS.get(c.get("estado"), c.get("estado"))
    c["subido"] = str(c.get("video_id") or "").startswith(PREFIJO_SUBIDO)   # (5/11) video propio: no hay video de YouTube detrás
    if c["subido"]:
        c["puede_editar"] = False                              # el editor de tramos y subtítulos es para recortes de YouTube
        c["estado_texto"] = "subido"
    c["miniatura"] = None if c["subido"] else (f"https://img.youtube.com/vi/{c['video_id']}/hqdefault.jpg" if c.get("video_id") else None)
    c["duracion_ms"] = int(c.get("fin_ms") or 0) - int(c.get("inicio_ms") or 0)
    c["sin_pausas"] = e.get("sin_pausas") if listo else None
    c["segmentos_hechos"] = e.get("segmentos_hechos") if listo else None
    c["timeline"] = e.get("timeline") if listo else None
    # (14/12) portada del reel y encuadre del vertical
    c["cuadros"] = (c.get("cuadros") or None) if c.get("url") else None
    c["portada_url"] = c.get("portada_url") or None
    c["portada_efectiva"] = portada_para_publicar(c) if c["cuadros"] or c["portada_url"] else None
    c["encuadre"] = rc.normalizar_encuadre(e.get("encuadre")) if c.get("formato") == "vertical" and not c["subido"] else None
    if listo and c["portada_efectiva"]:
        c["miniatura"] = c["portada_efectiva"]      # la tarjeta y el póster del reproductor muestran la portada
    return c


def _mmss(ms):
    ms = int(ms or 0)
    return f"{ms // 60000:02d}:{ms // 1000 % 60:02d}"


def _opciones():
    return {
        "tipografias": list(rc.FUENTES_CLIPS),
        "tamanos": dict(rc.TAMANOS),
        "colores": dict(rc.COLORES),
        "fondos": {n: {"tipo": t, "color": col, "alpha": a} for n, (t, col, a) in rc.FONDOS.items()},
        "posiciones": list(rc.POSICIONES_SUB),
        "estilo_defecto": dict(rc.ESTILO_DEFECTO),
        "limites": {"min_ms": MIN_MS, "max_ms": MAX_MS, "min_pedazo_ms": MIN_PEDAZO_MS, "portada_mb": MAX_PORTADA_MB},
        # (14/12) encuadre del vertical: nombre → x (None = el cuadro entero sobre fondo desenfocado); y cuántos cuadros trae la tira
        "encuadres": dict(rc.ENCUADRES),
        "encuadre_defecto": dict(rc.ENCUADRE_DEFECTO),
        "cuadros_tira": rc.CUADROS_TIRA,
    }


# ---------------- Rutas ----------------
@router.get("")
def listar(request: Request, todos: bool = False, equipo: bool = False, buscar: str = ""):
    """Los que pidió la persona (o el bot en su nombre). equipo=1: la biblioteca compartida (los
    LISTOS de las demás personas QUE ELLAS COMPARTIERON (2/11, Franco: «los clips se comparten cuando el usuario lo permite»),
    para abrir y publicar; sin editar ni borrar). todos=1 (solo aprobadores): todo el equipo, como
    Panel admin → Clips. buscar: filtra por título, video o quién lo pidió."""
    usuario, aprueba = _sesion_y_rol(request)
    if todos and not aprueba:
        raise HTTPException(403, "Solo para aprobadores.")
    if not db.disponible():
        return []
    filas = db.listar_clips(200)
    if equipo:
        filas = [c for c in filas if c.get("pedido_por") not in (usuario, "bot") and c.get("estado") == "listo" and c.get("url") and c.get("compartido")]
    elif not todos:
        filas = [c for c in filas if _propio(c, usuario)]
    if buscar.strip():
        b = buscar.strip().lower()
        filas = [c for c in filas if b in ((c.get("titulo") or "") + " " + (c.get("video_id") or "") + " " + (c.get("pedido_por") or "")).lower()]
    return [_decorar(c, usuario, aprueba) for c in filas]


@router.get("/opciones")
def opciones(request: Request):
    """Las listas de recortar_clip para los controles de estilo (son las mismas que usa libass al quemar), los límites del tramo y
    el estilo por defecto del equipo (config clips_estilo; null si nadie lo guardó: vale ESTILO_DEFECTO)."""
    auth.sesion(request)
    d = _opciones()
    d["estilo_equipo"] = _estilo_defecto_equipo() if db.disponible() else None
    return d


@router.get("/estilo-defecto")
def estilo_defecto(request: Request):
    auth.sesion(request)
    guardado = _estilo_defecto_equipo() if db.disponible() else None
    return {"estilo": rc.normalizar_estilo(guardado), "guardado": bool(guardado)}


@router.put("/estilo-defecto")
def guardar_estilo_defecto(datos: EstiloDefecto, usuario=Depends(auth.admin)):
    """Panel admin → Clips → «💾 Guardar como estilo por defecto»: vale para los recortes verticales nuevos. Es configuración: solo admins (21/10)."""
    if not db.disponible():
        raise HTTPException(503, "Sin Supabase.")
    estilo = rc.normalizar_estilo(datos.estilo)
    db.guardar_config("clips_estilo", estilo, usuario)
    return {"ok": True, "estilo": estilo}


@router.post("/subir")
def subir(request: Request, archivo: UploadFile = File(...), titulo: str = Form(""), formato: str = Form("horizontal")):
    """(5/11, Julián edita afuera, p. ej. en Premiere) «Subir un video»: mp4/mov de hasta 200 MB. Se baja a un archivo temporal de a
    pedazos (la API tiene 512 MB), se sube a la biblioteca de WordPress y queda una fila de clips ya 'listo' con video_id «subido:<uuid>»
    (así se distingue sin migración). Desde ahí es un recorte más: Diseñar, Abrir, Descargar, compartir, carpeta, borrar."""
    usuario, _ = _sesion_y_rol(request)
    if not db.disponible():
        raise HTTPException(503, "Sin Supabase: no puedo guardar el recorte.")
    if formato not in ("horizontal", "vertical"):
        raise HTTPException(400, "El formato es horizontal o vertical.")
    titulo = (titulo or "").strip()
    if not titulo:
        raise HTTPException(400, "Poné un título para el video.")
    tipo = (archivo.content_type or "").lower()
    if tipo not in TIPOS_VIDEO:
        raise HTTPException(415, "Solo se aceptan videos mp4 o mov.")
    tope = MAX_SUBIDA_MB * 1024 * 1024
    ext = TIPOS_VIDEO[tipo]
    nombre = re.sub(r"[^a-z0-9]+", "-", titulo.lower()).strip("-")[:50] or "video"
    nombre = f"subido-{nombre}-{uuid.uuid4().hex[:6]}{ext}"
    fd, ruta = tempfile.mkstemp(suffix=ext)
    try:
        total = 0
        with os.fdopen(fd, "wb") as out:
            while True:
                trozo = archivo.file.read(1024 * 1024)
                if not trozo:
                    break
                total += len(trozo)
                if total > tope:
                    # se sigue contando (sin guardar) solo para decir de cuánto se pasó
                    while True:
                        mas = archivo.file.read(1024 * 1024)
                        if not mas:
                            break
                        total += len(mas)
                    raise HTTPException(413, f"El video pesa {total / 1024 / 1024:.0f} MB; el máximo es {MAX_SUBIDA_MB} MB.")
                out.write(trozo)
        if total == 0:
            raise HTTPException(400, "El archivo está vacío.")
        dur_s = None
        try:
            dur_s = rc.duracion_video(ruta)
        except Exception as e:                      # sin ffmpeg: la duración queda en 0
            log.info("No pude leer la duración del video subido: %s", e)
        r = publicar.subir_video_wordpress(publicar.Config(os.environ), ruta, nombre, titulo=titulo, quien=usuario)
    finally:
        try:
            os.remove(ruta)
        except OSError:
            pass
    if not r.get("ok") or not r.get("url"):
        raise HTTPException(502, r.get("aviso") or "WordPress no aceptó el video.")
    cid = db.crear_clip_subido(PREFIJO_SUBIDO + uuid.uuid4().hex, int((dur_s or 0) * 1000), formato, titulo, usuario, r["url"])
    return {"ok": True, "id": cid, "url": r["url"], "aviso": r.get("aviso")}


@router.get("/{cid}")
def uno(cid: str, request: Request):
    usuario, aprueba = _sesion_y_rol(request)
    c = _decorar(_cargar(cid), usuario, aprueba)
    if not c["puede_editar"] and not c["propio"] and c.get("estado") == "listo" and c.get("url") and _edita_por_proyecto(c, usuario):
        c["puede_editar"] = True
        c["permiso"] = "editar"
    else:
        c["permiso"] = "dueño" if c["propio"] else ("editar" if aprueba else "ver")
    e = c.get("edicion") or {}
    srt = e.get("srt") or c.get("srt") or ""
    c["srt_actual"] = srt
    c["lineas"] = rc.leer_srt(srt)
    c["srt_corregido"] = bool(e.get("srt"))
    c["estilo_actual"] = rc.normalizar_estilo(e.get("estilo") or c.get("estilo") or (_estilo_defecto_equipo() if db.disponible() else None))
    c["estilo_propio"] = bool(e.get("estilo") or c.get("estilo"))
    c["version"] = e.get("guardado_en")      # (5/11) control de versión al guardar
    return c


@router.post("/{cid}/edicion")
def editar(cid: str, datos: Edicion, request: Request):
    """= «🔁 Regenerar el recorte»: arma clips.edicion con lo que cambió, valida el tramo (fin > inicio,
    entre 2 s y 3 min), avisa si los subtítulos corregidos eran del tramo anterior, pone estado 'pedido' y la nota. La cola de la
    nube lo aplica en ~15 min. Devuelve {ok, edicion, partes, avisos, mensaje}."""
    usuario, aprueba = _sesion_y_rol(request)
    c = _cargar(cid)
    if not _puede_cambiar(c, usuario, aprueba):
        raise HTTPException(403, "Este recorte lo pidió otra persona: solo quien lo pidió, un aprobador o quien lo tiene en una carpeta con permiso de edición pueden cambiarlo.")
    if str(c.get("video_id") or "").startswith(PREFIJO_SUBIDO):
        raise HTTPException(409, "Un video subido no se edita acá: se edita afuera y se vuelve a subir.")
    if c.get("estado") != "listo":
        raise HTTPException(409, "Solo se edita un recorte que ya está listo." + (" Este está en proceso." if c.get("estado") == "pedido" else ""))
    c409 = _presencia.conflicto(datos.version, *_presencia.version_de_recorte(c), usuario, que="recorte")   # (5/11) ¿alguien guardó mientras editabas?
    if c409:
        return c409
    edicion = dict(c.get("edicion") or {})
    nueva = dict(edicion)
    partes, avisos = [], []
    vertical = c.get("formato") == "vertical"

    # --- Tramo ---
    ini0, fin0 = int(c["inicio_ms"]), int(c["fin_ms"])
    ini_ms = int(datos.inicio_ms) if datos.inicio_ms is not None else ini0
    fin_ms = int(datos.fin_ms) if datos.fin_ms is not None else fin0
    if ini_ms < 0:
        raise HTTPException(400, "El inicio no puede ser negativo.")
    dur = (fin_ms - ini_ms) / 1000
    if fin_ms <= ini_ms:
        raise HTTPException(400, "El fin tiene que ser después del inicio.")
    if fin_ms - ini_ms < MIN_MS:
        raise HTTPException(400, f"Dura {dur:.1f} s: muy corto. Tiene que durar al menos 2 segundos.")
    if fin_ms - ini_ms > MAX_MS:
        raise HTTPException(400, f"Dura {dur / 60:.1f} min: muy largo. Como mucho 3 minutos.")
    tramo_cambio = (ini_ms, fin_ms) != (ini0, fin0)
    if tramo_cambio:
        nueva["inicio_ms"], nueva["fin_ms"] = ini_ms, fin_ms
        partes.append(f"tramo {_mmss(ini_ms)}–{_mmss(fin_ms)}")
    else:
        nueva.pop("inicio_ms", None)
        nueva.pop("fin_ms", None)

    # --- Segmentos (partir, sacar del medio y, desde el 22/10, reordenar): se guardan normalizados, absolutos, en ms, en orden de salida ---
    if datos.segmentos is not None:
        try:
            rel = rc.normalizar_segmentos(datos.segmentos, ini_ms, fin_ms)   # recorta al tramo, une contiguos, ValueError si se pisan
        except ValueError as e:
            raise HTTPException(400, str(e))
        if rel is None:
            nueva.pop("segmentos", None)
        else:
            corto = min(b - a for a, b in rel)
            if corto * 1000 < MIN_PEDAZO_MS:
                raise HTTPException(400, f"Hay un pedazo que dura {corto:.1f} s: cada pedazo tiene que durar al menos medio segundo.")
            total = sum(b - a for a, b in rel) * 1000
            if total < MIN_MS:
                raise HTTPException(400, "Lo que queda del recorte dura menos de 2 segundos.")
            if total > MAX_MS:
                raise HTTPException(400, f"Los pedazos suman {total / 60000:.1f} min: muy largo. Como mucho 3 minutos.")
            nueva["segmentos"] = [[ini_ms + int(round(a * 1000)), ini_ms + int(round(b * 1000))] for a, b in rel]
    segmentos_cambio = nueva.get("segmentos") != edicion.get("segmentos")
    if segmentos_cambio:
        seg = nueva.get("segmentos") or []
        n = len(seg)
        reordenados = any(seg[i][1] > seg[i + 1][0] for i in range(n - 1))
        partes.append(((f"{n} pedazos conservados" if n != 1 else "1 pedazo conservado") + (" en otro orden" if reordenados else "")) if n else "sin pedazos sacados")

    # --- Quitar pausas largas (21/10) ---
    pausas_antes = bool(edicion.get("quitar_pausas"))
    quitar = pausas_antes if datos.quitar_pausas is None else bool(datos.quitar_pausas)
    if quitar != pausas_antes:
        nueva["quitar_pausas"] = quitar
        partes.append("sin pausas largas" if quitar else "con las pausas")
        if not quitar and edicion.get("sin_pausas") and (edicion.get("srt") or "").strip():
            avisos.append("Los subtítulos que corregiste son del video sin pausas: al volver a poner las pausas se arman de nuevo "
                          "desde la transcripción (después los podés volver a corregir).")
            nueva.pop("srt", None)

    # --- Encuadre del vertical (14/12): qué parte del cuadro horizontal se conserva ---
    if datos.encuadre is not None:
        if not vertical:
            raise HTTPException(400, "El encuadre es solo para los recortes verticales: el horizontal sale con el cuadro entero.")
        try:
            enc = rc.normalizar_encuadre(datos.encuadre, estricto=True)
        except ValueError as e:
            raise HTTPException(400, str(e))
        if enc != rc.normalizar_encuadre(edicion.get("encuadre")):
            nueva["encuadre"] = enc
            partes.append(f"encuadre {rc.texto_encuadre(enc)}")
        elif "encuadre" in edicion:
            nueva["encuadre"] = edicion["encuadre"]

    # --- Subtítulos (solo vertical) ---
    if vertical:
        srt_actual = edicion.get("srt") or c.get("srt") or ""
        nuevo_srt = None
        if datos.lineas is not None:
            nuevo_srt = rc.armar_srt_de_lineas([l.model_dump() for l in datos.lineas])
        elif datos.srt is not None:
            nuevo_srt = datos.srt.strip().replace("\r", "")
        if tramo_cambio or segmentos_cambio:
            # (22/10) cambiar los pedazos (sacar, estirar, reordenar) mueve la timeline igual que cambiar el tramo: misma regla
            que = "el tramo" if tramo_cambio else "los pedazos"
            corregido = (nuevo_srt if nuevo_srt is not None else edicion.get("srt") or "").strip()
            if (corregido and corregido != (c.get("srt") or "").strip()) or edicion.get("srt"):
                if datos.descartar_srt:
                    nueva.pop("srt", None)
                    partes.append("subtítulos rearmados")
                    avisos.append(f"Como cambiaste {que}, los subtítulos se arman de nuevo desde la transcripción para el video nuevo; "
                                  "los corregidos se descartaron. Cuando el video esté listo los podés volver a corregir.")
                else:
                    nueva["srt"] = corregido
                    avisos.append("Los subtítulos que corregiste corresponden al tramo anterior: con el tramo nuevo pueden quedar corridos o cortados." if tramo_cambio
                                  else "Los subtítulos que corregiste corresponden al video anterior: con los pedazos nuevos pueden quedar corridos o cortados.")
            else:
                avisos.append(f"Como cambiaste {que}, los subtítulos se arman de nuevo desde la transcripción para el video nuevo.")
        elif nuevo_srt is not None:
            if not nuevo_srt.strip():
                raise HTTPException(400, "Quedaron todas las líneas vacías: el video saldría sin subtítulos. Dejá al menos una.")
            if nuevo_srt.strip() != srt_actual.strip():
                nueva["srt"] = nuevo_srt
                partes.append("subtítulos corregidos")

        # --- Estilo ---
        if datos.estilo is not None:
            actual = rc.normalizar_estilo(edicion.get("estilo") or c.get("estilo") or _estilo_defecto_equipo())
            estilo = rc.normalizar_estilo(datos.estilo)
            if estilo != actual:
                nueva["estilo"] = estilo
                partes.append("estilo")
            elif "estilo" in edicion:
                nueva["estilo"] = edicion["estilo"]

    if nueva == edicion:
        raise HTTPException(400, "Todavía no cambiaste nada.")
    hoy = datetime.date.today().strftime("%d/%m")
    nota = f"Cambios de {usuario} el {hoy}: {', '.join(partes) or 'edición'}. El video anterior se reemplaza cuando termine."
    version = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    nueva.update(guardado_en=version, guardado_por=usuario)       # (5/11) la versión que la próxima persona tiene que haber visto
    db.actualizar_clip(cid, {"edicion": nueva, "estado": "pedido", "error": None, "nota": nota})
    return {"ok": True, "edicion": {k: v for k, v in nueva.items() if k not in ("guardado_en", "guardado_por")},
            "partes": partes, "avisos": avisos, "version": version,
            "mensaje": "Listo, en unos 15 minutos el recorte aparece con los cambios."}


@router.get("/{cid}/usos")
def usos(cid: str, request: Request):
    """Piezas (no borrador/prueba) que usan ese video: para avisar antes de borrar (db.publicaciones_con_video)."""
    auth.sesion(request)
    c = _cargar(cid)
    try:
        return db.publicaciones_con_video(c.get("url")) if c.get("url") else []
    except Exception as e:
        log.warning("publicaciones_con_video: %s", e)
        return []


@router.delete("/{cid}")
def borrar(cid: str, request: Request):
    """= «🗑 Borrar» de Mis recortes: saca el archivo de WordPress (publicar.borrar_media_por_url) y la fila. Si está listo y
    WordPress no lo borra, no se borra la fila (502 con el aviso). En proceso o con error: se borra lo que haya."""
    usuario, aprueba = _sesion_y_rol(request)
    c = _cargar(cid)
    if not (_propio(c, usuario) or aprueba):
        raise HTTPException(403, "Este recorte lo pidió otra persona: solo quien lo pidió o un aprobador pueden borrarlo.")
    cfg = publicar.Config(os.environ)
    aviso = None
    if c.get("url"):
        ok, aviso = publicar.borrar_media_por_url(cfg, c["url"], quien=usuario)
        if not ok and c.get("estado") == "listo":
            raise HTTPException(502, aviso)
    # (14/12) la tira de cuadros, el cuadro horizontal y la portada propia también salen de WordPress (sin frenar el borrado si fallan)
    for u in _tira(c) + [(c.get("cuadros") or {}).get("horizontal"), c.get("portada_url")]:
        if u:
            try:
                publicar.borrar_media_por_url(cfg, u, quien=usuario)
            except Exception as e:
                log.warning("No pude borrar el cuadro %s: %s", u, e)
    db.borrar_clip(cid)
    from .proyectos import quitar_de_todos_los_proyectos
    quitar_de_todos_los_proyectos("recorte", cid)   # (2/11) que no quede como «(ya no existe)» en una carpeta
    return {"ok": True, "aviso": aviso}


# ---------------- Portada del reel (14/12, documento de Beto: «elegir la portada del reel, hoy queda un cuadro al azar») ----------------
class Portada(BaseModel):
    url: Optional[str] = None      # un cuadro de la tira (clips.cuadros.tira); null = ninguna elegida (vale el del medio)


def _guardar_portada(c, url, usuario):
    """Deja clips.portada_url = url. Si la anterior era una imagen propia (no está en la tira), se borra de WordPress."""
    anterior = c.get("portada_url")
    if anterior and anterior != url and anterior not in _tira(c):
        try:
            publicar.borrar_media_por_url(publicar.Config(os.environ), anterior, quien=usuario)
        except Exception as e:
            log.warning("No pude borrar la portada anterior %s: %s", anterior, e)
    db.actualizar_clip(c["id"], {"portada_url": url})
    c["portada_url"] = url
    return {"ok": True, "portada_url": url, "portada_efectiva": portada_para_publicar(c)}


@router.post("/{cid}/portada")
def elegir_portada(cid: str, datos: Portada, request: Request):
    """Un clic en un cuadro de la tira lo deja como portada del reel (clips.portada_url); null la saca (al publicar va el del medio).
    No regenera nada: la portada es un dato aparte del video. Mismos permisos que editar, sobre un recorte listo."""
    usuario, aprueba = _sesion_y_rol(request)
    c = _cargar(cid)
    if not _puede_cambiar(c, usuario, aprueba):
        raise HTTPException(403, "Este recorte lo pidió otra persona: solo quien lo pidió, un aprobador o quien lo tiene en una carpeta con permiso de edición pueden elegir la portada.")
    if c.get("estado") != "listo" or not c.get("url"):
        raise HTTPException(409, "La portada se elige cuando el recorte está listo.")
    url = (datos.url or "").strip() or None
    if url and url not in _tira(c) and url != c.get("portada_url"):
        raise HTTPException(400, "Esa imagen no es un cuadro de la tira de este recorte. Para una imagen propia usá «Subir una portada».")
    return _guardar_portada(c, url, usuario)


@router.post("/{cid}/portada/subir")
def subir_portada(cid: str, request: Request, archivo: UploadFile = File(...)):
    """«Subir una portada»: una imagen propia (jpg/png/webp, hasta 5 MB). Se pasa a JPEG (Instagram pide JPEG para cover_url) de
    hasta 1080×1920, se sube a WordPress y queda elegida."""
    usuario, aprueba = _sesion_y_rol(request)
    c = _cargar(cid)
    if not _puede_cambiar(c, usuario, aprueba):
        raise HTTPException(403, "Este recorte lo pidió otra persona: solo quien lo pidió, un aprobador o quien lo tiene en una carpeta con permiso de edición pueden elegir la portada.")
    if c.get("estado") != "listo" or not c.get("url"):
        raise HTTPException(409, "La portada se elige cuando el recorte está listo.")
    if (archivo.content_type or "").lower() not in TIPOS_PORTADA:
        raise HTTPException(415, "La portada tiene que ser una imagen jpg, png o webp.")
    datos = archivo.file.read(MAX_PORTADA_MB * 1024 * 1024 + 1)
    if len(datos) > MAX_PORTADA_MB * 1024 * 1024:
        raise HTTPException(413, f"La imagen pesa más de {MAX_PORTADA_MB} MB.")
    if not datos:
        raise HTTPException(400, "El archivo está vacío.")
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(datos)))
        im = im.convert("RGB")
        im.thumbnail((1080, 1920))
        salida = io.BytesIO()
        im.save(salida, "JPEG", quality=88, optimize=True)
        jpg = salida.getvalue()
    except Exception as e:
        raise HTTPException(400, f"No pude leer la imagen: {str(e)[:120]}")
    nombre = f"portada-{re.sub(r'[^a-z0-9]+', '-', str(cid).lower())[:24]}-{uuid.uuid4().hex[:6]}.jpg"
    titulo = f"Portada · {(c.get('titulo') or c.get('video_id') or '')[:80]}"
    r = publicar.subir_imagen_wordpress(publicar.Config(os.environ), jpg, nombre, titulo=titulo, etiquetas=["clip-portada"], quien=usuario, pieza=titulo)
    if not r.get("url"):
        raise HTTPException(502, r.get("aviso") or "WordPress no aceptó la imagen.")
    return _guardar_portada(c, r["url"], usuario)


class Compartir(BaseModel):
    compartido: bool


@router.post("/{cid}/compartir")
def compartir(cid: str, datos: Compartir, request: Request):
    """(2/11) El dueño comparte el recorte con el equipo (aparece en «Del equipo» y se puede guardar en proyectos ajenos) o deja
    de compartirlo. Solo el dueño, no los aprobadores: la regla es que lo permita quien lo pidió."""
    usuario, aprueba = _sesion_y_rol(request)
    c = _cargar(cid)
    if not _propio(c, usuario):
        raise HTTPException(403, "Solo quien pidió el recorte puede compartirlo.")
    db.actualizar_clip(cid, {"compartido": bool(datos.compartido)})
    return {"ok": True, "compartido": bool(datos.compartido)}


@router.post("/{cid}/reintentar")
def reintentar(cid: str, usuario=Depends(auth.aprobador)):
    """Panel admin → Clips → «↻ Reintentar»: un recorte en error vuelve a la cola (respeta la edición si la hay)."""
    c = _cargar(cid)
    if c.get("estado") != "error":
        raise HTTPException(409, "Solo se reintenta un recorte que falló.")
    db.actualizar_clip(cid, {"estado": "pedido", "error": None})
    return {"ok": True}


@router.get("/{cid}/descargar")
def descargar(cid: str, request: Request):
    """(3/11, reunión con Julián) «Descargar»: el mp4 tal cual está en WordPress, como archivo adjunto. La web no puede bajarlo
    directo desde WordPress (otro origen: el navegador lo abre en vez de guardarlo), así que la API lo baja y lo entrega.
    Lo ve cualquiera que vea el recorte (propio, compartido o aprobador), igual que «Abrir»."""
    _sesion_y_rol(request)
    c = _cargar(cid)
    if c.get("estado") != "listo" or not c.get("url"):
        raise HTTPException(409, "Ese recorte todavía no está listo.")
    datos, err = publicar.bajar_bytes(c["url"])
    if datos is None:
        raise HTTPException(502, f"No pude bajar el video de WordPress: {err}")
    nombre = os.path.basename(c["url"].split("?")[0]) or f"recorte-{cid}.mp4"
    return Response(content=datos, media_type="video/mp4",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Content-Length": str(len(datos))})

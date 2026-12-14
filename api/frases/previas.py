"""Vistas previas: la imagen compuesta de una frase y el mensaje de WhatsApp (prototipo). (3/11: antes en api/frases_rutas.py; montado bajo /frases por api/frases/__init__.py)."""
import calendar, datetime, json, logging, os, re, threading
from collections import OrderedDict
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from .. import auth
from . import _comun as c
from ._comun import DIAS, MESES, ESTADO_TXT, Nueva, Edicion, Mover, Intercambio, Reparto, Vaciar, PruebaMail, Activa, Canales, Solicitud, Resolver   # noqa: F401
import db                       # noqa: E402  (api/__init__ pone la raíz del repo en sys.path)
import programar_frases as pf   # noqa: E402
import canales as _canales      # noqa: E402  (hay una ruta llamada `canales` en manana.py)

log = logging.getLogger("api")
router = APIRouter()


FORMATOS_PREVIA = ("cuadrado", "historia")      # (14/12, Julián) la cuadrada del mail y el posteo, o la historia vertical de Instagram

# (15/12, Beto) La tarjeta «Mañana» pide la imagen (previa.jpg) y aparte el aviso del velo automático (previa-info): se compone una vez
# y queda en una caché chica por frase + texto + foto + estilo + formato. La API se reinicia seguido: no hace falta vencimiento.
_CACHE_PREVIAS: "OrderedDict[str, tuple]" = OrderedDict()
_CACHE_PREVIAS_MAX = 16
_candado_previas = threading.Lock()


def _foto_previa(f, foto):
    """La foto con la que se arma la vista previa: la propuesta (?foto=) o la de la frase / por defecto / del banco. (url, de dónde)."""
    cfg, publicar = c._cfg()
    if c._url_foto(foto):
        return c._url_foto(foto), "propuesta (no guardada)"
    return pf.foto_de_fondo(f, cfg, db, publicar)


def _componer_previa(f, foto, formato):
    """(bytes JPEG, info del velo) con caché. Mismo programar_frases.componer_detalle que usa el envío real, así la vista previa es lo que sale."""
    estilo = pf.estilo_de(f, db)
    clave = json.dumps([f.get("id"), f.get("texto"), f.get("autor"), foto, estilo, formato or None], sort_keys=True, default=str, ensure_ascii=False)
    with _candado_previas:
        if clave in _CACHE_PREVIAS:
            _CACHE_PREVIAS.move_to_end(clave)
            return _CACHE_PREVIAS[clave]
    jpg, info = pf.componer_detalle(f, foto, estilo, formato=formato or None)
    with _candado_previas:
        _CACHE_PREVIAS[clave] = (jpg, info or {})
        while len(_CACHE_PREVIAS) > _CACHE_PREVIAS_MAX:
            _CACHE_PREVIAS.popitem(last=False)
    return jpg, info or {}


@router.get("/{fid}/previa.jpg")
def previa(fid: str, foto: str = "", formato: str = "", usuario=Depends(auth.usuario_actual)):
    """La imagen compuesta chica (frase + autor + logo sobre la foto), como va a salir (frases_ui._vista_previa).
    Con ?foto=<url> la compone con esa foto en vez de la guardada (2/11 tarde: ver cómo quedaría una propuesta).
    Con ?formato=historia la arma en 1080×1920, como sale la historia de Instagram (14/12, weekly: Julián quiere ver el recorte
    de cada foto apaisada); sin formato (o cuadrado) es la de 1080×1080 del mail y el posteo. Mismo programar_frases.componer
    que usa el envío real, así la vista previa es lo que sale."""
    if formato and formato not in FORMATOS_PREVIA:
        raise HTTPException(400, "formato tiene que ser cuadrado o historia.")
    f = c._frase(fid)
    foto, de_donde = _foto_previa(f, foto)
    if not foto:
        raise HTTPException(404, "Sin foto para la vista previa: elegí una para la frase o cargá una por defecto en Configuración.")
    try:
        jpg, _info = _componer_previa(f, foto, formato)
    except Exception as e:
        raise HTTPException(502, f"No pude armar la vista previa: {e}")
    return Response(jpg, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=300", "X-Foto-De": de_donde.encode("ascii", "ignore").decode()})


@router.get("/{fid}/previa-info")
def previa_info(fid: str, foto: str = "", formato: str = "", usuario=Depends(auth.usuario_actual)):
    """(15/12, Beto) Lo que la imagen no puede decir: el aviso del velo automático («esta foto es clara, le puse más velo»), el
    contraste medido y el velo final de la vista previa de previa.jpg (mismos parámetros). Sin foto, aviso None y `sin_foto`."""
    if formato and formato not in FORMATOS_PREVIA:
        raise HTTPException(400, "formato tiene que ser cuadrado o historia.")
    f = c._frase(fid)
    foto, de_donde = _foto_previa(f, foto)
    if not foto:
        return {"aviso": None, "contraste": None, "velo": None, "sin_foto": True, "foto_de": de_donde, "formato": formato or "cuadrado"}
    try:
        _jpg, info = _componer_previa(f, foto, formato)
    except Exception as e:
        raise HTTPException(502, f"No pude armar la vista previa: {e}")
    return {"aviso": info.get("aviso"), "contraste": info.get("contraste"), "velo": info.get("velo"), "sin_foto": False,
            "foto_de": de_donde, "formato": formato or "cuadrado"}


@router.get("/{fid}/practica.jpg")
def previa_practica(fid: str, formato: str = "", usuario=Depends(auth.usuario_actual)):
    """(14/12, weekly) La segunda historia: la práctica del día de esa frase sobre la placa de color, como la compone la cola
    (programar_frases.componer_practica, 1080×1920; ?formato=cuadrado para la 1080×1080). 404 si la frase no tiene práctica."""
    if formato and formato not in FORMATOS_PREVIA:
        raise HTTPException(400, "formato tiene que ser cuadrado o historia.")
    f = c._frase(fid)
    if not pf.practica_de(f):
        raise HTTPException(404, "Esta frase no tiene práctica del día: ese día sale solo la frase.")
    try:
        jpg = pf.componer_practica(f, pf.estilo_de(f, db), formato=formato or "historia")
    except Exception as e:
        raise HTTPException(502, f"No pude armar la placa de la práctica: {e}")
    return Response(jpg, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=300"})


@router.get("/whatsapp/previa/{fecha}")
def whatsapp_previa(fecha: str, usuario=Depends(auth.usuario_actual)):
    """El mensaje al grupo de la comunidad tal cual se mandaría (publicar.mensaje_whatsapp + la imagen compuesta embebida).
    Prototipo de la reunión del 2/11: todavía no hay forma de mandar desde la cuenta común; el modo lo dice."""
    import base64
    c._con_db()
    d = c._fecha(fecha)
    f = db.frase_del_dia(d.isoformat())
    if not f:
        raise HTTPException(404, f"El {c._fecha_txt(d)} no tiene frase asignada.")
    cfg, publicar = c._cfg()
    imagen, de_donde = "", "sin foto"
    try:
        foto, de_donde = pf.foto_de_fondo(f, cfg, db, publicar)
        if foto:
            jpg = pf.componer(f, foto, pf.estilo_de(f, db))
            imagen = "data:image/jpeg;base64," + base64.b64encode(jpg).decode("ascii")
    except Exception as e:
        de_donde = f"no pude componer la imagen: {e}"
    pid = ((f.get("piezas") or {}).get("whatsapp"))
    p = db.obtener_publicacion(pid) if pid else None
    canales = db.obtener_config("frase_canales") or pf.CANALES_DEFECTO
    return {"fecha": d.isoformat(), "fecha_texto": c._fecha_txt(d), "texto": publicar.mensaje_whatsapp(f.get("texto"), f.get("autor")),
            "imagen": imagen, "imagen_de": de_donde, "grupo": os.environ.get("WHATSAPP_GRUPO") or "Comunidad Vivir Agradecidos",
            "modo": cfg.modo_wa, "canal_prendido": "whatsapp" in canales, "frase": c._publica(f),
            "pieza": {"id": pid, "estado": p.get("estado"), "fecha_programada": p.get("fecha_programada")} if p else None,
            "aviso": ("Prototipo: así saldría en el grupo. Por ahora no se manda: la cuenta común de la fundación no tiene API "
                      "(la reunión descartó WhatsApp Business). Cuando se defina cómo mandar, se prende el modo real sin cambiar esta pantalla.")}

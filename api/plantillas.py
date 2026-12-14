"""(14/12, weekly) Plantillas de campaña: la lógica pura, sin rutas. Una plantilla es un diseño base con nombre: fija casi todos los
valores de composición que hoy son controles sueltos de Diseñar (`parametros`) y deja pocas `variables` para la persona (foto, texto,
frase, bajada, firma, fecha, canal). Las claves de `parametros` son las mismas de api/pieza.Pieza, así viajan tal cual en
publicaciones.resultado.pieza (con sus claves cortas) y las compone imagen.componer_imagen sin traducción.

Las rutas están en api/plantillas_rutas.py; api/publicar_rutas.py llama a `aplicar` al guardar o mandar una pieza con plantilla_id,
así la identidad de la campaña no depende de lo que mandó la pantalla.
"""
from fastapi import HTTPException

import imagen     # noqa: E402  (api/__init__ pone la raíz del repo en sys.path)
import canales    # noqa: E402

# Lo que fija una plantilla (claves = campos de Pieza). `formato` es por canal: {"instagram": "vertical", "facebook": "cuadrado"}.
CLAVES_PARAMETROS = ("formato", "tipografia", "peso", "tamano", "color", "posicion", "alineacion", "logo", "posicion_logo", "firma",
                     "usar_compuesta", "subtitulo", "encuadre", "acercamiento", "velo_auto")   # (15/12, Beto) los tres últimos
# los parámetros que se copian tal cual a la pieza (los demás tienen regla propia en `aplicar`)
CLAVES_DIRECTAS = ("tipografia", "peso", "tamano", "color", "posicion", "alineacion", "logo", "posicion_logo", "usar_compuesta",
                   "encuadre", "acercamiento", "velo_auto")
# Lo que la persona puede tocar aunque haya plantilla, en el orden en que se muestran. Lo que no esté acá lo fija la plantilla.
VARIABLES = {
    "foto": "La foto (o las fotos del carrusel)",
    "texto": "El texto de la pieza: título, caption y hashtags",
    "frase": "La frase sobre la foto",
    "bajada": "La bajada (texto debajo del título)",
    "firma": "La firma",
    "fecha": "Cuándo sale",
    "canal": "El canal",
}
VARIABLES_DEFECTO = ("foto", "texto", "frase", "fecha", "canal")
CANALES_PERMITIDOS = ("instagram", "facebook")       # las plantillas son de composición de foto: solo redes
NOMBRE_MAX = 80


def _opciones(clave):
    return {"tipografia": imagen.TIPOGRAFIAS, "peso": imagen.PESOS, "tamano": imagen.TAMANOS, "color": imagen.COLORES,
            "posicion": imagen.POSICIONES, "alineacion": imagen.ALINEACIONES, "logo": imagen.LOGOS,
            "posicion_logo": imagen.POSICIONES_LOGO, "encuadre": imagen.ENCUADRES}.get(clave)


def validar_canales(lista):
    out = []
    for c in lista or []:
        c = str(c or "").strip().lower()
        if c not in CANALES_PERMITIDOS:
            raise HTTPException(400, f"El canal «{c}» no admite plantillas: solo {' y '.join(CANALES_PERMITIDOS)}.")
        if c not in out:
            out.append(c)
    if not out:
        raise HTTPException(400, "La plantilla tiene que aplicar al menos a un canal (Instagram o Facebook).")
    return out


def validar_variables(lista):
    out = []
    for v in lista or []:
        v = str(v or "").strip().lower()
        if v not in VARIABLES:
            raise HTTPException(400, f"«{v}» no es una variable: las posibles son {', '.join(VARIABLES)}.")
        if v not in out:
            out.append(v)
    return out


def validar_parametros(par):
    """Deja solo las claves conocidas con valores que imagen.py entiende; 400 si un valor no existe en las listas."""
    if not isinstance(par, dict):
        raise HTTPException(400, "Los parámetros tienen que ser un objeto {clave: valor}.")
    out = {}
    for k, v in par.items():
        if k not in CLAVES_PARAMETROS:
            continue
        if v is None:
            continue
        if k == "formato":
            if isinstance(v, str):
                v = {c: v for c in CANALES_PERMITIDOS}
            if not isinstance(v, dict):
                raise HTTPException(400, "El formato va por canal: {\"instagram\": \"vertical\", \"facebook\": \"cuadrado\"}.")
            fmts = {}
            for c, f in v.items():
                if f is None or f == "":
                    continue
                if f not in imagen.FORMATOS or f == "historia":
                    raise HTTPException(400, f"El formato «{f}» no existe (o es historia, que no se fija por plantilla).")
                fmts[str(c).lower()] = f
            out[k] = fmts
        elif k in ("usar_compuesta", "velo_auto"):
            out[k] = bool(v)
        elif k == "acercamiento":
            try:
                z = float(v)
            except (TypeError, ValueError):
                raise HTTPException(400, "El acercamiento tiene que ser un número (1 = la foto entera, hasta 3).")
            if not (imagen.ACERCAMIENTO_MIN <= z <= imagen.ACERCAMIENTO_MAX):
                raise HTTPException(400, f"El acercamiento va de {imagen.ACERCAMIENTO_MIN:g} a {imagen.ACERCAMIENTO_MAX:g}.")
            out[k] = imagen.acercamiento_valido(z)
        elif k in ("firma", "subtitulo"):
            out[k] = str(v).strip()
        else:
            opciones = _opciones(k)
            if opciones is not None and v not in opciones:
                raise HTTPException(400, f"«{v}» no es un valor válido de {k}: {', '.join(opciones)}.")
            out[k] = v
    return out


def parametros_de_pieza(p, canal):
    """Los parámetros que saldrían de una pieza ya diseñada («Guardar como plantilla»): sus valores de diseño normalizados con los
    defaults de Diseñar (publicar_rutas._normalizar_diseno). El formato queda para el canal de la pieza; los demás canales toman
    el formato que sugiere el registro de canales."""
    from . import publicar_rutas as pr     # import local: publicar_rutas importa este módulo
    d = pr._normalizar_diseno(p, canal)
    formato = {c: pr.FORMATO_POR_CANAL.get(c, "cuadrado") for c in CANALES_PERMITIDOS}
    if d["formato"] != "historia":
        formato[canal] = d["formato"]
    return {"formato": formato, "tipografia": d["tipografia"], "peso": d["peso"], "tamano": d["tamano"], "color": d["color"],
            "posicion": d["posicion"], "alineacion": d["alineacion"], "logo": d["logo"], "posicion_logo": d["posicion_logo"],
            "firma": (p.firma if p.firma is not None else pr.FIRMA_DEFECTO).strip(), "usar_compuesta": bool(p.usar_compuesta),
            "subtitulo": "", "encuadre": d["encuadre"], "acercamiento": d["acercamiento"], "velo_auto": d["velo_auto"]}


def aplicar(p, pl, canal=None):
    """Pone en la pieza `p` (api/pieza.Pieza) los valores fijos de la plantilla `pl` (fila de la tabla), respetando sus variables:
    la firma solo si no es variable, la bajada se fija (vacía) si no es variable, el formato por canal salvo en una historia o un
    video. Deja p.plantilla_id. 400 si el canal de la pieza no está entre los de la plantilla."""
    canal = (canal or p.canal_clave())
    canales_pl = [str(c).lower() for c in (pl.get("canales") or [])]
    if canal not in canales_pl:
        nombres = ", ".join(canales.textos().get(c, c) for c in canales_pl) or "ningún canal"
        raise HTTPException(400, f"La plantilla «{pl.get('nombre')}» es para {nombres}, no para {canales.textos().get(canal, canal)}.")
    par = pl.get("parametros") or {}
    variables = set(pl.get("variables") or [])
    for k in CLAVES_DIRECTAS:
        if par.get(k) is not None:
            setattr(p, k, par[k])
    if "firma" not in variables and par.get("firma") is not None:
        p.firma = par["firma"]
    if "bajada" not in variables:
        p.subtitulo = (par.get("subtitulo") or "").strip() or None
    if "frase" not in variables:
        p.texto_imagen = ""                       # la plantilla no lleva frase encima (foto sola, o solo el logo)
    es_historia = p.formato == "historia" or (p.video_url and p.vfmt == "historia")
    fmt = par.get("formato") or {}
    fmt = fmt.get(canal) if isinstance(fmt, dict) else fmt
    if fmt and not es_historia and not p.video_url and fmt in imagen.FORMATOS:
        p.formato = fmt
    p.plantilla_id = str(pl.get("id"))
    return p


def publica(pl, proyectos_por_id=None):
    """La plantilla como la ve la web: la fila más el nombre de la campaña (si se conoce) y los textos de las variables."""
    out = dict(pl)
    out["canales"] = list(pl.get("canales") or [])
    out["variables"] = list(pl.get("variables") or [])
    out["parametros"] = dict(pl.get("parametros") or {})
    pr = (proyectos_por_id or {}).get(str(pl.get("proyecto_id") or ""))
    out["proyecto_nombre"] = pr.get("nombre") if pr else None
    out["canales_texto"] = [canales.textos().get(c, c) for c in out["canales"]]
    return out

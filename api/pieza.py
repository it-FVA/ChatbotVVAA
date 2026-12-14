"""(3/11, revisión 5.2 punto 10) El modelo ÚNICO de una pieza, compartido por el chat (api/chat_rutas: /publicaciones/borrador y
/a-aprobar) y por Diseñar (api/publicar_rutas: /publicar/borrador, /a-aprobar y /enviar). Antes había dos modelos Pydantic (Pieza y
PiezaCompleta) y dos `_datos_borrador` que armaban el mismo dict con claves cortas; un campo nuevo se agregaba cuatro veces.

Un campo nuevo en la pieza = un campo acá (y, si se guarda con clave corta en `publicaciones.resultado.pieza`, una entrada en
CLAVES_CORTAS). a_borrador() y desde_fila() lo recorren solos; los tipos de la web salen del OpenAPI (`npm run tipos` en web/).
"""
import re
from typing import Optional

from fastapi import HTTPException
from pydantic import BaseModel, field_validator

import publicar      # noqa: E402  (api/__init__ pone la raíz del repo en sys.path): alt_de, el texto alternativo propuesto

ZONA_HORARIA = "-03:00"            # las fechas del formulario son hora de Argentina
CANALES_CON_HASHTAGS = ("instagram", "facebook")     # (2/12, Julián) los hashtags van al final del copy solo en estos canales


def normalizar_hashtags(s):
    """(2/12, pedido de Julián) El campo «Hashtags» como se guarda: cada palabra con # delante (si no lo traía), separadas por un
    espacio, sin repetidas (sin distinguir mayúsculas) y sin vacíos. Acepta comas y saltos de línea como separadores. Vacío → None."""
    vistos, salida = set(), []
    for palabra in re.split(r"[\s,]+", s or ""):
        palabra = palabra.strip().lstrip("#")
        if not palabra:
            continue
        if palabra.lower() in vistos:
            continue
        vistos.add(palabra.lower())
        salida.append("#" + palabra)
    return " ".join(salida) or None


def con_hashtags(texto, hashtags, canal):
    """(2/12, Julián) El texto que va a la cola: el copy y, en Instagram y Facebook, los hashtags al final en un párrafo aparte.
    Si el texto ya termina con esos mismos hashtags (una fila guardada ya unida, o la persona los escribió en el copy) no se repiten."""
    texto = (texto or "").rstrip()
    hashtags = normalizar_hashtags(hashtags)
    if not hashtags or (canal or "").strip().lower() not in CANALES_CON_HASHTAGS:
        return texto
    ultimas = texto.split()[-len(hashtags.split()):] if texto else []
    if ultimas and all(p.startswith("#") for p in ultimas) and (normalizar_hashtags(" ".join(ultimas)) or "").lower() == hashtags.lower():
        return texto
    return (texto + "\n\n" + hashtags) if texto else hashtags

# Campo del modelo → clave corta con la que se guarda en publicaciones.resultado.pieza (borradores y pruebas, desde el 22/10).
# Los campos que no están acá se guardan con su nombre.
CLAVES_CORTAS = {"imagen_url": "url", "imagen_busqueda": "busq", "formato": "fmt", "posicion_logo": "plogo", "tipografia": "tipo",
                 "posicion": "pos", "alineacion": "ali", "usar_compuesta": "usar_comp"}
# Campos que NO van al dict guardado (se derivan o viajan aparte)
NO_SE_GUARDAN = ("borrador_id", "fecha", "hora", "canal")
# (15/12, documento de Beto) salidas de foto que se pueden marcar de a varias en Diseñar: canal y formato. Una historia es la misma
# foto en 1080×1920 (sin texto debajo); el posteo lleva el formato de la pieza (cuadrado, vertical o retrato).
SALIDAS_FOTO = {
    "instagram:posteo": {"canal": "instagram", "formato": None, "texto": "Instagram · Posteo"},
    "instagram:historia": {"canal": "instagram", "formato": "historia", "texto": "Instagram · Historia"},
    "facebook:posteo": {"canal": "facebook", "formato": None, "texto": "Facebook · Posteo"},
    "facebook:historia": {"canal": "facebook", "formato": "historia", "texto": "Facebook · Historia"},
}


class FotoDiseno(BaseModel):
    """(18/11, Franco) Qué lleva encima una foto del carrusel. `texto`: None = la frase común de la pieza (texto_imagen), "" = esta foto sin
    frase (solo el logo), otra cosa = una frase propia. `compuesta`: False = esta foto sale tal cual, sin frase ni logo.
    (26/11, pedido de Julián) `firma`: None = la firma común de la pieza, "" = esta foto sin firma, otra cosa = una firma propia
    (un carrusel con tres citas de tres autores lleva tres firmas).
    (2/12, pedido de Julián) `subtitulo`: el texto aparte debajo del título de ESTA placa; None = sin subtítulo (no hereda el de la pieza:
    una carátula es una sola placa)."""
    url: str = ""
    texto: Optional[str] = None
    compuesta: bool = True
    firma: Optional[str] = None
    subtitulo: Optional[str] = None
    logo: Optional[str] = None      # (2/12, Julián) None = el logo de la pieza, "Sin logo" = esta foto sin logo (para que no se repita en todas las placas)


class Salida(BaseModel):
    """(15/12, documento de Beto: «una pieza, todos los formatos de una vez») Una salida más de la misma pieza, además de la principal
    (el canal y formato de la pieza): canal (instagram | facebook), formato (cuadrado | vertical | retrato | historia; None = el del
    canal) y, si se quiere, un encuadre y acercamiento propios (None = los de la pieza; la historia necesita más aire arriba)."""
    canal: str
    formato: Optional[str] = None
    encuadre: Optional[str] = None
    acercamiento: Optional[float] = None

    def clave(self):
        """'instagram:historia' | 'facebook:posteo'…: lo que identifica la salida (una por canal y formato)."""
        c = (self.canal or "").strip().lower()
        return f"{c}:{'historia' if self.formato == 'historia' else 'posteo'}"

    def etiqueta(self):
        """«Instagram · Historia», «Facebook · Posteo (vertical)»: para las tarjetas de Aprobación y Mis publicaciones."""
        base = SALIDAS_FOTO.get(self.clave(), {}).get("texto") or self.canal
        return base + (f" ({self.formato})" if self.formato and self.formato not in ("historia", "cuadrado") else "")


class Pieza(BaseModel):
    """Todo lo que deja el formulario de Diseñar (= los campos) o el recuadro «Publicar esta pieza» del chat (que manda menos)."""
    canal: str                                  # wordpress | instagram | facebook | youtube (canales.de_disenar())
    titulo: str = ""
    texto: str = ""
    # (2/12, pedido de Julián) Hashtags aparte del copy («#Gratitud #VivirAgradecidos»): van al final del texto en Instagram y Facebook
    # (con_hashtags, al mandar a aprobación o enviar). WordPress y WhatsApp no los llevan. Se guardan normalizados (normalizar_hashtags).
    hashtags: Optional[str] = None
    imagen_url: Optional[str] = None            # foto del banco, URL pegada o la subida con POST /banco/subir
    imagen_busqueda: Optional[str] = None
    fecha: Optional[str] = None                 # 'YYYY-MM-DD'
    hora: Optional[str] = None                  # 'HH:MM'
    # Diseño de la foto (Instagram / Facebook)
    texto_imagen: Optional[str] = None
    subtitulo: Optional[str] = None             # (2/12, Julián) placas tipo carátula: texto aparte debajo del título
    tamano: Optional[str] = None                # (2/12, Julián) tamaño del título: automático | chico | mediano | grande (imagen.TAMANOS)
    firma: Optional[str] = None
    formato: Optional[str] = None               # cuadrado | vertical | historia
    tipografia: Optional[str] = None
    peso: Optional[str] = None                  # normal | fina | negrita
    color: Optional[str] = None                 # (2/12) blanco | azul Fundación | negro (imagen.COLORES)
    posicion: Optional[str] = None              # centro | arriba | abajo
    alineacion: Optional[str] = None            # centro | izquierda
    logo: Optional[str] = None                  # nombre de imagen.LOGOS ('Sin logo' = ninguno)
    posicion_logo: Optional[str] = None
    usar_compuesta: bool = True                 # «Publicar así»: destildado = va la foto sola
    # (15/12, documento de Beto) encuadre de la foto (imagen.ENCUADRES, grilla de nueve; None = centro), acercamiento (1 = la foto
    # entera, hasta imagen.ACERCAMIENTO_MAX) y si el velo sube solo cuando la foto es clara (None = sí)
    encuadre: Optional[str] = None
    acercamiento: Optional[float] = None
    velo_auto: Optional[bool] = None
    # Pieza de video (un recorte que ya está en WordPress)
    video_url: Optional[str] = None
    video_formato: Optional[str] = None         # horizontal | vertical (el del recorte)
    vfmt: Optional[str] = None                  # reel | historia (formato en Instagram)
    borrador_id: Optional[str] = None           # si se está retomando un borrador: se actualiza (o se elimina al mandar)
    # (5/11, Franco) Carrusel: las URLs https de las fotos, en orden (2 a 10). imagen_url es la primera (la portada).
    imagenes: Optional[list[str]] = None
    # (18/11, Franco) Carrusel con composición: por foto, si va compuesta y con qué frase (alineada a `imagenes`; se empareja por url).
    # Sin esta lista, todas las fotos llevan la frase común (texto_imagen), la firma y el logo de la pieza, como la foto única.
    imagenes_diseno: Optional[list[FotoDiseno]] = None
    # (14/12, weekly: plantillas de campaña) La plantilla con la que se diseñó (api/plantillas.py). Al guardar o mandar la pieza la API
    # vuelve a aplicar sus valores fijos (publicar_rutas._con_plantilla): la identidad de la campaña no depende de la pantalla.
    plantilla_id: Optional[str] = None
    # (15/12, documento de Beto) Texto alternativo de la foto (accesibilidad y alcance): va como alt_text al contenedor de imagen de
    # Instagram (posteo y cada foto del carrusel; Instagram no lo acepta en historias ni reels) y como alt_text_custom a la foto de
    # Facebook (posteo, carrusel e historia). None = se propone solo desde la frase y la firma (publicar.alt_de).
    alt: Optional[str] = None
    # (15/12, documento de Beto) Las OTRAS salidas de esta misma pieza (además del canal y formato de la pieza): al mandar a aprobación
    # se crea una fila de `publicaciones` por salida, todas con el mismo resultado.grupo. Solo piezas de una foto en Instagram o Facebook.
    salidas: Optional[list[Salida]] = None

    @field_validator("hashtags", mode="before")
    @classmethod
    def _normalizar_hashtags(cls, v):
        """(2/12, Julián) Se guardan ya normalizados: «gratitud, #Vivir  #vivir» → «#gratitud #Vivir»; vacío → None."""
        return normalizar_hashtags(v if isinstance(v, str) else "") if v is not None else None

    def aplicar_carrusel(self, canal, estricto=True):
        """(5/11, Franco) Valida y normaliza un carrusel. Sin `imagenes` no hace nada y devuelve None. Con `imagenes` devuelve la
        lista limpia, deja imagen_url = la primera y el formato en cuadrado o vertical (una historia no es un carrusel).
        (18/11, Franco) La frase, la firma y el logo SÍ quedan: cada foto se compone como la foto única (publicar_rutas._compuestas_carrusel);
        `imagenes_diseno` queda alineada a `imagenes` (emparejada por url; lo que falte, con la frase común y compuesta).
        `estricto=False` (guardar borrador): deja guardar con 1 o más fotos, para poder retomarlo a medio armar."""
        if not self.imagenes:
            self.imagenes = None
            self.imagenes_diseno = None
            return None
        lista = [str(u).strip() for u in self.imagenes if str(u or "").strip()]
        if not lista:
            self.imagenes = None
            self.imagenes_diseno = None
            return None
        canal = (canal or "").strip().lower()
        if canal not in ("instagram", "facebook") or (canal == "instagram" and "historia" in ((self.formato or ""), (self.vfmt or ""))):
            raise HTTPException(400, "El carrusel solo sale en posteo de Instagram o Facebook.")
        if (self.video_url or "").strip():
            raise HTTPException(400, "Un carrusel no puede llevar un video a la vez.")
        if len(lista) > 10 or (estricto and len(lista) < 2):
            raise HTTPException(400, "Un carrusel lleva entre 2 y 10 fotos.")
        if not all(u.startswith("https://") for u in lista):
            raise HTTPException(400, "Las fotos del carrusel tienen que ser direcciones https.")
        self.imagenes = lista
        self.imagen_url = lista[0]
        if self.formato not in ("cuadrado", "vertical", "retrato"):
            self.formato = None          # el default del canal (publicar_rutas.FORMATO_POR_CANAL); Instagram recorta todas al de la primera
        por_url = {d.url: d for d in (self.imagenes_diseno or []) if d.url}
        previos = list(self.imagenes_diseno or [])
        self.imagenes_diseno = [por_url.get(u) or (previos[i] if i < len(previos) and not previos[i].url else None) or FotoDiseno(url=u)
                                for i, u in enumerate(lista)]
        for d, u in zip(self.imagenes_diseno, lista):
            d.url = u
            d.texto = d.texto.strip() if isinstance(d.texto, str) and d.texto.strip() else ("" if d.texto is not None else None)
            d.firma = d.firma.strip() if isinstance(d.firma, str) and d.firma.strip() else ("" if d.firma is not None else None)
            d.subtitulo = d.subtitulo.strip() if isinstance(d.subtitulo, str) and d.subtitulo.strip() else None
            d.logo = d.logo.strip() if isinstance(d.logo, str) and d.logo.strip() else None
        return lista

    def diseno_foto(self, i):
        """(18/11) El diseño de la foto i del carrusel: (texto efectivo, compuesta). texto None en la foto = la frase común."""
        d = self.imagenes_diseno[i] if self.imagenes_diseno and i < len(self.imagenes_diseno) else FotoDiseno()
        texto = (self.texto_imagen or "").strip() if d.texto is None else d.texto
        return texto, bool(d.compuesta)

    def logo_foto(self, i, logo_pieza):
        """(2/12) El logo de la foto i del carrusel: None si la foto dice «Sin logo»; si no, el de la pieza (ya resuelto: None = sin logo)."""
        d = self.imagenes_diseno[i] if self.imagenes_diseno and i < len(self.imagenes_diseno) else FotoDiseno()
        if d.logo == "Sin logo":
            return None
        return d.logo or logo_pieza

    def firma_foto(self, i, defecto=""):
        """(26/11) La firma de la foto i del carrusel: la propia si la tiene, si no la de la pieza (o `defecto` si la pieza no trae)."""
        d = self.imagenes_diseno[i] if self.imagenes_diseno and i < len(self.imagenes_diseno) else FotoDiseno()
        if d.firma is not None:
            return d.firma.strip()
        return (self.firma if self.firma is not None else defecto).strip()

    def subtitulo_foto(self, i):
        """(2/12) El texto debajo del título de la foto i del carrusel, o "" si no tiene (cada placa trae el suyo; no hay uno común)."""
        d = self.imagenes_diseno[i] if self.imagenes_diseno and i < len(self.imagenes_diseno) else FotoDiseno()
        return (d.subtitulo or "").strip()

    def canal_clave(self):
        return (self.canal or "").strip().lower()

    def salida_principal(self):
        """La salida que es la pieza misma: su canal y su formato (historia si es una historia de foto)."""
        return Salida(canal=self.canal_clave(), formato=self.formato, encuadre=self.encuadre, acercamiento=self.acercamiento)

    def salidas_extra(self):
        """(15/12) Las salidas marcadas además de la principal, sin repetidas ni la principal misma, en orden. Vacía si no hay o si la
        pieza no es una foto sola (un video o un carrusel salen por un solo canal). 400 si alguna no es una salida de foto conocida."""
        if not self.salidas or self.video_url or (self.imagenes and len(self.imagenes) >= 2):
            return []
        vistas, salida = {self.salida_principal().clave()}, []
        for s in self.salidas:
            s.canal = (s.canal or "").strip().lower()
            if s.clave() not in SALIDAS_FOTO:
                raise HTTPException(400, f"«{s.canal}» no es una salida de foto: las posibles son Instagram o Facebook, posteo o historia.")
            if s.clave() in vistas:
                continue
            vistas.add(s.clave())
            salida.append(s)
        return salida

    def alt_efectivo(self, firma_defecto=""):
        """(15/12) El texto alternativo que viaja: el escrito en la pieza o, si no hay, el propuesto desde la frase y la firma."""
        alt = " ".join((self.alt or "").split())
        if alt:
            return alt[:publicar.ALT_MAX]
        return publicar.alt_de(self.texto_imagen, self.firma if self.firma is not None else firma_defecto)

    def alts_carrusel(self, firma_defecto=""):
        """(15/12) Un texto alternativo por foto del carrusel: el de la pieza si lo escribió la persona; si no, el propuesto con la frase y la
        firma de cada foto (o None para la foto que va tal cual sin frase)."""
        if not self.imagenes:
            return None
        alt = " ".join((self.alt or "").split())
        if alt:
            return [alt[:publicar.ALT_MAX]] * len(self.imagenes)
        return [publicar.alt_de(self.diseno_foto(i)[0], self.firma_foto(i, firma_defecto)) for i in range(len(self.imagenes))]

    def fecha_iso(self):
        """'YYYY-MM-DDTHH:MM:SS' como arma el formulario (hora 09:00 si falta), o None si no se programa. 400 si está mal escrita."""
        if not self.fecha:
            return None
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", self.fecha):
            raise HTTPException(400, "La fecha tiene que ser AAAA-MM-DD.")
        hora = (self.hora or "09:00").strip()
        if not re.fullmatch(r"\d{1,2}:\d{2}", hora):
            raise HTTPException(400, "La hora tiene que ser HH:MM.")
        hh, mm = hora.split(":")
        return f"{self.fecha}T{int(hh):02d}:{int(mm):02d}:00"

    def fecha_con_zona(self):
        f = self.fecha_iso()
        return (f + ZONA_HORARIA) if f else None

    def a_borrador(self, canal=None, fecha_iso=None):
        """El dict `pieza` que se guarda en publicaciones.resultado («Guardar borrador», pruebas, piezas a aprobar) y que el
        formulario sabe retomar: claves cortas donde las hay (CLAVES_CORTAS), fecha y hora separadas, origen web."""
        fecha_iso = self.fecha_iso() if fecha_iso is None else fecha_iso
        d = {"canal": canal or self.canal_clave()}
        for campo, valor in self.model_dump().items():
            if campo in NO_SE_GUARDAN:
                continue
            if campo in ("titulo", "texto", "texto_imagen", "imagen_url", "imagen_busqueda"):
                valor = (valor or "").strip() if campo != "texto" else (valor or "")
            if campo == "vfmt" and not self.video_url:
                valor = None
            d[CLAVES_CORTAS.get(campo, campo)] = valor
        d["fecha"] = fecha_iso[:10] if fecha_iso else None
        d["hora"] = fecha_iso[11:16] if fecha_iso else None
        d["origen"] = "web"
        return d

    @classmethod
    def desde_fila(cls, fila, fecha_hora=None):
        """La pieza para precargar el formulario desde cualquier fila de `publicaciones` («Retomar»): el dict guardado si lo hay
        (claves cortas → campos) y, para lo que falte, las columnas de la fila. `fecha_hora`: función que convierte
        fecha_programada en ('YYYY-MM-DD', 'HH:MM') hora Argentina."""
        res = fila.get("resultado") or {}
        g = dict(res.get("pieza") or {})
        largas = {corta: campo for campo, corta in CLAVES_CORTAS.items()}
        datos = {}
        for k, v in g.items():
            campo = largas.get(k, k)
            if campo in cls.model_fields:
                datos[campo] = v
        datos.setdefault("canal", fila.get("canal") or "")
        datos.setdefault("titulo", fila.get("titulo") or "")
        datos.setdefault("texto", fila.get("texto") or "")
        datos.setdefault("imagen_url", fila.get("imagen_url") or "")
        datos.setdefault("texto_imagen", res.get("texto_imagen") or "")
        datos.setdefault("video_url", res.get("video_url"))
        datos.setdefault("imagenes", res.get("imagenes"))
        if not datos.get("formato"):   # (2/11) pruebas anteriores al 2/11 no guardaban el formulario: al menos el formato (historia) se rescata
            fmt = res.get("formato") or ("historia" if res.get("accion") == "historia" else None)
            if fmt:
                datos["formato"] = fmt
        if not datos.get("fecha") and fila.get("fecha_programada") and fecha_hora:
            datos["fecha"], datos["hora"] = fecha_hora(fila.get("fecha_programada"))
        datos["borrador_id"] = fila.get("id")
        limpio = {k: v for k, v in datos.items() if k in cls.model_fields}
        limpio["usar_compuesta"] = bool(limpio.get("usar_compuesta", True)) if limpio.get("usar_compuesta") is not None else True
        # (4/11) una pieza mandada a aprobación antes del 4/11 no guardaba el formulario y su imagen_url ya es la compuesta (la frase
        # está dentro de la foto): al corregirla no se vuelve a poner la frase encima, va la imagen tal cual
        if not g and res.get("texto_imagen") and fila.get("estado") not in ("borrador", "prueba"):
            limpio["usar_compuesta"] = False
        return cls(**{k: (str(v) if v is not None and k not in ("usar_compuesta", "imagenes", "imagenes_diseno", "acercamiento", "velo_auto", "salidas") else v) for k, v in limpio.items()})

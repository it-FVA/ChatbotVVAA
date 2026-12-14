"""
programar_frases.py — Encola la «Frase del día» como posteo de Instagram (19/10, reunión: calendario anual).

Corre en la misma pasada que la cola (procesar_cola.py lo llama al final; también se puede correr solo).
Qué hace, en orden:
  1. Cierra el circuito: las frases que ya tienen una fila en la cola (publicacion_id) toman su estado:
     cola 'publicada' → frase 'publicada'; cola 'simulada' → frase 'simulada'; cola 'error' → la frase vuelve a quedar
     sin fila (se puede volver a encolar o mover). (2/12, Julián) Todas las piezas 'cancelada' (alguien la bajó de la cola desde
     Aprobación o la retiró desde Mis publicaciones) → la frase queda 'saltada' (ese día no sale nada) y sin fila: el paso 2 no
     la vuelve a encolar. Antes quedaba 'programada' sin fila y la pasada siguiente la re-encolaba sola. Para que vuelva a salir,
     se la programa de nuevo desde el día (PATCH /frases/{id} estado=programada) o con «Volver a encolar» en la tarjeta Mañana.
  2. Si el interruptor `frase_activa` (tabla config) está prendido: para HOY y MAÑANA (hora Argentina), si hay frase
     asignada, en estado 'programada' y sin fila en la cola, arma la imagen (foto de fondo + frase + autor + logo,
     formato cuadrado, con imagen.componer_imagen, el mismo estilo que usa el formulario de publicar), la sube a la
     biblioteca de WordPress (Instagram necesita una URL pública) y deja la pieza en `publicaciones` con estado
     'pendiente' (el estado que lee la cola), **una pieza por canal activo** (config `frase_canales`, hoy ["instagram"];
     facebook también anda porque la cola ya lo publica; el mail será otro canal cuando haya endpoint: se agrega acá y en
     la cola, sin rehacer nada), usuario 'frase_del_dia' y fecha = ese día a la hora `frase_hora` (07:00 por defecto).
     La cola la publica cuando vence, con el modo que tenga PUBLICAR_* en ese momento (simulado = no sale nada).
     (14/12, weekly «Frase y Práctica del día») Con el interruptor `frase_practica` prendido, cada historia (Instagram y Facebook)
     lleva una SEGUNDA historia un minuto después: la práctica de la frase sobre una placa de color (imagen.componer_placa), pieza
     aparte en la cola y en frases.piezas como «historia_practica» / «historia_facebook_practica». Sin práctica, no se encola nada más.
  3. Rotación (pedido de Franco): si el día no tiene frase, le asigna sola la siguiente de la rotación
     (db.candidatas_rotacion: nunca publicadas primero, después las publicadas de la más antigua a la más reciente),
     así nunca se queda sin frase. Al salir de verdad se guardan ultima_publicada y veces_publicada.
Foto de fondo: la elegida para esa frase (frases.imagen_url) → la por defecto (config frase_imagen) → una del banco
etiquetada «cuadrado» (al azar; 19/10: todavía no hay ninguna). Sin foto, NO se encola: queda anotado en la salida y la
solapa avisa que falta la foto por defecto.

Uso:  python programar_frases.py              (variables del entorno / secrets.toml / clave.env)
      python programar_frases.py --simular    (fuerza todos los canales a simulado: no sube ni publica nada)
      python programar_frases.py --forzar     (ignora el interruptor frase_activa: para probar en local)
"""
import datetime, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

USUARIO = "frase_del_dia"
HORA_DEFECTO = "07:00"
CANALES_DEFECTO = ["instagram"]
# (26/10, reunión) Se suman la historia de Instagram (Beto: la frase va como historia diaria, guardada en Destacadas; el posteo
# satura) y el mail por Perfit (frase_mail.py: custom trigger, 200 por hora, arranca a la hora frase_mail_inicio: de madrugada ese día si es antes que frase_hora, si no la tarde anterior).
# (3/11) las salidas de la frase salen del registro único canales.SALIDAS_FRASE (historia = Instagram con formato historia)
import canales as _canales
from publicar import alt_de as _alt_de     # (15/12) el texto alternativo propuesto (el `publicar` de los parámetros puede ser un doble de prueba)
CANALES_POSIBLES = {k: s["nombre"] for k, s in _canales.SALIDAS_FRASE.items()}
# (2/11, reunión) «whatsapp»: prototipo. La pieza lleva la imagen compuesta y el mensaje (publicar.mensaje_whatsapp); la cola la
# «manda» con publicar.publicar_whatsapp, que hoy solo simula (no hay endpoint para la cuenta común de la fundación).
# (2/11, reunión: Alberto) «home»: la sección «Frase del Día» de la home lista la última entrada del tipo de contenido `frase`
# (la cargaba Maxi a mano). La cola crea esa entrada cada día con publicar.publicar_frase_home: solo texto y autor, sin imagen.
# Necesita el snippet distribucion/wordpress/frase_home_rest.php activo en el sitio (registra ese tipo y lo expone en la API) y
# sale con su propio modo PUBLICAR_HOME (borrador = queda como borrador en el sitio, real = publicada; sin la variable, el de WordPress).
MAIL_INICIO_DEFECTO = "15:00"
PIE_DEFECTO = "#FraseDelDía #VivirAgradecidos #Gratitud"
ESTILO_DEFECTO = {"logo": "Amarillo", "posicion_logo": "abajo derecha", "tipografia": None, "posicion": "centro",
                  "alineacion": "centro", "peso": "normal", "color": "blanco", "tamano": "automático", "formato": "cuadrado"}
# (14/12, weekly: la campaña pasa a ser «Frase y Práctica del día») La PRÁCTICA del día: con el interruptor `frase_practica` (config,
# apagado por defecto) cada salida de tipo historia (Instagram y Facebook) lleva una SEGUNDA historia, un minuto después de la frase:
# la práctica de esa frase (frases.practica, el modelo «Daily practice» de Grateful Living) sobre una placa de color plano
# (imagen.componer_placa), con el título chico «Práctica del día» y el mismo logo que la frase. Si la frase no tiene práctica, no se
# encola nada más. Diseño PROVISORIO hasta el mockup de Julián (azul Fundación con letra blanca): cambia acá, no en la cola.
PRACTICA_TITULO = "Práctica del día"
PRACTICA_PLACA = {"color_fondo": "azul Fundación", "color_texto": "blanco"}
SUFIJO_PRACTICA = "_practica"          # la clave en frases.piezas: «historia_practica», «historia_facebook_practica»
ZONA = datetime.timezone(datetime.timedelta(hours=-3))


def hoy_argentina():
    return datetime.datetime.now(ZONA).date()


def caption_de(frase, pie=None):
    """El texto del posteo: la frase, el autor y el pie (hashtags) de config."""
    t = (frase.get("texto") or "").strip()
    if not (t.startswith(("«", "“", '"')) or t.endswith(("»", "”", '"'))):
        t = f"«{t}»"
    partes = [t]
    if frase.get("autor"):
        partes.append(f"— {frase['autor']}")
    pie = PIE_DEFECTO if pie is None else pie
    if pie:
        partes.append(pie)
    return "\n\n".join(partes)


def firma_de(frase):
    return f"— {frase['autor']}" if frase.get("autor") else ""


def foto_de_fondo(frase, cfg, db, publicar):
    """URL de la foto para esta frase, según la prioridad del docstring. (url, de_donde) o (None, aviso)."""
    if frase.get("imagen_url"):
        return frase["imagen_url"], "elegida para la frase"
    defecto = db.obtener_config("frase_imagen")
    if defecto:
        return defecto, "foto por defecto"
    try:   # solo las del banco etiquetadas «cuadrado» (las que carga subir_banco.py); una cualquiera podría ser un retrato o un flyer
        banco = [b for b in publicar.buscar_imagenes_banco(cfg, "cuadrado", n=20) if "cuadrado" in (b.get("titulo") or "").lower()]
    except Exception:
        banco = []
    if banco:
        return random.choice(banco)["url"], "del banco (etiquetada cuadrado), al azar"
    return None, "no hay foto: ni elegida para la frase, ni por defecto (Panel admin → Frase del día → Cómo sale cada día), ni en el banco etiquetada «cuadrado»"


CLAVES_ESTILO = ("logo", "posicion_logo", "tipografia", "peso", "posicion", "alineacion", "color", "tamano",
                 "encuadre", "acercamiento")     # (15/12, Beto) qué parte de la foto queda: grilla de nueve y acercamiento


def estilo_de(frase, db):
    """(2/11) El estilo con el que se compone la imagen de ESTA frase: el global (config frase_estilo, Configuración → Estilo)
    pisado campo por campo por el propio de la frase (frases.estilo, solapa «Diseño» del día)."""
    e = dict(db.obtener_config("frase_estilo") or {})
    for k, v in ((frase or {}).get("estilo") or {}).items():
        if k in CLAVES_ESTILO and v not in (None, ""):
            e[k] = v
    return e


def componer_detalle(frase, foto, estilo=None, formato=None):
    """(15/12) La imagen compuesta y el detalle del velo automático: (bytes JPEG, info con «aviso», «contraste», «velo»)."""
    import imagen
    e = dict(ESTILO_DEFECTO, **(estilo or {}))
    if formato:
        e["formato"] = formato
    return imagen.componer_detalle(foto, frase.get("texto") or "", firma=firma_de(frase), formato=e.get("formato") or "cuadrado",
                                   tipografia=e.get("tipografia"), posicion=e.get("posicion") or "centro",
                                   alineacion=e.get("alineacion") or "centro", peso=e.get("peso") or "normal", color=e.get("color") or "blanco",
                                   tamano=e.get("tamano") or "automático",     # (2/12) la frase del día no lleva subtítulo
                                   logo=e.get("logo") if e.get("logo") != "Sin logo" else None,
                                   posicion_logo=e.get("posicion_logo") or "abajo derecha",
                                   encuadre=e.get("encuadre") or "centro", acercamiento=e.get("acercamiento") or 1.0)   # (15/12, Beto)


def componer(frase, foto, estilo=None, formato=None):
    return componer_detalle(frase, foto, estilo, formato)[0]


def practica_de(frase):
    """(14/12) El texto de la práctica de esa frase, limpio, o None si no tiene."""
    return " ".join(((frase or {}).get("practica") or "").split()) or None


def componer_practica(frase, estilo=None, formato="historia"):
    """(14/12) La placa de la práctica: texto sobre fondo plano (PRACTICA_PLACA) con el título «Práctica del día», el logo y la
    tipografía del estilo de la frase (estilo_de). `formato`: historia (la que sale) o cuadrado (vista previa)."""
    import imagen
    e = dict(ESTILO_DEFECTO, **(estilo or {}))
    return imagen.componer_placa(practica_de(frase) or "", formato=formato or "historia",
                                 color_fondo=PRACTICA_PLACA["color_fondo"], color_texto=PRACTICA_PLACA["color_texto"],
                                 logo=e.get("logo") if e.get("logo") != "Sin logo" else None,
                                 posicion_logo=e.get("posicion_logo") or "abajo derecha", titulo=PRACTICA_TITULO,
                                 tipografia=e.get("tipografia"), alineacion=e.get("alineacion") or "centro")


def un_minuto_despues(fecha_iso):
    """'AAAA-MM-DDTHH:MM:SS-03:00' → la misma fecha un minuto más tarde, en el mismo formato."""
    d = datetime.datetime.fromisoformat(fecha_iso) + datetime.timedelta(minutes=1)
    return d.isoformat(timespec="seconds")


def salidas_historia(salidas):
    """Las salidas de la frase que son historias (Instagram, Facebook), en orden."""
    return [c for c in salidas if _canales.canal_de_salida(c)[1] == "historia"]


def encolar_practica(frase, fecha, cfg, db, publicar, piezas_historia, quien=USUARIO, estilo=None, imagen_fallback=None):
    """(14/12) La segunda historia de cada salida: compone la placa de la práctica UNA vez, la sube a WordPress y deja una pieza por
    cada historia de `piezas_historia` ({salida: publicacion_id de la historia de la frase}), programada un minuto después de esa.
    Devuelve ({salida + '_practica': publicacion_id}, aviso). Sin práctica en la frase, no encola nada y lo dice."""
    texto = practica_de(frase)
    if not texto:
        return {}, "sin práctica: sale solo la frase"
    if not piezas_historia:
        return {}, "sin historias: la práctica sale solo como segunda historia"
    estilo = estilo if estilo is not None else estilo_de(frase, db)
    try:
        jpg = componer_practica(frase, estilo)
    except Exception as e:
        return {}, f"práctica: no pude componer la placa ({e})"
    res = publicar.subir_imagen_wordpress(cfg, jpg, f"practica-del-dia-{fecha.isoformat()}.jpg",
                                          titulo=f"Práctica del día {fecha.strftime('%d/%m/%Y')}",
                                          etiquetas=["frase-del-dia", "practica-del-dia", "pieza-compuesta", "historia"], quien=quien,
                                          pieza=texto[:60])
    imagen_url = res.get("url")
    aviso = None
    if not imagen_url:
        # WordPress apagado/simulado: no hay URL pública para la placa; va la historia de la frase en su lugar (nada sale de verdad)
        imagen_url = imagen_fallback
        aviso = (res.get("aviso") or "no se pudo subir la placa de la práctica") + " · va la imagen de la frase en su lugar"
        if not imagen_url:
            return {}, f"práctica: {aviso}"
    modos = cfg.resumen()
    out = {}
    for salida, pid_frase in piezas_historia.items():
        p = db.obtener_publicacion(pid_frase) if pid_frase else None
        if not p:
            continue
        canal_cola, _f = _canales.canal_de_salida(salida)
        cuando = un_minuto_despues(p["fecha_programada"]) if p.get("fecha_programada") else None
        extra = {"frase_id": frase["id"], "texto_imagen": texto, "autor": frase.get("autor"), "formato": "historia", "practica": True,
                 "pieza_frase": pid_frase, "frase_del_dia": fecha.isoformat(),
                 "alt": _alt_de(f"Práctica del día: {texto}")}     # (15/12) texto alternativo (Facebook lo acepta en la historia)
        if aviso:
            extra["aviso_imagen"] = aviso
        pid = db.encolar_publicacion(quien, canal_cola, modos.get(canal_cola, ""),
                                     f"{PRACTICA_TITULO} {fecha.strftime('%d/%m/%Y')}" + _canales.SALIDAS_FRASE[salida]["sufijo"],
                                     texto, imagen_url, cuando, extra=extra)
        if pid:
            out[salida + SUFIJO_PRACTICA] = pid
    if out:
        todas = dict(frase.get("piezas") or {}, **out)
        db.actualizar_frase(frase["id"], {"piezas": todas})
        frase["piezas"] = todas
    return out, ("práctica un minuto después por " + ", ".join(k[:-len(SUFIJO_PRACTICA)] for k in out) + (f"; {aviso}" if aviso else "")) if out else "práctica: no se encoló ninguna pieza"


def practica_faltante(frase, canales, db):
    """(14/12) Con `frase_practica` prendido: las historias de la frase (en `canales` y con pieza) que todavía no tienen su práctica,
    como {salida: publicacion_id de la historia}. Vacío si está apagado, la frase no tiene práctica o ya están todas."""
    if not db.obtener_config("frase_practica", False) or not practica_de(frase):
        return {}
    piezas = frase.get("piezas") or {}
    return {c: piezas[c] for c in salidas_historia(canales) if piezas.get(c) and not piezas.get(c + SUFIJO_PRACTICA)}


def inicio_mail(fecha, inicio=None, hora=None):
    """(3/11, Franco) Cuándo arranca el mail de la frase de `fecha`, como 'AAAA-MM-DDTHH:MM:00-03:00'. `inicio` es la hora
    (config frase_mail_inicio) y `hora` la de las redes (frase_hora). Si el mail arranca antes que las redes («01:00» con las
    redes a las 07:00), arranca ESE MISMO DÍA de madrugada: la frase viaja de noche y llega al despertar o durante la mañana.
    Si arranca después («15:00»), arranca el DÍA ANTERIOR a esa hora, como hasta el 3/11."""
    inicio = inicio or MAIL_INICIO_DEFECTO
    hora = hora or HORA_DEFECTO
    dia = fecha if inicio < hora else fecha - datetime.timedelta(days=1)
    return f"{dia.isoformat()}T{inicio}:00-03:00"


def encolar_frase(frase, fecha, cfg, db, publicar, hora=None, quien=USUARIO, canales=None, practica=None):
    """Arma la imagen, la sube a WordPress y deja una pieza por canal en la cola. Devuelve ({canal: publicacion_id}, aviso).
    (14/12) `practica` (None = config `frase_practica`): prendida, cada historia lleva su segunda pieza con la práctica del día
    (encolar_practica), que entra en el dict devuelto como «<salida>_practica»; sin práctica en la frase, el aviso lo dice."""
    hora = hora or db.obtener_config("frase_hora", HORA_DEFECTO) or HORA_DEFECTO
    canales = [c for c in (canales or db.obtener_config("frase_canales") or CANALES_DEFECTO) if c in CANALES_POSIBLES] or CANALES_DEFECTO
    fecha_iso = f"{fecha.isoformat()}T{hora}:00-03:00"
    # (2/11) la home del sitio lleva solo texto y autor: si es el único canal, no se compone ni se sube ninguna imagen
    solo_texto = all(c == "home" for c in canales)     # whatsapp sí lleva la imagen compuesta
    if solo_texto:
        foto, de_donde, imagen_url, res_img = None, "sin imagen (solo la home)", None, {}
    else:
        foto, de_donde = foto_de_fondo(frase, cfg, db, publicar)
        if not foto:
            return {}, de_donde
    estilo = estilo_de(frase, db)      # (2/11) el global pisado por el de la frase
    aviso_velo = None
    if not solo_texto:
        try:
            jpg, info_img = componer_detalle(frase, foto, estilo)
            aviso_velo = (info_img or {}).get("aviso")     # (15/12) «esta foto es clara, le puse más velo»: queda en la pieza
        except Exception as e:
            return {}, f"no pude componer la imagen: {e}"
        nombre = f"frase-del-dia-{fecha.isoformat()}.jpg"
        res_img = publicar.subir_imagen_wordpress(cfg, jpg, nombre, titulo=f"Frase del día {fecha.strftime('%d/%m/%Y')}",
                                                  etiquetas=["frase-del-dia", "pieza-compuesta"], quien=quien,
                                                  pieza=(frase.get("texto") or "")[:60])
        imagen_url = res_img.get("url")
    aviso_img = None
    if not imagen_url and not solo_texto:
        imagen_url = foto     # WordPress apagado/simulado: va la foto sin la frase encima (igual que el formulario)
        aviso_img = (res_img.get("aviso") or "no se pudo subir la imagen compuesta") + " · sale la foto sin la frase encima"
    pie = db.obtener_config("frase_pie")
    caption = caption_de(frase, pie)
    modos = cfg.resumen()            # (3/11) incluye mail (PUBLICAR_MAIL) y home: todos los canales del registro
    # (26/10) la historia va en 1080×1920: segunda imagen compuesta, misma foto y estilo (14/12: la misma para Instagram y Facebook)
    imagen_historia = None
    if any(_canales.canal_de_salida(c)[1] == "historia" for c in canales) and not solo_texto:
        try:
            jpg_h = componer(frase, foto, estilo, formato="historia")
            res_h = publicar.subir_imagen_wordpress(cfg, jpg_h, f"frase-del-dia-{fecha.isoformat()}-historia.jpg",
                                                    titulo=f"Frase del día {fecha.strftime('%d/%m/%Y')} (historia)",
                                                    etiquetas=["frase-del-dia", "pieza-compuesta", "historia"], quien=quien,
                                                    pieza=(frase.get("texto") or "")[:60])
            imagen_historia = res_h.get("url") or imagen_url
        except Exception as e:
            imagen_historia = imagen_url
            aviso_img = (aviso_img + "; " if aviso_img else "") + f"historia: no pude componer en vertical ({e}); va la cuadrada"
    piezas = {}
    for canal in canales:
        extra = {"frase_id": frase["id"], "texto_imagen": frase.get("texto"), "autor": frase.get("autor"), "formato": "cuadrado",
                 "foto_fondo": foto, "foto_de": de_donde, "frase_del_dia": fecha.isoformat(),
                 "alt": _alt_de(frase.get("texto"), frase.get("autor"))}     # (15/12) texto alternativo: frase y autor
        if aviso_img:
            extra["aviso_imagen"] = aviso_img
        if aviso_velo:
            extra["aviso_velo"] = aviso_velo
        canal_cola, imagen_pieza, cuando = canal, imagen_url, fecha_iso
        texto_pieza = caption
        if canal == "whatsapp":
            texto_pieza = publicar.mensaje_whatsapp(frase.get("texto"), frase.get("autor"))
        canal_cola, formato = _canales.canal_de_salida(canal)
        if formato:
            extra["formato"] = formato          # historia: procesar_cola la publica como historia (media_type=STORIES)
        if formato == "historia":
            imagen_pieza = imagen_historia or imagen_url
        elif canal == "mail":
            # a 200 por hora la lista lleva horas: arranca de madrugada ese día o la tarde anterior (inicio_mail)
            inicio = db.obtener_config("frase_mail_inicio", MAIL_INICIO_DEFECTO) or MAIL_INICIO_DEFECTO
            cuando = inicio_mail(fecha, inicio, hora)
        modo_canal = modos.get(canal_cola, "")
        pid = db.encolar_publicacion(quien, canal_cola, modo_canal,
                                     f"Frase del día {fecha.strftime('%d/%m/%Y')}" + _canales.SALIDAS_FRASE[canal]["sufijo"],
                                     texto_pieza, imagen_pieza, cuando, extra=extra)
        if pid:
            piezas[canal] = pid
    if piezas:
        # (2/11) si la frase ya tenía piezas (se prendió un canal después, p. ej. la home), se suman; no se pisan
        todas = dict(frase.get("piezas") or {}, **piezas)
        db.actualizar_frase(frase["id"], {"publicacion_id": frase.get("publicacion_id") or piezas.get("instagram") or list(piezas.values())[0],
                                          "piezas": todas, "estado": "programada"})
        frase["piezas"] = todas
    # (14/12) la segunda historia: la práctica sobre placa de color, un minuto después de cada historia de la frase
    aviso_practica = None
    if practica is None:
        practica = bool(db.obtener_config("frase_practica", False))
    historias = {c: piezas[c] for c in salidas_historia(piezas)}
    if practica and historias:
        practicas, aviso_practica = encolar_practica(frase, fecha, cfg, db, publicar, historias, quien=quien, estilo=estilo,
                                                     imagen_fallback=imagen_historia or imagen_url)
        piezas.update(practicas)
    salidas = [c for c in piezas if not c.endswith(SUFIJO_PRACTICA)]
    return piezas, (f"encolada para el {fecha_iso[:16].replace('T', ' ')} por {', '.join(salidas)} ({de_donde}"
                    + (f"; {aviso_img}" if aviso_img else "") + (f"; {aviso_practica}" if aviso_practica else "") + ")")


def repartir(frases, desde, ocupadas, modo="orden", semilla=None):
    """(19/10, antes en frases_ui) Asigna una fecha a cada frase a partir de `desde`, saltando `ocupadas`. Primero las nunca publicadas
    (modo 'orden' = del Sheet, 'azar' = mezcladas sin repetir autor dos días seguidos cuando se puede), después las ya publicadas de la
    más antigua a la más reciente (rotación). Devuelve [(frase, fecha)]. No escribe nada."""
    nuevas = sorted([f for f in frases if not f.get("ultima_publicada")], key=lambda f: (f.get("orden") is None, f.get("orden") or 0))
    viejas = sorted([f for f in frases if f.get("ultima_publicada")], key=lambda f: f["ultima_publicada"])
    if modo == "azar":
        random.Random(semilla).shuffle(nuevas)
    out, d, autor_prev = [], desde, None
    for pendientes in (nuevas, viejas):
        while pendientes:
            if d.isoformat() in ocupadas:
                d += datetime.timedelta(days=1)
                continue
            elegida = pendientes[0]
            if modo == "azar" and autor_prev and pendientes is nuevas:
                for f in pendientes:
                    if (f.get("autor") or "") != autor_prev:
                        elegida = f
                        break
            pendientes.remove(elegida)
            out.append((elegida, d))
            autor_prev = elegida.get("autor") or ""
            d += datetime.timedelta(days=1)
    return out


def guardar_reparto(db, reparto):
    """Escribe el reparto en la tabla (upsert por id, de a 200). Devuelve cuántas frases quedaron con día."""
    filas = [{"id": f["id"], "texto": f["texto"], "fecha": d.isoformat(), "estado": "programada", "publicacion_id": None, "piezas": None,
              "actualizado": db._ahora_iso()} for f, d in reparto]
    for i in range(0, len(filas), 200):
        db.upsert_frases(filas[i:i + 200], on_conflict="id")
    return len(filas)


def asignar_siguiente(db, fecha):
    """Rotación: le pone a `fecha` la siguiente frase (nunca publicada primero; después la publicada más antigua). Devuelve la frase o None."""
    for f in db.candidatas_rotacion(hoy_argentina().isoformat()):
        db.actualizar_frase(f["id"], {"fecha": fecha.isoformat(), "estado": "programada", "publicacion_id": None, "piezas": None})
        return db.obtener_frase(f["id"])
    return None


def cerrar_circuito(db):
    """Frases con piezas en la cola: toman el estado de la cola. Publicada de verdad por algún canal → 'publicada' (+ ultima_publicada,
    veces_publicada); todas simuladas → 'simulada'; todas canceladas → 'saltada' (2/12: no se re-encola); error/borradas → la frase
    queda libre para volver a encolarse.
    (26/10) Una pieza 'mail' en 'enviando' (tandas en curso) no cierra nada: la frase sigue 'programada' hasta que termine.
    Devuelve cuántas cambiaron."""
    n = 0
    for f in db.frases_para_marcar_publicadas():
        piezas = f.get("piezas") or ({"instagram": f["publicacion_id"]} if f.get("publicacion_id") else {})
        estados, cuando = {}, None
        for canal, pid in piezas.items():
            p = db.obtener_publicacion(pid)
            estados[canal] = (p or {}).get("estado") or "borrada"
            if p and p.get("estado") == "publicada":
                cuando = p.get("procesado_en") or cuando
        if not estados:
            db.actualizar_frase(f["id"], {"publicacion_id": None, "piezas": None}); n += 1
            continue
        vals = set(estados.values())
        if "publicada" in vals:
            db.actualizar_frase(f["id"], {"estado": "publicada", "ultima_publicada": cuando or db._ahora_iso(),
                                          "veces_publicada": int(f.get("veces_publicada") or 0) + 1}); n += 1
        elif vals <= {"simulada", "cancelada", "error", "borrada"} and "simulada" in vals:
            db.actualizar_frase(f["id"], {"estado": "simulada"}); n += 1
        elif vals <= {"cancelada", "borrada"} and "cancelada" in vals:
            # (2/12, Julián) la cancelaron a conciencia: ese día no sale nada, y main no la vuelve a tomar
            db.actualizar_frase(f["id"], {"estado": "saltada", "publicacion_id": None, "piezas": None}); n += 1
        elif vals <= {"cancelada", "error", "borrada"}:
            db.actualizar_frase(f["id"], {"publicacion_id": None, "piezas": None}); n += 1
    return n


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    from procesar_cola import _cargar_config_local
    _cargar_config_local()
    if "--simular" in argv:          # (3/11) todos los canales del registro
        for k in _canales.variables():
            os.environ[k] = "simulado"
    import db, publicar
    if not db.disponible():
        print("frase del día: sin Supabase, nada que hacer.")
        return 1
    cfg = publicar.Config(os.environ)
    n = cerrar_circuito(db)
    if n:
        print(f"frase del día: {n} frases tomaron el estado de la cola")
    activa = bool(db.obtener_config("frase_activa", False))
    if not activa and "--forzar" not in argv:
        print("frase del día: apagada (config frase_activa). No se encola nada.")
        return 0
    hora = db.obtener_config("frase_hora", HORA_DEFECTO) or HORA_DEFECTO
    hoy = hoy_argentina()
    canales = db.obtener_config("frase_canales") or CANALES_DEFECTO
    print(f"frase del día: activa · hora {hora} · canales {canales} · " + " ".join(f"{k}={v}" for k, v in cfg.modos.items() if k != "newsletter"))
    for d in (hoy, hoy + datetime.timedelta(days=1)):
        f = db.frase_del_dia(d.isoformat())
        if not f:
            f = asignar_siguiente(db, d)   # rotación: nunca se queda sin frase
            if not f:
                print(f"- {d}: sin frase asignada y no hay ninguna validada para rotar")
                continue
            print(f"- {d}: sin frase: asignada por rotación «{(f.get('texto') or '')[:50]}»"
                  + (f" (ya salió {f['veces_publicada']} vez/veces)" if f.get("veces_publicada") else " (nunca publicada)"))
        if f.get("estado") != "programada" or f.get("publicacion_id"):
            # (2/11) un canal prendido después de encolar la frase (p. ej. la home) se suma como pieza nueva, sin tocar las demás
            faltan = [c for c in canales if c in CANALES_POSIBLES and c not in (f.get("piezas") or {})] if f.get("estado") == "programada" else []
            if faltan:
                piezas, aviso = encolar_frase(f, d, cfg, db, publicar, hora=hora, canales=faltan)
                print(f"- {d}: en cola; canal/es nuevo/s {faltan} → {aviso}" if piezas else f"- {d}: en cola; NO pude sumar {faltan}: {aviso}")
                f = db.obtener_frase(f["id"]) or f
            # (14/12) la práctica se prendió después de encolar la frase: se suma la segunda historia a las historias que ya están
            sin_practica = practica_faltante(f, canales, db) if f.get("estado") == "programada" else {}
            if sin_practica:
                practicas, aviso = encolar_practica(f, d, cfg, db, publicar, sin_practica)
                print(f"- {d}: en cola; práctica sumada → {aviso}" if practicas else f"- {d}: en cola; NO pude sumar la práctica: {aviso}")
            elif not faltan:
                print(f"- {d}: ya está ({f.get('estado')}{', en cola' if f.get('publicacion_id') else ''})")
            continue
        piezas, aviso = encolar_frase(f, d, cfg, db, publicar, hora=hora)
        print(f"- {d}: «{(f.get('texto') or '')[:50]}» → {aviso}" if piezas else f"- {d}: NO encolada: {aviso}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

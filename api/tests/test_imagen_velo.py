"""(15/12, documento de Beto) imagen.componer_imagen: velo automático por contraste, encuadre con grilla de nueve y acercamiento,
zonas seguras de la historia, escala 2 y el envoltorio componer_detalle. Sin red: fotos sintéticas en memoria."""
import io

from PIL import Image, ImageStat

import imagen

TXT = "La gratitud es la llave de la alegría"


def _jpg(color, w=1200, h=1200):
    b = io.BytesIO()
    Image.new("RGB", (w, h), color).save(b, format="JPEG", quality=90)
    return b.getvalue()


def _abrir(jpg):
    return Image.open(io.BytesIO(jpg)).convert("RGB")


def _media(img, caja):
    return tuple(int(v) for v in ImageStat.Stat(img.crop(caja)).mean)


# ---------------- velo automático ----------------
def test_velo_sube_solo_en_foto_clara_y_avisa():
    jpg, info = imagen.componer_detalle(_jpg((235, 230, 220)), TXT, logo=None)
    assert info["velo_subido"] is True and info["velo"] > 0.45 and info["contraste"] >= imagen.CONTRASTE_MINIMO
    assert info["aviso"].startswith("Esta foto es clara: le puse más velo") and info["sombra"] is False
    # el velo subió de a 0,05 hasta justo alcanzar el contraste: ni un paso de más
    anterior, _, _ = imagen._velo_necesario(imagen._encuadrar(_abrir(_jpg((235, 230, 220))), 1080, 1080), imagen._perfil_velo(1080, 1080, "centro"),
                                            (200, 400, 880, 700), info["velo"] - imagen.VELO_PASO, False, (255, 255, 255), velo_auto=False)
    assert anterior < imagen.CONTRASTE_MINIMO
    assert _abrir(jpg).size == (1080, 1080)


def test_velo_apagado_avisa_y_deja_la_sombra():
    jpg, info = imagen.componer_detalle(_jpg((235, 230, 220)), TXT, logo=None, velo_auto=False)
    assert info["velo"] == 0.45 and info["velo_subido"] is False and info["contraste"] < imagen.CONTRASTE_MINIMO
    assert info["sombra"] is True and "prendé el velo automático" in info["aviso"]


def test_foto_oscura_no_toca_el_velo_ni_pone_sombra():
    jpg, info = imagen.componer_detalle(_jpg((40, 50, 60)), TXT, logo=None)
    assert info["velo"] == 0.45 and info["velo_subido"] is False and info["aviso"] is None and info["sombra"] is False
    assert info["contraste"] >= imagen.CONTRASTE_MINIMO


def test_texto_oscuro_aclara_el_fondo():
    jpg, info = imagen.componer_detalle(_jpg((20, 25, 30)), TXT, logo=None, color="azul Fundación")
    assert info["velo_subido"] is True and "la aclaré más" in info["aviso"]
    # el fondo detrás del texto quedó claro (el velo blanco subió)
    assert sum(_media(_abrir(jpg), (300, 480, 780, 600))) / 3 > 120      # el recorte incluye letras azules


def test_velo_al_maximo_sin_alcanzar_lo_dice():
    # un fondo casi blanco con texto blanco: ni al 92 % alcanza → aviso de que pruebe otra foto o el otro color
    jpg, info = imagen.componer_detalle(_jpg((255, 255, 255)), TXT, logo=None, oscurecer=0.1)
    assert info["velo"] >= 0.5 and info["aviso"]
    if info["contraste"] < imagen.CONTRASTE_MINIMO:
        assert "al máximo" in info["aviso"] and info["velo"] == imagen.VELO_MAX and info["sombra"] is True


def test_sin_texto_usa_el_velo_base():
    jpg, info = imagen.componer_detalle(_jpg((235, 230, 220)), "", logo=None)
    assert info["velo"] == 0.45 and info["aviso"] is None and _abrir(jpg).size == (1080, 1080)


def test_contraste_wcag():
    assert round(imagen.contraste((255, 255, 255), (0, 0, 0)), 1) == 21.0
    assert round(imagen.contraste((255, 255, 255), (255, 255, 255)), 1) == 1.0
    assert 4.4 < imagen.contraste((255, 255, 255), (118, 118, 118)) < 4.6      # el gris límite de AA


# ---------------- encuadre y acercamiento ----------------
def _foto_dos_mitades():
    """Apaisada 2:1: mitad izquierda roja, derecha azul; franja verde arriba."""
    im = Image.new("RGB", (2000, 1000), (200, 30, 30))
    im.paste((30, 30, 200), (1000, 0, 2000, 1000))
    im.paste((30, 200, 30), (0, 0, 2000, 200))
    b = io.BytesIO()
    im.save(b, format="JPEG", quality=95)
    return b.getvalue()


def test_encuadre_elige_que_parte_de_la_foto_queda():
    foto = _foto_dos_mitades()
    centro = _abrir(imagen.componer_imagen(foto, "", logo=None, oscurecer=0))
    izq = _abrir(imagen.componer_imagen(foto, "", logo=None, oscurecer=0, encuadre="centro izquierda"))
    der = _abrir(imagen.componer_imagen(foto, "", logo=None, oscurecer=0, encuadre="abajo derecha"))
    # centro: mitad y mitad; izquierda: todo rojo; derecha: todo azul
    r, g, b = _media(centro, (0, 300, 1080, 1080))
    assert abs(r - b) < 40
    assert _media(izq, (0, 300, 1080, 1080))[0] > 150 and _media(izq, (0, 300, 1080, 1080))[2] < 80
    assert _media(der, (0, 300, 1080, 1080))[2] > 150 and _media(der, (0, 300, 1080, 1080))[0] < 80
    # «centro» con acercamiento 1 es exactamente el recorte de siempre (ImageOps.fit centrado)
    from PIL import ImageOps
    base = ImageOps.exif_transpose(imagen._abrir(foto)).convert("RGB")
    assert list(imagen._encuadrar(base, 1080, 1080).getdata())[:50] == list(ImageOps.fit(base, (1080, 1080), method=Image.LANCZOS, centering=(0.5, 0.5)).getdata())[:50]


def test_acercamiento_acerca_y_se_acota():
    foto = _foto_dos_mitades()
    # con acercamiento 3 y encuadre arriba izquierda se ve solo la esquina: la franja verde ocupa más del lienzo que sin acercar
    sin = _abrir(imagen.componer_imagen(foto, "", logo=None, oscurecer=0, encuadre="arriba izquierda"))
    con = _abrir(imagen.componer_imagen(foto, "", logo=None, oscurecer=0, encuadre="arriba izquierda", acercamiento=3))
    assert _media(sin, (0, 300, 1080, 400))[1] < 100 and _media(con, (0, 300, 1080, 400))[1] > 150
    assert imagen.acercamiento_valido("2.5") == 2.5 and imagen.acercamiento_valido(9) == 3.0 and imagen.acercamiento_valido(0.2) == 1.0
    assert imagen.acercamiento_valido("nada") == 1.0 and imagen.acercamiento_valido(None) == 1.0
    assert imagen._anclaje("inventado") == (0.5, 0.5) and imagen._anclaje("abajo derecha") == (1.0, 1.0) and imagen._anclaje("arriba centro") == (0.5, 0.0)


# ---------------- historia: zonas seguras ----------------
def _hay_blanco(img, caja):
    return max(img.crop(caja).convert("L").getdata()) > 230


def test_historia_no_pone_texto_ni_logo_en_las_zonas_que_tapa_instagram(monkeypatch):
    foto = _jpg((40, 50, 60), 1200, 2200)
    logo = Image.new("RGBA", (400, 100), (255, 255, 255, 255))
    monkeypatch.setattr(imagen, "_logo_png", lambda l: logo if l else None)
    for pos, plogo in (("arriba", "arriba izquierda"), ("abajo", "abajo derecha"), ("centro", "abajo centro")):
        img = _abrir(imagen.componer_imagen(foto, TXT, formato="historia", posicion=pos, logo="x", posicion_logo=plogo))
        assert img.size == (1080, 1920)
        assert not _hay_blanco(img, (0, 0, 1080, 250)), pos
        assert not _hay_blanco(img, (0, 1670, 1080, 1920)), pos
        assert _hay_blanco(img, (0, 250, 1080, 1670))
    # en cuadrado el texto arriba sigue al 10 % (sin zonas)
    img = _abrir(imagen.componer_imagen(foto, TXT, formato="cuadrado", posicion="arriba", logo=None))
    assert _hay_blanco(img, (0, 100, 1080, 250))


# ---------------- escala 2 y componer_detalle ----------------
def test_escala_2_compone_a_2160_con_los_mismos_cortes():
    chica = _abrir(imagen.componer_imagen(_jpg((40, 50, 60), 2400, 2400), TXT, logo=None))
    grande = _abrir(imagen.componer_imagen(_jpg((40, 50, 60), 2400, 2400), TXT, logo=None, escala=2))
    assert chica.size == (1080, 1080) and grande.size == (2160, 2160)
    assert _abrir(imagen.componer_imagen(_jpg((40, 50, 60)), TXT, logo=None, formato="historia", escala="2")).size == (2160, 3840)
    assert _abrir(imagen.componer_imagen(_jpg((40, 50, 60)), TXT, logo=None, escala="raro")).size == (1080, 1080)
    # el texto blanco ocupa la misma proporción del lienzo en las dos
    def _filas_con_blanco(img):
        g = img.convert("L")
        return sum(1 for y in range(g.height) if max(g.crop((0, y, g.width, y + 1)).getdata()) > 230) / g.height
    assert abs(_filas_con_blanco(chica) - _filas_con_blanco(grande)) < 0.03


def test_componer_detalle_tolera_la_funcion_reemplazada(monkeypatch):
    monkeypatch.setattr(imagen, "componer_imagen", lambda foto, texto, **k: b"jpg")
    datos, info = imagen.componer_detalle("x", "y", formato="historia")
    assert datos == b"jpg" and info["aviso"] is None and info["contraste"] is None

"""(2/12, pedido de Julián) Hashtags aparte del copy: se normalizan al guardar, van al final del texto solo en Instagram y Facebook,
no se repiten si ya estaban, y _texto_plano ya no se come el # de un renglón que empieza con un hashtag."""
import db
import nucleo
import api.chat_rutas as cr
from api import campana
from api.pieza import Pieza, con_hashtags, normalizar_hashtags


def test_normalizar_hashtags():
    assert normalizar_hashtags("gratitud  VivirAgradecidos") == "#gratitud #VivirAgradecidos"
    assert normalizar_hashtags("#Gratitud, #gratitud\n#BrDavid ##Gracias") == "#Gratitud #BrDavid #Gracias"     # sin repetidas, # de más afuera
    assert normalizar_hashtags("   ") is None and normalizar_hashtags(None) is None and normalizar_hashtags("# #") is None
    # el modelo Pieza lo deja normalizado; vacío → None
    assert Pieza(canal="instagram", hashtags=" gratitud #Vivir ").hashtags == "#gratitud #Vivir"
    assert Pieza(canal="instagram", hashtags="").hashtags is None and Pieza(canal="instagram").hashtags is None


def test_con_hashtags_solo_en_redes_y_sin_repetir():
    assert con_hashtags("Hola.", "#Gratitud #Vivir", "instagram") == "Hola.\n\n#Gratitud #Vivir"
    assert con_hashtags("Hola.", "gratitud vivir", "facebook") == "Hola.\n\n#gratitud #vivir"
    assert con_hashtags("Hola.", "#Gratitud", "wordpress") == "Hola." and con_hashtags("Hola.", "#Gratitud", "whatsapp") == "Hola."
    assert con_hashtags("Hola.", "#Gratitud", "youtube") == "Hola." and con_hashtags("Hola.", None, "instagram") == "Hola."
    # ya termina con esos mismos hashtags (fila guardada ya unida, o escritos a mano): no se duplican
    assert con_hashtags("Hola.\n\n#Gratitud #Vivir", "#Gratitud #Vivir", "instagram") == "Hola.\n\n#Gratitud #Vivir"
    assert con_hashtags("Hola. #gratitud #vivir", "#Gratitud #Vivir", "instagram") == "Hola. #gratitud #vivir"
    # palabras sueltas al final que coinciden pero no son hashtags: sí se agregan
    assert con_hashtags("Fundación Vivir Agradecidos", "#Vivir #Agradecidos", "instagram") == "Fundación Vivir Agradecidos\n\n#Vivir #Agradecidos"
    assert con_hashtags("", "#Gratitud", "instagram") == "#Gratitud"


def test_texto_plano_respeta_hashtags():
    assert cr._texto_plano("# Título\n\nHola") == "Título\n\nHola"             # un título markdown lleva espacio después del #
    assert cr._texto_plano("Hola\n\n#Gratitud #VivirAgradecidos") == "Hola\n\n#Gratitud #VivirAgradecidos"
    assert cr._texto_plano("#Gratitud _hoy_ #frase_del_dia #_raro_") == "#Gratitud hoy #frase_del_dia #_raro_"
    assert cr._texto_plano("**Gratitud** es la [llave](https://x.y).") == "Gratitud es la llave."


def test_texto_canal():
    p = Pieza(canal="instagram", texto="**Hola** mundo", hashtags="gratitud")
    assert cr._texto_canal(p, "instagram") == "Hola mundo\n\n#gratitud"
    assert cr._texto_canal(p, "facebook") == "Hola mundo\n\n#gratitud"
    assert cr._texto_canal(p, "youtube") == "Hola mundo"
    assert cr._texto_canal(p, "wordpress") == "**Hola** mundo"


def test_a_aprobar_desde_el_chat_suma_los_hashtags(logueado, monkeypatch):
    monkeypatch.setattr(db, "disponible", lambda: True)
    monkeypatch.setattr(cr, "modos", lambda: {"wordpress": "borrador", "instagram": "real", "facebook": "real", "youtube": "privado"})
    propuesto = {}
    monkeypatch.setattr(db, "proponer_publicacion", lambda usuario, canal, modo, titulo, texto, imagen_url, fecha, extra=None:
                        propuesto.update(texto=texto, extra=extra) or 7)
    monkeypatch.setattr(db, "_req", lambda *a, **k: None)
    r = logueado.post("/publicaciones/a-aprobar", json={"canal": "instagram", "texto": "**Gratitud** es la llave.", "hashtags": "gratitud, #Vivir"})
    assert r.status_code == 200, r.text
    assert propuesto["texto"] == "Gratitud es la llave.\n\n#gratitud #Vivir"
    # en WordPress el texto va tal cual
    r = logueado.post("/publicaciones/a-aprobar", json={"canal": "wordpress", "titulo": "T", "texto": "**x**", "hashtags": "#a"})
    assert r.status_code == 200 and propuesto["texto"] == "**x**"


def test_borrador_y_retomar_conservan_los_hashtags():
    p = Pieza(canal="instagram", texto="Hola", hashtags="#Gratitud #Vivir")
    guardado = p.a_borrador("instagram", None)
    assert guardado["hashtags"] == "#Gratitud #Vivir"
    fila = {"id": "b1", "canal": "instagram", "texto": "Hola", "estado": "borrador", "resultado": {"pieza": guardado}}
    assert Pieza.desde_fila(fila).hashtags == "#Gratitud #Vivir"


def test_redactor_pasa_los_hashtags():
    tools = {t["function"]["name"]: t["function"]["parameters"] for t in nucleo.TOOLS}
    assert "hashtags" in tools["proponer_publicacion"]["properties"]
    assert "hashtags" in tools["proponer_campana"]["properties"]["piezas"]["items"]["properties"]
    assert "hashtags" in nucleo.system_msg()
    _, res = nucleo._ejecutar_tool("proponer_publicacion", {"texto": "Hola", "titulo": "T", "canal": "instagram", "imagen_busqueda": "x",
                                                            "hashtags": "#Gratitud   #Vivir\n#Hoy"})
    assert res["__pieza__"]["hashtags"] == "#Gratitud #Vivir #Hoy"
    _, res = nucleo._ejecutar_tool("proponer_publicacion", {"texto": "Hola", "titulo": "T", "canal": "", "imagen_busqueda": "x"})
    assert res["__pieza__"]["hashtags"] == ""
    piezas = [{"canal": "instagram", "titulo": "A", "texto": "a", "fuente": "f", "porque": "p", "hashtags": "#Uno #Dos"},
              {"canal": "wordpress", "titulo": "B", "texto": "b", "fuente": "f", "porque": "p", "hashtags": "#Uno"}]
    _, res = nucleo._ejecutar_tool("proponer_campana", {"nombre": "C", "descripcion": "d", "piezas": piezas})
    assert [p["hashtags"] for p in res["__campana__"]["piezas"]] == ["#Uno #Dos", "#Uno"]
    # la pieza de la campaña guarda los hashtags solo en Instagram y Facebook
    assert campana._pieza_normal("instagram", res["__campana__"]["piezas"][0])[2]["hashtags"] == "#Uno #Dos"
    assert campana._pieza_normal("wordpress", res["__campana__"]["piezas"][1])[2]["hashtags"] is None

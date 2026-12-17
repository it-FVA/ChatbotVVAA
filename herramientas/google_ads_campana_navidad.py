"""(16/12, Franco) Campañas de Navidad 2026 para la tienda, creadas por la Google Ads API y EN PAUSA.

Franco: «Google Ads nos regala 10.000 USD por mes y estamos usando la mitad. La tienda ya tiene toda la promo de
Navidad armada: hagamos una campaña alrededor de eso». Ad Grants solo permite campañas de Búsqueda (nada de Shopping
ni Display), con puja de hasta 2 USD por clic si no es por conversiones, palabras clave de más de una palabra, dos
grupos de anuncios por campaña con dos anuncios cada uno y al menos dos vínculos a sitio. Todo eso está acá.

Dos campañas, con lo que dice el carrusel de la tienda el 16/12 (lanzamiento de El Padrenuestro en ebook, 15 % off en
combos de libros físicos, 35 % off en combos de ebooks, 25 % off en combos por cantidad, libro de regalo por compra
mayor a $50.000):
  · «Navidad 2026 | Búsqueda | Tienda AR»: Argentina, libros físicos, combos, El Padrenuestro y ebooks.
  · «Navidad 2026 | Búsqueda | Ebooks internacional»: los países de las campañas de tráfico que ya corren, solo ebooks.

Uso (lee ~/.fva/clave.env como el resto):
    python herramientas/google_ads_campana_navidad.py            # muestra el plan y comprueba que las URLs respondan
    python herramientas/google_ads_campana_navidad.py --crear    # crea todo EN PAUSA; se activa a mano en Google Ads

(16/12, más tarde) Los textos NO prometen envío gratis: el carrito cotiza OCA (unos $14.000 a CABA por un combo) y el retiro en Vicente
López es lo único gratis. Las campañas de la primera corrida, que lo decían, se quitaron y se volvieron a crear.

`--activar` las prende (16/12, Franco lo pidió por chat). Si ya existe una campaña con el mismo nombre,
no la vuelve a crear.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from herramientas.google_ads_token import _cargar_clave_env  # noqa: E402

TIENDA = "https://tienda.viviragradecidos.org"
INICIO = dt.date(2026, 12, 17)
FIN = dt.date(2027, 1, 6)            # hasta Reyes: en Argentina también se regala el 6 de enero
PUJA_MAX_USD = 2.0                   # tope de Ad Grants para Maximizar clics
IDIOMA_ES = "languageConstants/1003"
GEO_AR = ["2032"]
# (16/12) los mismos países que las campañas «Trafico a la web …» que ya corren: ES, CL, UY, MX, BO, PE, US, CO y Centroamérica
GEO_INT = ["2724", "2152", "2858", "2484", "2068", "2604", "2840", "2170",
           "2044", "2084", "2188", "2214", "2218", "2222", "2320", "2340", "2558", "2591", "2630", "2862"]
NEGATIVAS = ["gratis", "pdf", "descargar", "resumen", "epub gratis", "online gratis", "biblioteca"]

# (16/12) Ad Grants pide que el sitio diga cómo se usa lo recaudado: una descripción de cada anuncio lo dice.
LO_RECAUDADO = "Tienda de Fundación Vivir Agradecidos, sin fines de lucro. Lo recaudado sostiene su obra."

GRUPOS_AR = [
    {
        "nombre": "Regalar un libro en Navidad",
        "url": f"{TIENDA}/libros/",
        "palabras": ["libros para regalar en navidad", "que libro regalar en navidad", "libro para regalar",
                     "regalos con sentido navidad", "regalos de navidad con sentido", "libros de gratitud",
                     "libros espirituales para regalar", "ideas de regalos navidad libros", "regalo navidad libro",
                     "libro de gratitud para regalar", "libros para regalar a mi mama", "libros para regalar a un amigo"],
        "anuncios": [
            {"titulos": ["¿Qué lectura querés regalar?", "Regalos con sentido en Navidad", "Libros de Vivir Agradecidos",
                         "Libros sobre gratitud", "Regalá un libro esta Navidad", "Hasta 25 % off en combos",
                         "3 cuotas sin interés", "Envíos a toda la Argentina", "Tienda de la Fundación", "Lecturas que acompañan"],
             "descripciones": ["Elegí una lectura que acompañe el camino de alguien. Libros de Br. David y otros autores.",
                               "Combos de libros físicos con 15 % y 25 % off. 3 cuotas sin interés desde $70.000.",
                               LO_RECAUDADO,
                               "Con tu compra mayor a $50.000 te llevás de regalo un libro de Br. David."]},
            {"titulos": ["Un libro para detenerse", "Regalá gratitud esta Navidad", "Libros de Br. David", "Para alguien que querés",
                         "Lecturas para regalar", "Combos con descuento", "Promos de Navidad", "Comprá online hoy",
                         "Libros y ebooks", "Regalos que acompañan"],
             "descripciones": ["Regalar un libro puede ser una invitación a detenerse, mirar y responder. Elegí el tuyo.",
                               "Promos de Navidad: combos de libros físicos con descuento y combos de ebooks con 35 % off.",
                               "Somos una fundación sin fines de lucro. Todo lo recaudado sostiene nuestras actividades.",
                               "Envíos a toda la Argentina y 3 cuotas sin interés. Mirá las promos de Navidad."]},
        ],
    },
    {
        "nombre": "Combos de libros con descuento",
        "url": f"{TIENDA}/libros/combos-libros-fisicos/",
        "palabras": ["combo de libros", "combos de libros para regalar", "pack de libros para regalar",
                     "libros en oferta navidad", "promociones de libros navidad", "ofertas de libros para regalar",
                     "combo libros regalo navidad", "libros con descuento navidad"],
        "anuncios": [
            {"titulos": ["Combos de libros 15 % off", "Combos por cantidad 25 % off", "Combos de Navidad", "Regalá varios libros",
                         "La Trilogía de Br. David", "Habitar la gratitud", "3 cuotas sin interés", "Envíos a toda la Argentina",
                         "Tienda Vivir Agradecidos", "Para regalar y compartir"],
             "descripciones": ["Combos de libros físicos con 15 % off y combos por cantidad con 25 % off. En Argentina.",
                               "Regalar un libro es invitar a detenerse. Elegí un combo y compartilo con quienes querés.",
                               LO_RECAUDADO,
                               "Con tu compra mayor a $80.000 te llevás dos libros de regalo. Envíos a toda la Argentina."]},
            {"titulos": ["Packs de libros para regalar", "Descuentos de Navidad", "Combos de libros físicos", "Regalemos juntos",
                         "Un libro de regalo extra", "Libros de gratitud en combo", "Ofertas en libros", "Comprá en 3 cuotas",
                         "Combos para regalar", "Libros de Br. David en combo"],
             "descripciones": ["Con tu compra mayor a $50.000 te llevás de regalo un libro de Br. David.",
                               "Por cada libro de regalo que te llevás, otro ejemplar se dona a una organización benéfica.",
                               "Fundación sin fines de lucro: lo recaudado sostiene talleres y actividades gratuitas.",
                               "Combos de libros físicos con hasta 25 % off. En 3 cuotas sin interés desde $70.000."]},
        ],
    },
    {
        "nombre": "El Padrenuestro, de Br. David",
        "url": f"{TIENDA}/productos/elpadrenuestro/",
        "palabras": ["el padrenuestro libro", "libro el padrenuestro", "david steindl-rast libros", "libros de david steindl rast",
                     "hermano david steindl rast", "brother david steindl rast", "libros del hermano david",
                     "padrenuestro david steindl rast", "libros de brother david"],
        "anuncios": [
            {"titulos": ["El Padrenuestro, de Br. David", "Lanzamiento en ebook", "David Steindl-Rast", "Una oración para todos",
                         "Nuevo libro de Br. David", "Ebook a $19.000", "Leelo en cualquier pantalla", "Con Brigitte Kwizda-Gredler",
                         "Tienda Vivir Agradecidos", "El sentido de una oración"],
             "descripciones": ["Una invitación de Br. David a entrar en el sentido profundo de una oración.",
                               "El Padrenuestro, de David Steindl-Rast y Brigitte Kwizda-Gredler. Lanzamiento en ebook.",
                               LO_RECAUDADO,
                               "Comprá el ebook y empezá a leer hoy. Regalá una lectura con sentido esta Navidad."]},
            {"titulos": ["Nuevo: El Padrenuestro", "Un libro de Br. David", "Ebook de lanzamiento", "Steindl-Rast en español",
                         "Antes de las palabras", "Para leer y regalar", "Ebook de la Fundación", "Lo nuevo de Br. David",
                         "Una oración, un camino", "Comprá y leé hoy"],
             "descripciones": ["El Padrenuestro, una oración para todos. Lo nuevo de Br. David, en ebook, para leer hoy.",
                               "Regalá el ebook a alguien que querés: llega al instante y se lee en cualquier dispositivo.",
                               "Somos una fundación sin fines de lucro. Todo lo recaudado sostiene nuestras actividades.",
                               "Lanzamiento de El Padrenuestro, de David Steindl-Rast. Ebook a $19.000 en la tienda."]},
        ],
    },
    {
        "nombre": "Ebooks para regalar",
        "url": f"{TIENDA}/libros/ebooks/",
        "palabras": ["ebooks para regalar", "libros digitales para regalar", "ebook de gratitud", "libros digitales de gratitud",
                     "regalar un ebook", "ebook david steindl rast", "libro digital de gratitud", "combo de ebooks"],
        "anuncios": [
            {"titulos": ["Ebooks de Vivir Agradecidos", "Combos de ebooks 35 % off", "Regalá un ebook hoy", "Llega al instante",
                         "Libros digitales de gratitud", "La Trilogía en ebook", "Se lee en cualquier pantalla", "Lecturas para regalar",
                         "Tienda de la Fundación", "Regalos de último momento"],
             "descripciones": ["Combos de ebooks con 35 % off. Llegan al instante y se leen en cualquier dispositivo.",
                               "Un regalo que llega hoy: libros digitales de Br. David y otros autores sobre gratitud.",
                               LO_RECAUDADO,
                               "Detenernos, Mirar y Responder: La Trilogía de Br. David en ebook, con descuento."]},
            {"titulos": ["Libros digitales con sentido", "Combos de ebooks 35 % off", "Para regalar sin esperar", "Ebooks sobre gratitud",
                         "Leé en el celular o la tablet", "Regalá una lectura hoy", "Promo de Navidad en ebooks", "Libros de Br. David",
                         "Comprá y descargá hoy", "Un regalo que acompaña"],
             "descripciones": ["¿Regalo de último momento? Un ebook llega al instante. Combos con 35 % off esta Navidad.",
                               "Libros digitales de Vivir Agradecidos: gratitud, presencia y sentido, donde quieras.",
                               "Somos una fundación sin fines de lucro. Todo lo recaudado sostiene nuestras actividades.",
                               "Elegí un ebook o un combo con descuento y regalalo hoy. Se lee en cualquier pantalla."]},
        ],
    },
]

# (16/12) internacional: solo ebooks (los libros físicos y sus promos son para Argentina) y se paga con PayPal
GRUPOS_INT = [
    {
        "nombre": "Ebooks para regalar",
        "url": f"{TIENDA}/libros/ebooks/",
        "palabras": GRUPOS_AR[3]["palabras"] + ["libros de gratitud en español", "ebooks en español de espiritualidad"],
        "anuncios": [
            {"titulos": ["Ebooks de Vivir Agradecidos", "Combos de ebooks 35 % off", "Regalá un ebook hoy", "Llega al instante",
                         "Libros digitales de gratitud", "La Trilogía en ebook", "Se lee en cualquier pantalla", "Pagás con PayPal",
                         "Tienda de la Fundación", "Desde cualquier país"],
             "descripciones": ["Combos de ebooks con 35 % off. Llegan al instante y se leen en cualquier dispositivo.",
                               "Libros digitales de Br. David y otros autores. Comprás con PayPal desde donde estés.",
                               LO_RECAUDADO,
                               "Detenernos, Mirar y Responder: La Trilogía de Br. David en ebook, con descuento."]},
            {"titulos": ["Libros digitales con sentido", "Combos de ebooks 35 % off", "Para regalar sin esperar", "Ebooks sobre gratitud",
                         "Leé en el celular o la tablet", "Regalá una lectura hoy", "Promo de Navidad en ebooks", "Libros de Br. David",
                         "Comprá con PayPal", "Un regalo que acompaña"],
             "descripciones": ["¿Regalo de último momento? Un ebook llega al instante. Combos con 35 % off esta Navidad.",
                               "Libros digitales de Vivir Agradecidos: gratitud, presencia y sentido, donde quieras.",
                               "Somos una fundación sin fines de lucro. Todo lo recaudado sostiene nuestras actividades.",
                               "Compras desde fuera de Argentina con PayPal. Elegí un ebook o un combo y regalalo hoy."]},
        ],
    },
    {
        "nombre": "El Padrenuestro, de Br. David",
        "url": f"{TIENDA}/productos/elpadrenuestro/",
        "palabras": GRUPOS_AR[2]["palabras"],
        "anuncios": [
            {"titulos": ["El Padrenuestro, de Br. David", "Lanzamiento en ebook", "David Steindl-Rast", "Una oración para todos",
                         "Nuevo libro de Br. David", "Pagás con PayPal", "Leelo en cualquier pantalla", "Con Brigitte Kwizda-Gredler",
                         "Tienda Vivir Agradecidos", "El sentido de una oración"],
             "descripciones": ["Una invitación de Br. David a entrar en el sentido profundo de una oración.",
                               "El Padrenuestro, de David Steindl-Rast y Brigitte Kwizda-Gredler. Lanzamiento en ebook.",
                               LO_RECAUDADO,
                               "Comprá el ebook con PayPal desde cualquier país y empezá a leer hoy."]},
            {"titulos": ["Nuevo: El Padrenuestro", "Un libro de Br. David", "Ebook de lanzamiento", "Steindl-Rast en español",
                         "Antes de las palabras", "Para leer y regalar", "Ebook de la Fundación", "Lo nuevo de Br. David",
                         "Una oración, un camino", "Desde cualquier país"],
             "descripciones": ["El Padrenuestro, una oración para todos. Lo nuevo de Br. David, en ebook, para leer hoy.",
                               "Regalá el ebook a alguien que querés: llega al instante y se lee en cualquier dispositivo.",
                               "Somos una fundación sin fines de lucro. Todo lo recaudado sostiene nuestras actividades.",
                               "Lanzamiento de El Padrenuestro, de David Steindl-Rast, en ebook. Se paga con PayPal."]},
        ],
    },
]

CAMPANAS = [
    {"nombre": "Navidad 2026 | Búsqueda | Tienda AR", "presupuesto_usd": 110, "geo": GEO_AR, "grupos": GRUPOS_AR,
     "sitelinks": [("Libros físicos", f"{TIENDA}/libros/fisicos/", "Br. David y otros autores", "Envíos a toda la Argentina"),
                   ("Combos con descuento", f"{TIENDA}/libros/combos-libros-fisicos/", "15 % y 25 % off", "3 cuotas sin interés"),
                   ("Ebooks 35 % off", f"{TIENDA}/libros/ebooks/", "Llegan al instante", "Combos de ebooks"),
                   ("Cómo comprar", f"{TIENDA}/como-comprar/", "Seis pasos", "Envío o retiro")],
     "callouts": ["Envíos a todo el país", "3 cuotas sin interés", "Hasta 25 % off en combos", "Retiro gratis en V. López"]},
    {"nombre": "Navidad 2026 | Búsqueda | Ebooks internacional", "presupuesto_usd": 60, "geo": GEO_INT, "grupos": GRUPOS_INT,
     "sitelinks": [("Ebooks", f"{TIENDA}/libros/ebooks/", "Libros digitales", "Llegan al instante"),
                   ("Combos de ebooks", f"{TIENDA}/libros/combos-libros-fisicos/combos-e-books-1xyzp/", "35 % off", "Promo de Navidad"),
                   ("El Padrenuestro", f"{TIENDA}/productos/elpadrenuestro/", "Lanzamiento de Br. David", "Solo en ebook"),
                   ("Cómo comprar", f"{TIENDA}/como-comprar/", "Seis pasos", "Pagás con PayPal")],
     "callouts": ["Pagás con PayPal", "Ebooks al instante", "Combos de ebooks 35 % off", "Somos una fundación"]},
]


def _largo(texto, tope, que):
    if len(texto) > tope:
        raise SystemExit(f"{que} de {len(texto)} caracteres (tope {tope}): {texto!r}")


def validar():
    """Los límites de Google: títulos 30, descripciones 90, vínculos 25 y sus líneas 35, callouts 25. Y las reglas de Ad Grants."""
    for c in CAMPANAS:
        assert len(c["grupos"]) >= 2 and len(c["sitelinks"]) >= 2, c["nombre"]
        for g in c["grupos"]:
            assert len(g["anuncios"]) >= 2, g["nombre"]
            for p in g["palabras"]:
                assert len(p.split()) >= 2, f"palabra clave de una sola palabra (Ad Grants no deja): {p!r}"
            for a in g["anuncios"]:
                assert 3 <= len(a["titulos"]) <= 15 and 2 <= len(a["descripciones"]) <= 4
                for t in a["titulos"]:
                    _largo(t, 30, "título")
                for d in a["descripciones"]:
                    _largo(d, 90, "descripción")
        for texto, _url, l1, l2 in c["sitelinks"]:
            _largo(texto, 25, "vínculo")
            _largo(l1, 35, "línea de vínculo")
            _largo(l2, 35, "línea de vínculo")
        for t in c["callouts"]:
            _largo(t, 25, "callout")


def urls():
    vistas = set()
    for c in CAMPANAS:
        for g in c["grupos"]:
            vistas.add(g["url"])
        for _t, u, _a, _b in c["sitelinks"]:
            vistas.add(u)
    return sorted(vistas)


def comprobar_urls():
    mal = []
    for u in urls():
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status != 200:
                    mal.append((u, r.status))
        except Exception as e:  # noqa: BLE001
            mal.append((u, str(e)[:60]))
    return mal


def plan():
    validar()
    print(f"Del {INICIO:%d/%m/%Y} al {FIN:%d/%m/%Y}. Puja máxima {PUJA_MAX_USD:.2f} USD por clic (Maximizar clics). Solo Búsqueda de Google.")
    total = 0
    for c in CAMPANAS:
        total += c["presupuesto_usd"]
        print(f"\n== {c['nombre']}  ·  {c['presupuesto_usd']} USD por día  ·  {len(c['geo'])} país(es)")
        for g in c["grupos"]:
            print(f"   · {g['nombre']}  →  {g['url']}")
            print(f"     {len(g['palabras'])} palabras clave (concordancia de frase), {len(g['anuncios'])} anuncios")
        print("   vínculos:", ", ".join(t for t, *_ in c["sitelinks"]), "| callouts:", ", ".join(c["callouts"]))
    print(f"\nNegativas (en las dos): {', '.join(NEGATIVAS)}")
    dias = (FIN - INICIO).days + 1
    print(f"Presupuesto: {total} USD por día entre las dos, {total * dias:,} USD como máximo en {dias} días.")
    mal = comprobar_urls()
    print("URLs:", "todas responden 200" if not mal else f"PROBLEMAS {mal}")
    return not mal


def _cliente():
    _cargar_clave_env()
    from google.ads.googleads.client import GoogleAdsClient
    cfg = {k.lower().removeprefix("google_ads_"): os.environ[k]
           for k in ("GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN")}
    cfg["use_proto_plus"] = True
    if os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN"):
        cfg["developer_token"] = os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"]
    return GoogleAdsClient.load_from_dict(cfg), os.environ["GOOGLE_ADS_CUSTOMER_ID"].replace("-", "")


def crear():
    if not plan():
        raise SystemExit("Hay URLs que no responden: no se crea nada.")
    cliente, cid = _cliente()
    ga = cliente.get_service("GoogleAdsService")
    existentes = {r.campaign.name for r in ga.search(customer_id=cid, query="SELECT campaign.name FROM campaign WHERE campaign.status != 'REMOVED'")}
    micros = lambda usd: int(round(usd * 1_000_000))
    for c in CAMPANAS:
        if c["nombre"] in existentes:
            print(f"\nYa existe «{c['nombre']}»: no se toca.")
            continue
        print(f"\nCreando «{c['nombre']}» en pausa…")
        # presupuesto (si quedó uno de una corrida anterior, se reusa)
        nombre_pres = f"Presupuesto {c['nombre']}"
        previos = [r.campaign_budget.resource_name for r in ga.search(
            customer_id=cid, query=f"SELECT campaign_budget.resource_name FROM campaign_budget WHERE campaign_budget.name = '{nombre_pres}' AND campaign_budget.status = 'ENABLED'")]
        if previos:
            presupuesto = previos[0]
        else:
            op = cliente.get_type("CampaignBudgetOperation")
            b = op.create
            b.name = nombre_pres
            b.amount_micros = micros(c["presupuesto_usd"])
            b.delivery_method = cliente.enums.BudgetDeliveryMethodEnum.STANDARD
            b.explicitly_shared = False
            presupuesto = cliente.get_service("CampaignBudgetService").mutate_campaign_budgets(customer_id=cid, operations=[op]).results[0].resource_name
        # campaña
        op = cliente.get_type("CampaignOperation")
        k = op.create
        k.name = c["nombre"]
        k.status = cliente.enums.CampaignStatusEnum.PAUSED
        k.advertising_channel_type = cliente.enums.AdvertisingChannelTypeEnum.SEARCH
        k.campaign_budget = presupuesto
        k.target_spend.cpc_bid_ceiling_micros = micros(PUJA_MAX_USD)
        k.network_settings.target_google_search = True
        k.network_settings.target_search_network = False
        k.network_settings.target_content_network = False
        k.network_settings.target_partner_search_network = False
        k.start_date_time = f"{INICIO:%Y-%m-%d} 00:00:00"        # (v26) en la zona horaria de la cuenta, America/Buenos_Aires
        k.end_date_time = f"{FIN:%Y-%m-%d} 23:59:59"
        k.geo_target_type_setting.positive_geo_target_type = cliente.enums.PositiveGeoTargetTypeEnum.PRESENCE
        k.contains_eu_political_advertising = cliente.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
        campana = cliente.get_service("CampaignService").mutate_campaigns(customer_id=cid, operations=[op]).results[0].resource_name
        print("  campaña", campana)
        # países, idioma y negativas
        ops = []
        for geo in c["geo"]:
            op = cliente.get_type("CampaignCriterionOperation")
            op.create.campaign = campana
            op.create.location.geo_target_constant = f"geoTargetConstants/{geo}"
            ops.append(op)
        op = cliente.get_type("CampaignCriterionOperation")
        op.create.campaign = campana
        op.create.language.language_constant = IDIOMA_ES
        ops.append(op)
        for n in NEGATIVAS:
            op = cliente.get_type("CampaignCriterionOperation")
            op.create.campaign = campana
            op.create.negative = True
            op.create.keyword.text = n
            op.create.keyword.match_type = cliente.enums.KeywordMatchTypeEnum.BROAD
            ops.append(op)
        cliente.get_service("CampaignCriterionService").mutate_campaign_criteria(customer_id=cid, operations=ops)
        print(f"  {len(c['geo'])} países, idioma español, {len(NEGATIVAS)} negativas")
        # grupos, palabras y anuncios
        for g in c["grupos"]:
            op = cliente.get_type("AdGroupOperation")
            op.create.name = g["nombre"]
            op.create.campaign = campana
            op.create.status = cliente.enums.AdGroupStatusEnum.ENABLED
            op.create.type_ = cliente.enums.AdGroupTypeEnum.SEARCH_STANDARD
            grupo = cliente.get_service("AdGroupService").mutate_ad_groups(customer_id=cid, operations=[op]).results[0].resource_name
            ops = []
            for p in g["palabras"]:
                op = cliente.get_type("AdGroupCriterionOperation")
                op.create.ad_group = grupo
                op.create.status = cliente.enums.AdGroupCriterionStatusEnum.ENABLED
                op.create.keyword.text = p
                op.create.keyword.match_type = cliente.enums.KeywordMatchTypeEnum.PHRASE
                ops.append(op)
            cliente.get_service("AdGroupCriterionService").mutate_ad_group_criteria(customer_id=cid, operations=ops)
            ops = []
            for a in g["anuncios"]:
                op = cliente.get_type("AdGroupAdOperation")
                op.create.ad_group = grupo
                op.create.status = cliente.enums.AdGroupAdStatusEnum.ENABLED
                ad = op.create.ad
                ad.final_urls.append(g["url"])
                ad.responsive_search_ad.path1 = "navidad"
                for t in a["titulos"]:
                    at = cliente.get_type("AdTextAsset")
                    at.text = t
                    ad.responsive_search_ad.headlines.append(at)
                for d in a["descripciones"]:
                    at = cliente.get_type("AdTextAsset")
                    at.text = d
                    ad.responsive_search_ad.descriptions.append(at)
                ops.append(op)
            cliente.get_service("AdGroupAdService").mutate_ad_group_ads(customer_id=cid, operations=ops)
            print(f"  grupo «{g['nombre']}»: {len(g['palabras'])} palabras, {len(g['anuncios'])} anuncios")
        # vínculos a sitio y callouts
        ops = []
        for texto, url, l1, l2 in c["sitelinks"]:
            op = cliente.get_type("AssetOperation")
            op.create.final_urls.append(url)
            op.create.sitelink_asset.link_text = texto
            op.create.sitelink_asset.description1 = l1
            op.create.sitelink_asset.description2 = l2
            ops.append(op)
        for t in c["callouts"]:
            op = cliente.get_type("AssetOperation")
            op.create.callout_asset.callout_text = t
            ops.append(op)
        res = cliente.get_service("AssetService").mutate_assets(customer_id=cid, operations=ops).results
        ops = []
        for i, r in enumerate(res):
            op = cliente.get_type("CampaignAssetOperation")
            op.create.campaign = campana
            op.create.asset = r.resource_name
            op.create.field_type = cliente.enums.AssetFieldTypeEnum.SITELINK if i < len(c["sitelinks"]) else cliente.enums.AssetFieldTypeEnum.CALLOUT
            ops.append(op)
        cliente.get_service("CampaignAssetService").mutate_campaign_assets(customer_id=cid, operations=ops)
        print(f"  {len(c['sitelinks'])} vínculos a sitio y {len(c['callouts'])} callouts")
    print("\nListo. Las campañas están EN PAUSA: se activan desde Google Ads → Campañas.")


def quitar():
    """Quita (estado REMOVED, no se puede deshacer) las campañas de este script que sigan en pausa, para volver a crearlas."""
    cliente, cid = _cliente()
    ga = cliente.get_service("GoogleAdsService")
    nombres = {c["nombre"] for c in CAMPANAS}
    ops = []
    for r in ga.search(customer_id=cid, query="SELECT campaign.resource_name, campaign.name, campaign.status FROM campaign WHERE campaign.status = 'PAUSED'"):
        if r.campaign.name in nombres:
            op = cliente.get_type("CampaignOperation")
            op.remove = r.campaign.resource_name
            ops.append(op)
            print("quitando", r.campaign.name)
    if ops:
        cliente.get_service("CampaignService").mutate_campaigns(customer_id=cid, operations=ops)
    print(f"{len(ops)} campaña(s) quitada(s).")


def activar():
    """(16/12, Franco: «terminalo vos») Pone en ENABLED las campañas de este script que estén en pausa. Los anuncios salen cuando Google los aprueba."""
    cliente, cid = _cliente()
    ga = cliente.get_service("GoogleAdsService")
    nombres = {c["nombre"] for c in CAMPANAS}
    ops = []
    for r in ga.search(customer_id=cid, query="SELECT campaign.resource_name, campaign.name FROM campaign WHERE campaign.status = 'PAUSED'"):
        if r.campaign.name in nombres:
            op = cliente.get_type("CampaignOperation")
            op.update.resource_name = r.campaign.resource_name
            op.update.status = cliente.enums.CampaignStatusEnum.ENABLED
            from google.api_core import protobuf_helpers
            cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))
            ops.append(op)
            print("activando", r.campaign.name)
    if ops:
        cliente.get_service("CampaignService").mutate_campaigns(customer_id=cid, operations=ops)
    print(f"{len(ops)} campaña(s) activada(s).")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--crear", action="store_true", help="crea las campañas (en pausa); sin esto solo muestra el plan")
    p.add_argument("--quitar", action="store_true", help="quita las campañas de este script que sigan en pausa (para rehacerlas con --crear)")
    p.add_argument("--activar", action="store_true", help="activa las campañas de este script que estén en pausa")
    a = p.parse_args()
    if a.quitar:
        quitar()
    if a.crear:
        crear()
    if a.activar:
        activar()
    if not (a.quitar or a.crear or a.activar):
        plan()


if __name__ == "__main__":
    main()

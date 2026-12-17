"""(16/12, Franco) Anuncios nuevos para las campañas «Trafico a la web …» de Google Ads, escritos por nosotros.

Google tenía 18 recomendaciones de «mejorar la calidad de los anuncios responsivos» sin propuesta de texto: pedía que
escribiéramos títulos con las palabras clave de cada grupo. Franco: «si ya tenemos toda la información, mandale mecha».

Qué hace: por cada grupo de anuncios activo de las campañas de tráfico (gratitud, meditación, abundancia, sufrimiento,
crecimiento espiritual, nuestra alma y el mundo, hermano david) agrega UN anuncio de búsqueda responsivo nuevo, con
títulos y descripciones propios (de lo que ya dice el sitio) y una página de destino real del sitio. Y detiene los
anuncios viejos que apuntaban a la búsqueda interna (`viviragradecidos.org//?s=abundancia`) o que tenían textos
vencidos («El 11 de julio…», «StendlRust»). Los demás anuncios viejos quedan: Google rota y elige.

Uso (lee ~/.fva/clave.env):
    python herramientas/google_ads_anuncios_trafico.py            # plan: qué agrega y qué detiene, y comprueba las URLs
    python herramientas/google_ads_anuncios_trafico.py --crear    # agrega los anuncios nuevos
    python herramientas/google_ads_anuncios_trafico.py --detener  # detiene los viejos con destino roto o texto vencido
"""

from __future__ import annotations

import argparse
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from herramientas.google_ads_token import _cargar_clave_env  # noqa: E402

SITIO = "https://viviragradecidos.org"
FUNDACION = "Fundación Vivir Agradecidos"

# (16/12) grupo (por nombre, en minúscula y sin acentos) → destino y textos. Títulos de hasta 30, descripciones de hasta 90.
COPY = {
    "gratitud": {
        "url": f"{SITIO}/temas/gratitud/",
        "titulos": ["Qué es la gratitud", "El poder de la gratitud", "Ejemplos de gratitud", "Gratitud a la vida",
                    "Agradecimiento y gratitud", "Vivir Agradecidos", FUNDACION, "Artículos, videos y prácticas",
                    "Enseñanzas de Br. David", "Gratitud que se practica"],
        "descripciones": ["Qué es la gratitud y cómo se practica: artículos, videos y ejercicios, en español.",
                          "Inspirados en Br. David Steindl-Rast: gratitud con método y sentido para todos los días.",
                          "Reflexiones, meditaciones y prácticas de gratitud, sin costo. Fundación sin fines de lucro",
                          "Ejemplos de gratitud, el poder de agradecer y un camino para vivir más agradecidos."],
    },
    "meditacion": {
        "url": f"{SITIO}/practicandolagratitud/",
        "titulos": ["Meditaciones guiadas", "Aprender a meditar", "Meditación para la gratitud", "Meditación cristiana",
                    "Ejercicios de meditación", "Formas de meditar", "Prácticas sin costo", "Meditación contemplativa",
                    "Vivir Agradecidos", "Meditar para agradecer"],
        "descripciones": ["Meditaciones guiadas, ejercicios de respiración y prácticas contemplativas, en español.",
                          "Aprendé a meditar con prácticas sencillas y sin costo de la Fundación Vivir Agradecidos.",
                          "Meditación y gratitud: prácticas de Br. David Steindl-Rast y de otros maestros.",
                          "Un espacio de prácticas para detenerse, mirar y responder. Fundación sin fines de lucro."],
    },
    "abundancia": {
        "url": f"{SITIO}/vivir-en-la-abundancia/",
        "titulos": ["Vivir en abundancia", "Abundancia y gratitud", "Qué es la abundancia", "Atraer abundancia",
                    "Abundancia espiritual", "La abundancia habita en ti", "Gratitud que abre la mirada",
                    "Vivir Agradecidos", "Artículos y prácticas", "Del asombro a la abundancia"],
        "descripciones": ["La abundancia empieza por agradecer lo que ya hay. Artículos y prácticas, en español.",
                          "Gratitud y abundancia: una mirada para descubrir la plenitud en la vida cotidiana.",
                          "Reflexiones de Br. David Steindl-Rast y otros autores sobre vivir en abundancia.",
                          "Fundación sin fines de lucro. Lecturas, videos y prácticas sin costo."],
    },
    "sufrimiento": {
        "url": f"{SITIO}/temas/paz/",
        "titulos": ["Cómo encontrar la paz", "Salir del sufrimiento", "Cómo ser feliz", "Del sufrimiento a la paz",
                    "Encontrar la paz interior", "Calmar la angustia", "La gratitud como camino", "Vivir Agradecidos",
                    "Reflexiones y prácticas", "Qué es la felicidad"],
        "descripciones": ["Cuando duele, la gratitud puede ser un camino. Reflexiones y prácticas para hallar la paz.",
                          "Del sufrimiento a la paz: artículos, meditaciones y enseñanzas de Br. David Steindl-Rast.",
                          "Un espacio sin costo para detenerse, mirar y responder. Fundación Vivir Agradecidos.",
                          "Cómo ser feliz sin negar el dolor: la mirada de la gratitud, en español."],
    },
    "crecimiento/transformacion espiritual": {
        "url": f"{SITIO}/temas/felicidad-y-plenitud/",
        "titulos": ["Crecimiento espiritual", "Crecimiento personal", "Paz interior", "Aprender a ser feliz",
                    "Paz mental y emocional", "Espiritualidad y gratitud", "Un espacio para la reflexión",
                    "Notas, videos y ejercicios", "Vivir Agradecidos", "Hacia la paz interior"],
        "descripciones": ["Crecimiento personal y espiritual desde la gratitud: notas, videos y ejercicios sin costo.",
                          "Encontrá la paz interior con prácticas sencillas. Fundación Vivir Agradecidos.",
                          "Inspirados en Br. David Steindl-Rast: espiritualidad con los pies en la tierra.",
                          "Una fundación sin fines de lucro que invita a vivir más agradecidos, en español."],
    },
    "nuestra alma y el mundo": {
        "url": f"{SITIO}/practicandolagratitud/",
        "titulos": ["Taller de mindfulness", "Cursos de autoconocimiento", "Prácticas de atención plena",
                    "Mejorar la relación de pareja", "Gratitud en la vida cotidiana", "Vivir Agradecidos",
                    "Prácticas sin costo", "Equilibrio emocional", "Meditar en gratitud", "Un espacio para practicar"],
        "descripciones": ["Prácticas de mindfulness y gratitud para la vida cotidiana. Talleres y recursos.",
                          "Autoconocimiento con la mirada de Br. David Steindl-Rast: detenerse, mirar y responder.",
                          "Un espacio sin costo para cultivar la atención plena y la gratitud, en español.",
                          "Fundación Vivir Agradecidos: talleres, meditaciones y artículos."],
    },
    "hermano david": {
        "url": f"{SITIO}/hno-david-steindl-rast/",
        "titulos": ["David Steindl-Rast", "Hermano David Steindl-Rast", "Br. David, monje benedictino",
                    "Biografía de Br. David", "Enseñanzas de Br. David", "Libros de Br. David", "Videos de Br. David",
                    "Gratitud según Br. David", "Vivir Agradecidos", "Cien años de Br. David"],
        "descripciones": ["Biografía, libros, videos y artículos de David Steindl-Rast, el monje de la gratitud.",
                          "La Fundación Vivir Agradecidos difunde en español las enseñanzas de Br. David.",
                          "Br. David Steindl-Rast cumplió 100 años: conocé su vida y su mirada sobre la gratitud.",
                          "Artículos, conferencias y meditaciones de Br. David, sin costo."],
    },
}
VENCIDOS = ("11 De Julio", "11 de julio", "StendlRust", "SteindlRust", "Nuevo Encuentro Mensual")
# (16/12, Franco) «no nos olvidemos de Argentina»: la campaña AR estaba detenida por un CTR de 1,4 % (anuncios viejos y destinos
# rotos). Entra en el plan: se le agregan los anuncios nuevos, se detienen TODOS sus anuncios viejos y se vuelve a prender con
# un presupuesto moderado, para medir el lunes 21 si con los textos nuevos levanta.
CAMPANA_AR = "Trafico a la web AR"
PRESUPUESTO_AR_USD = 60
DESTINO_ROTO = "?s="


def _clave(nombre):
    n = nombre.strip().lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u")):
        n = n.replace(a, b)
    return n


def validar():
    for k, c in COPY.items():
        for t in c["titulos"]:
            assert len(t) <= 30, f"título largo ({len(t)}) en {k}: {t!r}"
        for d in c["descripciones"]:
            assert len(d) <= 90, f"descripción larga ({len(d)}) en {k}: {d!r}"
        assert 3 <= len(c["titulos"]) <= 15 and 2 <= len(c["descripciones"]) <= 4


def comprobar_urls():
    mal = []
    for k, c in COPY.items():
        try:
            with urllib.request.urlopen(urllib.request.Request(c["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as r:
                if r.status != 200:
                    mal.append((k, r.status))
        except Exception as e:  # noqa: BLE001
            mal.append((k, str(e)[:60]))
    return mal


def _cliente():
    _cargar_clave_env()
    from google.ads.googleads.client import GoogleAdsClient
    cfg = {k.lower().removeprefix("google_ads_"): os.environ[k]
           for k in ("GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN")}
    cfg["use_proto_plus"] = True
    if os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN"):
        cfg["developer_token"] = os.environ["GOOGLE_ADS_DEVELOPER_TOKEN"]
    return GoogleAdsClient.load_from_dict(cfg), os.environ["GOOGLE_ADS_CUSTOMER_ID"].replace("-", "")


def grupos_y_anuncios(cliente, cid):
    """Grupos activos de las campañas de tráfico activas, con sus anuncios activos."""
    ga = cliente.get_service("GoogleAdsService")
    grupos = {}
    # primero los grupos (aunque no tengan anuncios activos: después de --detener, AR y abundancia quedan así)
    for r in ga.search(customer_id=cid, query="SELECT campaign.name, ad_group.resource_name, ad_group.name FROM ad_group WHERE campaign.status IN ('ENABLED','PAUSED') AND ad_group.status='ENABLED' AND campaign.name LIKE 'Trafico a la web%'"):
        grupos[r.ad_group.resource_name] = {"campana": r.campaign.name, "nombre": r.ad_group.name, "anuncios": []}
    q = ("SELECT campaign.name, ad_group.resource_name, ad_group.name, ad_group_ad.resource_name, ad_group_ad.ad.type, "
         "ad_group_ad.ad.final_urls, ad_group_ad.ad.responsive_search_ad.headlines, ad_group_ad.ad.responsive_search_ad.descriptions, "
         "ad_group_ad.ad.expanded_text_ad.description, ad_group_ad.ad.expanded_text_ad.headline_part1 "
         "FROM ad_group_ad WHERE campaign.status IN ('ENABLED','PAUSED') AND ad_group.status='ENABLED' AND campaign.name LIKE 'Trafico a la web%' "
         "AND ad_group_ad.status='ENABLED'")
    for r in ga.search(customer_id=cid, query=q):
        g = grupos.setdefault(r.ad_group.resource_name, {"campana": r.campaign.name, "nombre": r.ad_group.name, "anuncios": []})
        a = r.ad_group_ad
        textos = [h.text for h in a.ad.responsive_search_ad.headlines] + [d.text for d in a.ad.responsive_search_ad.descriptions]
        textos += [a.ad.expanded_text_ad.description, a.ad.expanded_text_ad.headline_part1]
        g["anuncios"].append({"rn": a.resource_name, "tipo": a.ad.type.name, "urls": list(a.ad.final_urls), "textos": textos})
    return grupos


def _para_detener(anuncio, campana=""):
    if campana == CAMPANA_AR:
        return "campaña AR: se reemplazan todos los anuncios viejos"
    if any(DESTINO_ROTO in u for u in anuncio["urls"]):
        return "destino roto (búsqueda interna)"
    if any(v in (t or "") for t in anuncio["textos"] for v in VENCIDOS):
        return "texto vencido"
    return None


def plan(cliente=None, cid=None):
    validar()
    mal = comprobar_urls()
    print("URLs de destino:", "todas responden 200" if not mal else f"PROBLEMAS {mal}")
    if cliente is None:
        cliente, cid = _cliente()
    grupos = grupos_y_anuncios(cliente, cid)
    nuevos, detener, sin_copy = [], [], []
    for rn, g in grupos.items():
        k = _clave(g["nombre"])
        if k in COPY:
            nuevos.append((rn, g))
        else:
            sin_copy.append(f"{g['campana']} › {g['nombre']}")
        for a in g["anuncios"]:
            motivo = _para_detener(a, g["campana"])
            if motivo:
                detener.append((a["rn"], f"{g['campana']} › {g['nombre']} · {a['tipo']} · {motivo}"))
    print(f"\nAnuncios nuevos a crear: {len(nuevos)} (uno por grupo)")
    for _, g in nuevos:
        print(f"  + {g['campana'][:30]} › {g['nombre']} → {COPY[_clave(g['nombre'])]['url']}")
    print(f"\nAnuncios viejos a detener: {len(detener)}")
    for _, d in detener:
        print("  -", d)
    if sin_copy:
        print("\nGrupos sin texto preparado (no se tocan):", sin_copy)
    return not mal, nuevos, detener


def crear():
    cliente, cid = _cliente()
    ok, nuevos, _ = plan(cliente, cid)
    if not ok:
        raise SystemExit("Hay URLs que no responden: no se crea nada.")
    svc = cliente.get_service("AdGroupAdService")
    ops = []
    for rn, g in nuevos:
        c = COPY[_clave(g["nombre"])]
        ya = [a for a in g["anuncios"] if a["tipo"] == "RESPONSIVE_SEARCH_AD" and a["urls"] == [c["url"]] and c["titulos"][0] in a["textos"]]
        if ya:
            print(f"  ya tiene el anuncio nuevo: {g['campana'][:30]} › {g['nombre']} ({len(ya)})")
            if g["campana"] != CAMPANA_AR or len(ya) >= 2:
                continue
        # (16/12) en AR se detienen todos los viejos, y Ad Grants pide dos anuncios por grupo: va una segunda variante
        variantes = [(c["titulos"], c["descripciones"])]
        if g["campana"] == CAMPANA_AR:
            variantes.append((list(reversed(c["titulos"])), list(reversed(c["descripciones"]))))
        variantes = variantes[len(ya):]
        for titulos, descripciones in variantes:
            op = cliente.get_type("AdGroupAdOperation")
            op.create.ad_group = rn
            op.create.status = cliente.enums.AdGroupAdStatusEnum.ENABLED
            ad = op.create.ad
            ad.final_urls.append(c["url"])
            ad.responsive_search_ad.path1 = "gratitud"
            for t in titulos:
                at = cliente.get_type("AdTextAsset"); at.text = t; ad.responsive_search_ad.headlines.append(at)
            for d in descripciones:
                at = cliente.get_type("AdTextAsset"); at.text = d; ad.responsive_search_ad.descriptions.append(at)
            ops.append(op)
    # (16/12) partial_failure: Google permite hasta 3 anuncios responsivos activos por grupo; si un grupo está al tope,
    # que no frene a los demás (la primera corrida sin esto falló entera con RESOURCE_LIMIT)
    req = cliente.get_type("MutateAdGroupAdsRequest")
    req.customer_id = cid
    req.operations.extend(ops)
    req.partial_failure = True
    res = svc.mutate_ad_group_ads(request=req)
    creados = sum(1 for r in res.results if r.resource_name)
    print(f"\nCreados {creados} de {len(ops)} anuncios nuevos (entran en revisión de Google).")
    if res.partial_failure_error.message:
        from google.ads.googleads.errors import GoogleAdsException  # noqa: F401
        detalle = cliente.get_type("GoogleAdsFailure")
        for d in res.partial_failure_error.details:
            if d.Is(detalle._pb.DESCRIPTOR):
                d.Unpack(detalle._pb)
                for e in detalle.errors:
                    idx = e.location.field_path_elements[0].index if e.location.field_path_elements else -1
                    g = nuevos[min(idx, len(nuevos) - 1)][1] if idx >= 0 else {"campana": "?", "nombre": "?"}
                    print(f"  no creado: {g['campana']} › {g['nombre']} · {e.error_code} · {e.message}")


def detener():
    from google.api_core import protobuf_helpers
    cliente, cid = _cliente()
    _, _, lista = plan(cliente, cid)
    svc = cliente.get_service("AdGroupAdService")
    ops = []
    for rn, _ in lista:
        op = cliente.get_type("AdGroupAdOperation")
        op.update.resource_name = rn
        op.update.status = cliente.enums.AdGroupAdStatusEnum.PAUSED
        from google.api_core import protobuf_helpers
        cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))
        ops.append(op)
    if ops:
        svc.mutate_ad_group_ads(customer_id=cid, operations=ops)
    print(f"\nDetenidos {len(ops)} anuncios viejos.")
    # grupos de AR sin texto preparado: se detiene el grupo entero para que no quede un grupo activo sin anuncios
    grupos = grupos_y_anuncios(cliente, cid)
    ops = []
    for rn, g in grupos.items():
        if g["campana"] == CAMPANA_AR and _clave(g["nombre"]) not in COPY:
            op = cliente.get_type("AdGroupOperation")
            op.update.resource_name = rn
            op.update.status = cliente.enums.AdGroupStatusEnum.PAUSED
            cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))
            ops.append(op)
            print("  grupo detenido:", g["campana"], "›", g["nombre"])
    if ops:
        cliente.get_service("AdGroupService").mutate_ad_groups(customer_id=cid, operations=ops)


def prender_ar():
    """Pone la campaña AR con presupuesto moderado y la activa (después de --crear y --detener)."""
    cliente, cid = _cliente()
    ga = cliente.get_service("GoogleAdsService")
    from google.api_core import protobuf_helpers
    for r in ga.search(customer_id=cid, query=f"SELECT campaign.resource_name, campaign.status, campaign_budget.resource_name, campaign_budget.amount_micros FROM campaign WHERE campaign.name = '{CAMPANA_AR}'"):
        op = cliente.get_type("CampaignBudgetOperation")
        op.update.resource_name = r.campaign_budget.resource_name
        op.update.amount_micros = PRESUPUESTO_AR_USD * 1_000_000
        cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))
        cliente.get_service("CampaignBudgetService").mutate_campaign_budgets(customer_id=cid, operations=[op])
        op = cliente.get_type("CampaignOperation")
        op.update.resource_name = r.campaign.resource_name
        op.update.status = cliente.enums.CampaignStatusEnum.ENABLED
        cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))
        cliente.get_service("CampaignService").mutate_campaigns(customer_id=cid, operations=[op])
        print(f"{CAMPANA_AR}: presupuesto {r.campaign_budget.amount_micros/1e6:.0f} → {PRESUPUESTO_AR_USD} USD por día, estado {r.campaign.status.name} → ENABLED")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--crear", action="store_true")
    p.add_argument("--detener", action="store_true")
    p.add_argument("--prender-ar", action="store_true", help="presupuesto moderado y activar la campaña de Argentina")
    a = p.parse_args()
    if a.crear:
        crear()
    if a.detener:
        detener()
    if a.prender_ar:
        prender_ar()
    if not (a.crear or a.detener or a.prender_ar):
        plan()


if __name__ == "__main__":
    main()

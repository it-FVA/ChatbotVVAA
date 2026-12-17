"""(16/12, Franco) Las dos campañas de marca de Argentina (creadas en julio para el Mes de la Gratitud) seguían mostrando en
diciembre anuncios de la Noche de la Gratitud del 17 de julio y del programa «El Poder de la Gratitud» (inscripción cerrada).
Franco: «Argentina siempre prendida, nunca con cosas viejas».

Qué hace: en «Marca | Búsqueda | Mes de la Gratitud 2026» y «Gratitud | Búsqueda | Demanda genérica»
  · detiene los grupos 1B (Noche de la Gratitud) y 1C (El Poder de la Gratitud);
  · en 1A (marca) y en «Grupo de anuncios 1» (demanda genérica) crea dos anuncios nuevos por grupo con textos vigentes
    (comunidad de prácticas, Pausa de los Viernes, Círculo de Gratitud) y detiene los anuncios viejos;
  · quita los vínculos a sitio vencidos (Noche, Programa) y enlaza tres ya aprobados (Reflexiones, Prácticas, Cinco Gestos de Paz).

Uso: sin opciones muestra el plan; `--aplicar` lo hace. Idempotente: no duplica anuncios ni vínculos.
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from herramientas.google_ads_token import _cargar_clave_env  # noqa: E402

SITIO = "https://viviragradecidos.org"
CAMPANAS = {23993374228: "Marca | Búsqueda | Mes de la Gratitud 2026", 23991313595: "Gratitud | Búsqueda | Demanda genérica"}
GRUPOS_DETENER = {197332681905: "1B | Noche de la Gratitud", 197659276029: "1C | El Poder de la Gratitud"}
COPY = {
    195206804342: {   # 1A | Fundación y Mes de la Gratitud → marca
        "url": f"{SITIO}/",
        "titulos": ["Fundación Vivir Agradecidos", "Vivir Agradecidos", "Gratitud que se practica", "Inspirados en Br. David",
                    "Comunidad de prácticas", "La Pausa de los Viernes", "Círculo de Gratitud", "Frase del día",
                    "Artículos, videos y prácticas", "Sumate a la comunidad"],
        "descripciones": ["La Fundación que difunde en español las enseñanzas de Br. David sobre la gratitud.",
                          "Encuentros gratuitos, meditaciones, artículos y la Frase del día. Sumate a la comunidad.",
                          "Gratitud con método y sentido para todos los días. Fundación sin fines de lucro.",
                          "Pausa de los Viernes, Círculo de Gratitud y más propuestas abiertas, en vivo y sin costo"],
    },
    197710991003: {   # Grupo de anuncios 1 → curso/taller/programa de gratitud
        "url": f"{SITIO}/practicandolagratitud/",
        "titulos": ["Practicar la gratitud", "Taller de gratitud", "Curso de gratitud online", "Gratitud con método",
                    "Encuentros en vivo y sin costo", "Un hábito que se sostiene", "Vivir Agradecidos", "Círculo de Gratitud",
                    "Meditaciones y ejercicios", "Inspirados en Br. David"],
        "descripciones": ["Prácticas para que la gratitud se vuelva hábito: encuentros en vivo y meditaciones.",
                          "Taller y círculo de gratitud abiertos, sin costo. Fundación Vivir Agradecidos.",
                          "Gratitud con método, con la mirada de Br. David Steindl-Rast. Empezá hoy.",
                          "Una comunidad que practica la gratitud todos los días. Sumate."],
    },
}
SITELINKS_VENCIDOS = ("noche-de-la-gratitud", "programa-de-gratitud-2026")
SITELINKS_BUENOS = {23499595837: "Reflexiones", 23499595852: "Prácticas", 23499595849: "Cinco Gestos de Paz"}


def validar():
    for g, c in COPY.items():
        for t in c["titulos"]:
            assert len(t) <= 30, f"título largo ({len(t)}): {t!r}"
        for d in c["descripciones"]:
            assert len(d) <= 90, f"descripción larga ({len(d)}): {d!r}"


def _cliente():
    _cargar_clave_env()
    from google.ads.googleads.client import GoogleAdsClient
    cfg = {k.lower().removeprefix("google_ads_"): os.environ[k]
           for k in ("GOOGLE_ADS_CLIENT_ID", "GOOGLE_ADS_CLIENT_SECRET", "GOOGLE_ADS_REFRESH_TOKEN")}
    cfg["use_proto_plus"] = True
    return GoogleAdsClient.load_from_dict(cfg), os.environ["GOOGLE_ADS_CUSTOMER_ID"].replace("-", "")


def estado(cliente, cid):
    ga = cliente.get_service("GoogleAdsService")
    ids = ",".join(str(i) for i in CAMPANAS)
    anuncios = {}
    for r in ga.search(customer_id=cid, query=f"SELECT ad_group.id, ad_group_ad.resource_name, ad_group_ad.ad.final_urls, ad_group_ad.ad.responsive_search_ad.headlines FROM ad_group_ad WHERE campaign.id IN ({ids}) AND ad_group_ad.status='ENABLED'"):
        anuncios.setdefault(r.ad_group.id, []).append({"rn": r.ad_group_ad.resource_name, "urls": list(r.ad_group_ad.ad.final_urls),
                                                        "t": [h.text for h in r.ad_group_ad.ad.responsive_search_ad.headlines]})
    grupos = {r.ad_group.id: (r.ad_group.resource_name, r.ad_group.status.name) for r in ga.search(customer_id=cid, query=f"SELECT ad_group.id, ad_group.resource_name, ad_group.status FROM ad_group WHERE campaign.id IN ({ids})")}
    vinculos = []
    for r in ga.search(customer_id=cid, query=f"SELECT campaign.id, campaign_asset.resource_name, campaign_asset.status, asset.id, asset.final_urls, asset.sitelink_asset.link_text FROM campaign_asset WHERE campaign.id IN ({ids}) AND campaign_asset.field_type='SITELINK' AND campaign_asset.status='ENABLED'"):
        vinculos.append({"camp": r.campaign.id, "rn": r.campaign_asset.resource_name, "asset": r.asset.id, "texto": r.asset.sitelink_asset.link_text, "urls": list(r.asset.final_urls)})
    return anuncios, grupos, vinculos


def _es_nuevo(a, c):
    return a["urls"] == [c["url"]] and c["titulos"][0] in a["t"]


def plan(cliente=None, cid=None):
    validar()
    if cliente is None:
        cliente, cid = _cliente()
    anuncios, grupos, vinculos = estado(cliente, cid)
    acciones = {"detener_grupos": [], "crear": [], "detener_anuncios": [], "quitar_vinculos": [], "enlazar": []}
    for gid, nombre in GRUPOS_DETENER.items():
        if grupos.get(gid, ("", ""))[1] == "ENABLED":
            acciones["detener_grupos"].append((grupos[gid][0], nombre))
    for gid, c in COPY.items():
        viejos = [a for a in anuncios.get(gid, []) if not _es_nuevo(a, c)]
        nuevos = [a for a in anuncios.get(gid, []) if _es_nuevo(a, c)]
        for i in range(2 - len(nuevos)):
            acciones["crear"].append((grupos[gid][0], gid, i + len(nuevos)))
        acciones["detener_anuncios"] += [(a["rn"], gid) for a in viejos]
    for v in vinculos:
        if any(x in u for u in v["urls"] for x in SITELINKS_VENCIDOS):
            acciones["quitar_vinculos"].append((v["rn"], v["texto"]))
    for camp in CAMPANAS:
        tiene = {v["asset"] for v in vinculos if v["camp"] == camp}
        for aid, texto in SITELINKS_BUENOS.items():
            if aid not in tiene:
                acciones["enlazar"].append((camp, aid, texto))
    for k, v in acciones.items():
        print(f"{k}: {len(v)}", [x[1] if k != 'enlazar' else x[2] for x in v][:8])
    return acciones


def aplicar():
    from google.api_core import protobuf_helpers
    cliente, cid = _cliente()
    acc = plan(cliente, cid)
    E = cliente.enums
    # 1) anuncios nuevos primero (así ningún grupo queda sin anuncios)
    ops = []
    for grupo_rn, gid, variante in acc["crear"]:
        c = COPY[gid]
        titulos = c["titulos"] if variante == 0 else list(reversed(c["titulos"]))
        descripciones = c["descripciones"] if variante == 0 else list(reversed(c["descripciones"]))
        op = cliente.get_type("AdGroupAdOperation")
        op.create.ad_group = grupo_rn
        op.create.status = E.AdGroupAdStatusEnum.ENABLED
        ad = op.create.ad
        ad.final_urls.append(c["url"])
        ad.responsive_search_ad.path1 = "gratitud"
        for t in titulos:
            at = cliente.get_type("AdTextAsset"); at.text = t; ad.responsive_search_ad.headlines.append(at)
        for d in descripciones:
            at = cliente.get_type("AdTextAsset"); at.text = d; ad.responsive_search_ad.descriptions.append(at)
        ops.append(op)
    if ops:
        cliente.get_service("AdGroupAdService").mutate_ad_group_ads(customer_id=cid, operations=ops)
        print("creados", len(ops))
    # 2) anuncios viejos detenidos
    ops = []
    for rn, _ in acc["detener_anuncios"]:
        op = cliente.get_type("AdGroupAdOperation"); op.update.resource_name = rn; op.update.status = E.AdGroupAdStatusEnum.PAUSED
        cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb)); ops.append(op)
    if ops:
        cliente.get_service("AdGroupAdService").mutate_ad_group_ads(customer_id=cid, operations=ops)
        print("anuncios viejos detenidos", len(ops))
    # 3) grupos del evento y del programa detenidos
    ops = []
    for rn, _ in acc["detener_grupos"]:
        op = cliente.get_type("AdGroupOperation"); op.update.resource_name = rn; op.update.status = E.AdGroupStatusEnum.PAUSED
        cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb)); ops.append(op)
    if ops:
        cliente.get_service("AdGroupService").mutate_ad_groups(customer_id=cid, operations=ops)
        print("grupos detenidos", len(ops))
    # 4) vínculos: primero enlazar los buenos, después quitar los vencidos
    ops = []
    for camp, aid, _ in acc["enlazar"]:
        op = cliente.get_type("CampaignAssetOperation")
        op.create.campaign = f"customers/{cid}/campaigns/{camp}"
        op.create.asset = f"customers/{cid}/assets/{aid}"
        op.create.field_type = E.AssetFieldTypeEnum.SITELINK
        ops.append(op)
    if ops:
        cliente.get_service("CampaignAssetService").mutate_campaign_assets(customer_id=cid, operations=ops)
        print("vínculos enlazados", len(ops))
    ops = []
    for rn, _ in acc["quitar_vinculos"]:
        op = cliente.get_type("CampaignAssetOperation"); op.remove = rn; ops.append(op)
    if ops:
        cliente.get_service("CampaignAssetService").mutate_campaign_assets(customer_id=cid, operations=ops)
        print("vínculos vencidos quitados", len(ops))
    print("\nEstado final:")
    plan(cliente, cid)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--aplicar", action="store_true")
    a = p.parse_args()
    aplicar() if a.aplicar else plan()

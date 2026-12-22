"""Google Ads · «Trafico a la web AR» rehecha en concordancia de frase (22/12, Franco).

Por qué: Argentina estuvo todo 2026 entre 1,4 y 2,9 % de clics con los mismos anuncios y la misma configuración que México (7 %).
En 90 días la campaña se mostró para 21.134 búsquedas distintas: las más grandes eran «música relajante», «suerte», «felicidad» y
«gratitud» a secas, todas por debajo de 1 %. Las palabras clave estaban todas en concordancia amplia y Google las estiraba a cualquier cosa.

Qué hace (idempotente; sin --aplicar solo muestra el plan):
  1. detiene los grupos que no tienen nada que ver con lo que ofrece el sitio (abundancia, Sufrimiento, crecimiento);
  2. en «gratitud» y «Meditacion» detiene las palabras amplias y agrega pocas en concordancia de FRASE (las que en Argentina pasaron de
     4 % en 90 días, más las que nombran lo que el sitio tiene: práctica, ejercicios, diario, meditación de gratitud);
  3. «hermano david» queda como estaba (7,9 % en 90 días);
  4. palabras negativas de campaña para lo que sobraba (música, dormir, dinero, suerte, frases…);
  5. solo gente que está en Argentina (no «interesada en» Argentina), presupuesto chico y campaña ENCENDIDA.
La cola la vigila sola: ver `guardia_ctr` en metricas_google_ads.py.

    python herramientas/google_ads_ar_frase.py            # plan
    python herramientas/google_ads_ar_frase.py --aplicar
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from herramientas.google_ads_marca_ar import _cliente  # noqa: E402

CAMPANA = "Trafico a la web AR"
GRUPOS_DETENER = ("abundancia", "Sufrimiento", "crecimiento/transformacion espiritual")
FRASE = {
    "gratitud": ["gratitud cristiana", "gratitud espiritual", "ejemplos de gratitud", "el poder de la gratitud", "gratitud al universo",
                 "práctica de gratitud", "ejercicios de gratitud", "diario de gratitud", "vivir con gratitud", "gratitud diaria",
                 "cómo practicar la gratitud", "vivir agradecido"],
    "Meditacion": ["meditación de gratitud", "meditación guiada de gratitud", "meditación para la ansiedad", "meditación corta guiada",
                   "meditación con dios", "meditación para agradecer"],
}
NEGATIVAS = ["música", "musica", "dormir", "relajante", "dinero", "suerte", "frases", "imágenes", "imagenes", "grabovoi", "arcángel",
             "arcangel", "hoponopono", "canción", "cancion", "letra"]
PRESUPUESTO_USD = 20


def aplicar(hacer):
    from google.api_core import protobuf_helpers
    cliente, cid = _cliente()
    E = cliente.enums
    ga = cliente.get_service("GoogleAdsService")
    q = lambda sql: list(ga.search(customer_id=cid, query=sql))
    camp = q(f"SELECT campaign.id, campaign.resource_name, campaign.status, campaign.geo_target_type_setting.positive_geo_target_type, "
             f"campaign_budget.resource_name, campaign_budget.amount_micros, campaign_budget.explicitly_shared FROM campaign WHERE campaign.name='{CAMPANA}'")[0]
    grupos = {r.ad_group.name: r.ad_group for r in q(f"SELECT ad_group.id, ad_group.name, ad_group.status, ad_group.resource_name FROM ad_group WHERE campaign.name='{CAMPANA}' AND ad_group.status!='REMOVED'")}
    palabras = q(f"SELECT ad_group.name, ad_group_criterion.resource_name, ad_group_criterion.keyword.text, ad_group_criterion.keyword.match_type, ad_group_criterion.status "
                 f"FROM ad_group_criterion WHERE campaign.name='{CAMPANA}' AND ad_group_criterion.type='KEYWORD' AND ad_group_criterion.negative=FALSE AND ad_group_criterion.status!='REMOVED'")
    negativas = {r.campaign_criterion.keyword.text.lower() for r in q(f"SELECT campaign_criterion.keyword.text FROM campaign_criterion WHERE campaign.name='{CAMPANA}' AND campaign_criterion.type='KEYWORD' AND campaign_criterion.negative=TRUE")}

    det_grupos = [grupos[n] for n in GRUPOS_DETENER if n in grupos and grupos[n].status == E.AdGroupStatusEnum.ENABLED]
    det_amplias = [p for p in palabras if p.ad_group.name in FRASE and p.ad_group_criterion.keyword.match_type == E.KeywordMatchTypeEnum.BROAD
                   and p.ad_group_criterion.status == E.AdGroupCriterionStatusEnum.ENABLED]
    ya = {(p.ad_group.name, p.ad_group_criterion.keyword.text.lower()) for p in palabras if p.ad_group_criterion.keyword.match_type == E.KeywordMatchTypeEnum.PHRASE}
    nuevas = [(g, t) for g, ts in FRASE.items() for t in ts if (g, t.lower()) not in ya]
    reactivar = [p for p in palabras if p.ad_group.name in FRASE and p.ad_group_criterion.keyword.match_type == E.KeywordMatchTypeEnum.PHRASE
                 and p.ad_group_criterion.status == E.AdGroupCriterionStatusEnum.PAUSED and p.ad_group_criterion.keyword.text.lower() in {t.lower() for t in FRASE[p.ad_group.name]}]
    neg_nuevas = [n for n in NEGATIVAS if n.lower() not in negativas]
    print(f"Plan · grupos a detener: {[g.name for g in det_grupos]}")
    print(f"     · palabras amplias a detener en gratitud y Meditacion: {len(det_amplias)}")
    print(f"     · palabras de frase nuevas: {len(nuevas)} · a reactivar: {len(reactivar)} · negativas nuevas: {len(neg_nuevas)}")
    print(f"     · presupuesto {camp.campaign_budget.amount_micros / 1e6:.0f} → {PRESUPUESTO_USD} USD/día · geo {camp.campaign.geo_target_type_setting.positive_geo_target_type.name} → PRESENCE · estado {camp.campaign.status.name} → ENABLED")
    assert not camp.campaign_budget.explicitly_shared, "el presupuesto es compartido: no se toca"
    if not hacer:
        return

    def mascara(op):
        cliente.copy_from(op.update_mask, protobuf_helpers.field_mask(None, op.update._pb))

    ops = []
    for g_ in det_grupos:
        op = cliente.get_type("AdGroupOperation"); op.update.resource_name = g_.resource_name; op.update.status = E.AdGroupStatusEnum.PAUSED; mascara(op); ops.append(op)
    if ops:
        cliente.get_service("AdGroupService").mutate_ad_groups(customer_id=cid, operations=ops)
    ops = []
    for g_, t in nuevas:                                   # primero las nuevas: ningún grupo queda sin palabras
        op = cliente.get_type("AdGroupCriterionOperation")
        op.create.ad_group = grupos[g_].resource_name
        op.create.status = E.AdGroupCriterionStatusEnum.ENABLED
        op.create.keyword.text = t
        op.create.keyword.match_type = E.KeywordMatchTypeEnum.PHRASE
        ops.append(op)
    for p in reactivar:
        op = cliente.get_type("AdGroupCriterionOperation"); op.update.resource_name = p.ad_group_criterion.resource_name; op.update.status = E.AdGroupCriterionStatusEnum.ENABLED; mascara(op); ops.append(op)
    for p in det_amplias:
        op = cliente.get_type("AdGroupCriterionOperation"); op.update.resource_name = p.ad_group_criterion.resource_name; op.update.status = E.AdGroupCriterionStatusEnum.PAUSED; mascara(op); ops.append(op)
    if ops:
        cliente.get_service("AdGroupCriterionService").mutate_ad_group_criteria(customer_id=cid, operations=ops)
    ops = []
    for n in neg_nuevas:
        op = cliente.get_type("CampaignCriterionOperation")
        op.create.campaign = camp.campaign.resource_name
        op.create.negative = True
        op.create.keyword.text = n
        op.create.keyword.match_type = E.KeywordMatchTypeEnum.BROAD
        ops.append(op)
    if ops:
        cliente.get_service("CampaignCriterionService").mutate_campaign_criteria(customer_id=cid, operations=ops)
    op = cliente.get_type("CampaignBudgetOperation"); op.update.resource_name = camp.campaign_budget.resource_name
    op.update.amount_micros = PRESUPUESTO_USD * 1_000_000; mascara(op)
    cliente.get_service("CampaignBudgetService").mutate_campaign_budgets(customer_id=cid, operations=[op])
    op = cliente.get_type("CampaignOperation"); op.update.resource_name = camp.campaign.resource_name
    op.update.status = E.CampaignStatusEnum.ENABLED
    op.update.geo_target_type_setting.positive_geo_target_type = E.PositiveGeoTargetTypeEnum.PRESENCE
    mascara(op)
    cliente.get_service("CampaignService").mutate_campaigns(customer_id=cid, operations=[op])
    print("aplicado. Estado final:")
    aplicar(False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--aplicar", action="store_true")
    aplicar(p.parse_args().aplicar)

"""Google Ads · campaña «Marca | Búsqueda | Mes de la Gratitud 2026»: segundo grupo de anuncios «1D | Br. David Steindl-Rast».

Ad Grants exige al menos dos grupos de anuncios por campaña; tras detener los grupos de la Noche y del programa (16/12)
la campaña de marca quedó con uno solo. Este script agrega el grupo del fundador espiritual: palabras clave de marca
(frase y exacta), dos anuncios responsivos a /hno-david-steindl-rast/. Idempotente: si el grupo ya existe, no lo repite.

    python herramientas/google_ads_marca_br_david.py            # muestra el plan
    python herramientas/google_ads_marca_br_david.py --aplicar  # lo crea
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from herramientas.google_ads_marca_ar import _cliente  # noqa: E402

CAMPANA = 23993374228
NOMBRE = "1D | Br. David Steindl-Rast"
URL = "https://viviragradecidos.org/hno-david-steindl-rast/"
PALABRAS = [("EXACT", "david steindl rast"), ("EXACT", "br david steindl rast"), ("EXACT", "hermano david steindl rast"),
            ("PHRASE", "david steindl rast"), ("PHRASE", "steindl rast"), ("PHRASE", "hermano david"),
            ("PHRASE", "brother david steindl rast"), ("PHRASE", "libros de david steindl rast")]
TITULOS = ["Br. David Steindl-Rast", "Hermano David Steindl-Rast", "Vida y obra de Br. David", "Sus libros y charlas",
           "Gratitud, su enseñanza", "Videos en español", "Fundación Vivir Agradecidos", "Frases de Br. David",
           "Quién es Br. David", "Su mensaje en español"]
DESCRIPCIONES = ["Biografía, libros, videos y frases de Br. David Steindl-Rast, el monje de la gratitud.",
                 "La Fundación Vivir Agradecidos difunde en español la obra de Br. David Steindl-Rast.",
                 "Charlas, meditaciones y artículos de Br. David, con traducciones propias y sin costo.",
                 "Conocé su vida, su obra y su enseñanza sobre la gratitud. Sumate a la comunidad."]


def validar():
    assert all(len(t) <= 30 for t in TITULOS), [t for t in TITULOS if len(t) > 30]
    assert all(len(d) <= 90 for d in DESCRIPCIONES), [d for d in DESCRIPCIONES if len(d) > 90]


def existente(cliente, cid):
    ga = cliente.get_service("GoogleAdsService")
    for r in ga.search(customer_id=cid, query=f"SELECT ad_group.id, ad_group.name, ad_group.status FROM ad_group WHERE campaign.id={CAMPANA} AND ad_group.status!='REMOVED'"):
        if r.ad_group.name == NOMBRE:
            return r.ad_group.id
    return None


def aplicar(hacer):
    validar()
    cliente, cid = _cliente()
    E = cliente.enums
    gid = existente(cliente, cid)
    if gid:
        print(f"Ya existe «{NOMBRE}» ({gid}): no se toca.")
        return
    print(f"Plan: grupo «{NOMBRE}» en la campaña {CAMPANA}, {len(PALABRAS)} palabras clave, 2 anuncios a {URL}")
    if not hacer:
        return
    op = cliente.get_type("AdGroupOperation")
    op.create.name = NOMBRE
    op.create.campaign = f"customers/{cid}/campaigns/{CAMPANA}"
    op.create.status = E.AdGroupStatusEnum.ENABLED
    op.create.type_ = E.AdGroupTypeEnum.SEARCH_STANDARD
    grupo_rn = cliente.get_service("AdGroupService").mutate_ad_groups(customer_id=cid, operations=[op]).results[0].resource_name
    print("grupo creado:", grupo_rn)
    ops = []
    for tipo, texto in PALABRAS:
        op = cliente.get_type("AdGroupCriterionOperation")
        op.create.ad_group = grupo_rn
        op.create.status = E.AdGroupCriterionStatusEnum.ENABLED
        op.create.keyword.text = texto
        op.create.keyword.match_type = getattr(E.KeywordMatchTypeEnum, tipo)
        ops.append(op)
    cliente.get_service("AdGroupCriterionService").mutate_ad_group_criteria(customer_id=cid, operations=ops)
    print("palabras clave:", len(ops))
    ops = []
    for variante in (0, 1):
        titulos = TITULOS if variante == 0 else list(reversed(TITULOS))
        descripciones = DESCRIPCIONES if variante == 0 else list(reversed(DESCRIPCIONES))
        op = cliente.get_type("AdGroupAdOperation")
        op.create.ad_group = grupo_rn
        op.create.status = E.AdGroupAdStatusEnum.ENABLED
        ad = op.create.ad
        ad.final_urls.append(URL)
        ad.responsive_search_ad.path1 = "br-david"
        for t in titulos:
            at = cliente.get_type("AdTextAsset"); at.text = t; ad.responsive_search_ad.headlines.append(at)
        for d in descripciones:
            at = cliente.get_type("AdTextAsset"); at.text = d; ad.responsive_search_ad.descriptions.append(at)
        ops.append(op)
    cliente.get_service("AdGroupAdService").mutate_ad_group_ads(customer_id=cid, operations=ops)
    print("anuncios:", len(ops))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--aplicar", action="store_true")
    aplicar(p.parse_args().aplicar)

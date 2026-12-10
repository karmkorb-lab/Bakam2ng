
"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: punktid.py

Kirjeldus:
Kontrollib mängija kokkupõrkeid esemetega ning arvutab
EAP-de ja motivatsiooni muutused.
"""


def kontrolli_kokkuporkeid(mangija_rect, esemed):
    """Tagastab kokkupõrgete EAP-d, motivatsiooni muutuse ja teate.

    Kokkupõrkel eemaldatakse ese nimekirjast, et seda ei saaks
    mitu korda koguda. Kui kokkupõrkeid on mitu, liidetakse mõjud
    kokku ja kuvatakse viimase eseme teade.
    """
    eap_muutus = 0
    motivatsiooni_muutus = 0
    teade = None
    teate_tyyp = None

    for ese in esemed[:]:
        if mangija_rect.colliderect(ese.rect):
            eap_muutus += ese.eap
            motivatsiooni_muutus += ese.motivatsioon

            if ese.eap > 0:
                teade = f"{ese.nimi}: +{ese.eap} EAP"
            elif ese.motivatsioon > 0:
                teade = f"{ese.nimi}: +{ese.motivatsioon}% motivatsiooni"
            elif ese.motivatsioon < 0:
                teade = f"{ese.nimi}: {ese.motivatsioon}% motivatsiooni"

            teate_tyyp = ese.tyyp
            esemed.remove(ese)

    return eap_muutus, motivatsiooni_muutus, teade, teate_tyyp

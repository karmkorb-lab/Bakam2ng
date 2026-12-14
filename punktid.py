"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: punktid.py

Kirjeldus: Tuvastab mängija kokkupõrked esemetega ning arvutab
EAP-de ja motivatsiooni muutused.
"""


def kontrolli_kokkuporkeid(mangija_rect, esemed):
    """Kontrollib kokkupõrkeid ja eemaldab tabatud esemed nimekirjast.

    Tagastab EAP-de muutuse, motivatsiooni muutuse, teate,
    teate tüübi ja tabatud esemete nimekirja.

    Mitme kokkupõrke korral liidetakse esemete mõjud kokku,
    kuid kuvatakse ainult viimane tekkinud teade.
    """
    eap_muutus = 0
    motivatsiooni_muutus = 0
    teade = None
    teate_tyyp = None
    tabatud_esemed = []

    # Läbime nimekirja koopiat, et saaksime esemeid algsest
    # nimekirjast eemaldada ilma järgmisi esemeid vahele jätmata.
    for ese in esemed[:]:
        if not mangija_rect.colliderect(ese.rect):
            continue

        eap_muutus += ese.eap
        motivatsiooni_muutus += ese.motivatsioon

        # Säilitame tabatud esemed visuaalsete efektide jaoks,
        # kuid eemaldame need mängualalt, et vältida topeltarvestust.
        tabatud_esemed.append(ese)
        esemed.remove(ese)

        # +d lisab positiivsele arvule plussmärgi ja negatiivsele miinusmärgi.
        if ese.eap > 0:
            teade = f"{ese.nimi}: {ese.eap:+d} EAP"
        elif ese.motivatsioon != 0:
            teade = f"{ese.nimi}: {ese.motivatsioon:+d}% motivatsiooni"
        else:
            # Mõjuta ese ei muuda eelnevalt tekkinud teadet ega selle tüüpi.
            continue

        teate_tyyp = ese.tyyp

    return eap_muutus, motivatsiooni_muutus, teade, teate_tyyp, tabatud_esemed
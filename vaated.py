"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: vaated.py

Kirjeldus: Semestrite kokkuvõtted ja mängu lõpuvaated.
"""

import pygame

from seaded import (
    LAIUS, KÕRGUS, MAX_EBAONNESTUMISI,
    SEMESTRI_EAP, SEMESTRITE_ARV
)

from menuu import lae_font, tekst, paneel, TEGELASED

# Vaadete värvid
VALGE = (243, 241, 232)
SININE = (139, 186, 240)
ROHELINE = (125, 206, 142)
PUNANE = (235, 98, 98)
KULDNE = (245, 190, 50)
HALL = (168, 178, 191)

PANEELI_TAUST = (22, 30, 48)
NUPU_TAUST = (39, 57, 82)
NUPU_AKTIIVNE = (62, 92, 130)

def vorminda_aeg(aeg):
    """Teisendab sekundid minutiteks ja sekunditeks."""
    minutid = int(aeg) // 60
    sekundid = int(aeg) % 60

    return f"{minutid:02d}:{sekundid:02d}"

def joonista_nupp(ekraan, font, sisu, x, y):
    """Joonistab nupu, mis muudab hiirega peale liikudes värvi."""
    nupp = pygame.Rect(0, 0, 280, 50)
    nupp.center = (x, y)

    hiir = pygame.mouse.get_pos()

    if nupp.collidepoint(hiir):
        varv = NUPU_AKTIIVNE
    else:
        varv = NUPU_TAUST

    paneel(ekraan, nupp, varv, SININE)
    tekst(ekraan, font, sisu, x, y, VALGE)

    return nupp

def joonista_statistika_rida(ekraan, font, nimetus, vaartus, y):
    """Joonistab statistika nimetuse ja väärtuse ühele reale."""
    vasak = font.render(nimetus, True, HALL)
    parem = font.render(str(vaartus), True, VALGE)

    ekraan.blit(vasak, (210, y))
    ekraan.blit(parem, (590 - parem.get_width(), y))

def joonista_kaart(ekraan, pealkiri, varv, read, nupu_tekst,
                   suur_font, font):
    """Joonistab kokkuvõttekaardi koos statistika ja nupuga."""
    kaart = pygame.Rect(160, 65, 480, 470)

    paneel(ekraan, kaart, PANEELI_TAUST, varv)

    tekst(ekraan, suur_font, pealkiri, LAIUS // 2, 115, varv)

    # Eraldusjoon pealkirja all
    pygame.draw.line(ekraan, varv, (200, 150), (600, 150), 2)

    # Statistika kuvamine
    y = 175

    for nimetus, vaartus in read:
        joonista_statistika_rida(ekraan, font, nimetus, vaartus, y)
        y += 36

    nupp = joonista_nupp(ekraan, font, nupu_tekst, LAIUS // 2, 485)

    return nupp

def semestri_vaade(ekraan, statistika, semester, eap,
                   motivatsioon, lopp_pohjus, suur_font, font):
    """Kuvab läbitud või ebaõnnestunud semestri kokkuvõtte."""

    if lopp_pohjus == "semester":
        pealkiri = f"{semester}. semester läbitud!"
        varv = ROHELINE
        nupu_tekst = "Järgmine semester"
    else:
        pealkiri = "Semester ebaõnnestus!"
        varv = PUNANE
        nupu_tekst = "Proovi uuesti"

    read = [
        ("Ainepunktid", f"{eap}/{SEMESTRI_EAP}"),
        ("Motivatsioon", f"{motivatsioon}%"),
        ("Kulunud aeg", vorminda_aeg(statistika.semestri_aeg)),
        ("Boonused", statistika.semestri_boonused),
        ("Takistused", statistika.semestri_takistused),
        ("Stipendiumid", statistika.semestri_stipendiumid),
        ("Ebaõnnestumised",
         f"{statistika.semestri_ebaonnestumised}/{MAX_EBAONNESTUMISI}")
    ]

    return joonista_kaart(
        ekraan, pealkiri, varv, read, nupu_tekst, suur_font, font
    )

def eksmat_vaade(ekraan, statistika, semester, suur_font, font):
    """Kuvab eksmatrikuleerimise korral kogu mängu statistika."""

    read = [
        ("Läbitud semestreid", f"{semester - 1}/{SEMESTRITE_ARV}"),
        ("Kogutud EAP", statistika.kogu_eap),
        ("Kulunud aeg", vorminda_aeg(statistika.kogu_aeg)),
        ("Boonused", statistika.kogu_boonused),
        ("Takistused", statistika.kogu_takistused),
        ("Stipendiumid", statistika.kogu_stipendiumid),
        ("Ebaõnnestumised", statistika.kogu_ebaonnestumised)
    ]

    return joonista_kaart(
        ekraan, "Eksmatrikuleeritud!", PUNANE,
        read, "Uus mäng", suur_font, font
    )

def diplomi_vaade(ekraan, statistika, valitud_tegelane,
                  suur_font, font):
    """Kuvab mängu edukal läbimisel bakalaureusediplomi."""

    nimi = dict(TEGELASED)[valitud_tegelane]
    kesk_x = LAIUS // 2

    tint = (47, 39, 35)
    kuldne = (145, 105, 25)

    tekst(ekraan, suur_font, nimi, kesk_x, 245, tint)

    tekst(ekraan, font, "Informaatika", kesk_x, 285, tint)

    tekst(ekraan, font, "Bakalaureusekraad", kesk_x, 315, tint)

    tekst(ekraan, font, f"{statistika.kogu_eap} EAP",
          kesk_x, 350, tint)

    # Tunnustus veatu läbimise eest.
    if statistika.kogu_ebaonnestumised == 0:
        tekst(ekraan, font, "CUM LAUDE", kesk_x, 390, kuldne)

    nupp = joonista_nupp(
        ekraan, font, "Vaata statistikat", 245, 490
    )

    return nupp

def loppstatistika_vaade(ekraan, statistika, suur_font, font):
    """Kuvab edukalt lõpetatud mängu statistika."""

    read = [
        ("Läbitud semestreid", SEMESTRITE_ARV),
        ("Kogutud EAP", statistika.kogu_eap),
        ("Kulunud aeg", vorminda_aeg(statistika.kogu_aeg)),
        ("Boonused", statistika.kogu_boonused),
        ("Takistused", statistika.kogu_takistused),
        ("Stipendiumid", statistika.kogu_stipendiumid),
        ("Ebaõnnestumised", statistika.kogu_ebaonnestumised)
    ]

    return joonista_kaart(
        ekraan, "Õpingud lõpetatud!", KULDNE,
        read, "Uus mäng", suur_font, font
    )
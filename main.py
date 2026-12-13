
"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: main.py

Kirjeldus:
Käivitab mängu, haldab esemete ilmumist ja kokkupõrkeid ning
kuvab EAP-de ja motivatsiooni näitajad. Semestrite ja levelite
vahetamine lisatakse hiljem.
"""

import random

import pygame

from esemed import Ese
from mangija import Mangija
from punktid import kontrolli_kokkuporkeid
from seaded import (
    FPS, KÕRGUS, LAIUS,
    MANGIJA_KORGUS, MANGIJA_LAIUS,
    VALGE
)

# Esialgu mängime ühte semestrit.
MAX_MOTIVATSIOON = 100
SEMESTRI_EAP = 30
ESEME_KIIRUS = 360
ESEME_ILMUMISE_VAHE = 0.75
STIPI_ILMUMISE_AEG = 10

# Kasutajaliidese värvid
TAUST = (18, 20, 28)
HUD_TAUST = (29, 34, 46)
RIBA_TAUST = (65, 73, 88)
ROHELINE = (67, 196, 114)
SININE = (75, 156, 239)
PUNANE = (233, 81, 81)
KULDNE = (245, 190, 50)


def joonista_riba(
    ekraan, font, nimi, vaartus, maksimum,
    x, y, varv, yhik=""
):
    """Joonistab väärtuse ja täidetud progressiriba."""
    laius = 350
    korgus = 18
    suhe = max(0, min(vaartus / maksimum, 1))

    tekst = font.render(
        f"{nimi}: {vaartus}/{maksimum}{yhik}",
        True,
        VALGE
    )
    ekraan.blit(tekst, (x, y - 32))

    riba = pygame.Rect(x, y, laius, korgus)
    pygame.draw.rect(
        ekraan, RIBA_TAUST, riba, border_radius=8
    )

    taidetud_laius = round(laius * suhe)

    if taidetud_laius > 0:
        taidetud_riba = pygame.Rect(
            x, y, taidetud_laius, korgus
        )
        pygame.draw.rect(
            ekraan, varv, taidetud_riba, border_radius=8
        )


def main():
    """Käivitab mängu ühe semestri prototüübi."""
    pygame.init()

    ekraan = pygame.display.set_mode((LAIUS, KÕRGUS))
    pygame.display.set_caption("Bakamäng")
    taimer = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 23)
    suur_font = pygame.font.SysFont("arial", 44)

    # Mängija algpositsioon
    algne_x = LAIUS // 2 - MANGIJA_LAIUS // 2
    algne_y = KÕRGUS - MANGIJA_KORGUS - 20

    mangija = Mangija(algne_x, algne_y)
    esemed = []

    # Mängu statistika
    motivatsioon = MAX_MOTIVATSIOON
    eap = 0

    ilmumise_aeg = 0
    mangus_aeg = 0
    stipp_ilmunud = False

    teade = ""
    teate_lopp = 0
    teate_varv = VALGE

    mang_tootab = True
    mang_labi = False
    lopp_pohjus = None

    while mang_tootab:
        dt = taimer.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                mang_tootab = False

            # R alustab sama semestri prototüübi uuesti
            if (
                event.type == pygame.KEYDOWN
                and mang_labi
                and event.key == pygame.K_r
            ):
                mangija = Mangija(algne_x, algne_y)
                esemed = []

                motivatsioon = MAX_MOTIVATSIOON
                eap = 0

                ilmumise_aeg = 0
                mangus_aeg = 0
                stipp_ilmunud = False

                teade = ""
                teate_lopp = 0
                mang_labi = False
                lopp_pohjus = None

        if not mang_tootab:
            break

        ekraan.fill(TAUST)

        if not mang_labi:
            # Mängija liikumine
            mangija.uuenda(dt)

            # HUD on 125 px kõrge.
            # Mängija ei liigu selle taha.
            mangija.rect.top = max(mangija.rect.top, 127)

            # Aja arvestamine
            ilmumise_aeg += dt
            mangus_aeg += dt

            # Kuldne ese ilmub ühe mängukorra jooksul korra
            if (
                mangus_aeg >= STIPI_ILMUMISE_AEG
                and not stipp_ilmunud
            ):
                stipendium = Ese("stipp", 0, -60)

                stipendium.rect.x = random.randint(
                    0,
                    LAIUS - stipendium.rect.width
                )

                esemed.append(stipendium)
                stipp_ilmunud = True

            # Tavaliste esemete genereerimine
            if ilmumise_aeg >= ESEME_ILMUMISE_VAHE:
                liik = random.choices(
                    [
                        "a", "kummipart", "läpakas",
                        "energiajook", "kohv",
                        "bug", "f", "kell"
                    ],
                    weights=[
                        10, 10, 10,
                        9, 9,
                        18, 18, 16
                    ],
                    k=1
                )[0]

                uus_ese = Ese(liik, 0, -90)

                # Osa takistusi ilmub mängija teele
                if (
                    uus_ese.tyyp == "takistus"
                    and random.random() < 0.75
                ):
                    x = (
                        mangija.rect.centerx
                        - uus_ese.rect.width // 2
                    )
                else:
                    x = random.randint(
                        0,
                        LAIUS - uus_ese.rect.width
                    )

                # Ese jääb ekraani piiridesse
                uus_ese.rect.x = max(
                    0,
                    min(x, LAIUS - uus_ese.rect.width)
                )

                esemed.append(uus_ese)
                ilmumise_aeg = 0

            # Esemete liigutamine ja joonistamine
            for ese in esemed[:]:
                ese.liiguta(ESEME_KIIRUS, dt)
                ese.joonista(ekraan)

                if ese.ekraanilt_valjas():
                    esemed.remove(ese)

            # Kokkupõrked ja statistika muutused
            (
                eap_muutus,
                moti_muutus,
                uus_teade,
                teate_tyyp
            ) = kontrolli_kokkuporkeid(
                mangija.rect, esemed
            )

            # Piirame EAP-d 30 ja motivatsiooni 100-ga
            eap = max(
                0,
                min(SEMESTRI_EAP, eap + eap_muutus)
            )

            motivatsioon = max(
                0,
                min(
                    MAX_MOTIVATSIOON,
                    motivatsioon + moti_muutus
                )
            )

            # Kokkupõrke visuaalne tagasiside
            if uus_teade is not None:
                teade = uus_teade
                teate_lopp = (
                    pygame.time.get_ticks() + 1000
                )

                teate_varv = {
                    "eap": SININE,
                    "booster": ROHELINE,
                    "megabooster": KULDNE,
                    "takistus": PUNANE
                }.get(teate_tyyp, VALGE)

            # Mängija joonistamine
            mangija.joonista(ekraan)

            # Ajutine ühe semestri lõpu kontroll
            if motivatsioon == 0:
                mang_labi = True
                lopp_pohjus = "motivatsioon"

            elif eap == SEMESTRI_EAP:
                mang_labi = True
                lopp_pohjus = "eap"

        else:
            # Mängu lõpu ekraan
            if lopp_pohjus == "motivatsioon":
                lopp_tekst = "Motivatsioon sai otsa!"
                lopp_varv = PUNANE
                selgitus = "Alusta semestrit uuesti."
            else:
                lopp_tekst = "30 EAP koos!"
                lopp_varv = SININE
                selgitus = "Semester läbitud (prototüüp)."

            pealkiri = suur_font.render(
                lopp_tekst, True, lopp_varv
            )

            selgituse_tekst = font.render(
                selgitus, True, VALGE
            )

            uuesti_tekst = font.render(
                "Vajuta R, et uuesti mängida",
                True,
                VALGE
            )

            ekraan.blit(
                pealkiri,
                pealkiri.get_rect(
                    center=(LAIUS // 2, KÕRGUS // 2 - 35)
                )
            )

            ekraan.blit(
                selgituse_tekst,
                selgituse_tekst.get_rect(
                    center=(LAIUS // 2, KÕRGUS // 2 + 25)
                )
            )

            ekraan.blit(
                uuesti_tekst,
                uuesti_tekst.get_rect(
                    center=(LAIUS // 2, KÕRGUS // 2 + 70)
                )
            )

        # HUD joonistatakse viimasena,
        # et esemed seda ei kataks
        pygame.draw.rect(
            ekraan,
            HUD_TAUST,
            (0, 0, LAIUS, 125)
        )

        pygame.draw.line(
            ekraan,
            VALGE,
            (0, 125),
            (LAIUS, 125),
            2
        )

        # Motivatsiooni progressiriba
        joonista_riba(
            ekraan, font,
            "Motivatsioon",
            motivatsioon,
            MAX_MOTIVATSIOON,
            20, 55,
            ROHELINE,
            "%"
        )

        # EAP progressiriba
        joonista_riba(
            ekraan, font,
            "EAP",
            eap,
            SEMESTRI_EAP,
            430, 55,
            SININE
        )

        # Viimase kokkupõrke teade
        if (
            pygame.time.get_ticks() < teate_lopp
            and not mang_labi
        ):
            teate_tekst = font.render(
                teade, True, teate_varv
            )
            ekraan.blit(teate_tekst, (20, 90))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

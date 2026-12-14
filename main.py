"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: main.py

Kirjeldus: Käivitab mängu ja haldab mängutsüklit, esemete ilmumist,
kokkupõrkeid, statistikat ning mängu lõppemist.
"""

import random

import pygame

from vaated import semestri_vaade
from menuu import lae_font
from efektid import Efektid
from esemed import Ese
from hud import HUD
from mangija import Mangija
from menuu import avamenuu
from punktid import kontrolli_kokkuporkeid
from statistika import Statistika
from seaded import (MAX_EBAONNESTUMISI, KIIRUSE_KASV, ILMUMISVAHE_VAHENEMINE,
    ASSETS_KAUST, FPS, KÕRGUS, LAIUS,
    MANGIJA_KORGUS, MANGIJA_LAIUS, VALGE,
    MAX_MOTIVATSIOON, SEMESTRI_EAP, SEMESTRITE_ARV,
    ESEME_KIIRUS, ESEME_ILMUMISE_VAHE, STIPI_ILMUMISE_AEG,
    TAKISTUSE_SIHTIMISE_TOENAOSUS, ESEMETE_KAALUD, TEATE_KESTUS_MS
)


TAUSTADE_KAUST = ASSETS_KAUST / "taustad"

# Kokkupõrketeadete ja lõpuvaate värvid.
ROHELINE = (67, 196, 114)
SININE = (75, 156, 239)
PUNANE = (233, 81, 81)
KULDNE = (245, 190, 50)

TEADETE_VARVID = {
    "eap": SININE,
    "booster": ROHELINE,
    "megabooster": KULDNE,
    "takistus": PUNANE
}


def lae_taust(failinimi):
    """Laadib taustapildi ja kohandab selle ekraani mõõtmetega."""
    pilt = pygame.image.load(str(TAUSTADE_KAUST / failinimi)).convert()
    return pygame.transform.scale(pilt, (LAIUS, KÕRGUS))


def loo_ese(liik, mangija):
    """Loob määratud liiki eseme ekraani ülaserva taha."""
    ese = Ese(liik, 0, 0)

    # Ese peab alustama täielikult väljaspool nähtavat mänguala.
    # Sünkroniseerime ka liikumisel kasutatava täpse y-koordinaadi.
    ese.rect.bottom = 0
    ese.y = float(ese.rect.y)

    # Osa takistusi ilmub mängija praeguse x-koordinaadi järgi.
    if (ese.tyyp == "takistus"
            and random.random() < TAKISTUSE_SIHTIMISE_TOENAOSUS):
        x = mangija.rect.centerx - ese.rect.width // 2
    else:
        x = random.randint(0, LAIUS - ese.rect.width)

    # Takistame ka sihitud esemel ekraani servast välja ulatumist.
    ese.rect.x = max(0, min(x, LAIUS - ese.rect.width))
    return ese


def loo_juhuslik_ese(mangija):
    """Valib tavalise eseme liigi vastavalt ilmumiskaaludele."""
    liik = random.choices(
        list(ESEMETE_KAALUD),
        weights=list(ESEMETE_KAALUD.values()),
        k=1
    )[0]

    return loo_ese(liik, mangija)


def joonista_loppvaade(ekraan, font, suur_font, lopp_pohjus):
    """Kuvab mängukorra tulemuse ja taaskäivitamise juhise."""
    if lopp_pohjus == "motivatsioon":
        lopp_tekst = "Motivatsioon sai otsa!"
        lopp_varv = PUNANE
        selgitus = "Alusta semestrit uuesti."
    else:
        lopp_tekst = f"{SEMESTRI_EAP} EAP koos!"
        lopp_varv = SININE
        selgitus = "Semester läbitud (prototüüp)."

    pealkiri = suur_font.render(lopp_tekst, True, lopp_varv)
    selgituse_tekst = font.render(selgitus, True, VALGE)
    uuesti_tekst = font.render("Vajuta R, et uuesti mängida", True, VALGE)

    kesk_x = LAIUS // 2
    kesk_y = KÕRGUS // 2

    ekraan.blit(pealkiri, pealkiri.get_rect(
        center=(kesk_x, kesk_y - 35)
    ))

    ekraan.blit(selgituse_tekst, selgituse_tekst.get_rect(
        center=(kesk_x, kesk_y + 25)
    ))

    ekraan.blit(uuesti_tekst, uuesti_tekst.get_rect(
        center=(kesk_x, kesk_y + 70)
    ))


def main():
    """Käivitab mängu ühe semestri prototüübi."""
    pygame.init()

    ekraan = pygame.display.set_mode((LAIUS, KÕRGUS))
    pygame.display.set_caption("Bakamäng")
    taimer = pygame.time.Clock()

    font = lae_font(22)
    suur_font = lae_font(34)
    hud = HUD()
    efektid = Efektid()
    statistika = Statistika()

    taust = lae_taust("delta.png")
    menuu_taust = lae_taust("deltamenuu.png")
    semestri_taust = lae_taust("semestrilopp.png")
    valitud_tegelane = avamenuu(ekraan, menuu_taust)

    if valitud_tegelane is None:
        pygame.quit()
        return

    # Mängija alustab ekraani allosas horisontaalselt keskel.
    algne_x = (LAIUS - MANGIJA_LAIUS) // 2
    algne_y = KÕRGUS - MANGIJA_KORGUS - 20

    mangija = Mangija(algne_x, algne_y, valitud_tegelane)
    esemed = []

    # Mängu statistika
    motivatsioon = MAX_MOTIVATSIOON
    eap = 0
    semester = 1

    # Esemete ilmumise ajastus
    aeg_viimasest_ilmumisest = 0.0
    mangu_kestus = 0.0
    stipp_ilmunud = False

    # Kokkupõrketeated
    teade = ""
    teate_lopp_ms = 0
    teate_varv = VALGE

    # None tähendab aktiivset mängu; muu väärtus näitab lõppemise põhjust.
    lopp_pohjus = None
    mang_tootab = True
    nupp = None

    # Avamenüüs veedetud aeg ei kuulu mänguaja hulka.
    taimer.tick()

    while mang_tootab:
        # dt on eelmisest kaadrist möödunud aeg sekundites.
        dt = taimer.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                mang_tootab = False
                break

            # Kontrollime, kas mängija vajutas hiirega nuppu.
            hiireklikk = (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and nupp is not None
                    and nupp.collidepoint(event.pos)
            )

            # Kontrollime klaviatuuri sisendit.
            enter = event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
            restart = event.type == pygame.KEYDOWN and event.key == pygame.K_r

            if lopp_pohjus is not None:

                if (enter or hiireklikk) and lopp_pohjus == "semester":
                    semester += 1
                    statistika.uus_semester()

                elif (enter or hiireklikk) and lopp_pohjus == "kordamine":
                    pass

                elif (restart or hiireklikk) and lopp_pohjus in ("eksmat", "diplom"):
                    semester = 1
                    statistika = Statistika()

                else:
                    continue

                nupp = None

                # Kasutame juba laaditud mängija animatsioonikaadreid.
                mangija.algseadista(algne_x, algne_y)
                esemed.clear()
                efektid.algseadista()

                motivatsioon = MAX_MOTIVATSIOON
                eap = 0

                aeg_viimasest_ilmumisest = 0.0
                mangu_kestus = 0.0
                stipp_ilmunud = False

                teade = ""
                teate_lopp_ms = 0
                teate_varv = VALGE
                lopp_pohjus = None
                dt = 0.0

        if not mang_tootab:
            break

        ekraan.blit(taust, (0, 0))

        if lopp_pohjus is None:
            # --- Mängu oleku uuendamine ---
            mangija.uuenda(dt)
            efektid.uuenda(dt)

            # Mänguaeg edeneb ainult aktiivse mängukorra ajal.
            aeg_viimasest_ilmumisest += dt
            mangu_kestus += dt
            statistika.lisa_aeg(dt)

            # Stipendium ilmub ühe mängukorra jooksul ainult üks kord.
            if mangu_kestus >= STIPI_ILMUMISE_AEG and not stipp_ilmunud:
                esemed.append(loo_ese("stipp", mangija))
                stipp_ilmunud = True

            if aeg_viimasest_ilmumisest >= ESEME_ILMUMISE_VAHE:
                esemed.append(loo_juhuslik_ese(mangija))

                # Säilitame ajastuse ülejäägi, et intervall ei nihkuks.
                aeg_viimasest_ilmumisest -= ESEME_ILMUMISE_VAHE

            # Läbime nimekirja koopiat, et saaksime väljunud esemed eemaldada.
            for ese in esemed[:]:
                ese.liiguta(ESEME_KIIRUS, dt)

                if ese.ekraanilt_valjas():
                    esemed.remove(ese)

            # --- Kokkupõrked ja punktiarvestus ---
            vana_eap = eap
            vana_motivatsioon = motivatsioon

            # Tuvastame kokkupõrked ühe korra ja saame tabatud esemed efektide jaoks.
            (
                eap_muutus,
                motivatsiooni_muutus,
                uus_teade,
                teate_tyyp,
                tabatud_esemed
            ) = kontrolli_kokkuporkeid(mangija.rect, esemed)

            for ese in tabatud_esemed:
                efektid.kokkuporge(ese)
                statistika.lisa_ese(ese)

            # Statistika peab jääma lubatud piiridesse ka mitme kokkupõrke korral.
            eap = max(0, min(SEMESTRI_EAP, eap + eap_muutus))

            motivatsioon = max(0, min(
                MAX_MOTIVATSIOON, motivatsioon + motivatsiooni_muutus
            ))

            efektid.statistika_muutus(
                vana_eap, eap, vana_motivatsioon, motivatsioon
            )

            if uus_teade is not None:
                teade = uus_teade
                teate_lopp_ms = pygame.time.get_ticks() + TEATE_KESTUS_MS
                teate_varv = TEADETE_VARVID.get(teate_tyyp, VALGE)

            # --- Mänguala joonistamine ---
            for ese in esemed:
                efektid.joonista_ese(ekraan, ese)

            mangija.joonista(ekraan, efektid.tabamus)
            efektid.joonista_osakesed(ekraan)

            # Kontrollime semestri lõppemise tingimusi.
            if motivatsioon == 0:
                statistika.lisa_ebaonnestumine()

                if statistika.semestri_ebaonnestumised >= MAX_EBAONNESTUMISI:
                    lopp_pohjus = "eksmat"
                else:
                    lopp_pohjus = "kordamine"

            elif eap == SEMESTRI_EAP:
                statistika.lisa_eap(eap)

                if semester == SEMESTRITE_ARV:
                    lopp_pohjus = "diplom"
                else:
                    lopp_pohjus = "semester"


        else:

            if lopp_pohjus in ("semester", "kordamine"):

                ekraan.blit(semestri_taust, (0, 0))

                nupp = semestri_vaade(

                    ekraan, statistika, semester, eap,

                    motivatsioon, lopp_pohjus, suur_font, font

                )

            else:

                joonista_loppvaade(ekraan, font, suur_font, lopp_pohjus)

            pygame.display.flip()

            continue

        # HUD kuvatakse nii aktiivse mängu kui ka lõpuvaate ajal.
        hud.joonista(
            ekraan,
            eap=eap,
            motivatsioon=motivatsioon,
            semester=semester,
            max_eap=SEMESTRI_EAP,
            max_motivatsioon=MAX_MOTIVATSIOON,
            semestreid=SEMESTRITE_ARV
        )

        if lopp_pohjus is None:
            efektid.joonista_hud(ekraan, motivatsioon, MAX_MOTIVATSIOON)

            hud.joonista_teade(
                ekraan, teade, teate_varv,
                teate_lopp_ms - pygame.time.get_ticks()
            )

        # Kuvame valmis joonistatud kaadri ekraanil.
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
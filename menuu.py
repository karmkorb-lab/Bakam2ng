"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: menuu.py

Kirjeldus: Kuvab avamenüü ja võimaldab valida mängija tegelase.
"""

from pathlib import Path

import pygame
from mangija import KAADRITE_ARV, MANGIJATE_KAUST
from seaded import FPS


FONDI_TEE = (
    Path(__file__).resolve().parent
    / "assets" / "fonts" / "PixelifySans-Regular.ttf"
)

# Menüü kujundus põhineb fikseeritud sisemisel resolutsioonil.
MENUU_LAIUS = 800
MENUU_KORGUS = 600

TEGELASED = (
    ("poiss_1", "Marten"),
    ("poiss_2", "Leo"),
    ("tudruk_1", "Iiris"),
    ("tudruk_2", "Mia"),
)

# Menüü värvid
VALGE = (243, 241, 232)
SININE = (139, 186, 240)
HALL = (168, 178, 191)


def lae_font(suurus):
    """Laadib menüü fondi või kasutab asendusfonti."""
    if FONDI_TEE.is_file():
        try:
            return pygame.font.Font(str(FONDI_TEE), suurus)
        except (pygame.error, OSError) as viga:
            print(f"Fonti ei õnnestunud laadida: {FONDI_TEE}. {viga}")

    return pygame.font.SysFont("monospace", suurus)


def tekst(pind, font, sisu, x, y, varv=VALGE):
    """Joonistab teksti antud keskpunkti järgi."""
    pilt = font.render(sisu, True, varv)
    pind.blit(pilt, pilt.get_rect(center=(x, y)))


def paneel(pind, rect, taust, aar):
    """Joonistab lõigatud nurkadega menüüpaneeli."""
    x, y, laius, korgus = rect
    nurk = 6

    # Lõigatud nurgad sobivad pixel art'i stiiliga.
    punktid = [
        (x + nurk, y), (x + laius - nurk, y),
        (x + laius, y + nurk), (x + laius, y + korgus - nurk),
        (x + laius - nurk, y + korgus), (x + nurk, y + korgus),
        (x, y + korgus - nurk), (x, y + nurk)
    ]
    pygame.draw.polygon(pind, taust, punktid)
    pygame.draw.polygon(pind, aar, punktid, 2)


def lae_eelvaade(kaust):
    """Kontrollib jooksukaadreid ja tagastab eelvaate või None."""
    kaadrite_teed = [
        kaust / f"run_{i:02d}.png"
        for i in range(1, KAADRITE_ARV + 1)
    ]

    # Pooleliolevat tegelast ei saa valida, kui mõni kaader puudub.
    if not all(tee.is_file() for tee in kaadrite_teed):
        return None

    kaadri_mootmed = None
    jooksupilt = None

    # Kontrollime samu graafikanõudeid nagu Mangija klassis.
    for tee in kaadrite_teed:
        try:
            pilt = pygame.image.load(str(tee)).convert_alpha()
        except (pygame.error, OSError) as viga:
            print(f"Tegelase pilti ei õnnestunud laadida: {tee}. {viga}")
            return None

        if kaadri_mootmed is None:
            kaadri_mootmed = pilt.get_size()
        elif pilt.get_size() != kaadri_mootmed:
            print(f"Animatsioonikaadri mõõtmed ei klapi: {tee}")
            return None

        # Jätame meelde esimese nähtava jooksukaadri eelvaate jaoks.
        if jooksupilt is None:
            ala = pilt.get_bounding_rect(min_alpha=100)
            if ala.width > 0 and ala.height > 0:
                jooksupilt = pilt

    if jooksupilt is None:
        print(f"Tegelase animatsioonikaadrid on tühjad: {kaust}")
        return None

    # Eelistame seisva tegelase pilti, kuid see ei ole mängimiseks vajalik.
    pilt = jooksupilt
    idle_tee = kaust / "idle.png"

    if idle_tee.is_file():
        try:
            idle_pilt = pygame.image.load(str(idle_tee)).convert_alpha()
            ala = idle_pilt.get_bounding_rect(min_alpha=100)
            if ala.width > 0 and ala.height > 0:
                pilt = idle_pilt
        except (pygame.error, OSError) as viga:
            print(f"Eelvaatepilti ei õnnestunud laadida: {idle_tee}. {viga}")

    # Eemaldame läbipaistvad servad ja säilitame pildi proportsioonid.
    ala = pilt.get_bounding_rect(min_alpha=100)
    pilt = pilt.subsurface(ala)
    suhe = min(90 / pilt.get_width(), 100 / pilt.get_height())

    moot = (
        max(1, round(pilt.get_width() * suhe)),
        max(1, round(pilt.get_height() * suhe))
    )

    return pygame.transform.scale(pilt, moot)


def joonista_siluett(pind, kaart):
    """Joonistab ajutise silueti poolelioleva tegelase asemele."""
    x, y = kaart.centerx, kaart.y + 14
    varv = (69, 77, 89)

    pygame.draw.rect(pind, varv, (x - 14, y, 28, 27), border_radius=5)
    pygame.draw.rect(pind, varv, (x - 18, y + 30, 36, 36), border_radius=3)
    pygame.draw.rect(pind, varv, (x - 26, y + 32, 7, 36))
    pygame.draw.rect(pind, varv, (x + 19, y + 32, 7, 36))
    pygame.draw.rect(pind, varv, (x - 15, y + 65, 13, 30))
    pygame.draw.rect(pind, varv, (x + 2, y + 65, 13, 30))


def joonista_tegelase_kaart(pind, font, kaart, silt, pilt, aktiivne, hiir):
    """Joonistab tegelase kaardi koos eelvaate ja valiku olekuga."""
    on_valmis = pilt is not None
    hiir_kaardil = on_valmis and kaart.collidepoint(hiir)

    if aktiivne:
        aar = SININE
    elif hiir_kaardil:
        aar = (119, 147, 177)
    else:
        aar = (79, 88, 100)

    taustavarv = (36, 50, 64) if aktiivne else (29, 34, 43)
    paneel(pind, kaart, taustavarv, aar)

    if on_valmis:
        asukoht = pilt.get_rect(center=(kaart.centerx, kaart.y + 62))
        pind.blit(pilt, asukoht)
    else:
        joonista_siluett(pind, kaart)

    if aktiivne:
        olek = "VALITUD"
    elif on_valmis:
        olek = "VALI"
    else:
        olek = "TULEKUL"

    tekst(pind, font, silt, kaart.centerx, kaart.y + 122)
    tekst(pind, font, olek, kaart.centerx, kaart.y + 143,
          SININE if aktiivne else HALL)


def avamenuu(ekraan, taust):
    """Tagastab valitud tegelase kaustanime või None menüü sulgemisel."""
    pind = pygame.Surface((MENUU_LAIUS, MENUU_KORGUS))
    taust = pygame.transform.scale(taust, pind.get_size())

    # Tume läbipaistev kate parandab menüü teksti loetavust.
    kate = pygame.Surface(pind.get_size(), pygame.SRCALPHA)
    kate.fill((12, 16, 23, 178))
    taust.blit(kate, (0, 0))

    suur_font = lae_font(48)
    keskmine_font = lae_font(19)
    vaike_font = lae_font(14)
    nupp_font = lae_font(26)
    kell = pygame.time.Clock()

    # Kontrollime graafikat ainult menüü avamisel, mitte iga kaadri ajal.
    eelvaated = {
        nimi: lae_eelvaade(MANGIJATE_KAUST / nimi)
        for nimi, _ in TEGELASED
    }

    # Vaikimisi valime esimese mängimiseks valmis tegelase.
    valitud = next(
        (nimi for nimi, _ in TEGELASED if eelvaated[nimi] is not None),
        None
    )

    kaardid = [
        pygame.Rect(133 + i * 138, 240, 120, 160)
        for i in range(len(TEGELASED))
    ]
    nupp = pygame.Rect(279, 445, 242, 55)

    def hiire_asukoht(pos):
        # Teisendame hiire koordinaadid menüü sisemisse resolutsiooni,
        # et klikkimine töötaks ka siis, kui akna suurus erineb sellest.
        return (
            int(pos[0] * MENUU_LAIUS / ekraan.get_width()),
            int(pos[1] * MENUU_KORGUS / ekraan.get_height())
        )

    while True:
        kell.tick(FPS)
        hiir = hiire_asukoht(pygame.mouse.get_pos())

        # --- Sündmuste käsitlemine ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and valitud:
                    return valitud

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                klikk = hiire_asukoht(event.pos)

                for (nimi, _), kaart in zip(TEGELASED, kaardid):
                    if kaart.collidepoint(klikk) and eelvaated[nimi] is not None:
                        valitud = nimi
                        break

                if nupp.collidepoint(klikk) and valitud:
                    return valitud

        # --- Menüü joonistamine ---
        pind.blit(taust, (0, 0))

        # Veidi nihutatud tume pealkiri tekitab tekstile varju.
        tekst(pind, suur_font, "BAKAMÄNG", 402, 72, (12, 16, 23))
        tekst(pind, suur_font, "BAKAMÄNG", 400, 69)
        tekst(pind, keskmine_font, "Informaatikatudengi ellujäämismäng", 400, 121)
        tekst(pind, vaike_font,
              "Kogu ainepunkte, väldi takistusi ja hoia motivatsiooni.",
              400, 153, HALL)
        tekst(pind, vaike_font, "6 semestrit. 180 EAP-d. Üks diplom.",
              400, 176, HALL)
        tekst(pind, keskmine_font, "VALI OMA TEGELANE", 400, 219)

        for (nimi, silt), kaart in zip(TEGELASED, kaardid):
            joonista_tegelase_kaart(
                pind, vaike_font, kaart, silt,
                eelvaated[nimi], nimi == valitud, hiir
            )

        # Mängi-nupp on aktiivne ainult valmis tegelase valimisel.
        if valitud is None:
            nupu_varv = (78, 86, 98)
            nupu_aar = (100, 110, 125)
            juhis = "Ühtegi valmis tegelast ei leitud."
        else:
            nupu_varv = (174, 209, 250) if nupp.collidepoint(hiir) else SININE
            nupu_aar = (188, 216, 249)
            juhis = "Liikumine: WASD / nooleklahvid"

        paneel(pind, nupp, nupu_varv, nupu_aar)
        tekst(pind, nupp_font, "MÄNGI", nupp.centerx, nupp.centery, (20, 35, 53))
        tekst(pind, vaike_font, juhis, 400, 528, HALL)
        tekst(pind, vaike_font, "Loonud Merilin-Grete Kakko ja Karm Korb",
              400, 573, HALL)

        # Skaleerime valmis menüü ainult siis, kui akna mõõtmed erinevad.
        if ekraan.get_size() == pind.get_size():
            ekraan.blit(pind, (0, 0))
        else:
            ekraan.blit(pygame.transform.scale(pind, ekraan.get_size()), (0, 0))

        pygame.display.flip()
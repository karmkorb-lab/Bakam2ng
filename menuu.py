"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: menuu.py

Kirjeldus: Avavaade ja tegelase valimine."""

from pathlib import Path
import pygame

JUUR = Path(__file__).resolve().parent
TEGELASED = (
    ("poiss_1", "Poiss 1"),
    ("poiss_2", "Poiss 2"),
    ("tudruk_1", "Tüdruk 1"),
    ("tudruk_2", "Tüdruk 2"),
)
LAIUS, KORGUS = 800, 600
VALGE = (243, 241, 232)
SININE = (139, 186, 240)
HALL = (168, 178, 191)


def lae_font(suurus):
    fail = JUUR / "assets" / "fonts" / "PixelifySans-Regular.ttf"
    if fail.is_file():
        return pygame.font.Font(str(fail), suurus)
    return pygame.font.SysFont("monospace", suurus)


def tekst(pind, font, sisu, x, y, varv=VALGE):
    pilt = font.render(sisu, True, varv)
    pind.blit(pilt, pilt.get_rect(center=(x, y)))


def paneel(pind, r, taust, aar):
    # Lõigatud nurgad sobivad pixel art HUD-iga.
    x, y, w, h = r
    k = 6
    punktid = [(x+k,y), (x+w-k,y), (x+w,y+k),
               (x+w,y+h-k), (x+w-k,y+h), (x+k,y+h),
               (x,y+h-k), (x,y+k)]
    pygame.draw.polygon(pind, taust, punktid)
    pygame.draw.polygon(pind, aar, punktid, 2)


def lae_eelvaade(kaust):
    # Kui idle puudub, kasutame esimest jooksukaadrit.
    fail = kaust / "idle.png"
    if not fail.is_file():
        fail = kaust / "run_01.png"
    pilt = pygame.image.load(str(fail)).convert_alpha()
    ala = pilt.get_bounding_rect(min_alpha=100)
    if not ala.width or not ala.height:
        return None
    pilt = pilt.subsurface(ala)
    suhe = min(90 / pilt.get_width(), 100 / pilt.get_height())
    return pygame.transform.scale(pilt, (
        max(1, round(pilt.get_width() * suhe)),
        max(1, round(pilt.get_height() * suhe)),
    ))


def avamenuu(ekraan, taust):
    """Tagastab valitud tegelase kaustanime või None, kui mäng suletakse."""
    pind = pygame.Surface((LAIUS, KORGUS))
    taust = pygame.transform.scale(taust, (LAIUS, KORGUS))
    kate = pygame.Surface((LAIUS, KORGUS), pygame.SRCALPHA)
    kate.fill((12, 16, 23, 178))
    taust.blit(kate, (0, 0))

    suur = lae_font(48)
    keskmine = lae_font(19)
    vaike = lae_font(14)
    nupp_font = lae_font(26)
    kell = pygame.time.Clock()

    valmis = {}
    eelvaated = {}
    for nimi, _ in TEGELASED:
        kaust = JUUR / "assets" / "mangijad" / nimi
        valmis[nimi] = all(
            (kaust / f"run_{i:02d}.png").is_file()
            for i in range(1, 6)
        )
        if valmis[nimi]:
            eelvaated[nimi] = lae_eelvaade(kaust)

    valitud = next((nimi for nimi, _ in TEGELASED if valmis[nimi]), None)
    kaardid = [pygame.Rect(133 + i * 138, 240, 120, 160) for i in range(4)]
    nupp = pygame.Rect(279, 445, 242, 55)

    def hiire_asukoht(pos):
        return (int(pos[0] * LAIUS / ekraan.get_width()),
                int(pos[1] * KORGUS / ekraan.get_height()))

    while True:
        kell.tick(60)
        hiir = hiire_asukoht(pygame.mouse.get_pos())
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
                    if kaart.collidepoint(klikk) and valmis[nimi]:
                        valitud = nimi
                if nupp.collidepoint(klikk) and valitud:
                    return valitud

        pind.blit(taust, (0, 0))
        tekst(pind, suur, "BAKAMÄNG", 402, 72, (12, 16, 23))
        tekst(pind, suur, "BAKAMÄNG", 400, 69)
        tekst(pind, keskmine, "Informaatikatudengi ellujäämismäng", 400, 121)
        tekst(pind, vaike, "Kogu ainepunkte, väldi takistusi ja hoia motivatsiooni.", 400, 153, HALL)
        tekst(pind, vaike, "6 semestrit. 180 EAP-d. Üks diplom.", 400, 176, HALL)
        tekst(pind, keskmine, "VALI OMA TEGELANE", 400, 219)

        for (nimi, silt), kaart in zip(TEGELASED, kaardid):
            aktiivne = nimi == valitud
            on_valmis = valmis[nimi]
            hover = on_valmis and kaart.collidepoint(hiir)
            aar = SININE if aktiivne else ((119, 147, 177) if hover else (79, 88, 100))
            taustavarv = (36, 50, 64) if aktiivne else (29, 34, 43)
            paneel(pind, kaart, taustavarv, aar)
            pilt = eelvaated.get(nimi)
            if pilt is not None:
                pind.blit(pilt, pilt.get_rect(center=(kaart.centerx, kaart.y + 62)))
            else:
                # Ajutine siluett, kuni karakteri pildid valmivad.
                x, y = kaart.centerx, kaart.y + 14
                varv = (69, 77, 89)
                pygame.draw.rect(pind, varv, (x-14, y, 28, 27), border_radius=5)
                pygame.draw.rect(pind, varv, (x-18, y+30, 36, 36), border_radius=3)
                pygame.draw.rect(pind, varv, (x-26, y+32, 7, 36))
                pygame.draw.rect(pind, varv, (x+19, y+32, 7, 36))
                pygame.draw.rect(pind, varv, (x-15, y+65, 13, 30))
                pygame.draw.rect(pind, varv, (x+2, y+65, 13, 30))
            tekst(pind, vaike, silt, kaart.centerx, kaart.y + 122)
            olek = "VALITUD" if aktiivne else ("VALI" if on_valmis else "TULEKUL")
            tekst(pind, vaike, olek, kaart.centerx, kaart.y + 143, SININE if aktiivne else HALL)

        nupu_varv = ((174, 209, 250) if nupp.collidepoint(hiir) else SININE) if valitud else (78, 86, 98)
        paneel(pind, nupp, nupu_varv, (188, 216, 249) if valitud else (100, 110, 125))
        tekst(pind, nupp_font, "MÄNGI", nupp.centerx, nupp.centery, (20, 35, 53))
        juhis = "Liikumine: WASD / nooleklahvid" if valitud else "Ühtegi valmis tegelast ei leitud."
        tekst(pind, vaike, juhis, 400, 528, HALL)
        tekst(pind, vaike, "Loonud Merilin-Grete Kakko ja Karm Korb", 400, 573, HALL)

        if ekraan.get_size() == pind.get_size():
            ekraan.blit(pind, (0, 0))
        else:
            ekraan.blit(pygame.transform.scale(pind, ekraan.get_size()), (0, 0))
        pygame.display.flip()

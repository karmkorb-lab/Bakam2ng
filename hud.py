"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: hud.py

Kirjeldus: Kuvab mängija EAP-d, motivatsiooni, semestri edenemist
ja ajutisi kokkupõrketeateid.
"""

from pathlib import Path

import pygame


# Kasutajaliidese värvid
SININE = (101, 156, 233)
ROHELINE = (125, 206, 142)
KOLLANE = (233, 182, 90)
PUNANE = (235, 98, 98)
VALGE = (243, 245, 247)
HALL = (181, 189, 200)

# HUD-i mõõtmed peavad vastama efektid.py mõõtmetele (pikslites).
HUD_SERV = 20
HUD_VAHE = 30
HUD_Y = 20
HUD_KESKOSA_LAIUS = 160
HUD_PANEELI_KORGUS = 64

# Kokkupõrketeate animatsiooni parameetrid
TEATE_KESTUS_MS = 1000
TEATE_HAJUMISE_KESTUS_MS = 250
TEATE_ALGNE_Y = 108
TEATE_NIHE = 12


class HUD:
    """Kuvab mängu statistikat, muutmata selle väärtusi."""

    def __init__(self):
        fondi_tee = (
            Path(__file__).resolve().parent
            / "assets" / "fonts" / "PixelifySans-Regular.ttf"
        )

        # Kui kohandatud font puudub, kasutame süsteemifonti.
        if fondi_tee.is_file():
            try:
                self.font = pygame.font.Font(str(fondi_tee), 20)
                self.vaike_font = pygame.font.Font(str(fondi_tee), 15)
                return
            except (pygame.error, OSError) as viga:
                print(f"Fonti ei õnnestunud laadida: {fondi_tee}. {viga}")

        self.font = pygame.font.SysFont("monospace", 18, bold=True)
        self.vaike_font = pygame.font.SysFont("monospace", 14)

    def _paneel(self, ekraan, x, y, laius, korgus):
        """Joonistab varju ja lõigatud nurkadega HUD-i paneeli."""
        pind = pygame.Surface((laius + 5, korgus + 5), pygame.SRCALPHA)

        # Kaheksa punkti moodustavad lõigatud nurkadega paneeli.
        punktid = [
            (5, 0), (laius - 6, 0), (laius - 1, 5),
            (laius - 1, korgus - 6),
            (laius - 6, korgus - 1), (5, korgus - 1),
            (0, korgus - 6), (0, 5)
        ]

        # Nihutatud koopia loob paneeli alla varju.
        varju_punktid = [(px + 3, py + 4) for px, py in punktid]
        pygame.draw.polygon(pind, (0, 0, 0, 65), varju_punktid)
        pygame.draw.polygon(pind, (28, 34, 44, 230), punktid)
        pygame.draw.polygon(pind, (98, 107, 120, 255), punktid, 2)

        ekraan.blit(pind, (x, y))

    def _riba(self, ekraan, x, y, laius, nimi, tekst, suhe, varv,
              segmente=15):
        """Joonistab segmentideks jagatud statistikariba."""
        self._paneel(ekraan, x, y, laius, HUD_PANEELI_KORGUS)

        silt = self.font.render(nimi, True, varv)
        vaartus = self.font.render(tekst, True, VALGE)
        ekraan.blit(silt, (x + 12, y + 7))
        ekraan.blit(vaartus, vaartus.get_rect(
            topright=(x + laius - 12, y + 7)
        ))

        riba = pygame.Rect(x + 12, y + 34, laius - 24, 18)
        pygame.draw.rect(ekraan, (16, 20, 26), riba)
        pygame.draw.rect(ekraan, (86, 97, 112), riba, 1)

        # Piirame täituvuse vahemikku 0–1, et riba ei saaks üle täituda.
        suhe = max(0, min(1, suhe))
        sisemine = riba.inflate(-4, -4)
        hele_varv = tuple(min(255, kanal + 35) for kanal in varv)

        for i in range(segmente):
            # Arvutame iga segmendi piirid eraldi, et ümardamisvead ei kuhjuks.
            algus = sisemine.x + round(i * sisemine.width / segmente)
            lopp = sisemine.x + round((i + 1) * sisemine.width / segmente)

            segment = pygame.Rect(
                algus, sisemine.y,
                max(1, lopp - algus - 2), sisemine.height
            )
            pygame.draw.rect(ekraan, (48, 57, 70), segment)

            # Segment võib olla tühi, osaliselt täidetud või täielikult täis.
            segmendi_suhe = max(0, min(1, suhe * segmente - i))
            taidetud_laius = round(segment.width * segmendi_suhe)

            if taidetud_laius > 0:
                pygame.draw.rect(ekraan, varv, (
                    segment.x, segment.y, taidetud_laius, segment.height
                ))
                pygame.draw.rect(ekraan, hele_varv, (
                    segment.x, segment.y, taidetud_laius, 2
                ))

    def _semester(self, ekraan, x, y, laius, semester, kokku):
        """Kuvab praeguse semestri ja semestrite edenemise."""
        self._paneel(ekraan, x, y, laius, HUD_PANEELI_KORGUS)
        kesk = x + laius // 2

        silt = self.vaike_font.render("SEMESTER", True, HALL)
        arv = self.font.render(f"{semester} / {kokku}", True, VALGE)
        ekraan.blit(silt, silt.get_rect(midtop=(kesk, y + 5)))
        ekraan.blit(arv, arv.get_rect(midtop=(kesk, y + 21)))

        # Läbitud semestrid on kollased, aktiivne valge ja tulevased hallid.
        for i in range(kokku):
            algus = x + 14 + round(i * (laius - 28) / kokku)
            lopp = x + 14 + round((i + 1) * (laius - 28) / kokku)

            if i + 1 < semester:
                varv = KOLLANE
            elif i + 1 == semester:
                varv = VALGE
            else:
                varv = (65, 73, 84)

            pygame.draw.rect(ekraan, varv, (
                algus, y + 49, max(1, lopp - algus - 4), 5
            ))

    def joonista(self, ekraan, eap, motivatsioon, semester=1,
                 max_eap=30, max_motivatsioon=100, semestreid=6):
        """Joonistab EAP-, semestri- ja motivatsioonipaneelid."""
        ekraani_laius = ekraan.get_width()

        # Keskmine paneel on fikseeritud laiusega, ülejäänud ruum
        # jagatakse võrdselt EAP- ja motivatsioonipaneeli vahel.
        kylgmine_laius = (
            ekraani_laius - 2 * HUD_SERV - 2 * HUD_VAHE
            - HUD_KESKOSA_LAIUS
        ) // 2

        # Motivatsiooni värv näitab, kui lähedal on mängija kaotusele.
        suhe = max(0, min(1, motivatsioon / max_motivatsioon))

        if suhe <= 0.25:
            varv = PUNANE
        elif suhe <= 0.5:
            varv = KOLLANE
        else:
            varv = ROHELINE

        self._riba(
            ekraan, HUD_SERV, HUD_Y, kylgmine_laius, "EAP",
            f"{eap} / {max_eap}", eap / max_eap, SININE
        )

        self._semester(
            ekraan, (ekraani_laius - HUD_KESKOSA_LAIUS) // 2,
            HUD_Y, HUD_KESKOSA_LAIUS, semester, semestreid
        )

        self._riba(
            ekraan, ekraani_laius - HUD_SERV - kylgmine_laius,
            HUD_Y, kylgmine_laius, "MOTIVATSIOON",
            f"{round(suhe * 100)}%", suhe, varv
        )

    def joonista_teade(self, ekraan, teade, varv, alles_ms):
        """Kuvab ülespoole liikuva ja järk-järgult hajuva teate."""
        if not teade or alles_ms <= 0:
            return

        # Viimase 250 millisekundi jooksul muutub teade läbipaistvaks.
        alpha = min(255, round(255 * alles_ms / TEATE_HAJUMISE_KESTUS_MS))

        pilt = self.font.render(teade, True, varv)
        vari = self.font.render(teade, True, (15, 19, 25))
        pilt.set_alpha(alpha)
        vari.set_alpha(alpha)

        # Teade liigub oma kuvamise jooksul 12 pikslit ülespoole.
        edenemine = 1 - min(1, alles_ms / TEATE_KESTUS_MS)
        y = TEATE_ALGNE_Y - round(TEATE_NIHE * edenemine)

        asukoht = pilt.get_rect(midtop=(ekraan.get_width() // 2, y))

        ekraan.blit(vari, asukoht.move(2, 2))
        ekraan.blit(pilt, asukoht)
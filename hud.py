"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: hud.py

Kirjeldus: Mängusisene floating HUD.
"""

from pathlib import Path
import pygame

SININE = (101, 156, 233)
ROHELINE = (125, 206, 142)
KOLLANE = (233, 182, 90)
PUNANE = (235, 98, 98)
VALGE = (243, 245, 247)
HALL = (181, 189, 200)


class HUD:
    def __init__(self):
        fonti_tee = (Path(__file__).resolve().parent / "assets"
                     / "fonts" / "PixelifySans-Regular.ttf")
        if fonti_tee.is_file():
            self.font = pygame.font.Font(str(fonti_tee), 20)
            self.vaike_font = pygame.font.Font(str(fonti_tee), 15)
        else:
            self.font = pygame.font.SysFont("monospace", 18, bold=True)
            self.vaike_font = pygame.font.SysFont("monospace", 14)

    def _paneel(self, ekraan, x, y, laius, korgus):
        pind = pygame.Surface((laius + 5, korgus + 5), pygame.SRCALPHA)
        punktid = [(5, 0), (laius-6, 0), (laius-1, 5),
                   (laius-1, korgus-6), (laius-6, korgus-1),
                   (5, korgus-1), (0, korgus-6), (0, 5)]
        pygame.draw.polygon(pind, (0, 0, 0, 65),
                            [(px+3, py+4) for px, py in punktid])
        pygame.draw.polygon(pind, (28, 34, 44, 230), punktid)
        pygame.draw.polygon(pind, (98, 107, 120, 255), punktid, 2)
        ekraan.blit(pind, (x, y))

    def _riba(self, ekraan, x, y, laius, nimi, tekst, suhe, varv,
              segmente=15):
        self._paneel(ekraan, x, y, laius, 64)
        silt = self.font.render(nimi, True, varv)
        vaartus = self.font.render(tekst, True, VALGE)
        ekraan.blit(silt, (x+12, y+7))
        ekraan.blit(vaartus, vaartus.get_rect(topright=(x+laius-12, y+7)))

        riba = pygame.Rect(x+12, y+34, laius-24, 18)
        pygame.draw.rect(ekraan, (16, 20, 26), riba)
        pygame.draw.rect(ekraan, (86, 97, 112), riba, 1)
        suhe = max(0, min(1, suhe))
        sisemine = riba.inflate(-4, -4)
        for i in range(segmente):
            algus = sisemine.x + round(i*sisemine.width/segmente)
            lopp = sisemine.x + round((i+1)*sisemine.width/segmente)
            segment = pygame.Rect(algus, sisemine.y,
                                  max(1, lopp-algus-2), sisemine.height)
            pygame.draw.rect(ekraan, (48, 57, 70), segment)
            tais = round(segment.width * max(0, min(1, suhe*segmente-i)))
            if tais > 0:
                pygame.draw.rect(ekraan, varv,
                                 (segment.x, segment.y, tais, segment.height))
                hele = tuple(min(255, v+35) for v in varv)
                pygame.draw.rect(ekraan, hele,
                                 (segment.x, segment.y, tais, 2))

    def _semester(self, ekraan, x, y, laius, semester, kokku):
        self._paneel(ekraan, x, y, laius, 64)
        kesk = x + laius//2
        silt = self.vaike_font.render("SEMESTER", True, HALL)
        arv = self.font.render(f"{semester} / {kokku}", True, VALGE)
        ekraan.blit(silt, silt.get_rect(midtop=(kesk, y+5)))
        ekraan.blit(arv, arv.get_rect(midtop=(kesk, y+21)))
        for i in range(kokku):
            algus = x+14+round(i*(laius-28)/kokku)
            lopp = x+14+round((i+1)*(laius-28)/kokku)
            varv = KOLLANE if i+1 < semester else VALGE if i+1 == semester else (65, 73, 84)
            pygame.draw.rect(ekraan, varv, (algus, y+49, max(1, lopp-algus-4), 5))

    def joonista(self, ekraan, eap, motivatsioon, semester=1,
                 max_eap=30, max_motivatsioon=100, semestreid=6):
        laius = ekraan.get_width()
        serv, vahe, y = 20, 30, 20
        keskmine = 160
        kylgmine = (laius-2*serv-2*vahe-keskmine)//2
        suhe = max(0, min(1, motivatsioon/max_motivatsioon))
        varv = PUNANE if suhe <= .25 else KOLLANE if suhe <= .5 else ROHELINE
        self._riba(ekraan, serv, y, kylgmine, "EAP",
                   f"{eap} / {max_eap}", eap/max_eap, SININE)
        self._semester(ekraan, (laius-keskmine)//2, y,
                       keskmine, semester, semestreid)
        self._riba(ekraan, laius-serv-kylgmine, y, kylgmine,
                   "MOTIVATSIOON", f"{round(suhe*100)}%", suhe, varv)

    def joonista_teade(self, ekraan, teade, varv, alles_ms):
        if not teade or alles_ms <= 0:
            return
        alpha = min(255, round(255 * alles_ms / 250))
        pilt = self.font.render(teade, True, varv)
        vari = self.font.render(teade, True, (15, 19, 25))
        pilt.set_alpha(alpha)
        vari.set_alpha(alpha)
        y = 108 - round(12 * (1-min(1, alles_ms/1000)))
        asukoht = pilt.get_rect(midtop=(ekraan.get_width()//2, y))
        ekraan.blit(vari, asukoht.move(2, 2))
        ekraan.blit(pilt, asukoht)
"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: efektid.py

Kirjeldus: Esemete animatsioonid ja visuaalne tagasiside.
"""

import math
import random
from copy import copy
import pygame

SININE = (101, 156, 233)
ROHELINE = (125, 206, 142)
PUNANE = (235, 98, 98)
KULDNE = (245, 204, 100)
HUD_HELENDUSE_KESTUS = 0.85
VARVID = {"eap": SININE, "booster": ROHELINE,
          "takistus": PUNANE, "megabooster": KULDNE}


class Efektid:
    def __init__(self):
        # Eraldi juhuarvugeneraator: efektid ei mõjuta esemete ilmumist.
        self.rng = random.Random()
        self.algseadista()

    def algseadista(self):
        self.osakesed = []
        self.aeg = 0.0
        self.tabamus = 0.0
        self.eap_helendus = 0.0
        self.moti_helendus = 0.0
        self.moti_varv = ROHELINE

    def uuenda(self, dt):
        self.aeg += dt
        self.tabamus = max(0, self.tabamus - dt)
        self.eap_helendus = max(0, self.eap_helendus - dt)
        self.moti_helendus = max(0, self.moti_helendus - dt)
        for p in self.osakesed:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 90 * dt
            p[4] -= dt
        self.osakesed = [p for p in self.osakesed if p[4] > 0]

    def joonista_ese(self, ekraan, ese):
        """Kasutab eseme senist joonistamist, muutmata tegelikku rect-i."""
        # EAP-esemed ja takistused kukuvad ilma lisaanimatsioonita.
        if ese.tyyp != "megabooster":
            ese.joonista(ekraan)
            return

        w, h = ese.rect.size
        # Joonistame koopia ajutisele läbipaistvale pinnale.
        # Varu mahutab ka esemest veidi välja ulatuva graafika.
        varu = max(w, h, 16)
        pind = pygame.Surface((w + 2 * varu, h + 2 * varu), pygame.SRCALPHA)
        koopia = copy(ese)
        koopia.rect = ese.rect.copy()
        koopia.rect.topleft = (varu, varu)
        if hasattr(koopia, "y"):
            koopia.y = float(varu)
        koopia.joonista(pind)
        ala = pind.get_bounding_rect()
        if not ala.width or not ala.height:
            return
        pilt = pind.subsurface(ala)
        nihe = pygame.Vector2(ala.center) - pygame.Vector2(koopia.rect.center)
        t = self.aeg + ese.rect.centerx * 0.013
        suurus = 1.0
        if ese.tyyp == "megabooster":
            suurus = 1 + 0.035 * math.sin(t * 5)
        if suurus != 1:
            pilt = pygame.transform.scale(pilt, (max(1, round(ala.width*suurus)),
                                                  max(1, round(ala.height*suurus))))
        kesk = pygame.Vector2(ese.rect.center) + nihe
        ekraan.blit(pilt, pilt.get_rect(center=(round(kesk.x), round(kesk.y))))
        if ese.tyyp == "megabooster":
            self._sarad(ekraan, ese.rect, t)

    def _sarad(self, ekraan, rect, t):
        for i in range(3):
            a = i * 2 * math.pi / 3 + t * 1.8
            x = rect.centerx + math.cos(a) * (rect.width / 2 + 5)
            y = rect.centery + math.sin(a) * (rect.height / 2 + 5)
            s = 2 + round(2 * (1 + math.sin(t * 7 + i)) / 2)
            x, y = round(x), round(y)
            pygame.draw.line(ekraan, KULDNE, (x-s, y), (x+s, y), 2)
            pygame.draw.line(ekraan, KULDNE, (x, y-s), (x, y+s), 2)

    def kokkuporge(self, ese):
        varv = VARVID.get(ese.tyyp, (240, 240, 240))
        arv = 24 if ese.tyyp == "megabooster" else 12
        x, y = ese.rect.center
        for _ in range(arv):
            a = self.rng.uniform(0, 2 * math.pi)
            v = self.rng.uniform(45, 135)
            kestus = self.rng.uniform(0.30, 0.50)
            self.osakesed.append([float(x), float(y), math.cos(a)*v,
                                  math.sin(a)*v, kestus, kestus,
                                  self.rng.randint(2, 5), varv])
        if ese.tyyp == "takistus":
            self.tabamus = 0.22

    def statistika_muutus(self, vana_eap, eap, vana_moti, motivatsioon):
        if eap != vana_eap:
            self.eap_helendus = HUD_HELENDUSE_KESTUS
        if motivatsioon != vana_moti:
            self.moti_helendus = HUD_HELENDUSE_KESTUS
            self.moti_varv = ROHELINE if motivatsioon > vana_moti else PUNANE

    def joonista_osakesed(self, ekraan):
        if not self.osakesed:
            return
        pind = pygame.Surface(ekraan.get_size(), pygame.SRCALPHA)
        for x, y, vx, vy, alles, kestus, suurus, varv in self.osakesed:
            alpha = round(255 * max(0, min(1, alles / kestus)))
            pygame.draw.rect(pind, (*varv, alpha),
                             (round(x), round(y), suurus, suurus))
        ekraan.blit(pind, (0, 0))

    def _helenda(self, ekraan, x, laius, varv, tugevus):
        if tugevus <= 0 or laius < 12:
            return
        h = 64
        pind = pygame.Surface((laius, h), pygame.SRCALPHA)
        punktid = [(5, 0), (laius-6, 0), (laius-1, 5),
                   (laius-1, h-6), (laius-6, h-1),
                   (5, h-1), (0, h-6), (0, 5)]
        alpha = round(220 * min(1, tugevus))
        pygame.draw.polygon(pind, (*varv, alpha), punktid, 3)
        ekraan.blit(pind, (x, 20))

    def joonista_hud(self, ekraan, motivatsioon, max_motivatsioon=100):
        # Sama geomeetria kui praeguses hud.py failis.
        w = ekraan.get_width()
        laius = (w - 2*20 - 2*30 - 160) // 2
        self._helenda(ekraan, 20, laius, SININE, self.eap_helendus / (HUD_HELENDUSE_KESTUS - 0.25))
        x = w - 20 - laius
        if self.moti_helendus > 0:
            self._helenda(ekraan, x, laius, self.moti_varv,
                          self.moti_helendus / (HUD_HELENDUSE_KESTUS - 0.25))
        elif 0 < motivatsioon <= max_motivatsioon * 0.25:
            tugevus = 0.18 + 0.22 * (1 + math.sin(self.aeg * 5)) / 2
            self._helenda(ekraan, x, laius, PUNANE, tugevus)

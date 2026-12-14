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
from seaded import (
    HUD_SERV, HUD_VAHE, HUD_Y, HUD_KESKOSA_LAIUS, HUD_PANEELI_KORGUS,
    HUD_SININE, HUD_ROHELINE, HUD_PUNANE, TABAMUSE_KESTUS,
    MAX_MOTIVATSIOON, MADALA_MOTIVATSIOONI_PIIR
)


# Efektide värvid
KULDNE = (245, 204, 100)

VARVID = {
    "eap": HUD_SININE,
    "booster": HUD_ROHELINE,
    "takistus": HUD_PUNANE,
    "megabooster": KULDNE
}

# Efektide kestused sekundites ja osakeste kiirendus (px/s²)
HUD_HELENDUSE_KESTUS = 0.85
HUD_HELENDUSE_HAJUMISE_KESTUS = 0.60
OSAKESTE_GRAVITATSIOON = 90


class Efektid:
    """Haldab mängu animatsioone ja visuaalset tagasisidet."""

    def __init__(self):
        # Eraldi juhuarvugeneraator: efektid ei mõjuta esemete ilmumist.
        self.juhuarvugeneraator = random.Random()
        self.algseadista()

    def algseadista(self):
        """Nullib kõik efektid uue mängukorra alustamiseks."""
        self.osakesed = []
        self.aeg = 0.0
        self.tabamus = 0.0
        self.eap_helendus = 0.0
        self.motivatsiooni_helendus = 0.0
        self.motivatsiooni_varv = HUD_ROHELINE

    def uuenda(self, dt):
        """Uuendab efektide taimereid ja osakeste asukohti."""
        self.aeg += dt
        self.tabamus = max(0, self.tabamus - dt)
        self.eap_helendus = max(0, self.eap_helendus - dt)
        self.motivatsiooni_helendus = max(
            0, self.motivatsiooni_helendus - dt
        )

        for osake in self.osakesed:
            osake["x"] += osake["kiirus_x"] * dt
            osake["y"] += osake["kiirus_y"] * dt

            # Imiteerime gravitatsiooni, suurendades kiirust allapoole.
            osake["kiirus_y"] += OSAKESTE_GRAVITATSIOON * dt
            osake["alles"] -= dt

        # Eemaldame osakesed, mille eluiga on lõppenud.
        self.osakesed = [
            osake for osake in self.osakesed
            if osake["alles"] > 0
        ]

    def joonista_ese(self, ekraan, ese):
        """Joonistab eseme, muutmata selle tegelikku kokkupõrkeala."""

        # Ainult megaboosteril on täiendav animatsioon.
        if ese.tyyp != "megabooster":
            ese.joonista(ekraan)
            return

        laius, korgus = ese.rect.size

        # Ajutine läbipaistev pind mahutab ka esemest välja ulatuva graafika.
        varu = max(laius, korgus, 16)
        pind = pygame.Surface(
            (laius + 2 * varu, korgus + 2 * varu),
            pygame.SRCALPHA
        )

        # Muudame ainult koopia asukohta, et kokkupõrkeala ei muutuks.
        koopia = copy(ese)
        koopia.rect = ese.rect.copy()
        koopia.rect.topleft = (varu, varu)
        koopia.joonista(pind)

        # Eemaldame ajutise pildi üleliigsed läbipaistvad servad.
        ala = pind.get_bounding_rect()
        if not ala.width or not ala.height:
            return

        pilt = pind.subsurface(ala)

        # Säilitame graafika algse nihke kokkupõrkeala keskpunkti suhtes.
        nihe = (
            pygame.Vector2(ala.center)
            - pygame.Vector2(koopia.rect.center)
        )

        # Eseme x-koordinaat annab animatsioonile erineva algfaasi.
        animatsiooni_aeg = self.aeg + ese.rect.centerx * 0.013

        # Siinusfunktsioon muudab eseme suurust sujuvalt kuni ±3,5%.
        suurus = 1 + 0.035 * math.sin(animatsiooni_aeg * 5)

        if suurus != 1:
            pilt = pygame.transform.scale(pilt, (
                max(1, round(ala.width * suurus)),
                max(1, round(ala.height * suurus))
            ))

        kesk = pygame.Vector2(ese.rect.center) + nihe
        asukoht = pilt.get_rect(center=(round(kesk.x), round(kesk.y)))
        ekraan.blit(pilt, asukoht)

        self._sarad(ekraan, ese.rect, animatsiooni_aeg)

    def _sarad(self, ekraan, rect, aeg):
        """Joonistab megaboosteri ümber kolm liikuvat sädet."""

        for i in range(3):
            # Jaotame sädemed võrdsete vahedega ümber eseme.
            nurk = i * 2 * math.pi / 3 + aeg * 1.8
            x = rect.centerx + math.cos(nurk) * (rect.width / 2 + 5)
            y = rect.centery + math.sin(nurk) * (rect.height / 2 + 5)

            # Muudame sädemete suurust sujuvalt 2–4 pikslini.
            suurus = 2 + round(1 + math.sin(aeg * 7 + i))
            x, y = round(x), round(y)

            pygame.draw.line(
                ekraan, KULDNE, (x - suurus, y), (x + suurus, y), 2
            )
            pygame.draw.line(
                ekraan, KULDNE, (x, y - suurus), (x, y + suurus), 2
            )

    def kokkuporge(self, ese):
        """Loob kokkupõrke asukohta värvilised osakesed."""
        varv = VARVID.get(ese.tyyp, (240, 240, 240))
        osakeste_arv = 24 if ese.tyyp == "megabooster" else 12
        x, y = ese.rect.center

        for _ in range(osakeste_arv):
            nurk = self.juhuarvugeneraator.uniform(0, 2 * math.pi)
            kiirus = self.juhuarvugeneraator.uniform(45, 135)
            kestus = self.juhuarvugeneraator.uniform(0.30, 0.50)

            # Jagame juhusliku liikumissuuna x- ja y-telje kiirusteks.
            self.osakesed.append({
                "x": float(x),
                "y": float(y),
                "kiirus_x": math.cos(nurk) * kiirus,
                "kiirus_y": math.sin(nurk) * kiirus,
                "alles": kestus,
                "kestus": kestus,
                "suurus": self.juhuarvugeneraator.randint(2, 5),
                "varv": varv
            })

        # Takistusega kokkupõrge aktiveerib mängija punase vilgatuse.
        if ese.tyyp == "takistus":
            self.tabamus = TABAMUSE_KESTUS

    def statistika_muutus(self, vana_eap, eap, vana_moti, motivatsioon):
        """Aktiveerib HUD-i helenduse, kui statistika muutub."""

        if eap != vana_eap:
            self.eap_helendus = HUD_HELENDUSE_KESTUS

        if motivatsioon != vana_moti:
            self.motivatsiooni_helendus = HUD_HELENDUSE_KESTUS
            self.motivatsiooni_varv = (
                HUD_ROHELINE if motivatsioon > vana_moti else HUD_PUNANE
            )

    def joonista_osakesed(self, ekraan):
        """Joonistab järk-järgult hajuvad osakesed."""

        if not self.osakesed:
            return

        pind = pygame.Surface(ekraan.get_size(), pygame.SRCALPHA)

        for osake in self.osakesed:
            # Läbipaistmatus väheneb proportsionaalselt allesjäänud elueaga.
            suhe = osake["alles"] / osake["kestus"]
            alpha = round(255 * max(0, min(1, suhe)))

            pygame.draw.rect(
                pind,
                (*osake["varv"], alpha),
                (
                    round(osake["x"]), round(osake["y"]),
                    osake["suurus"], osake["suurus"]
                )
            )

        ekraan.blit(pind, (0, 0))

    def _helenda(self, ekraan, x, laius, varv, tugevus):
        """Joonistab HUD-i paneeli ümber helendava äärise."""

        if tugevus <= 0 or laius < 12:
            return

        korgus = HUD_PANEELI_KORGUS
        pind = pygame.Surface((laius, korgus), pygame.SRCALPHA)

        # Järgime HUD-i lõigatud nurkadega paneeli kuju.
        punktid = [
            (5, 0), (laius - 6, 0), (laius - 1, 5),
            (laius - 1, korgus - 6),
            (laius - 6, korgus - 1), (5, korgus - 1),
            (0, korgus - 6), (0, 5)
        ]

        alpha = round(220 * min(1, tugevus))
        pygame.draw.polygon(pind, (*varv, alpha), punktid, 3)
        ekraan.blit(pind, (x, HUD_Y))

    def joonista_hud(self, ekraan, motivatsioon, max_motivatsioon=MAX_MOTIVATSIOON):
        """Joonistab EAP- ja motivatsioonipaneelide helenduse."""
        ekraani_laius = ekraan.get_width()

        laius = (
            ekraani_laius - 2 * HUD_SERV - 2 * HUD_VAHE
            - HUD_KESKOSA_LAIUS
        ) // 2

        # Helendus püsib alguses täistugevusel ja hajub viimase 0,6 s jooksul.
        self._helenda(
            ekraan, HUD_SERV, laius, HUD_SININE,
            self.eap_helendus / HUD_HELENDUSE_HAJUMISE_KESTUS
        )

        x = ekraani_laius - HUD_SERV - laius

        if self.motivatsiooni_helendus > 0:
            self._helenda(
                ekraan, x, laius, self.motivatsiooni_varv,
                self.motivatsiooni_helendus / HUD_HELENDUSE_HAJUMISE_KESTUS
            )

        elif 0 < motivatsioon <= max_motivatsioon * MADALA_MOTIVATSIOONI_PIIR:
            # Madala motivatsiooni korral pulseerib punane hoiatusääris.
            tugevus = 0.18 + 0.22 * (1 + math.sin(self.aeg * 5)) / 2
            self._helenda(ekraan, x, laius, HUD_PUNANE, tugevus)
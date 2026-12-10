"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: esemed.py

Kirjeldus:
See moodul sisaldab mängus kasutatavate takistuste
ja booster'ite andmeid ning Ese klassi, mis võimaldab
esemeid luua, liigutada ja ekraanile joonistada.
"""

from pathlib import Path
import pygame
from seaded import KÕRGUS

ESEMED = {
    # EAP esemed
    "a": {
        "nimi": "Tulemus A",
        "tyyp": "eap",
        "eap": 5,
        "motivatsioon": 0,
        "värv": (70, 155, 110)
    },
    "kummipart": {
        "nimi": "Kummipart",
        "tyyp": "eap",
        "eap": 5,
        "motivatsioon": 0,
        "värv": (70, 155, 110)
    },
    "läpakas": {
        "nimi": "Töötav kood",
        "tyyp": "eap",
        "eap": 5,
        "motivatsioon": 0,
        "värv": (70, 155, 110)
    },
    # Booster esemed
    "energiajook": {
        "nimi": "Energiajook",
        "tyyp": "booster",
        "eap": 0,
        "motivatsioon": 15,
        "värv": (80, 190, 110)
    },
    "kohv": {
        "nimi": "Kohv",
        "tyyp": "booster",
        "eap": 0,
        "motivatsioon": 15,
        "värv": (80, 190, 110)
    },
    # Takistused
    "bug": {
        "nimi": "Bug sinu koodis",
        "tyyp": "takistus",
        "eap": 0,
        "motivatsioon": -15,
        "värv": (230, 60, 60)
    },
    "f": {
        "nimi": "Said F-i",
        "tyyp": "takistus",
        "eap": 0,
        "motivatsioon": -15,
        "värv": (230, 60, 60)
    },
    "kell": {
        "nimi": "Hommikune loeng",
        "tyyp": "takistus",
        "eap": 0,
        "motivatsioon": -15,
        "värv": (230, 60, 60)
    },
    # Megabooster
    "stipp": {
        "nimi": "Said stippi",
        "tyyp": "megabooster",
        "eap": 0,
        "motivatsioon": 75,
        "värv": (245, 190, 50)
    },
}


class Ese:
    """Mängus kasutatav takistus või boonusese."""

    def __init__(self, liik, x, y):
        """Loob eseme ning määrab selle omadused ja asukoha."""

        andmed = ESEMED[liik]

        self.liik = liik
        self.nimi = andmed["nimi"]
        self.tyyp = andmed["tyyp"]
        self.eap = andmed["eap"]
        self.motivatsioon = andmed["motivatsioon"]
        self.varv = andmed["värv"]

        # Määrame eseme suuruse vastavalt selle tüübile
        if self.tyyp == "takistus":
            suurus = 150
        elif self.tyyp == "megabooster":
            suurus = 95
        else:
            suurus = 120

        self.rect = pygame.Rect(x, y, suurus, suurus)
        self.y = float(y)

        # Leiame eseme pildi vastavalt selle liigile
        pildi_tee = (
            Path(__file__).resolve().parent
            / "assets"
            / "esemed"
            / f"{self.liik}.png"
        )

        if pildi_tee.exists():
            pilt = pygame.image.load(
                str(pildi_tee)
            ).convert_alpha()

            self.pilt = pygame.transform.smoothscale(
                pilt, self.rect.size
            )
        else:
            self.pilt = None


    def liiguta(self, kiirus, dt):
        """Liigutab eset allapoole vastavalt kiirusele ja ajale."""

        self.y += kiirus * dt
        self.rect.y = round(self.y)

    
    def joonista(self, ekraan):
        """Joonistab eseme pildina või värvilise ruuduna."""

        if self.pilt is not None:
            ekraan.blit(self.pilt, self.rect)
        else:
            pygame.draw.rect(
                ekraan,
                self.varv,
                self.rect
            )


    def ekraanilt_valjas(self):
        """Kontrollib, kas ese on mänguaknast väljunud."""

        return self.rect.top > KÕRGUS
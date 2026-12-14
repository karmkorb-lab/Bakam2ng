"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: esemed.py

Kirjeldus: Sisaldab esemete omadusi ja Ese klassi, mis võimaldab
esemeid luua, liigutada ja ekraanile joonistada.
"""

from pathlib import Path

import pygame
from seaded import KÕRGUS


ESEMETE_KAUST = Path(__file__).resolve().parent / "assets" / "esemed"

# Esemete omadused ja nende mõju mängija statistikale.
ESEMED = {
    # EAP-esemed
    "a": {
        "nimi": "Tulemus A",
        "tyyp": "eap",
        "eap": 5,
        "motivatsioon": 0,
        "varv": (70, 155, 110)
    },
    "kummipart": {
        "nimi": "Kummipart",
        "tyyp": "eap",
        "eap": 5,
        "motivatsioon": 0,
        "varv": (70, 155, 110)
    },
    "läpakas": {
        "nimi": "Töötav kood",
        "tyyp": "eap",
        "eap": 5,
        "motivatsioon": 0,
        "varv": (70, 155, 110)
    },

    # Boosterid
    "energiajook": {
        "nimi": "Energiajook",
        "tyyp": "booster",
        "eap": 0,
        "motivatsioon": 15,
        "varv": (80, 190, 110)
    },
    "kohv": {
        "nimi": "Kohv",
        "tyyp": "booster",
        "eap": 0,
        "motivatsioon": 15,
        "varv": (80, 190, 110)
    },

    # Takistused
    "bug": {
        "nimi": "Bug sinu koodis",
        "tyyp": "takistus",
        "eap": 0,
        "motivatsioon": -15,
        "varv": (230, 60, 60)
    },
    "f": {
        "nimi": "Said F-i",
        "tyyp": "takistus",
        "eap": 0,
        "motivatsioon": -15,
        "varv": (230, 60, 60)
    },
    "kell": {
        "nimi": "Hommikune loeng",
        "tyyp": "takistus",
        "eap": 0,
        "motivatsioon": -15,
        "varv": (230, 60, 60)
    },

    # Megabooster
    "stipp": {
        "nimi": "Said stippi",
        "tyyp": "megabooster",
        "eap": 0,
        "motivatsioon": 75,
        "varv": (245, 190, 50)
    },
}


class Ese:
    """Mängus kasutatav takistus või boonusese."""

    # Kõik sama liiki esemed kasutavad sama laaditud ja skaleeritud pilti.
    piltide_vahemalu = {}

    def __init__(self, liik, x, y):
        """Loob eseme ning määrab selle omadused ja algasukoha."""
        andmed = ESEMED[liik]

        self.liik = liik
        self.nimi = andmed["nimi"]
        self.tyyp = andmed["tyyp"]
        self.eap = andmed["eap"]
        self.motivatsioon = andmed["motivatsioon"]
        self.varv = andmed["varv"]

        # Eseme tüüp määrab selle pildi ja kokkupõrkeala suuruse.
        if self.tyyp == "takistus":
            suurus = 150
        elif self.tyyp == "megabooster":
            suurus = 95
        else:
            suurus = 120

        self.rect = pygame.Rect(x, y, suurus, suurus)

        # Rect kasutab täisarvulisi koordinaate. Hoiame täpset
        # y-koordinaati eraldi, et vältida liikumisel ümardamisvigu.
        self.y = float(y)

        # Pildi laadimine toimub ainult selle liigi esmakordsel loomisel.
        if liik not in Ese.piltide_vahemalu:
            Ese.piltide_vahemalu[liik] = self._lae_pilt()

        self.pilt = Ese.piltide_vahemalu[liik]

    def _lae_pilt(self):
        """Laadib ja skaleerib eseme pildi või tagastab None."""
        pildi_tee = ESEMETE_KAUST / f"{self.liik}.png"

        # Puuduv pilt ei takista poolelioleva mängu testimist.
        if not pildi_tee.is_file():
            return None

        try:
            pilt = pygame.image.load(str(pildi_tee))
        except (pygame.error, OSError) as viga:
            print(f"Eseme pilti ei õnnestunud laadida: {pildi_tee}. {viga}")
            return None

        pilt = pilt.convert_alpha()
        return pygame.transform.smoothscale(pilt, self.rect.size)

    def liiguta(self, kiirus, dt):
        """Liigutab eset allapoole (kiirus px/s, dt sekundites)."""
        self.y += kiirus * dt
        self.rect.y = round(self.y)

    def joonista(self, ekraan):
        """Joonistab eseme pildina või värvilise ruuduna."""
        if self.pilt is not None:
            ekraan.blit(self.pilt, self.rect)
        else:
            pygame.draw.rect(ekraan, self.varv, self.rect)

    def ekraanilt_valjas(self):
        """Kontrollib, kas ese on täielikult ekraani alaservast möödunud."""
        return self.rect.top > KÕRGUS
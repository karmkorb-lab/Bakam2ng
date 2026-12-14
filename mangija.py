"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: mangija.py

Kirjeldus: Haldab mängija liikumist, kokkupõrkeala ja animatsiooni.
"""

from pathlib import Path

import pygame
from seaded import (
    FPS, LAIUS, KÕRGUS,
    MANGIJA_LAIUS, MANGIJA_KORGUS, MANGIJA_KIIRUS
)


MANGIJATE_KAUST = Path(__file__).resolve().parent / "assets" / "mangijad"
KAADRITE_ARV = 5
KAADRI_KESTUS = 0.11  # sekundites

# Praegu on need väärtused kasutusel ka main.py ja efektid.py failides.
HUD_ALUMINE_PIIR = 96
TABAMUSE_KESTUS = 0.22  # sekundites


class Mangija:
    """Haldab mängija asukohta, juhtimist ja visuaalset olekut."""

    def __init__(self, x, y, tegelane="poiss_1"):
        self.rect = pygame.Rect(x, y, MANGIJA_LAIUS, MANGIJA_KORGUS)

        # Seadetes on kiirus veel pikslites kaadri kohta 60 FPS juures.
        # Teisendame selle piksliteks sekundis.
        self.kiirus = MANGIJA_KIIRUS * 60

        self.kaadrid = self._lae_kaadrid(tegelane)
        self.algseadista(x, y)

    def _lae_kaadrid(self, tegelane):
        """Laadib ja skaleerib tegelase jooksuanimatsiooni kaadrid."""
        kaust = MANGIJATE_KAUST / tegelane
        pildid = []

        # Pildid laaditakse ainult mängija loomisel, mitte mängutsüklis.
        for i in range(1, KAADRITE_ARV + 1):
            faili_tee = kaust / f"run_{i:02d}.png"

            try:
                pilt = pygame.image.load(str(faili_tee)).convert_alpha()
            except (pygame.error, OSError) as viga:
                raise RuntimeError(
                    f"Tegelase pilti ei õnnestunud laadida: {faili_tee}"
                ) from viga

            # Ühise lõikeala kasutamiseks peavad kaadrid olema sama mõõtu.
            if pildid and pilt.get_size() != pildid[0].get_size():
                raise ValueError(
                    f"Animatsioonikaadri mõõtmed ei klapi: {faili_tee}"
                )

            pildid.append(pilt)

        # Ühine lõikeala hoiab tegelase kaadrite vahetumisel samas asukohas.
        ala = None

        for pilt in pildid:
            kaadri_ala = pilt.get_bounding_rect(min_alpha=100)

            if kaadri_ala.width > 0 and kaadri_ala.height > 0:
                if ala is None:
                    ala = kaadri_ala
                else:
                    ala.union_ip(kaadri_ala)

        if ala is None:
            raise ValueError(
                f"Tegelase animatsioonikaadrid on tühjad: {kaust}"
            )

        # Lisame väikese varu ja piirame lõikeala pildi servadega.
        ala.inflate_ip(4, 4)
        ala = ala.clip(pildid[0].get_rect())

        # Skaleerime kaadrid kokkupõrkeala mõõtmetesse, säilitades proportsioonid.
        suhe = min(
            self.rect.width / ala.width,
            self.rect.height / ala.height
        )

        moot = (
            max(1, round(ala.width * suhe)),
            max(1, round(ala.height * suhe))
        )

        # scale() säilitab pixel art'i teravuse.
        return [
            pygame.transform.scale(pilt.subsurface(ala), moot)
            for pilt in pildid
        ]

    def kasitle_sisendit(self, dt):
        """Liigutab mängijat vastavalt vajutatud klahvidele."""
        klahvid = pygame.key.get_pressed()
        liikumine = self.kiirus * dt

        # Säilitame algse juhtimise: korraga saab liikuda ühes suunas.
        if klahvid[pygame.K_a] or klahvid[pygame.K_LEFT]:
            self.x -= liikumine
        elif klahvid[pygame.K_d] or klahvid[pygame.K_RIGHT]:
            self.x += liikumine
        elif klahvid[pygame.K_w] or klahvid[pygame.K_UP]:
            self.y -= liikumine
        elif klahvid[pygame.K_s] or klahvid[pygame.K_DOWN]:
            self.y += liikumine

    def piira_liikumist(self):
        """Hoiab mängija ekraani servade ja HUD-i vahel."""

        # Piirame täpset asukohta enne täisarvudeks ümardamist.
        self.x = max(0, min(self.x, LAIUS - self.rect.width))
        self.y = max(
            HUD_ALUMINE_PIIR,
            min(self.y, KÕRGUS - self.rect.height)
        )

        self.rect.topleft = (round(self.x), round(self.y))

    def uuenda_animatsiooni(self, dt):
        """Vahetab jooksuanimatsiooni kaadreid vastavalt möödunud ajale."""

        # Tegelane jookseb pidevalt, ka siis, kui klahve ei vajutata.
        self.animatsiooni_aeg += dt

        # Vajadusel liigume ühe uuendusega edasi mitu animatsioonikaadrit.
        while self.animatsiooni_aeg >= KAADRI_KESTUS:
            self.animatsiooni_aeg -= KAADRI_KESTUS
            self.kaadri_indeks = (
                self.kaadri_indeks + 1
            ) % len(self.kaadrid)

    def uuenda(self, dt=1 / FPS):
        """Uuendab mängija asukohta ja animatsiooni (dt sekundites)."""
        self.kasitle_sisendit(dt)
        self.piira_liikumist()
        self.uuenda_animatsiooni(dt)

    def joonista(self, ekraan, tabamus=0):
        """Joonistab mängija koos võimaliku punase tabamusefektiga."""
        pilt = self.kaadrid[self.kaadri_indeks]

        if tabamus > 0:
            # Muudame koopiat, et algne animatsioonikaader ei jääks punaseks.
            pilt = pilt.copy()
            tugevus = min(1, tabamus / TABAMUSE_KESTUS)

            pilt.fill(
                (round(105 * tugevus), 0, 0),
                special_flags=pygame.BLEND_RGB_ADD
            )

        # Joondame graafika kokkupõrkeala alumise serva keskele.
        asukoht = pilt.get_rect(midbottom=self.rect.midbottom)
        ekraan.blit(pilt, asukoht)

    def algseadista(self, x, y):
        """Taastab algasukoha ja animatsiooni ilma pilte uuesti laadimata."""

        # Rect kasutab täisarve. Säilitame täpse asukoha ujukomaarvudena,
        # et väikeste liikumissammude ümardamisvead ei kuhjuks.
        self.x = float(x)
        self.y = float(y)

        self.piira_liikumist()

        self.kaadri_indeks = 0
        self.animatsiooni_aeg = 0.0
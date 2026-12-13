"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: mangija.py

Kirjeldus:
Kood mängija käitumise kohta mängus.
"""

import pygame
from pathlib import Path
from seaded import *

class Mangija:
    def __init__(self, x, y, tegelane="poiss_1"):
        self.rect = pygame.Rect(x, y, MANGIJA_LAIUS, MANGIJA_KORGUS)
        self.kiirus = MANGIJA_KIIRUS
        self.elud = 3

        # Mängukarakteri graafika kaust
        kaust = (
            Path(__file__).resolve().parent
            / "assets"
            / "mangijad"
            / tegelane
        )

        # Laadime sisse kõik viis jooksuanimatsiooni kaadrit.
        # Pildid laaditakse ainult mängija loomisel.
        pildid = [
            pygame.image.load(
                str(kaust / f"run_{i:02d}.png")
            ).convert_alpha()
            for i in range(1, 6)
        ]

        # Leiame kõigile kaadritele ühise lõikeala.
        # See aitab vältida tegelase hüppamist
        # animatsioonikaadrite vahetumisel.
        ala = pildid[0].get_bounding_rect(min_alpha=100)

        for pilt in pildid[1:]:
            ala.union_ip(
                pilt.get_bounding_rect(min_alpha=100)
            )

        ala.inflate_ip(4, 4)
        ala.clamp_ip(pildid[0].get_rect())

        # Muudame piltide suurust,
        # säilitades originaalsed proportsioonid.
        suhe = min(
            self.rect.width / ala.width,
            self.rect.height / ala.height
        )

        moot = (
            max(1, round(ala.width * suhe)),
            max(1, round(ala.height * suhe))
        )

        # Kasutame scale(), et säilitada pixel art'i teravus.
        self.kaadrid = [
            pygame.transform.scale(
                pilt.subsurface(ala), moot
            )
            for pilt in pildid
        ]

        # Animatsiooni algsed parameetrid
        self.kaadri_indeks = 0
        self.animatsiooni_aeg = 0.0
        self.kaadri_kestus = 0.11

    def kasitle_sisendit(self):
        klahvid = pygame.key.get_pressed()

        if klahvid[pygame.K_a] or klahvid[pygame.K_LEFT]:
            self.rect.x -= self.kiirus
        elif klahvid[pygame.K_d] or klahvid[pygame.K_RIGHT]:
            self.rect.x += self.kiirus
        elif klahvid[pygame.K_w] or klahvid[pygame.K_UP]:
            self.rect.y -= self.kiirus
        elif klahvid[pygame.K_s] or klahvid[pygame.K_DOWN]:
            self.rect.y += self.kiirus

    def piira_liikumist(self):
        # Takistame mängijal ekraanilt välja liikumist.
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > LAIUS:
            self.rect.right = LAIUS
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > KÕRGUS:
            self.rect.bottom = KÕRGUS

    def uuenda_animatsiooni(self, dt):
        # Tegelane jookseb pidevalt,
        # ka siis, kui klahve ei vajutata.
        self.animatsiooni_aeg += dt

        while self.animatsiooni_aeg >= self.kaadri_kestus:
            self.animatsiooni_aeg -= self.kaadri_kestus

            self.kaadri_indeks = (
                self.kaadri_indeks + 1
            ) % len(self.kaadrid)

    def uuenda(self, dt=1 / FPS):
        self.kasitle_sisendit()
        self.piira_liikumist()
        self.uuenda_animatsiooni(dt)

    def joonista(self, ekraan, tabamus=0):
        # Jooksuanimatsiooni praegune kaader
        pilt = self.kaadrid[self.kaadri_indeks]

        # Punane vilgatus takistusega kokkupõrkel
        if tabamus > 0:
            pilt = pilt.copy()

            tugevus = min(1, tabamus / 0.22)

            pilt.fill(
                (round(105 * tugevus), 0, 0),
                special_flags=pygame.BLEND_RGB_ADD
            )

        # Joondame pildi tegelase kokkupõrkeala järgi
        asukoht = pilt.get_rect(
            midbottom=self.rect.midbottom
        )

        ekraan.blit(pilt, asukoht)


    def kaota_elu(self):
        self.elud -= 1

    def lisa_elu(self):
        if self.elud < MAX_ELUD:
            self.elud += 1

    def algseadista(self, x, y):
        self.rect.x = x
        self.rect.y = y
        self.elud = 3

        self.kaadri_indeks = 0
        self.animatsiooni_aeg = 0.0


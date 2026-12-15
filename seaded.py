"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: seaded.py

Kirjeldus: Mängu reeglid ja mitmes moodulis kasutatavad konstandid.
"""

from pathlib import Path


# Ekraani mõõtmed (px) ja kaadrisagedus.
LAIUS = 800
KÕRGUS = 600
FPS = 60

# Mängija mõõtmed (px), liikumiskiirus (px/s) ja animatsioon.
MANGIJA_LAIUS = 60
MANGIJA_KORGUS = 130
MANGIJA_KIIRUS = 300
KAADRITE_ARV = 5

# Mängureeglid
MAX_MOTIVATSIOON = 100
SEMESTRI_EAP = 30
SEMESTRITE_ARV = 6
MAX_EBAONNESTUMISI = 4
MADALA_MOTIVATSIOONI_PIIR = 0.25

# Raskusastme muutumine igal semestril
KIIRUSE_KASV = 20
ILMUMISVAHE_VAHENEMINE = 0.05

# Esemete kiirus (px/s) ja ilmumise ajad (s).
ESEME_KIIRUS = 360
ESEME_ILMUMISE_VAHE = 0.75
STIPI_ILMUMISE_AEG = 10
TAKISTUSE_SIHTIMISE_TOENAOSUS = 0.75

# Suurem kaal tähendab suuremat ilmumise tõenäosust.
# Stipendium ilmub eraldi ajastuse alusel ega kuulu juhuvalikusse.
ESEMETE_KAALUD = {
    "a": 10,
    "kummipart": 10,
    "läpakas": 10,
    "energiajook": 9,
    "kohv": 9,
    "bug": 18,
    "f": 18,
    "kell": 16
}

# HUD-i ühised mõõtmed (px).
HUD_SERV = 20
HUD_VAHE = 30
HUD_Y = 20
HUD_KESKOSA_LAIUS = 160
HUD_PANEELI_KORGUS = 64
HUD_ALUMINE_PIIR = HUD_Y + HUD_PANEELI_KORGUS + 12

# Visuaalsete efektide kestused.
TABAMUSE_KESTUS = 0.22  # sekundites
TEATE_KESTUS_MS = 1000  # millisekundites

# Üldised RGB-värvid.
MUST = (0, 0, 0)
VALGE = (255, 255, 255)
ROHELINE = (0, 255, 0)
PUNANE = (255, 0, 0)
KOLLANE = (255, 255, 0)

# HUD-i ja selle helenduse ühised värvid.
HUD_SININE = (101, 156, 233)
HUD_ROHELINE = (125, 206, 142)
HUD_PUNANE = (235, 98, 98)

# Graafikafailide asukohad projekti kausta suhtes.
ASSETS_KAUST = Path(__file__).resolve().parent / "assets"
MANGIJATE_KAUST = ASSETS_KAUST / "mangijad"
FONDI_TEE = ASSETS_KAUST / "fonts" / "PixelifySans-VariableFont_wght.ttf"
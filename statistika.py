"""
Projekt: Bakamäng
Autorid: Merilin-Grete Kakko, Karm Korb
Fail: statistika.py

Kirjeldus: Semestri ja kogu mängu statistika haldamine.
"""

class Statistika:

    def __init__(self):
        # Kogu mängu statistika
        self.kogu_aeg = 0
        self.kogu_eap = 0
        self.kogu_boonused = 0
        self.kogu_takistused = 0
        self.kogu_stipendiumid = 0
        self.kogu_ebaonnestumised = 0

        # Semestri statistika
        self.uus_semester()

    def lisa_aeg(self, dt):
        """Lisab mängitud aja statistikale."""
        self.kogu_aeg += dt
        self.semestri_aeg += dt

    def lisa_ebaonnestumine(self):
        """Registreerib semestri ebaõnnestumise."""
        self.kogu_ebaonnestumised += 1
        self.semestri_ebaonnestumised += 1

    def uus_semester(self):
        """Nullib uue semestri alguses semestri statistika."""
        self.semestri_aeg = 0
        self.semestri_boonused = 0
        self.semestri_takistused = 0
        self.semestri_stipendiumid = 0
        self.semestri_ebaonnestumised = 0

    def lisa_ese(self, ese):
        """Registreerib mängijaga kokku põrganud eseme."""
        if ese.tyyp == "booster":
            self.kogu_boonused += 1
            self.semestri_boonused += 1

        elif ese.tyyp == "takistus":
            self.kogu_takistused += 1
            self.semestri_takistused += 1

        elif ese.tyyp == "megabooster":
            self.kogu_stipendiumid += 1
            self.semestri_stipendiumid += 1

    def lisa_eap(self, eap):
        """Lisab läbitud semestri ainepunktid kogusummale."""
        self.kogu_eap += eap

if __name__ == "__main__":
    statistika = Statistika()

    statistika.lisa_aeg(15)
    statistika.lisa_aeg(20)
    statistika.lisa_ebaonnestumine()
    statistika.lisa_eap(30)

    print("Kogu aeg:", statistika.kogu_aeg)
    print("Semestri aeg:", statistika.semestri_aeg)
    print("Ebaõnnestumised:", statistika.kogu_ebaonnestumised)
    print("Kogu EAP:", statistika.kogu_eap)

    statistika.uus_semester()

    print("Pärast semestri vahetust:")
    print("Kogu aeg:", statistika.kogu_aeg)
    print("Semestri aeg:", statistika.semestri_aeg)
    print("Semestri ebaõnnestumised:", statistika.semestri_ebaonnestumised)

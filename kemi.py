"""Klasser och kontroller för att räkna ut en molekyl från massprocent.

Används av både terminalversionen (main.py) och GUI:t (gui.py).
"""

import math

FILNAMN = "/Users/hanneswelander/Library/CloudStorage/OneDrive-KTH/Y1/DD1317/Prog/p-upp/avikt.txt"
TOLERANS = 0.05
MAX_MULTIPEL = 100
SUMMA_TOLERANS = 0.5


class ValidationError(Exception):
    """Kastas när inmatade data inte är giltiga."""


def validera_rad(system, delar):
    """Kontrollerar en inmatad rad och returnerar ämne och andel.

    Argument:
    system -- periodiska systemet att slå upp ämnet i (PeriodiskaSystemet)
    delar -- inmatad rad uppdelad i ord (list)

    Returnerar en tupel (ämne, andel) där ämne är i små bokstäver.
    Kastar ValidationError med ett felmeddelande om raden är ogiltig.
    """
    if len(delar) != 2:
        raise ValidationError(
            "Skriv in först ämnets förkortning därefter andel!")

    ämne = delar[0].lower()

    try:
        andel = float(delar[1])
    except ValueError:
        raise ValidationError("Skriv in en andel i sifferform!")

    if not system.finns(ämne):
        raise ValidationError("Ämnet finns inte!")

    if andel <= 0 or andel > 100:
        raise ValidationError("Andelen måste vara mellan 0 och 100!")

    return ämne, andel


def lägg_till_andel(andelar, ämne, andel):
    """Lägger till ett ämne om summan inte blir mer än 100 %.

    Finns ämnet redan ersätts dess gamla andel.

    Argument:
    andelar -- ämne som nyckel och andel i procent som värde (dict)
    ämne -- ämnets förkortning med små bokstäver (str)
    andel -- ämnets andel i procent (float)

    Ändrar andelar. Kastar ValidationError om summan blir mer än 100 %.
    """
    summa = sum(andelar.values()) - andelar.get(ämne, 0) + andel
    if summa > 100 + SUMMA_TOLERANS:
        raise ValidationError("Andelarna kan inte bli mer än 100 %!")
    andelar[ämne] = andel


def kontrollera_summa(andelar):
    """Kontrollerar att andelarna tillsammans blir 100 %.

    Argument:
    andelar -- ämne som nyckel och andel i procent som värde (dict)

    Kastar ValidationError om summan är mindre än 100 %.
    """
    summa = sum(andelar.values())
    if summa < 100 - SUMMA_TOLERANS:
        raise ValidationError(
            "Andelarna blir " + str(round(summa, 1)) + " %, de måste bli 100 %!")


class Molekyl:
    """En molekyl beskriven med antal atomer per ämne.

    Variabler:
    antal -- ämne (små bokstäver) som nyckel och antal atomer som värde (dict)

    Metoder:
    __str__ -- returnerar molekylformeln, till exempel "H2O"
    """

    def __init__(self, antal):
        """Skapar en molekyl.

        Argument:
        antal -- ämne som nyckel och antal atomer som värde (dict)
        """
        self.antal = antal

    def __str__(self):
        """Returnerar molekylformeln, där antal 1 inte skrivs ut."""
        formel = ""
        for ämne, antal in self.antal.items():
            formel += ämne.capitalize()
            if antal != 1:
                formel += str(antal)
        return formel


class PeriodiskaSystemet:
    """Atomvikter för grundämnena i periodiska systemet.

    Variabler:
    atomvikter -- ämne (små bokstäver) som nyckel och atomvikt som värde (dict)

    Metoder:
    läs_in_fil -- läser in atomvikter från en fil
    finns -- kontrollerar om ett ämne finns
    hitta_molekyl -- räknar ut minsta molekyl från massprocent
    """

    def __init__(self):
        """Skapar ett tomt periodiskt system."""
        self.atomvikter = {}

    def läs_in_fil(self, filnamn):
        """Läser in atomvikter från en fil.

        Varje rad i filen ska ha formatet:
        förkortning atomnummer namn atomvikt. Tomma rader hoppas över.

        Argument:
        filnamn -- sökväg till filen (str)

        Kastar FileNotFoundError om filen inte finns.
        """
        with open(filnamn, "r", encoding="utf-8") as fil:
            for rad in fil:
                delar = rad.split()
                if not delar:
                    continue
                self.atomvikter[delar[0].lower()] = float(delar[3])

    def finns(self, ämne):
        """Returnerar True om ämnet finns, annars False.

        Argument:
        ämne -- ämnets förkortning med små bokstäver (str)
        """
        return ämne in self.atomvikter

    def hitta_molekyl(self, andelar):
        """Räknar ut molekylen med minsta möjliga heltal av atomer.

        Andelarna delas med atomvikterna så att de blir substansmängder.
        Sedan provas multiplar tills alla kvoter ligger nära ett heltal.

        Argument:
        andelar -- ämne som nyckel och massprocent som värde (dict)

        Returnerar en Molekyl, eller None om ingen multipel upp till
        MAX_MULTIPEL passar.
        """
        mol = {}
        for ämne, andel in andelar.items():
            mol[ämne] = andel / self.atomvikter[ämne]

        minsta = min(mol.values())

        for multipel in range(1, MAX_MULTIPEL + 1):
            antal = {}
            alla_heltal = True

            for ämne, substansmängd in mol.items():
                tal = substansmängd / minsta * multipel
                if not math.isclose(tal, round(tal), abs_tol=TOLERANS):
                    alla_heltal = False
                antal[ämne] = round(tal)

            if alla_heltal:
                return Molekyl(antal)

        return None

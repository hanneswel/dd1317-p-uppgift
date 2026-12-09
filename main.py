"""Räknar ut en molekyl från ämnenas andelar i massprocent.

Användaren matar in ämnen och deras andelar i procent. Programmet
skriver ut molekylen med minsta möjliga antal atomer och ett
stapeldiagram över andelarna.

"""

from kemi import (FILNAMN, PeriodiskaSystemet, ValidationError,
                  kontrollera_summa, lägg_till_andel, validera_rad)


def fråga_användare(system):
    """Frågar efter ämnen och andelar tills de tillsammans blir 100 %.

    Argument:
    system -- periodiska systemet att slå upp ämnen i (PeriodiskaSystemet)

    Returnerar en dict med ämne (små bokstäver) som nyckel och andel i
    procent som värde. Läser från tangentbordet och skriver felmeddelanden.
    """
    print("Ge ämne och motsvarande andel i procent.")
    andelar = {}
    while True:
        delar = input("Ämne och andel: ").split()

        try:
            if not delar:
                kontrollera_summa(andelar)
                break

            ämne, andel = validera_rad(system, delar)
            lägg_till_andel(andelar, ämne, andel)
        except ValidationError as fel:
            print(fel)

    return andelar


def skriv_stapeldiagram(andelar):
    """Skriver ut ett stapeldiagram där varje | motsvarar en procent.

    Argument:
    andelar -- ämne som nyckel och andel i procent som värde (dict)
    """
    print("Andelar i procent (| = 1 %):")
    for ämne, andel in andelar.items():
        print(ämne.capitalize().ljust(3) + "|" * round(andel), andel, "%")


def fråga_igen():
    """Frågar om användaren vill göra en ny analys.

    Returnerar True om svaret är j och False om svaret är n.
    Frågar igen tills svaret är j eller n.
    """
    while True:
        svar = input("Vill du analysera ett nytt ämne (j/n)? ").lower()
        if svar == "j":
            return True
        if svar == "n":
            return False
        print("Svara j eller n!")


def main():
    """Läser in atomvikter och kör analyser tills användaren avslutar."""
    system = PeriodiskaSystemet()
    try:
        system.läs_in_fil(FILNAMN)
    except FileNotFoundError:
        print("Filen", FILNAMN, "finns inte!")
        return

    while True:
        andelar = fråga_användare(system)
        molekyl = system.hitta_molekyl(andelar)

        if molekyl is None:
            print("Kunde inte hitta någon molekyl som passar andelarna.")
        else:
            print("Det måste vara " + str(molekyl) + ".")
            skriv_stapeldiagram(andelar)

        if not fråga_igen():
            break


if __name__ == "__main__":
    main()

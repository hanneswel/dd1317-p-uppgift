"""Grafiskt gränssnitt som räknar ut en molekyl från massprocent.

Användaren lägger till ämnen och andelar ett i taget och trycker på
Beräkna. Fönstret visar molekylen och ett stapeldiagram över andelarna.
"""

import tkinter as tk

from kemi import (FILNAMN, PeriodiskaSystemet, ValidationError,
                  kontrollera_summa, lägg_till_andel, validera_rad)


class MolekylFönster:
    """Fönster för att mata in andelar och visa molekylen.

    Variabler:
    system -- atomvikterna att räkna med (PeriodiskaSystemet)
    andelar -- ämne som nyckel och andel i procent som värde (dict)
    root -- huvudfönstret (tk.Tk)
    fel_ruta, inlagda, resultat, diagram -- etiketter för text (tk.Label)
    ämne_fält, andel_fält -- textfält för inmatning (tk.Entry)

    Metoder:
    lägg_till -- lägger till ämnet och andelen från textfälten
    beräkna -- räknar ut och visar molekylen och stapeldiagrammet
    rensa -- tömmer allt inför en ny analys
    visa_andelar -- visar de ämnen som lagts till
    visa_diagram -- visar stapeldiagrammet
    """

    def __init__(self, system):
        """Skapar fönstret med alla fält, knappar och etiketter.

        Argument:
        system -- periodiska systemet med inlästa atomvikter
                  (PeriodiskaSystemet)
        """
        self.system = system
        self.andelar = {}

        self.root = tk.Tk()
        self.root.title("Vilken molekyl?")

        self.fel_ruta = tk.Label(self.root, fg="red")
        self.fel_ruta.pack()

        tk.Label(self.root, text="Ämne", font=("Arial", 18)).pack(padx=10, pady=10)
        self.ämne_fält = tk.Entry(self.root)
        self.ämne_fält.pack(padx=10, pady=10)

        tk.Label(self.root, text="Andel", font=("Arial", 18)).pack(padx=10, pady=10)
        self.andel_fält = tk.Entry(self.root)
        self.andel_fält.pack(padx=10, pady=10)

        tk.Button(self.root, text="Lägg till", command=self.lägg_till).pack(padx=10)
        tk.Button(self.root, text="Beräkna", command=self.beräkna).pack(padx=10)
        tk.Button(self.root, text="Rensa", command=self.rensa).pack(padx=10)

        self.inlagda = tk.Label(self.root)
        self.inlagda.pack()

        self.resultat = tk.Label(self.root)
        self.resultat.pack()

        self.diagram = tk.Label(self.root, font=("Courier", 14), justify="left")
        self.diagram.pack(padx=10, pady=10)

    def lägg_till(self):
        """Lägger till ämnet och andelen från textfälten.

        Ändrar andelar. Visar ett felmeddelande om inmatningen är ogiltig.
        """
        delar = [self.ämne_fält.get(), self.andel_fält.get()]
        try:
            ämne, andel = validera_rad(self.system, delar)
            lägg_till_andel(self.andelar, ämne, andel)
            self.fel_ruta.config(text="")
            self.ämne_fält.delete(0, tk.END)
            self.andel_fält.delete(0, tk.END)
        except ValidationError as fel:
            self.fel_ruta.config(text=str(fel))

        self.visa_andelar()

    def beräkna(self):
        """Räknar ut molekylen och visar den med ett stapeldiagram.

        Visar ett felmeddelande om andelarna inte blir 100 % eller om
        ingen molekyl passar.
        """
        self.resultat.config(text="")
        self.diagram.config(text="")
        try:
            kontrollera_summa(self.andelar)
        except ValidationError as fel:
            self.fel_ruta.config(text=str(fel))
            return

        molekyl = self.system.hitta_molekyl(self.andelar)
        if molekyl is None:
            self.fel_ruta.config(text="Kunde inte hitta någon molekyl som passar andelarna.")
        else:
            self.fel_ruta.config(text="")
            self.resultat.config(text="Det måste vara " + str(molekyl) + ".")
            self.visa_diagram()

    def rensa(self):
        """Tömmer andelar, textfält och etiketter inför en ny analys."""
        self.andelar = {}
        self.ämne_fält.delete(0, tk.END)
        self.andel_fält.delete(0, tk.END)
        for etikett in (self.fel_ruta, self.inlagda, self.resultat, self.diagram):
            etikett.config(text="")

    def visa_andelar(self):
        """Visar de ämnen och andelar som lagts till, ett per rad."""
        text = ""
        for ämne, andel in self.andelar.items():
            text += ämne.capitalize() + " " + str(andel) + " %\n"
        self.inlagda.config(text=text)

    def visa_diagram(self):
        """Visar ett stapeldiagram där varje | motsvarar en procent."""
        text = ""
        for ämne, andel in self.andelar.items():
            text += (ämne.capitalize().ljust(3) + "|" * round(andel)
                     + " " + str(andel) + " %\n")
        self.diagram.config(text=text)


def main():
    """Läser in atomvikter och startar fönstret."""
    system = PeriodiskaSystemet()
    try:
        system.läs_in_fil(FILNAMN)
    except FileNotFoundError:
        print("Filen", FILNAMN, "finns inte!")
        return

    fönster = MolekylFönster(system)
    fönster.root.mainloop()


if __name__ == "__main__":
    main()

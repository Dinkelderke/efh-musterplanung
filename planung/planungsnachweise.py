"""Architektur-Nachweise: Treppe, Schallschutz, Brandschutz, Rettungswege."""
from .haus import *
from .basis import f
t = TREPPE
SM = 2*STEIG+AUFTR
TREPPEN_TAB = [["Größe", "Nachweis"], ["Steigungshöhe s = 2,975 m / 17", f"{f(STEIG*100, 2)} cm ≤ 20 cm"], ["Auftritt a", "28,0 cm ≥ 23 cm"], ["Schrittmaß 2s + a", f"{f(SM*100, 1)} cm (59 … 65 cm)"], ["Nutzbare Laufbreite", f"{f(t['lauf_b'], 2)} m Lauf − 0,08 m Handlauf = {f(t['lauf_b']-.08, 2)} m ≥ 0,80 m"], ["Podesttiefe", f"{f(D-.25-t['podest_y']-.015, 2)} m ≥ 1,00 m"],
 ["Lichte Durchgangshöhe", "Deckenöffnung über gesamter Treppe; ≥ 2,00 m"], ["Geländerhöhe", "0,90 m; Öffnungsmaß ≤ 12 cm"]]

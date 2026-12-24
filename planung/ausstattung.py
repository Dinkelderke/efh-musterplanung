"""Ausstattung: Sanitärobjekte, Küche, Möbel, Elektroinstallation (Lage aus einer Liste)."""
from .haus import *
# Sanitär: id, Raum, Art, Rechteck, Vorwandelement, Höhen über OKFF, Anschlussleitungen
SAN = [
 dict(id="E07.1", raum="E07", art="Dusche", name="Dusche bodengleich 90/100, Duschrinne wandnah", r=(9.725, 6.485, 10.625, 7.485), ok=0, kw="C15", ww="W15", sw="S2", el="Unterputz-Thermostat, UK Körper +1,10", vr="KW/WW 0,15 l/s"),
 dict(id="E07.2", raum="E07", art="WC", name="Wand-WC spülrandlos", r=(9.725, 7.82, 10.265, 8.18), ok=.42, kw="C15", ww=None, sw="S3", el="Vorwandelement WC, Bauhöhe 1,12 m, UP-Spülkasten", vr="0,13 l/s"),
 dict(id="E07.3", raum="E07", art="WT", name="Doppelwaschtisch 120, zwei Becken, Beckenmitten 60 cm", r=(9.725, 8.45, 10.205, 9.65), ok=.86, mehr=("C20", "W17", "S12"), kw="C19", ww="W16", sw="S11", el="2 Vorwandelemente WT, 4 Eckventile", vr="je Becken KW/WW 0,07 l/s"),
 dict(id="E07.4", raum="E07", art="Wanne", name="Badewanne 180/80", r=(11.485, 8.00, 12.285, 9.80), ok=.58, kw="C9", ww="W9", sw="S6", el="UP-Wannenarmatur, UK Körper +0,60", vr="KW/WW 0,15 l/s"),
 dict(id="E07.5", raum="E07", art="HHK", name="Handtuchheizkörper elektrisch 600 W, 600 x 1200", r=(12.225, 7.36, 12.285, 7.96), ok=1.80, kw=None, ww=None, sw=None, el="UP-Dose +0,60, Schutzbereich beachten", vr="-"),
 dict(id="E06.1", raum="E06", art="WC", name="Wand-WC spülrandlos", r=(8.77, 8.115, 9.13, 8.655), ok=.42, kw="C18", ww=None, sw="S4", el="Vorwandelement WC, Bauhöhe 1,12 m", vr="0,13 l/s"),
 dict(id="E06.2", raum="E06", art="WT", name="Handwaschbecken 45/28, nur kalt", r=(9.13, 8.975, 9.41, 9.425), ok=.86, kw="C16", ww=None, sw="S10", el="ohne Vorwandelement, mit Stockschrauben an KS-Wand; Eckventil +0,55", vr="KW 0,07 l/s"),
 dict(id="K04.1", raum="K04", art="WC", name="Wand-WC spülrandlos", r=(12.77, 6.33, 13.13, 6.87), ok=.42, kw="C12", ww=None, sw="G1", el="Vorwandelement WC, Bauhöhe 1,12 m", vr="0,13 l/s"),
 dict(id="K04.2", raum="K04", art="WT", name="Waschtisch 60", r=(13.45, 6.40, 14.05, 6.87), ok=.86, kw="C12", ww="W12", sw="G6", el="Vorwandelement WT", vr="KW/WW 0,07 l/s"),
 dict(id="K04.3", raum="K04", art="Dusche", name="Dusche bodengleich 90/90, Rinne nordseitig", r=(14.325, 5.97, 15.24, 6.87), ok=0, kw="C12", ww="W12", sw="G2", el="UP-Thermostat +1,10", vr="KW/WW 0,15 l/s"),
 dict(id="K04.4", raum="K04", art="HHK", name="Handtuchheizkörper elektrisch 600 W, 600 x 1200", r=(13.40, 5.11, 14.00, 5.17), ok=1.80, kw=None, ww=None, sw=None, el="UP-Dose +0,60", vr="-"),
 dict(id="K03.1", raum="K03", art="WM", name="Waschmaschine, Trockner im Turm", r=(9.20, 4.335, 9.80, 4.935), ok=1.75, kw="C13", ww=None, sw="G4", el="Geräteventil mit Sicherungseinrichtung +1,03, neben dem Turm (12 cm östlich)", vr="0,15 l/s"),
 dict(id="K03.2", raum="K03", art="Ausguss", name="Ausgussbecken 50/40", r=(10.55, 4.535, 11.05, 4.935), ok=.65, kw="C17", ww="W13", sw="G3", el="Wandbatterie +1,03", vr="KW/WW 0,15 l/s"),
 dict(id="E02.1", raum="E02", art="Spüle", name="Einbauspüle 80", r=(1.45, 9.08, 2.25, 9.55), ok=.91, kw="C6", ww="W5", sw="S8a", el="Eckventile +0,35/+0,25", vr="KW/WW 0,07 l/s"),
 dict(id="E02.2", raum="E02", art="GSP", name="Geschirrspüler 60", r=(2.27, 9.015, 2.87, 9.615), ok=.86, kw="C6", ww=None, sw="S8a", el="Kombi-Eckventil", vr="0,07 l/s")]
MOEB = [("Arbeitszeile 80 tief", (.175, 9.015, 3.155, 9.815)), ("Arbeitszeile", (.175, 5.60, .775, 8.00)), ("Hochschränke Kühl/Backofen", (.175, 8.00, .775, 9.015)), ("Kochfeld", (.225, 5.90, .725, 6.70)),
 ("Esstisch", (2.0, 3.0, 4.0, 3.95)), ("Sofa", (4.6, .6, 5.5, 3.1)), ("Lowboard", (7.2, .9, 7.66, 2.3)), ("Bett 180", (12.9, .35, 14.8, 2.45)), ("Schrank", (11.32, 2.25, 11.92, 4.08)), ("Bett 90", (7.90, .25, 8.85, 2.3)), ("Schreibtisch", (9.0, .22, 10.4, .87)),
 ("Bett 90", (14.30, 7.7, 15.25, 9.75)), ("Schreibtisch", (14.60, 5.75, 15.28, 6.85)), ("Garderobe", (6.15, 8.86, 6.45, 9.75))]
MOEB_KG = [("Regal", (.27, 6.0, .75, 9.7)), ("Regal", (5.13, .4, 5.63, 3.95)), ("Werkbank", (13.6, .30, 15.2, 1.0)), ("Sofa", (.35, 1.2, 1.25, 3.4))]
# Elektro: (Raum, Symbol, x, y, Höhe, Stromkreis) – S Steckdose, SD Doppel, SF feuchtraum, A Ausschalter, W Wechsel, K Kreuz/Taster, L Deckenleuchte, WL Wandleuchte, RWM, D Daten, TH Raumthermostat, RF Raffstoretaster, F Festanschluss
EI = []
def _r(raum, *l):
    for s in l: EI.append((raum,)+s)
_r("E01", ("SD", .22, .6, .3, "F17"), ("SD", .22, 4.3, .3, "F17"), ("SD", 3.9, .22, .3, "F17"), ("SD", 7.64, .7, .3, "F17"), ("SD", 7.64, 2.9, .3, "F17"), ("SD", 5.0, 4.89, .3, "F17"), ("D", 7.64, 2.6, .3, "F25"), ("L", 2.6, 2.6, 0, "F18"), ("L", 5.7, 2.3, 0, "F18"), ("W", 6.45, 4.89, 1.05, "F18"), ("W", .95, 4.89, 1.05, "F18"), ("RF", 6.25, 4.89, 1.05, "F24"), ("TH", 7.64, 4.2, 1.5, "F3"), ("RWM", 4.0, 3.4, 0, "F25"))
_r("E02", ("SD", .8, 9.77, 1.10, "F14"), ("SD", 2.95, 9.77, 1.10, "F14"), ("SD", .22, 7.6, 1.0, "F14"), ("F", .22, 6.3, .3, "F10"), ("S", .22, 8.35, .3, "F13"), ("S", .22, 8.9, .3, "F11"), ("S", 2.57, 9.77, .3, "F12"), ("L", 1.9, 7.4, 0, "F18"), ("W", 3.2, 5.16, 1.05, "F18"), ("W", 3.64, 6.35, 1.05, "F18"), ("TH", 3.64, 7.0, 1.5, "F3"))
_r("E03", ("L", 6.6, 5.75, 0, "F18"), ("L", 10.2, 5.75, 0, "F18"), ("WL", 3.90, 8.2, 2.0, "F18"), ("K", 7.95, 5.16, 1.05, "F18"), ("K", 11.1, 6.33, 1.05, "F18"), ("S", 9.75, 6.33, .3, "F20"), ("RWM", 9.3, 5.75, 0, "F25"))
_r("E04", ("L", 7.1, 8.0, 0, "F18"), ("W", 7.99, 9.70, 1.05, "F18"), ("SD", 7.99, 7.4, .3, "F20"), ("D", 7.99, 7.1, 1.5, "F25"), ("TH", 7.99, 8.5, 1.5, "F3"))
_r("E05", ("L", 8.78, 6.85, 0, "F18"), ("A", 9.36, 6.60, 1.05, "F18"), ("S", 9.36, 6.90, .3, "F20"))
_r("E06", ("L", 8.75, 9.2, 0, "F21"), ("A", 7.99, 8.80, 1.05, "F21"), ("S", 9.36, 9.55, 1.15, "F22"))
_r("E07", ("L", 10.8, 7.9, 0, "F21"), ("WL", 9.57, 9.05, 1.95, "F21"), ("A", 11.15, 6.53, 1.05, "F21"), ("SF", 9.57, 9.72, 1.15, "F22"), ("F", 12.24, 7.65, .6, "F7"), ("TH", 11.0, 6.53, 1.5, "F3"))
_r("E08", ("L", 13.3, 2.6, 0, "F21"), ("W", 12.42, 4.89, 1.05, "F21"), ("SD", 12.75, .22, .3, "F19"), ("SD", 14.95, .22, .3, "F19"), ("SD", 15.27, 3.6, .3, "F19"), ("D", 15.27, 3.3, .3, "F25"), ("RF", 12.25, 4.89, 1.25, "F24"), ("TH", 11.33, 4.5, 1.5, "F3"), ("RWM", 13.3, 3.4, 0, "F25"))
_r("E09", ("L", 9.5, 2.5, 0, "F21"), ("A", 10.03, 4.89, 1.05, "F21"), ("SD", 8.9, .22, .3, "F19"), ("SD", 10.6, .22, .3, "F19"), ("SD", 11.12, 3.4, .3, "F19"), ("D", 10.75, .22, .3, "F25"), ("RF", 9.85, 4.89, 1.05, "F24"), ("TH", 11.12, 4.5, 1.5, "F3"), ("RWM", 9.5, 3.4, 0, "F25"))
_r("E10", ("L", 13.8, 7.4, 0, "F21"), ("A", 12.45, 6.30, 1.05, "F21"), ("SD", 15.27, 5.6, .3, "F20"), ("SD", 14.15, 9.77, .3, "F20"), ("SD", 12.45, 8.6, .3, "F20"), ("D", 15.27, 5.4, .3, "F25"), ("RF", 12.45, 6.48, 1.05, "F24"), ("TH", 12.45, 6.9, 1.5, "F3"), ("RWM", 13.8, 8.4, 0, "F25"))
_r("K01", ("L", 6.4, 5.75, 0, "F23"), ("L", 10.7, 5.75, 0, "F23"), ("K", 4.0, 6.33, 1.05, "F23"), ("K", 11.9, 6.33, 1.05, "F23"), ("S", 9.7, 6.33, .3, "F28"), ("RWM", 8.8, 5.75, 0, "F25"), ("TH", 8.95, 6.33, 1.5, "F3"))
_r("K02", ("L", 7.9, 8.6, 0, "F23"), ("L", 11.2, 8.3, 0, "F23"), ("A", 7.42, 6.53, 1.05, "F23"), ("SD", 12.24, 8.6, 1.05, "F3"), ("SD", 6.18, 8.0, 1.05, "F4"), ("F", 7.05, 9.70, 1.6, "F4"), ("F", 10.9, 9.70, 1.8, "F2"), ("S", 12.24, 7.6, 1.1, "F5"), ("F", 12.24, 7.85, 1.5, "F6"), ("F", 10.4, 6.53, 1.5, "F3"), ("RWM", 9.4, 8.9, 0, "F25"))
_r("K03", ("L", 9.5, 2.5, 0, "F23"), ("A", 8.97, 4.89, 1.05, "F23"), ("SF", 9.05, 4.89, 1.35, "F15"), ("SF", 9.05, 4.89, 1.15, "F16"), ("TH", 7.90, 4.2, 1.5, "F3"))
_r("K04", ("L", 13.6, 6.0, 0, "F23"), ("A", 12.45, 5.18, 1.05, "F23"), ("SF", 13.32, 6.86, 1.15, "F28"), ("F", 13.7, 5.15, .6, "F8"), ("WL", 13.55, 6.86, 1.95, "F23"), ("TH", 12.45, 6.35, 1.5, "F3"))
_r("K05", ("L", 2.6, 2.6, 0, "F23"), ("A", 4.95, 4.75, 1.05, "F23"), ("SD", .29, .8, .3, "F28"), ("SD", 4.95, .8, .3, "F28"), ("SD", .29, 4.4, .3, "F28"), ("D", .29, 4.1, .3, "F25"), ("TH", 4.95, 4.4, 1.5, "F3"), ("RWM", 2.6, 3.5, 0, "F25"))
_r("K06", ("L", 6.4, 2.6, 0, "F23"), ("A", 6.35, 4.89, 1.05, "F23"), ("S", 6.5, .29, .3, "F28"))
_r("K07", ("L", 13.6, 8.6, 0, "F23"), ("A", 12.45, 8.60, 1.05, "F23"), ("SD", 15.19, 9.5, 1.05, "F28"))
_r("K08", ("L", 13.2, 2.6, 0, "F23"), ("A", 12.42, 4.89, 1.05, "F23"), ("SD", 14.3, .29, 1.1, "F28"), ("SD", 15.19, 3.4, .3, "F28"))
_r("K09", ("L", 1.9, 7.4, 0, "F23"), ("A", 3.64, 6.35, 1.05, "F23"), ("S", 3.64, 8.9, .3, "F28"))
# Abweichende Übergabepunkte (Leitungsende liegt an einem anderen Objekt): (Objekt, Leitung) -> (Punkt, Anschlussart)
_T = "T-Stück durchgeschleift, Stich ≤ 0,7 m"
ANSCHL = {("E07.2", "C15"): ((9.57, 8.00, .95), _T), ("E02.2", "C6"): ((2.05, 9.68, .35), "Kombi-Eckventil an Spüle"), ("E02.2", "S8a"): ((1.90, 9.665, .47), "Geräteanschluss am Spülensiphon"),
 ("K04.1", "C12"): ((12.95, 6.96, -2.025), _T), ("K04.2", "C12"): ((13.85, 6.96, -2.425), _T), ("K04.2", "W12"): ((13.65, 6.96, -2.425), _T), ("E07.3", "C19"): ((9.67, 8.85, .55), "Eckventil Becken Süd kalt"), ("E07.3", "W16"): ((9.67, 8.65, .55), "Eckventil Becken Süd warm"), ("E07.3", "C20"): ((9.67, 9.45, .55), "Eckventil Becken Nord kalt"), ("E07.3", "W17"): ((9.67, 9.25, .55), "Eckventil Becken Nord warm")}
ACHSEN_X = [("1", 0.0), ("2", 3.7725), ("3", 6.0475), ("4", 7.7725), ("5", W)]
ACHSEN_Y = [("A", 0.0), ("B", 5.0225), ("C", D)]
def lage(x=None, y=None):
    """Kurzbezug: 'B+1,23' = 1,23 m nördlich Achse B, '4−0,35' = 0,35 m westlich Achse 4"""
    o = []
    for v, A in ((x, ACHSEN_X), (y, ACHSEN_Y)):
        if v is not None: a = min(A, key=lambda a: abs(a[1]-v)); d = v-a[1]; o.append(a[0]+("+" if d >= 0 else "−")+f"{abs(d):.3f}".rstrip("0").ljust(4, "0").replace(".", ","))
    return "|".join(o)
def achsbezug(x, y):
    """Achsbezug: Abstand zur nächstgelegenen Achse"""
    ax = min(ACHSEN_X, key=lambda a: abs(a[1]-x)); ay = min(ACHSEN_Y, key=lambda a: abs(a[1]-y)); 
    v = lambda d, p, n: f"{abs(d)*100:.1f}".replace(".", ",").replace(",0", "")+" cm "+(p if d > 0 else n)
    return f"Achse {ax[0]} {v(x-ax[1], 'östl.', 'westl.')}", f"Achse {ay[0]} {v(y-ay[1], 'nördl.', 'südl.')}"

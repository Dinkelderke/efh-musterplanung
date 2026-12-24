"""Architekturmodell: Wände, Öffnungen, Räume, Decken. Alle Maße Rohbau in m."""
from dataclasses import dataclass, field
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from .basis import *

W, D = 15.49, 9.99
AWD = {"EG": 0.175, "KG": 0.25}      # tragende Schale
DAEMM = {"EG": 0.18, "KG": 0.12}     # Außendämmung
KLEB = 0.01; PUTZ_A = 0.01           # Kleber, Außenputz
PUTZ_I = 0.015

@dataclass
class Wand:
    id: str; g: str; x0: float; y0: float; x1: float; y1: float
    typ: str            # AW, TW (tragend), NT (nichttragend)
    mat: str
    @property
    def d(self): return round(min(self.x1-self.x0, self.y1-self.y0), 4)
    @property
    def richtung(self): return "x" if (self.x1-self.x0) > (self.y1-self.y0) else "y"
    @property
    def poly(self): return box(self.x0, self.y0, self.x1, self.y1)
    @property
    def z0(self): return OKRD[self.g]
    @property
    def z1(self): return UKD[self.g]

@dataclass
class Oeffnung:
    id: str; wand: str; a: float; b: float; br: float; hoehe: float  # a: Beginn entlang Wandachse, br über OKFF
    art: str            # F Fenster, FT Fenstertür, HT Haustür, IT Innentür, DG Durchgang, LS Kellerfenster mit Lichtschacht
    bez: str = ""; anschlag: str = "L"; auf: int = 1   # auf: +1 öffnet nach +normal, -1 nach -normal
    uw: float = 0.80; g: float = 0.50; sonn: bool = True
    @property
    def w(self): return next(w for w in WAENDE if w.id == self.wand)
    @property
    def rect(self):
        w = self.w
        return (self.a, w.y0, self.a+self.b, w.y1) if w.richtung == "x" else (w.x0, self.a, w.x1, self.a+self.b)
    @property
    def z0(self): return OKFF[self.w.g] + self.br
    @property
    def z1(self): return self.z0 + self.hoehe

@dataclass
class Raum:
    nr: str; name: str; g: str; poly: Polygon
    ti: float           # Norm-Innentemperatur; None = unbeheizt
    belag: str; nutz: str = "NUF 1"
    zul: float = 0; abl: float = 0; stempel: tuple = None
    @property
    def fertig(self): return self.poly.buffer(-PUTZ_I, join_style=2)
    @property
    def nrf(self): return self.fertig.area
    @property
    def lh(self): return UKD[self.g] - OKFF[self.g] - (0.015 if self.g == "EG" else 0)
    @property
    def vol(self): return self.nrf * self.lh

S, B = "KS-Planstein 20-2,0", "Stahlbeton C25/30"
def _w():
    L = []
    for g, d, m in (("EG", .175, S), ("KG", .25, B)):
        L += [Wand(f"{g}-AW-S", g, 0, 0, W, d, "AW", m), Wand(f"{g}-AW-N", g, 0, D-d, W, D, "AW", m),
              Wand(f"{g}-AW-W", g, 0, d, d, D-d, "AW", m), Wand(f"{g}-AW-O", g, W-d, d, W, D-d, "AW", m)]
        n = D-d
        L += [Wand(f"{g}-IW1", g, d, 4.935, W-d, 5.11, "TW", S),
              Wand(f"{g}-IW2", g, 7.685, d, 7.86, 4.935, "TW", S),
              Wand(f"{g}-IW3", g, 3.685, 5.11, 3.86, n, "TW", S),
              Wand(f"{g}-IW4", g, 5.96, 6.485 if g == "EG" else 6.37, 6.135, n, "TW", S),
              Wand(f"{g}-IW9", g, 12.285, 5.11, 12.40, n, "NT", S),
              Wand(f"{g}-IW10", g, 11.17, d, 11.285, 4.935, "NT", S)]
    n = D-.175
    L += [Wand("EG-IW5", "EG", 8.15, 6.37, 12.285, 6.485, "NT", S), Wand("EG-IW6", "EG", 8.035, 6.37, 8.15, n, "NT", S),
          Wand("EG-IW7", "EG", 9.41, 6.485, 9.525, n, "NT", S), Wand("EG-IW8", "EG", 8.15, 7.80, 9.41, 7.915, "NT", S)]
    L += [Wand("KG-IW5", "KG", 6.135, 6.37, 12.285, 6.485, "NT", S), Wand("KG-IW11", "KG", 5.00, .25, 5.115, 4.935, "NT", S),
          Wand("KG-IW12", "KG", 12.40, 7.10, W-.25, 7.215, "NT", S)]
    return L
WAENDE = _w()
WAND = {w.id: w for w in WAENDE}

O = Oeffnung
OEFFNUNGEN = [
    # EG Außen
    O("F01", "EG-AW-S", .93, 2.51, 0, 2.26, "FT", "Hebe-Schiebe-Tür Terrasse", "L", 1),
    O("F02", "EG-AW-S", 4.43, 2.51, 0, 2.26, "FT", "Fensterelement bodentief, 1 Flügel DK, 1 fest", "R", 1),
    O("F03", "EG-AW-S", 8.76, 1.51, .85, 1.41, "F", "Fenster einflügelig DK, Rettungsweg", "L", 1),
    O("F04", "EG-AW-S", 12.51, 1.51, .85, 1.41, "F", "Fenster einflügelig DK, Rettungsweg", "R", 1),
    O("F05", "EG-AW-W", 1.68, 2.01, 0, 2.26, "FT", "Fensterelement bodentief, 1 Flügel DK, 1 fest", "L", 1),
    O("F06", "EG-AW-W", 6.93, 1.01, 1.10, 1.16, "F", "Fenster einflügelig DK", "L", 1),
    O("F07", "EG-AW-N", 1.18, 1.51, 1.10, 1.16, "F", "Küchenfenster einflügelig DK", "L", -1),
    O("F08", "EG-AW-N", 4.40, 1.01, 1.25, 1.01, "F", "Treppenfenster Festverglasung", "L", -1),
    O("T01", "EG-AW-N", 6.53, 1.26, 0, 2.26, "HT", "Haustür RC 2, UD ≤ 1,0", "L", -1, 1.0, .0, False),
    O("F09", "EG-AW-N", 8.525, .51, 1.50, .76, "F", "WC-Fenster DK, satiniert", "L", -1),
    O("F10", "EG-AW-N", 10.40, 1.01, 1.25, 1.01, "F", "Badfenster DK, satiniert", "R", -1),
    O("F11", "EG-AW-O", 6.93, 1.51, .85, 1.41, "F", "Fenster einflügelig DK, Rettungsweg", "L", -1),
    O("F12", "EG-AW-O", 1.93, 1.01, .85, 1.41, "F", "Fenster einflügelig DK", "R", -1),
    # EG Innen (Rohbaumaß 2,135 über OKFF)
    O("T02", "EG-IW1", 6.60, .885, 0, 2.135, "IT", "Innentür", "R", -1),
    O("D01", "EG-IW1", 1.05, 2.01, 0, 2.26, "DG", "Durchgang Küche/Wohnen"),
    O("T03", "EG-IW3", 5.25, .885, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T04", "EG-IW5", 8.29, .885, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T05", "EG-IW6", 8.93, .76, 0, 2.135, "IT", "Innentür WC", "R", 1),
    O("T06", "EG-IW5", 11.30, .885, 0, 2.135, "IT", "Innentür Bad", "R", 1),
    O("T07", "EG-IW1", 10.185, .885, 0, 2.135, "IT", "Innentür", "R", -1),
    O("T08", "EG-IW1", 11.405, .76, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T09", "EG-IW9", 5.25, .885, 0, 2.135, "IT", "Innentür", "L", 1),
    # KG Außen: Kellerfenster in Lichtschächten
    O("K01F", "KG-AW-S", 1.87, 1.26, 1.10, 1.385, "LS", "Kellerfenster Notausstieg, licht ≥ 0,90 x 1,20", "L", 1, .9),
    O("K02F", "KG-AW-S", 5.90, 1.00, 1.85, .625, "LS", "Kellerfenster, Leibungsfenster", "L", 1, .9),
    O("K03F", "KG-AW-S", 9.00, 1.00, 1.85, .625, "LS", "Kellerfenster, Leibungsfenster", "L", 1, .9),
    O("K04F", "KG-AW-S", 12.80, 1.00, 1.85, .625, "LS", "Kellerfenster, Leibungsfenster", "L", 1, .9),
    O("K05F", "KG-AW-W", 7.00, 1.00, 1.85, .625, "LS", "Kellerfenster, Leibungsfenster", "L", 1, .9),
    O("K06F", "KG-AW-N", 7.95, 1.00, 1.70, .625, "LS", "Kellerfenster, Leibungsfenster", "L", -1, .9),
    O("K07F", "KG-AW-O", 5.60, 1.00, 1.85, .625, "LS", "Kellerfenster, Leibungsfenster", "L", -1, .9),
    # KG Innen
    O("T21", "KG-IW1", 3.96, .885, 0, 2.135, "IT", "Innentür Hobby", "L", -1),
    O("T22", "KG-IW1", 5.30, .885, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T23", "KG-IW1", 7.96, .885, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T24", "KG-IW1", 11.405, .76, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T25", "KG-IW3", 5.25, .885, 0, 2.135, "IT", "Innentür", "L", -1),
    O("T26", "KG-IW5", 6.30, 1.01, 0, 2.135, "IT", "Tür Technikzentrale T30-RS (Empfehlung), Schwelle 3 cm", "L", 1),
    O("T27", "KG-IW9", 5.25, .885, 0, 2.135, "IT", "Innentür Duschbad", "L", 1),
    O("T28", "KG-IW9", 7.55, .885, 0, 2.135, "IT", "Tür Hausanschlussraum", "R", 1),
]
for _o in OEFFNUNGEN:
    if _o.art in ("IT", "DG", "HT"): _o.sonn = False
    if _o.art == "LS": _o.sonn = False
OEF = {o.id: o for o in OEFFNUNGEN}
def din(o):
    """Anschlagrichtung nach DIN 107: Blick auf die Öffnungsseite (Seite, zu der der Flügel aufschlägt), Bänder links oder rechts"""
    if o.art == "DG" or "Festverglasung" in o.bez: return "–"
    l = o.anschlag == "L"; return "links" if (l == (o.auf < 0) if o.w.richtung == "x" else l == (o.auf > 0)) else "rechts"

PODEST_W = dict(x0=-1.30, y0=1.53, x1=-.20, y1=3.84, ok=-.02, stufe=.35)     # Austrittspodest vor F05, 1 Zwischenstufe
AUSKL = (4.935, 6.365, 5.96, 6.485)     # Ausklinkung Deckenkante für Lauf 2: bis Wandflucht, zur Augenseite 2 cm Fuge
TERR = (.70, -3.40, 7.60, -.20)     # Terrasse; deckt die Rinne vor F01 (Öffnung - 15 cm) mit ab
BEL_TR = .015     # Belag Treppe und Podest (Feinsteinzeug 9 mm + Dünnbett), einheitlich
RAFF = ("F01", "F02", "F03", "F04", "F05", "F06", "F11", "F12")     # Fenster mit Raffstore (Süd, West, Ost)
def fluegel(o):
    """Flügelteilung: (von, bis, Art 'HS'|'DK'|'F', Bandseite 'L'|'R') entlang der Wandkoordinate; L = kleinere Koordinate"""
    m = o.a+o.b/2
    if "Festverglasung" in o.bez: return [(o.a, o.a+o.b, "F", "")]
    if "Schiebe" in o.bez: return [(o.a, m, "HS", ""), (m, o.a+o.b, "F", "")]
    if o.art == "FT": return [(o.a, m, "DK", "L"), (m, o.a+o.b, "F", "")] if o.anschlag == "L" else [(o.a, m, "F", ""), (m, o.a+o.b, "DK", "R")]
    return [(o.a, o.a+o.b, "DK", o.anschlag)]
DA_HOCH, DA_TIEF, DA_GEF = .333, .14, .02     # Gefälledämmung Nord/Süd, i. M. 23,5 cm
OK_ABD_T = round(OK_DD+DA_TIEF+.01, 3); NA_EIN, NA_STAU = .05, .075     # Tiefpunkt Abdichtung an DA1/DA2; Einlauf Notabläufe darüber (ein Niveau), Stauhöhe
NOTAB = [("NA1", "W", .175, 1.15), ("NA2", "S", 3.935, .175), ("NA3", "S", W-3.935, .175), ("NA4", "O", W-.175, 1.15)]; OK_NA = round(OK_ABD_T+NA_EIN, 3)
ATT_OEFF = [("AT1", "S", .55, .25, .25, OK_DD, "DA1 Attikaablauf"), ("AT2", "S", W-.55, .25, .25, OK_DD, "DA2 Attikaablauf")]+[(f"AT{i+3}", s, x if s == "S" else y, .25, .25, round(OK_NA-.075, 3), n+" Notablauf") for i, (n, s, x, y) in enumerate(NOTAB)]     # Aussparungen Attika: Nr., Seite, Achse, B, H, UK, Zweck (Planungsmaß)
ANSTAU = round(NA_EIN+NA_STAU, 3)     # größte Anstauhöhe am Tiefpunkt
R = Raum
_e, _k = .175, .25
RAEUME = [
    R("E01", "Wohnen/Essen", "EG", box(_e, _e, 7.685, 4.935), 20, "Feinsteinzeug 10 mm", zul=50),
    R("E02", "Küche", "EG", box(_e, 5.11, 3.685, D-_e), 20, "Feinsteinzeug 10 mm", abl=40),
    R("E03", "Flur/Treppe", "EG", unary_union([box(3.86, 5.11, 12.285, 6.37), box(3.86, 6.36, 5.96, D-_e), box(5.95, 6.36, 6.135, 6.485)]).union(box(3.86, 5.11, 12.285, 6.37)), 20, "Feinsteinzeug 10 mm", "VF 9"),
    R("E04", "Diele", "EG", box(6.135, 6.37, 8.035, D-_e), 20, "Feinsteinzeug 10 mm", "VF 9"),
    R("E05", "Abstell/HKV", "EG", box(8.15, 6.485, 9.41, 7.375), 20, "Feinsteinzeug 10 mm", "NUF 7"),
    R("E06", "WC", "EG", box(8.15, 7.915, 9.41, D-_e), 20, "Feinsteinzeug 10 mm", "NUF 7", abl=20),
    R("E07", "Bad", "EG", box(9.525, 6.485, 12.285, D-_e), 24, "Feinsteinzeug 10 mm", "NUF 7", abl=40),
    R("E08", "Schlafen", "EG", box(11.285, _e, W-_e, 4.935), 20, "Eiche-Fertigparkett 14 mm", zul=30),
    R("E09", "Kind 1", "EG", box(7.86, _e, 11.17, 4.935), 20, "Eiche-Fertigparkett 14 mm", zul=25),
    R("E10", "Kind 2", "EG", box(12.40, 5.11, W-_e, D-_e), 20, "Eiche-Fertigparkett 14 mm", zul=25),
    R("K01", "Flur/Treppe", "KG", unary_union([box(3.86, 5.11, 12.285, 6.37), box(3.86, 6.36, 5.96, D-_k), box(5.95, 6.36, 6.135, 6.37)]), 20, "Feinsteinzeug 10 mm", "VF 9"),
    R("K02", "Technikzentrale", "KG", box(6.135, 6.485, 12.285, D-_k), None, "Feinsteinzeug R10", "TF 8"),
    R("K03", "Waschen/Trocknen", "KG", box(7.86, _k, 11.17, 4.935), 20, "Feinsteinzeug 10 mm", "NUF 7", abl=20),
    R("K04", "Duschbad", "KG", box(12.40, 5.11, W-_k, 7.10), 24, "Feinsteinzeug 10 mm", "NUF 7", abl=40),
    R("K05", "Hobby", "KG", box(_k, _k, 5.00, 4.935), 20, "Vinyl 5 mm", "NUF 1", zul=25),
    R("K06", "Lager", "KG", box(5.115, _k, 7.685, 4.935), None, "Feinsteinzeug 10 mm", "NUF 4"),
    R("K07", "Hausanschlussraum", "KG", box(12.40, 7.215, W-_k, D-_k), None, "Feinsteinzeug R10", "TF 8"),
    R("K08", "Werkraum", "KG", box(11.285, _k, W-_k, 4.935), None, "Feinsteinzeug 10 mm", "NUF 3", zul=15),
    R("K09", "Vorrat", "KG", box(_k, 5.11, 3.685, D-_k), None, "Feinsteinzeug 10 mm", "NUF 4", abl=10),
]
RAUM = {r.nr: r for r in RAEUME}
SCHACHT = dict(id="S1", x0=8.15, y0=7.45, x1=9.41, y1=7.80, wand=.075)     # Installationsschacht EG
TREPPE = dict(x0=3.86, x1=5.96, y0=6.485, lauf_b=.97, auge=.09, fuge=.035, n1=9, n2=8, podest_y=8.725)
SCHACHT2 = dict(id="S2", x0=6.135, y0=8.42, x1=6.47, y1=8.78, wand=.0125)   # Außenluftschacht Diele
DECKENLOCH = box(3.86, 6.485, 5.96, D-.25)    # Treppenöffnung in Decke über KG
def gelaende(y):
    """Geländehöhe ü. ±0,00: am Haus GOK −0,30, geradlinig auf −0,62 (Nordgrenze) und −0,45 (Südgrenze)"""
    if y > D: return GOK-(min(y, GRUND["y1"])-D)*(.62+GOK)/(GRUND["y1"]-D)
    return GOK-min(-y, -GRUND["y0"])*(.45+GOK)/(-GRUND["y0"]) if y < 0 else GOK
GRUBE = dict(x0=10.85, y0=6.53, x1=12.10, y1=7.78, t=0.63, est=0.08)    # Vertiefung Hebeanlage: t bis OK Rohsohle, est = Schutz-/Auflastplatte
GRUBE_OK = round(OKRD["KG"]-GRUBE["t"]+GRUBE["est"], 3)     # Aufstellfläche Hebeanlage
VORWAND = [  # Installationsvorwände (Geschoss, x0,y0,x1,y1, Höhe über OKFF)
    ("EG", 9.525, 6.485, 9.725, D-.175, 1.20, "Bad West"), ("EG", 8.15, 7.915, 9.41, 8.115, 1.20, "WC Süd"),
    ("EG", 12.185, 8.0, 12.285, D-.175, .60, "Wanne"), ("KG", 12.40, 6.87, W-.25, 7.10, 1.20, "Duschbad Nord"), ("KG", 12.40, 6.87, 13.20, 7.10, 2.595, "Duschbad Installationsschacht raumhoch"),
    ("EG", .175, 9.615, 3.155, D-.175, .86, "Küche Nord")]
SCH_K = dict(x0=3.155, y0=9.465, x1=3.685, y1=9.815)     # Eckschacht Küche 53/35 (außen), raumhoch
ABK_K = dict(x0=3.155, y0=9.085, x1=3.455, y1=9.465, uk=1.90)     # Abkofferung nur um Rohrverzug S9, ab +1,90 bis Decke

def waende(g): return [w for w in WAENDE if w.g == g]
def raeume(g): return [r for r in RAEUME if r.g == g]
def oeff(g): return [o for o in OEFFNUNGEN if o.w.g == g]
def wandpoly(g, z=None):
    """Wandfläche im Horizontalschnitt in Höhe z (absolut), Öffnungen abgezogen"""
    u = unary_union([w.poly for w in waende(g)])
    for o in oeff(g):
        if z is None or (o.z0 - .001 <= z <= o.z1 or o.art in ("IT", "DG", "HT", "FT")):
            u = u.difference(box(*o.rect))
    return u
def aussen(g, mit_daemm=True):
    a = (DAEMM[g] + KLEB + PUTZ_A) if mit_daemm else 0
    return box(-a, -a, W+a, D+a)

# ---- Flächen
BGF = {g: aussen(g).area for g in ("KG", "EG")}
def flaechen():
    t = TREPPE
    out = []
    for r in RAEUME:
        a = r.nrf; wofl = 0
        treppenloch = (t["x1"]-t["x0"]) * (D-_e-t["y0"])
        if r.g == "EG":
            wofl = a - (treppenloch if r.nr == "E03" else 0)      # Treppen > 3 Steigungen zählen nicht (WoFlV § 3)
        out.append(dict(nr=r.nr, name=r.name, g=r.g, a=a, lh=r.lh, v=a*r.lh, wofl=wofl, nutz=r.nutz, belag=r.belag))
    return out
WOFL = sum(x["wofl"] for x in flaechen())
NRF = {g: sum(x["a"] for x in flaechen() if x["g"] == g) for g in ("KG", "EG")}
BRI = {"KG": BGF["KG"] * (OKRD["EG"]-UK_BP), "EG": BGF["EG"] * (OK_ATT - OKRD["EG"])}
if __name__ == "__main__":
    for x in flaechen(): print(x["nr"], x["name"], round(x["a"], 2), round(x["wofl"], 2))
    print("WoFl", round(WOFL, 1), "NRF", NRF, "BGF", BGF, "BRI", BRI)

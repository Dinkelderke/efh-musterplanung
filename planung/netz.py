"""3D-Leitungsnetz aller Gewerke. Koordinaten = Rohrachse, absolute Höhe bez. OKFF EG ±0,00.
Schichtprinzip unter der Kellerdecke: Lage A (Achse −0,440) = Nord-Süd, Lage B (Achse −0,545) = Ost-West."""
import math
from dataclasses import dataclass, field
from .haus import *
A, B_ = -.440, -.545
# Schlüssel: (da, di, Bezeichnung, Material/Fabrikat)
DIM = {
 "E22": (.022, .0196, "22 x 1,2", "Edelstahl 1.4521, Viega Sanpress Inox"), "E28": (.028, .0256, "28 x 1,2", "Edelstahl 1.4521, Viega Sanpress Inox"),
 "X32": (.032, .0262, "32 x 2,9", "PE-Xa, vorgedämmte Erdleitung mit Mantelrohr"), "R16": (.016, .0116, "16 x 2,2", "PE-Xc/Al/PE-Xc, Viega Raxofix"), "R20": (.020, .0144, "20 x 2,8", "PE-Xc/Al/PE-Xc, Viega Raxofix"),
 "R25": (.025, .0196, "25 x 2,7", "PE-Xc/Al/PE-Xc, Viega Raxofix"), "R32": (.032, .0256, "32 x 3,2", "PE-Xc/Al/PE-Xc, Viega Raxofix"),
 "DN32": (.032, .0284, "DN 32", "PP, Wavin SiTech+"), "DN40": (.040, .0364, "DN 40", "PP, Wavin SiTech+"), "DN50": (.050, .0464, "DN 50", "PP, Wavin SiTech+"), "DN70": (.075, .0712, "DN 70", "PP, Wavin SiTech+"), "DN90": (.090, .0846, "DN 90", "PP, Wavin SiTech+"),
 "DN100": (.110, .1036, "DN 100", "PP, Wavin SiTech+"), "PE90": (.090, .0792, "DN 80 (90 x 5,4)", "PE 100 SDR 17"),
 "LR80": (.080, .075, "Bündel d 80", "Leerrohre FFKuS-EM-F 25/32, gebündelt"), "LR50": (.050, .042, "DN 50", "Kabelschutzrohr PE, druckwasserdicht eingeführt"),
 "CT90": (.090, .077, "DN 90", "Zehnder ComfoTube Flow 90"), "WF160": (.160, .160, "DN 160", "Wickelfalzrohr verzinkt"), "CP160": (.246, .160, "DN 160 (EPP 43 mm)", "Zehnder ComfoPipe Plus 160"),
}
SYS = {  # System: (Gewerk, Name, Farbe RGB)
 "HV": ("H", "Heizung/Kühlung Vorlauf", (200, 0, 0)), "HR": ("H", "Heizung/Kühlung Rücklauf", (0, 60, 200)),
 "PWC": ("T", "Trinkwasser kalt PWC", (0, 130, 60)), "PWH": ("T", "Trinkwasser warm PWH", (220, 60, 0)), "PWH-C": ("T", "Zirkulation PWH-C", (170, 0, 160)),
 "SW": ("A", "Schmutzwasser", (120, 70, 20)), "SWD": ("A", "Schmutzwasser-Druckleitung", (90, 40, 0)), "KON": ("A", "Kondensat/Abblaseleitung", (110, 110, 60)), "ENT": ("A", "Entlüftungsleitung", (150, 130, 90)),
 "ZUL": ("L", "Zuluft", (210, 40, 40)), "ABL": ("L", "Abluft", (190, 140, 0)), "AUL": ("L", "Außenluft", (0, 140, 80)), "FOL": ("L", "Fortluft", (130, 80, 30)),
 "ELT": ("E", "Elektrotrasse (Leerrohrbündel)", (90, 90, 90))}
@dataclass
class Leitung:
    id: str; sys: str; dim: str; pts: list; iso: float = 0.0; v: float = 0.0   # v: Volumenstrom l/s bzw. m³/h (Luft)
    von: str = ""; nach: str = ""; bem: str = ""; verb: tuple = ()             # verb: verbundene Leitungen/Geräte
    @property
    def gw(self): return SYS[self.sys][0]
    @property
    def da(self): return DIM[self.dim][0]
    @property
    def di(self): return DIM[self.dim][1]
    @property
    def r(self): return self.da/2 + self.iso
    @property
    def L(self): return sum(math.dist(a, b) for a, b in zip(self.pts, self.pts[1:]))
    @property
    def boegen(self):
        n = 0
        for a, b, c in zip(self.pts, self.pts[1:], self.pts[2:]):
            u = [y-x for x, y in zip(a, b)]; w = [y-x for x, y in zip(b, c)]
            if abs(sum(i*j for i, j in zip(u, w))) < .7*math.dist(a, b)*math.dist(b, c): n += 1
        return n
@dataclass
class Geraet:
    id: str; pos: str; name: str; gw: str; box: tuple; wart: tuple = None; typ: str = ""; bem: str = ""; rund: bool = False
FK = OKFF["KG"]
def g(id, pos, name, gw, x0, y0, z0, dx, dy, dz, wart=None, typ="", bem="", rund=False):
    return Geraet(id, pos, name, gw, (x0, y0, z0, x0+dx, y0+dy, z0+dz), wart, typ, bem, rund)
GERAETE = [
 g("KWL", "L01", "Lüftungsgerät mit WRG", "L", 6.25, 9.17, FK+1.15, .725, .57, .85, (6.25, 8.47, FK, 6.975, 9.17, FK+2.0), "Zehnder ComfoAir Q350 TR"),
 g("SD-ZUL", "L02", "Schalldämpfer Zuluft", "L", 6.51, 7.50, -.62, .42, .50, .23, None, "Zehnder ComfoWell CW-S 420"), g("SD-ABL", "L03", "Schalldämpfer Abluft", "L", 6.99, 7.50, -.62, .42, .50, .23, None, "Zehnder ComfoWell CW-S 420"),
 g("VT-ZUL", "L04", "Luftverteiler Zuluft 8 x DN 90", "L", 6.51, 7.27, -.62, .42, .23, .23, None, "Zehnder ComfoWell CW-D 420"), g("VT-ABL", "L05", "Luftsammler Abluft 8 x DN 90", "L", 6.99, 7.27, -.62, .42, .23, .23, None, "Zehnder ComfoWell CW-D 420"),
 g("SPW", "T01", "Trinkwasserspeicher 281 l", "T", 9.05, 8.88, FK+.10, .65, .75, 1.804, (9.05, 8.13, FK, 9.70, 8.75, FK+2.0), "Vaillant uniSTOR plus VIH RW 300/3 BR", "Maße nach Schwestertyp VIH R 300/3 BR"),
 g("PUF", "H03", "Pufferspeicher 100 l (Trennspeicher)", "H", 10.20, 9.15, FK+.10, .47, .47, .984, None, "Vaillant VP RW 100/3 B", rund=True),
 g("VB", "H04", "Verteilerbalken 2 Heizkreise", "H", 10.10, 9.36, -1.84, .62, .24, .09), 
 g("PG1", "H05", "Pumpengruppe HK1 EG", "H", 10.12, 9.40, -1.75, .25, .22, .40, (10.10, 8.75, FK+.60, 10.72, 9.15, FK+2.0), "DAB EVOSTA 2 40-70/180"), g("PG2", "H06", "Pumpengruppe HK2 KG", "H", 10.45, 9.40, -1.75, .25, .22, .40, None, "DAB EVOSTA 2 40-70/180"),
 g("MEH", "H02", "Hydraulikstation mit Umschaltventil und E-Heizung", "H", 10.95, 9.39, -1.90, .44, .35, .72, (10.95, 8.69, FK, 11.39, 9.39, FK+2.0), "Vaillant VWZ MEH 97/6"),
 g("MAG", "H07", "Membran-Ausdehnungsgefäß Heizung 25 l", "H", 11.94, 9.36, FK+.35, .28, .28, .491, None, "Reflex NG 25", rund=True),
 g("REF", "T02", "Membran-Ausdehnungsgefäß Trinkwasser 18 l", "T", 8.66, 9.305, FK+.37, .28, .28, .418, None, "Reflex Refix DD 18", rund=True),
 g("HWS", "T03", "Hauswasserstation (Rückspülfilter, Druckminderer)", "T", 13.72, 9.50, -2.05, .305, .20, .44, (13.3, 8.8, FK, 14.3, 9.5, FK+2.0), "Resideo HS10S 1\""),
 g("WZ", "T04", "Wasserzähler Q3=4", "T", 13.22, 9.54, -1.95, .24, .14, .20, None, "Versorger (Stadtnetze)"),
 g("ZP", "T05", "Zirkulationspumpe", "T", 8.92, 9.43, -1.27, .12, .14, .14, None, "DAB EVOSTA 2 11/85 SAN"),
 g("HEB", "A01", "Fäkalienhebeanlage in Bodenvertiefung", "A", 11.50, 6.65, GRUBE_OK, .525, .525, .53, (10.88, 7.185, GRUBE_OK, 12.09, 7.77, FK+2.0), "Jung Pumpen compli 300 E"),
 g("HKV-EG", "H08", "Heizkreisverteiler EG 11-fach im Aufputzschrank", "H", 8.18, 7.255, .25, 1.20, .12, .75, (8.15, 6.60, 0, 9.41, 7.255, 2.0), "Uponor Vario S 11x3/4 Euro"),
 g("HKV-KG", "H09", "Heizkreisverteiler KG 6-fach im Aufputzschrank", "H", 7.95, 6.485, FK+.25, .90, .13, .75, (7.95, 6.615, FK, 8.85, 7.30, FK+2.0), "Uponor Vario S 6x3/4 Euro"),
 g("ZS", "E01", "Zähler-/Verteilerschrank 1100 x 1400", "E", 14.99, 8.00, FK+.55, .25, 1.10, 1.40, (13.79, 8.00, FK, 14.99, 9.10, FK+2.0), "Hager univers Z (Zählerfeld, APZ, Verteilerfeld)"),
 g("WR", "E02", "PV-Hybridwechselrichter 10 kW", "E", 12.95, 7.215, FK+1.10, .53, .18, .60, (12.95, 7.40, FK, 13.48, 8.10, FK+2.0), "Fronius Symo GEN24 10.0 Plus"),
 g("BAT", "E03", "Batteriespeicher 7,68 kWh", "E", 13.90, 7.42, FK, .585, .298, .995, (13.90, 7.72, FK, 14.485, 8.00, FK+2.0), "BYD Battery-Box Premium HVS 7.7"),
]
GER = {x.id: x for x in GERAETE}
L = Leitung
AUSLASS = {"Z1": "x", "Z2": "y", "Z3": "x", "Z4": "x", "Z7": "y"}     # Bodenauslasskästen 350 x 130 mm: Längsrichtung
def auslass(i): p = LTG[i].pts[-1]; a, c = (.35, .13) if AUSLASS[i] == "x" else (.13, .35); return (p[0]-a/2, p[1]-c/2, p[0]+a/2, p[1]+c/2)
def _lueftung():
    o = []
    o += [L("AUL-1", "AUL", "CP160", [(6.43, 9.32, -.975), (6.43, 9.32, -.523), (6.30, 9.32, -.523), (6.30, 8.60, -.523), (6.30, 8.60, 4.15)], 0, 170, "Dachhaube AUL", "KWL", verb=("KWL",)),
          L("FOL-1", "FOL", "CP160", [(6.80, 9.59, -.975), (6.80, 9.59, -.523), (8.42, 9.59, -.523), (8.42, 7.625, -.523), (8.42, 7.625, 4.35)], 0, 170, "KWL", "Dachhaube FOL", verb=("KWL",)),
          L("ZUL-1", "ZUL", "WF160", [(6.72, 9.30, -.975), (6.72, 9.30, -.475), (6.72, 8.00, -.475)], 0, 170, "KWL", "SD-ZUL", verb=("KWL", "SD-ZUL")),
          L("ABL-1", "ABL", "WF160", [(6.975, 9.36, -1.15), (7.20, 9.36, -1.15), (7.20, 9.36, -.475), (7.20, 8.00, -.475)], 0, 170, "SD-ABL", "KWL", verb=("KWL", "SD-ABL"))]
    z = lambda id_, raum, q, x, row, pts: o.append(L(id_, "ZUL", "CT90", [(x, 7.27, A if row == 1 else B_)]+pts, 0, q, "VT-ZUL", raum, verb=("VT-ZUL",)))
    a = lambda id_, raum, q, x, row, pts: o.append(L(id_, "ABL", "CT90", [(x, 7.27, A if row == 1 else B_)]+pts, 0, q, raum, "VT-ABL", verb=("VT-ABL",)))
    z("Z5", "K05", 25, 6.57, 2, [(6.57, 6.28, B_), (4.60, 6.28, B_), (4.60, 6.28, A), (4.60, 4.92, A)])
    z("Z7", "E10", 25, 6.87, 2, [(6.87, 6.28, B_), (12.55, 6.28, B_), (12.55, 6.28, A), (12.55, 9.48, A), (12.55, 9.48, -.02)])
    z("Z4", "E08", 30, 6.77, 2, [(6.77, 6.17, B_), (12.05, 6.17, B_), (12.05, 6.17, A), (12.05, 4.72, A), (12.05, 4.72, B_), (14.90, 4.72, B_), (14.90, 4.72, -.02)])
    z("Z1", "E01", 25, 6.57, 1, [(6.57, 6.17, A), (6.57, 6.17, B_), (4.72, 6.17, B_), (4.72, 6.17, A), (4.72, 4.70, A), (4.72, 4.70, B_), (.45, 4.70, B_), (.45, 4.70, -.02)])
    z("Z2", "E01", 25, 6.67, 1, [(6.67, 6.06, A), (6.67, 6.06, B_), (7.56, 6.06, B_), (7.56, 6.06, A), (7.56, 2.50, A), (7.56, 2.50, -.02)])
    z("Z3", "E09", 25, 6.77, 1, [(6.77, 5.95, A), (6.77, 5.95, B_), (8.20, 5.95, B_), (8.20, 5.95, A), (8.20, 4.80, A), (8.20, 4.80, -.02)])
    z("Z6", "K08", 15, 6.87, 1, [(6.87, 5.84, A), (6.87, 5.84, B_), (11.90, 5.84, B_), (11.90, 5.84, A), (11.90, 4.92, A)])
    a("A1", "E02", 40, 7.05, 1, [(7.05, 5.73, A), (7.05, 5.73, B_), (3.555, 5.73, B_), (3.555, 5.73, A), (3.555, 9.62, A), (3.555, 9.62, 2.30), (3.555, 9.465, 2.30)])
    a("A6", "K09", 10, 7.15, 1, [(7.15, 5.62, A), (7.15, 5.62, B_), (3.67, 5.62, B_)])
    a("A5", "K03", 20, 7.25, 1, [(7.25, 5.73, A), (7.25, 5.73, B_), (9.30, 5.73, B_), (9.30, 5.73, A), (9.30, 4.92, A)])
    a("A4", "K04", 40, 7.35, 1, [(7.35, 5.62, A), (7.35, 5.62, B_), (12.42, 5.62, B_)])
    a("A2", "E07", 40, 7.35, 2, [(7.35, 7.00, B_), (9.02, 7.00, B_), (9.02, 7.00, A), (9.02, 7.54, A), (9.02, 7.54, 2.30), (9.54, 7.54, 2.30)])
    a("A3", "E06", 20, 7.25, 2, [(7.25, 6.88, B_), (8.76, 6.88, B_), (8.76, 6.88, A), (8.76, 7.54, A), (8.76, 7.54, 2.30), (8.76, 7.93, 2.30)])
    return o
def _heizung():
    i28, i22 = .030, .020; h = []
    P = lambda *a, **k: h.append(L(*a, **k))
    P("H-WPV", "HV", "E28", [(11.90, 9.68, -.95), (11.90, 9.50, -.95), (11.30, 9.50, -.95), (11.30, 9.50, -1.18)], i28, .239, "H-WPVa", "MEH", verb=("MEH", "H-WPVa"))
    P("H-WPVa", "HV", "X32", [(14.30, 10.82, -.05), (14.30, 10.82, -.95), (11.90, 10.82, -.95), (11.90, 9.68, -.95)], i28, .239, "WP", "H-WPV", verb=("H-WPV",))
    P("H-WPRa", "HR", "X32", [(11.55, 9.68, -1.15), (11.55, 11.02, -1.15), (14.80, 11.02, -1.15), (14.80, 10.82, -1.15), (14.80, 10.82, -.05)], i28, .239, "H-WPR", "WP", verb=("H-WPR",))
    P("H-WPR", "HR", "E28", [(10.80, 9.44, -2.70), (11.55, 9.44, -2.70), (11.55, 9.44, -1.15), (11.55, 9.68, -1.15)], i28, .239, "T RL", "H-WPRa", verb=("H-PUR", "H-SPR", "H-WPRa"))
    P("H-PUV", "HV", "E28", [(11.05, 9.50, -1.90), (11.05, 9.50, -2.05), (10.62, 9.50, -2.05)], i28, .239, "MEH", "PUF", verb=("MEH", "PUF"))
    P("H-PUR", "HR", "E28", [(10.65, 9.44, -2.70), (10.80, 9.44, -2.70)], i28, .239, "PUF", "T RL", verb=("PUF", "H-WPR", "H-SPR"))
    P("H-SPV", "HV", "E28", [(11.10, 9.66, -1.18), (11.10, 9.66, -.80), (9.80, 9.66, -.80), (9.80, 9.66, -1.75), (9.80, 9.40, -1.75), (9.70, 9.40, -1.75)], i28, .239, "MEH", "SPW", verb=("MEH", "SPW"))
    P("H-SPR", "HR", "E28", [(9.70, 9.08, -2.55), (10.80, 9.08, -2.55), (10.80, 9.44, -2.55), (10.80, 9.44, -2.70)], i28, .239, "SPW", "T RL", verb=("SPW", "H-WPR"))
    P("H-VBV", "HV", "E28", [(10.22, 9.55, -2.05), (9.97, 9.55, -2.05), (9.97, 9.55, -1.81), (10.10, 9.55, -1.81)], i28, .24, "PUF", "VB", verb=("PUF", "VB"))
    P("H-VBR", "HR", "E28", [(10.10, 9.38, -1.81), (9.97, 9.38, -1.81), (9.97, 9.38, -2.70), (10.22, 9.38, -2.70)], i28, .24, "VB", "PUF", verb=("PUF", "VB"))
    P("H1V", "HV", "E28", [(10.18, 9.48, -1.35), (10.18, 9.48, B_), (9.78, 9.48, B_), (9.78, 9.48, A), (9.78, 7.31, A), (9.78, 7.31, B_), (9.32, 7.31, B_), (9.32, 7.31, .25)], i28, 0, "PG1", "HKV-EG", verb=("PG1", "HKV-EG"))
    P("H1R", "HR", "E28", [(8.24, 7.31, .25), (8.24, 7.31, B_), (8.24, 7.18, B_), (9.88, 7.18, B_), (9.88, 7.18, A), (9.88, 9.37, A), (9.88, 9.37, B_), (10.305, 9.37, B_), (10.305, 9.48, B_), (10.305, 9.48, -1.35)], i28, 0, "HKV-EG", "PG1", verb=("PG1", "HKV-EG"))
    P("H2V", "HV", "E22", [(10.51, 9.48, -1.35), (10.51, 9.48, A), (10.51, 6.55, A), (10.51, 6.55, B_), (9.36, 6.55, B_), (9.36, 6.55, -2.45), (8.85, 6.55, -2.45)], i22, 0, "PG2", "HKV-KG", verb=("PG2", "HKV-KG"))
    P("H2R", "HR", "E22", [(8.85, 6.55, -2.20), (9.25, 6.55, -2.20), (9.25, 6.55, B_), (9.25, 6.85, B_), (10.635, 6.85, B_), (10.635, 6.85, A), (10.635, 9.48, A), (10.635, 9.48, -1.35)], i22, 0, "HKV-KG", "PG2", verb=("PG2", "HKV-KG"))
    P("H-MAG", "HR", "E22", [(11.55, 9.44, -2.35), (11.94, 9.44, -2.35)], 0, 0, "H-WPR", "MAG", verb=("H-WPR", "MAG"))
    return h
def _trinkwasser():
    c, w, t = .013, .020, []
    P = lambda *a, **k: t.append(L(*a, **k))
    P("C1", "PWC", "R32", [(13.00, 10.25, -1.45), (13.00, 9.62, -1.45), (13.00, 9.62, -1.85), (14.20, 9.62, -1.85), (14.20, 9.62, B_), (12.22, 9.62, B_)], c, 0, "Hausanschluss", "T1", verb=("HWS", "WZ", "C2", "C9"))
    P("C2", "PWC", "R32", [(12.22, 9.62, B_), (10.00, 9.62, B_)], c, 0, "T1", "T2", verb=("C1", "C3", "C10", "C9"))
    P("C3", "PWC", "R32", [(10.00, 9.62, B_), (10.00, 9.62, A), (10.00, 8.45, A)], c, 0, "T2", "T3", verb=("C2", "C4", "C11", "C10"))
    P("C4", "PWC", "R25", [(10.00, 8.45, A), (10.00, 6.76, A)], c, 0, "T3", "T4", verb=("C3", "C5", "C12", "C11"))
    P("C5", "PWC", "R25", [(10.00, 6.76, A), (10.00, 5.50, A)], c, 0, "T4", "T5", verb=("C4", "C6", "C13", "C12"))
    P("C6", "PWC", "R25", [(10.00, 5.50, A), (10.00, 5.50, B_), (3.12, 5.50, B_), (3.12, 5.50, A), (3.12, 9.68, A), (3.12, 9.68, .35), (1.95, 9.68, .35)], c, 0, "T5", "Küche", verb=("C5", "C13"))
    P("C7", "PWC", "R20", [(3.12, 9.68, .35), (3.12, 10.17, .35)], c, 0, "C6", "Außenzapfstelle Nord", verb=("C6",))
    P("C9", "PWC", "R16", [(12.22, 9.62, B_), (12.22, 8.85, B_), (12.22, 8.85, .60)], c, 0, "T1", "Wanne", verb=("C1", "C2"))
    P("C10", "PWC", "R25", [(10.00, 9.62, B_), (9.63, 9.62, B_), (9.63, 9.62, -.90), (8.80, 9.62, -.90), (8.80, 9.62, -2.72), (8.80, 9.30, -2.72), (9.05, 9.30, -2.72)], c, 0, "T2", "SPW", verb=("C2", "C3", "SPW", "REF"))
    P("C11", "PWC", "R25", [(10.00, 8.45, A), (10.00, 8.45, B_), (9.57, 8.45, B_), (9.57, 8.45, .62)], c, 0, "T3", "Bad Vorwand", verb=("C3", "C4", "C15", "C16"))
    P("C15", "PWC", "R20", [(9.57, 8.45, .50), (9.57, 7.06, .50), (9.57, 7.06, 1.10), (9.67, 7.06, 1.10)], c, 0, "C11", "Dusche EG / WC", verb=("C11", "C16", "C18"))
    P("C18", "PWC", "R16", [(9.57, 8.05, .50), (9.28, 8.05, .50), (9.28, 8.05, .95)], c, 0, "C15", "WC EG", verb=("C15",))
    P("C16", "PWC", "R16", [(9.57, 8.45, .62), (9.57, 9.15, .62), (9.57, 9.15, .55), (9.40, 9.15, .55)], c, 0, "C11", "HWB WC", verb=("C11", "C19", "C20"))
    P("C19", "PWC", "R16", [(9.57, 8.85, .62), (9.57, 8.85, .55), (9.67, 8.85, .55)], c, 0, "C16", "Waschtisch EG Becken Süd", verb=("C16",))
    P("C20", "PWC", "R16", [(9.57, 9.15, .62), (9.57, 9.45, .62), (9.57, 9.45, .55), (9.67, 9.45, .55)], c, 0, "C16", "Waschtisch EG Becken Nord", verb=("C16",))
    P("C12", "PWC", "R20", [(10.00, 6.76, A), (10.00, 6.76, -.73), (11.85, 6.76, -.73), (11.85, 7.055, -.73), (12.50, 7.055, -.73), (12.50, 7.055, -2.40), (14.86, 7.055, -2.40), (14.86, 7.055, -1.875), (14.86, 6.96, -1.875)], c, 0, "T4", "Duschbad KG", verb=("C4", "C5"))
    P("C13", "PWC", "R20", [(10.00, 5.50, A), (10.00, 4.87, A), (10.00, 4.87, -1.95), (9.92, 4.87, -1.95)], c, 0, "T5", "Waschmaschine", verb=("C5", "C6", "C17"))
    P("C17", "PWC", "R16", [(10.00, 4.87, -1.95), (10.00, 4.87, -2.10), (10.875, 4.87, -2.10), (10.875, 4.87, -1.95)], c, 0, "C13", "Ausguss", verb=("C13",))
    P("W1", "PWH", "R25", [(9.375, 9.30, -1.071), (9.375, 9.30, -.90), (9.375, 8.75, -.90), (10.10, 8.75, -.90), (10.10, 8.75, A), (10.10, 8.68, A)], w, 0, "SPW", "TW1", verb=("SPW", "W2", "W9"))
    P("W2", "PWH", "R25", [(10.10, 8.68, A), (10.10, 8.35, A)], w, 0, "TW1", "TW2", verb=("W1", "W3", "W9", "W11"))
    P("W3", "PWH", "R25", [(10.10, 8.35, A), (10.10, 6.68, A)], w, 0, "TW2", "TW3", verb=("W2", "W4", "W11", "W12"))
    P("W4", "PWH", "R20", [(10.10, 6.68, A), (10.10, 5.40, A)], w, 0, "TW3", "TW4", verb=("W3", "W5", "W12", "W13"))
    P("W5", "PWH", "R16", [(10.10, 5.40, A), (10.10, 5.40, B_), (3.00, 5.40, B_), (3.00, 5.40, A), (3.00, 9.68, A), (3.00, 9.68, .25), (1.95, 9.68, .25)], w, 0, "TW4", "Küche", verb=("W4", "W13", "Z-C1"))
    P("W9", "PWH", "R16", [(10.10, 8.68, A), (10.10, 8.68, B_), (12.12, 8.68, B_), (12.12, 9.00, B_), (12.12, 9.00, A), (12.22, 9.00, A), (12.22, 9.00, .60)], w, 0, "TW1", "Wanne", verb=("W1", "W2"))
    P("W11", "PWH", "R20", [(10.10, 8.35, A), (10.10, 8.35, B_), (9.655, 8.35, B_), (9.655, 8.35, .35)], w, 0, "TW2", "Bad Vorwand", verb=("W2", "W3", "W15", "W16"))
    P("W15", "PWH", "R16", [(9.655, 8.35, .35), (9.57, 8.35, .35), (9.57, 6.91, .35), (9.57, 6.91, 1.10), (9.67, 6.91, 1.10)], .009, 0, "W11", "Dusche EG", verb=("W11", "W16"))
    P("W16", "PWH", "R16", [(9.655, 8.35, .35), (9.655, 8.35, .80), (9.57, 8.35, .80), (9.57, 8.65, .80), (9.67, 8.65, .80), (9.67, 8.65, .55)], .009, 0, "W11", "Waschtisch EG Becken Süd", verb=("W11", "W15", "W17"))
    P("W17", "PWH", "R16", [(9.57, 8.65, .80), (9.57, 9.25, .80), (9.67, 9.25, .80), (9.67, 9.25, .55)], .009, 0, "W16", "Waschtisch EG Becken Nord", verb=("W16",))
    P("W12", "PWH", "R20", [(10.10, 6.68, A), (10.10, 6.68, -.65), (11.95, 6.68, -.65), (11.95, 7.055, -.65), (12.64, 7.055, -.65), (12.64, 7.055, -2.28), (14.71, 7.055, -2.28), (14.71, 7.055, -1.875), (14.71, 6.96, -1.875)], w, 0, "TW3", "Duschbad KG", verb=("W3", "W4"))
    P("W13", "PWH", "R16", [(10.10, 5.40, A), (10.10, 4.87, A), (10.10, 4.87, -1.80), (10.725, 4.87, -1.80), (10.725, 4.87, -1.95)], .009, 0, "TW4", "Ausguss", verb=("W4", "W5"))
    P("Z-C1", "PWH-C", "R16", [(3.00, 9.68, .25), (2.88, 9.68, .25), (2.88, 9.68, A), (2.88, 5.30, A), (2.88, 5.30, B_), (10.20, 5.30, B_), (10.20, 5.30, A), (10.20, 8.25, A), (10.20, 8.25, B_), (8.98, 8.25, B_), (8.98, 9.50, B_), (8.98, 9.50, -1.60), (8.98, 9.30, -1.60), (9.05, 9.30, -1.60)], w, 0, "Küche", "SPW", verb=("W5", "ZP", "SPW"))
    return t
def _abwasser():
    s = []
    P = lambda *a, **k: s.append(L(*a, **k))
    P("S1", "SW", "DN100", [(9.47, 7.71, -.665), (9.47, 10.25, -.692)], 0, 0, "Entlüftung", "Grundleitung Nord", "Gefälle 1,1 %", verb=("S2", "S3", "S4", "S5", "S6", "S7"))
    P("S2", "SW", "DN50", [(9.82, 6.95, -.16), (9.82, 6.95, -.640), (9.47, 6.95, -.645), (9.47, 7.71, -.655)], 0, 0, "Dusche EG", "S1", verb=("S1", "S7"))
    P("S3", "SW", "DN90", [(9.62, 8.00, .23), (9.62, 8.00, -.655), (9.47, 8.15, -.669)], 0, 0, "WC Bad", "S1", verb=("S1",))
    P("S4", "SW", "DN90", [(8.95, 8.02, .23), (8.95, 8.02, -.655), (9.47, 8.52, -.6735)], 0, 0, "WC EG", "S1", verb=("S1",))
    P("S5", "SW", "DN70", [(9.62, 9.05, .50), (9.62, 9.05, -.665), (9.62, 9.15, -.667), (9.47, 9.30, -.673)], 0, 0, "Waschtisch EG + HWB", "S1", verb=("S1", "S11", "S12"))
    P("S6", "SW", "DN50", [(11.95, 8.90, -.08), (11.95, 8.90, -.630), (9.62, 8.90, -.660), (9.47, 9.05, -.665)], 0, 0, "Badewanne", "S1", verb=("S1",))
    P("S7", "ENT", "DN100", [(9.47, 7.71, -.665), (9.29, 7.71, -.660), (9.29, 7.71, 3.75)], 0, 0, "S1", "Dachentlüfter", verb=("S1", "S2", "D2"))
    P("S8", "SW", "DN70", [(3.30, 9.665, .45), (3.30, 9.665, -.70), (3.30, 10.25, -.71)], 0, 0, "Küche", "Grundleitung Nord", verb=("S9", "S8a"))
    P("S9", "ENT", "DN70", [(3.30, 9.665, .45), (3.30, 9.665, 1.95), (3.30, 9.24, 2.375), (3.30, 9.24, 3.75)], 0, 0, "S8", "Dachentlüfter", verb=("S8", "S8a"))
    P("S8a", "SW", "DN70", [(1.90, 9.665, .475), (3.30, 9.665, .447)], 0, 0, "Spüle/GSP", "S8", verb=("S8", "S9"))
    P("G1", "SW", "DN100", [(12.95, 7.02, -2.745), (11.76, 7.02, -2.769), (11.76, 7.02, -3.225)], 0, 0, "WC/WT Duschbad KG", "HEB", "Zulauf senkrecht DN 100", verb=("HEB",))
    P("G6", "SW", "DN50", [(13.75, 7.02, -2.50), (13.75, 7.02, -2.700), (12.95, 7.02, -2.725)], 0, 0, "Waschtisch KG", "G1", "in Vorwand", verb=("G1",))
    P("S10", "SW", "DN50", [(9.40, 9.24, .49), (9.56, 9.24, .480), (9.62, 9.18, .476)], 0, 0, "Handwaschbecken", "S12", verb=("S12",))
    P("S11", "SW", "DN50", [(9.62, 8.75, .48), (9.62, 9.05, .47)], 0, 0, "Waschtisch EG Becken Süd", "S5", verb=("S5", "S12"))
    P("S12", "SW", "DN50", [(9.62, 9.35, .48), (9.62, 9.18, .4743), (9.62, 9.05, .47)], 0, 0, "Waschtisch EG Becken Nord + HWB", "S5", verb=("S5", "S10"))
    P("G2", "SW", "DN50", [(14.40, 6.70, -3.119), (14.40, 6.86, -3.121), (11.90, 6.90, -3.147), (11.90, 6.90, -3.225)], 0, 0, "Dusche KG", "HEB", "im Bodenaufbau, Zulauf senkrecht DN 50", verb=("HEB",))
    P("G3", "SW", "DN50", [(10.80, 4.87, -2.695), (10.80, 4.87, -3.125), (10.80, 6.00, -3.1365), (10.95, 6.15, -3.139)], 0, 0, "Ausguss", "G7", "im Bodenaufbau", verb=("G7", "G4"))
    P("G4", "SW", "DN50", [(9.70, 4.87, -2.45), (9.70, 4.87, -3.118), (9.70, 5.15, -3.121), (10.70, 6.15, -3.1365), (10.95, 6.15, -3.139)], 0, 0, "Waschmaschine", "G7", "im Bodenaufbau", verb=("G7", "G3"))
    P("G5", "SW", "DN50", [(BA1[0], BA1[1], -3.114), (10.95, 6.72, -3.162)], 0, 0, "Bodenablauf Technik", "G7", "im Bodenaufbau", verb=("G7",))
    P("G7", "SW", "DN70", [(10.95, 6.15, -3.141), (10.95, 6.72, -3.147), (10.95, 6.72, -3.565), (11.50, 6.91, -3.575)], 0, 0, "G3/G4/G5", "HEB", "Sammelleitung, Zulauf waagerecht DN 100, 180 mm über Behältersohle", verb=("G3", "G4", "G5", "HEB"))
    P("N1", "KON", "DN32", [(6.60, 9.665, -1.83), (6.60, 9.665, -2.89), (BA1[0]-.19, 9.665, -2.915), (BA1[0]-.19, BA1[1], -2.925), (BA1[0]-.08, BA1[1], -2.928)], 0, 0, "Siphon L01", "BA1", "Kondensat, freier Auslauf über BA1", verb=("KWL",))
    P("N2", "KON", "DN40", [(11.05, 9.665, -1.95), (11.05, 9.665, -2.20), (8.97, 9.665, -2.222), (8.97, 9.665, -2.915), (8.97, BA1[1], -2.925), (BA1[0]+.08, BA1[1], -2.928)], 0, 0, "Trichter SV Heizung (H02)", "BA1", "Abblaseleitung SV Heizung", verb=("MEH", "N3"))
    P("N3", "KON", "DN40", [(9.20, 9.665, -1.03), (9.20, 9.665, -2.22)], 0, 0, "Trichter Sicherheitsgruppe T23", "N2", "Abblaseleitung SV Trinkwasser", verb=("N2",))
    P("D1", "SWD", "PE90", [(11.72, 6.80, -3.225), (11.72, 6.80, -3.12), (11.72, 6.585, -3.12), (12.04, 6.585, -3.12), (12.04, 6.585, -.47), (12.20, 6.585, -.47), (12.20, 8.30, -.475), (12.20, 8.30, -1.30), (12.20, 10.25, -1.32)], .009, 0, "HEB", "Kontrollschacht", "Rückstauschleife Sohle −0,51 über RSE −0,65", verb=("HEB",))
    P("D2", "ENT", "DN70", [(11.56, 6.72, -3.225), (11.56, 6.72, -3.10), (11.56, 6.58, -3.10), (11.56, 6.58, -.56), (11.56, 7.42, -.555), (9.29, 7.42, -.545), (9.29, 7.71, -.545)], 0, 0, "HEB", "S7", verb=("HEB", "S7"))
    return s
WPA = dict(x0=14.00, y0=10.60, b=1.10, t=.45, h=.765, z0=GOK+.25)   # Außeneinheit
BA1 = (8.75, 9.00)                                              # Bodenablauf Technikzentrale
RINNE = [  # Kabelrinnen 100x60, (Punkte Achse)
 ("R1", [(15.10, 8.65, -.77), (12.06, 8.65, -.77), (12.06, 7.95, -.77), (7.60, 7.95, -.77)])]
def _elektro():
    return [L("E-ST", "ELT", "LR80", [(8.22, 7.85, -.77), (8.22, 7.63, -.77), (8.22, 7.63, 3.45)], 0, 0, "Rinne R1", "EG / Dach (PV-DC)", "Steigtrasse im Schacht S1"),
            L("E-WP", "ELT", "LR50", [(15.00, 9.55, -.95), (15.00, 10.82, -.97), (15.00, 10.82, -.05)], 0, 0, "Zählerschrank", "WP Außeneinheit", "Zuleitung F1, Rohrende gasdicht verschlossen"),
            L("E-BUS", "ELT", "LR50", [(14.80, 9.55, -.95), (14.80, 10.68, -.97), (14.80, 10.68, -.05)], 0, 0, "Regler", "WP Außeneinheit", "eBUS, Rohrende gasdicht verschlossen")]
LEITUNGEN = _lueftung()+_heizung()+_trinkwasser()+_abwasser()+_elektro()
LTG = {l.id: l for l in LEITUNGEN}

"""Entwässerung nach DIN EN 12056 / DIN 1986-100: SW, Hebeanlage, RW, Notentwässerung, Rigole."""
import math
import numpy as np
from .netz import *
DU = {"Dusche EG": .8, "WC Bad": 2.0, "WC EG": 2.0, "Waschtisch EG Süd": .5, "Waschtisch EG Nord": .5, "Handwaschbecken": .5, "Badewanne": .8, "Spüle": .8, "Geschirrspüler": .8,
      "Dusche KG": .8, "WC KG": 2.0, "Waschtisch KG": .5, "Waschmaschine": .8, "Ausguss": .8, "Bodenablauf Technik": .8}
AN = {"S2": ["Dusche EG"], "S3": ["WC Bad"], "S4": ["WC EG"], "S5": ["Waschtisch EG Süd", "Waschtisch EG Nord", "Handwaschbecken"], "S11": ["Waschtisch EG Süd"], "S12": ["Waschtisch EG Nord", "Handwaschbecken"], "S10": ["Handwaschbecken"], "S6": ["Badewanne"], "S8a": ["Spüle", "Geschirrspüler"], "S8": ["Spüle", "Geschirrspüler"],
      "G1": ["WC KG", "Waschtisch KG"], "G6": ["Waschtisch KG"], "G2": ["Dusche KG"], "G3": ["Ausguss"], "G4": ["Waschmaschine"], "G5": ["Bodenablauf Technik"], "G7": ["Ausguss", "Waschmaschine", "Bodenablauf Technik"]}
KB = .5
def qww(l): 
    s = sum(DU[x] for x in l); return max(KB*math.sqrt(s), max(DU[x] for x in l)), s
def voll(di, J, kb=1e-3, nu=1.31e-6):
    """Vollfüllung nach Prandtl-Colebrook: (Q l/s, v m/s)"""
    v = -2*math.log10(2.51*nu/(di*math.sqrt(2*9.81*di*J))+kb/(3.71*di))*math.sqrt(2*9.81*di*J)
    return v*math.pi*di*di/4*1000, v
def teil(q, di, J):
    """Füllungsgrad h/d und Geschwindigkeit bei Teilfüllung (Bretting/geometrisch)"""
    Qv, vv = voll(di, J); lo, hi = .001, .94
    for _ in range(60):
        h = (lo+hi)/2; qv = .46-.5*math.cos(math.pi*h)+.04*math.cos(2*math.pi*h)
        if qv*Qv < q: lo = h
        else: hi = h
    th = 2*math.acos(1-2*h); A = di*di/8*(th-math.sin(th))
    return h, q/1000/A
def gefaelle(l):
    """kleinstes Gefälle der liegenden Abschnitte (Neigung < 45°)"""
    g = [abs(b[2]-a[2])/math.dist(a[:2], b[:2]) for a, b in zip(l.pts, l.pts[1:]) if math.dist(a[:2], b[:2]) > .05 and abs(b[2]-a[2]) < math.dist(a[:2], b[:2])]
    return min(g) if g else None
ALLE_S1 = ["Dusche EG", "WC Bad", "WC EG", "Handwaschbecken", "Waschtisch EG Süd", "Waschtisch EG Nord", "Badewanne"]
KGL = ["Dusche KG", "WC KG", "Waschtisch KG", "Waschmaschine", "Ausguss", "Bodenablauf Technik"]
# --- Hebeanlage Jung compli 300 E [A1]
PK = ([15, 19, 22, 24, 28, 29, 30], [7, 6, 5, 4, 3, 2, 1])      # Q m³/h, H m
def heb():
    d = LTG["D1"]; q, s = qww(KGL); zmax = max(p[2] for p in d.pts); hg = zmax-(GRUBE_Z+.18)
    def hv(Q):
        w = Q/3600/(math.pi*d.di**2/4); lam, _ = _l(w, d.di); return (lam*d.L/d.di + 1.5+2.2+d.boegen*.4+1.0)*w*w/19.62 + 5.5*lam/d.di*w*w/19.62      # RV 2,2; Schieber/Eintritt 1,5; Austritt 1
    lo, hi = 5., 30.
    H = lambda Q: float(np.interp(Q, *PK))
    for _ in range(60):
        m = (lo+hi)/2
        if hg+hv(m) < H(m): lo = m
        else: hi = m
    w = m/3600/(math.pi*d.di**2/4)
    return dict(q=q, sdu=s, hg=hg, hv=hv(m), H=hg+hv(m), Q=m, w=w, L=d.L, inh=math.pi*d.di**2/4*d.L*1000, bog=d.boegen, zmax=zmax, sohle=zmax-d.di/2)
from .hydraulik_basis import lam_col
def _l(w, d): return lam_col(w, d, .1e-3, 1.31e-6)
GRUBE_Z = GRUBE_OK
# Unbelüftete Anschlussleitungen DIN EN 12056-2 Tab. 4/5, System I (Sekundärquelle, am Original zu prüfen): Nennweite → max. Q_ww l/s; L ≤ 4 m, Höhenunterschied ≤ 1 m, höchstens 3 Bögen 90°, J ≥ 1 %
QUNB = {"DN 50": .80, "DN 70": 1.50, "DN 90": 2.25, "DN 100": 2.50}; UNB = ("S2", "S3", "S4", "S5", "S10", "S11", "S12", "S6", "G2", "G3", "G4", "G5", "G6", "G7")
def unbelueftet(i):
    l = LTG[i]; q = qww(AN[i])[0]; dz = l.pts[0][2]-l.pts[-1][2]; bog = sum(math.degrees(math.acos(max(-1, min(1, sum((y-x)*(w-v) for x, y, v, w in zip(a, b, b, c))/math.dist(a, b)/math.dist(b, c))))) for a, b, c in zip(l.pts, l.pts[1:], l.pts[2:]))/90
    return dict(q=q, qmax=QUNB[DIM[l.dim][2]], L=l.L, dz=dz, bog=bog, J=gefaelle(l))
HEB = heb()
TA = {}
for i, l in AN.items():
    q, s = qww(l); J = gefaelle(LTG[i])
    r = dict(id=i, l=l, du=s, q=q, dim=DIM[LTG[i].dim][2], di=LTG[i].di, J=J, L=LTG[i].L, von=LTG[i].von, nach=LTG[i].nach)
    if J: r["hd"], r["v"] = teil(q, LTG[i].di, J)
    TA[i] = r
qs, ds = qww(ALLE_S1); QT = qs; Js = gefaelle(LTG["S1"])
TA["S1"] = dict(id="S1", l=ALLE_S1, du=ds, q=QT, dim="DN 100", di=LTG["S1"].di, J=Js, L=LTG["S1"].L, von="Entlüftung", nach="Grundleitung")
TA["S1"]["hd"], TA["S1"]["v"] = teil(QT, LTG["S1"].di, Js)
# --- Außenanlagen (Koordinaten Haus-System)
SW_SCHACHT = dict(x=9.47, y=14.80, ds=round(gelaende(14.80), 2), sohle=-1.57, dn=800)   # Kontrollschacht DN 800 vor der Grenze
GL = dict(J=.02, dn="DN 150 PVC-U KG 2000 (160 x 4,9)", di=.1502)
_a = ALLE_S1+["Spüle", "Geschirrspüler"]; QGL = qww(_a)[0]+HEB["Q"]/3.6; GL["hd"], GL["v"] = teil(QGL, GL["di"], GL["J"]); GL["q"] = QGL
RW = dict(A=(W+2*(.20)-.6)*(D+2*.20-.6), C=1.0, hoch=165.1)
RW["A"] = 166.0
RW["q5"] = R55*RW["C"]*RW["A"]/1e4; RW["q100"] = R5100*RW["A"]/1e4; RW["not"] = (R5100-R55*RW["C"])*RW["A"]/1e4
RW["ab"] = 2*4.5; RW["nab"] = len(NOTAB)*2.5
FALL = [("RR1", -.32, .60), ("RR2", W+.32, .60)]             # Außenliegende Fallrohre DN 100 Südwest/Südost
RIG = dict(b=1.6, h=.60, l=None, s=.95, x0=5.0, y0=-11.6, ok=-1.45, kf=KF_BODEN, fz=1.2)
def rigole():
    """Rechteck-Kunststoffkörperrigole, Nachweis über T = 100 a (enthält Überflutungsnachweis)"""
    D_ = [5, 10, 15, 30, 60, 120, 240, 480, 720, 1440]
    # bekannt: 5 min 696,7 l/(s·ha) = 20,9 mm; 60 min 45,0 mm; 1440 min 101 mm → doppelt-logarithmische Interpolation
    hN = np.exp(np.interp(np.log(D_), np.log([5, 60, 1440]), np.log([20.9, H100_60, H100_1440])))
    Au = RW["A"]*1.0; L = 1.0
    def noetig(L):
        As = RIG["b"]*L; Vm = -9
        for d, h in zip(D_, hN):
            qzu = Au*h/1000; qs = (As+(RIG["b"]+L)*2*RIG["h"]/2)*RIG["kf"]*.5*d*60      # kf/2 ungesättigt
            V = (qzu-qs)*RIG["fz"]; 
            if V > Vm: Vm, dm = V, d
        return Vm, dm
    while RIG["b"]*L*RIG["h"]*RIG["s"] < noetig(L)[0]: L += .8
    v, d = noetig(L)
    return dict(L=L, V=RIG["b"]*L*RIG["h"]*RIG["s"], Verf=v, D=d, tab=list(zip(D_, [float(x) for x in hN])), t_leer=v*1000/((RIG["b"]*L+(RIG["b"]+L)*RIG["h"])*RIG["kf"]*.5*1000)/3600)
RIG.update(rigole()); RIG["l"] = RIG["L"]
# Erdleitungen außen (Bezeichnung, System, Punkte (x,y,z Sohle), Dimension)
ERDLTG = [("GL1", "SW", [(9.47, 10.25, -.75), (9.47, 10.85, -1.35), (9.47, 14.40, -1.48)], "DN 150 PVC-U"), ("GL2", "SW", [(3.30, 10.25, -.75), (3.30, 10.85, -1.35), (3.30, 14.80, -1.45), (9.07, 14.80, -1.52)], "DN 100 PVC-U"),
    ("GLD", "SWD", [(12.20, 10.25, -1.36), (12.20, 13.60, -1.37), (9.80, 14.60, -1.43)], "DN 80 PE 100 90 x 5,4"), ("AK", "SW", [(9.47, 15.20, -1.57), (9.47, 16.50, -1.596), (9.47, 19.0, -1.646)], "DN 150 PVC-U"),
    ("RW1", "RW", [(-.32, .42, -.90), (-.32, -9.0, -1.03), (4.2, -10.8, -1.08), (5.0, -10.8, -1.09)], "DN 125 PVC-U"), ("RW2", "RW", [(W+.32, .42, -.90), (W+.32, -9.0, -1.03), (12.4, -10.8, -1.08), (11.6, -10.8, -1.09)], "DN 125 PVC-U")]
if __name__ == "__main__":
    for t in TA.values(): print(t["id"], t["dim"], "DU %.1f q %.2f J %s hd %s v %s" % (t["du"], t["q"], round(t["J"]*100, 2) if t["J"] else "-", round(t.get("hd", 0), 2), round(t.get("v", 0), 2)))
    print(HEB); print(RW); print(RIG)
    print("frei bis HGW", RIG["ok"]-RIG["h"]-HGW)

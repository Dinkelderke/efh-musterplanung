"""Heizung/Kälte: Rohrnetz, Pumpen, Abgleich, Wärmeerzeuger, Speicher, MAG, Schall."""
import math
import numpy as np
from .fbh import *
from .netz import LEITUNGEN, LTG, DIM, WPA, GER
G9 = 9.81
ZETA = {"Bogen 90°": .7, "T-Stück Abzweig": 1.3, "Kugelhahn": .3, "Behälteranschluss": 1.5}     # Standardwerte, am Herstellerblatt zu prüfen
def lam_col(w, d, k, nu):
    Re = w*d/nu
    if Re < 2320: return 64/Re, Re
    l = .03
    for _ in range(40): l = (-2*math.log10(2.51/(Re*math.sqrt(l))+k/(3.71*d)))**-2
    return l, Re
def strecke(l, v, zeta_extra=0, k=1.5e-6, nu=.80e-6, rho=RHO):
    w = v/1000/(math.pi*l.di**2/4); lam, Re = lam_col(w, l.di, k, nu); R = lam/l.di*rho*w*w/2
    z = l.boegen*ZETA["Bogen 90°"]+zeta_extra
    return dict(id=l.id, dim=DIM[l.dim][2], v=v, L=l.L, w=w, Re=Re, lam=lam, R=R, bog=l.boegen, zeta=z, dpr=R*l.L, dpz=z*rho*w*w/2, dp=R*l.L+z*rho*w*w/2, von=l.von, nach=l.nach, di=l.di)
VHK = {"EG": summe("EG"), "KG": summe("KG")}
for i in ("H1V", "H1R"): LTG[i].v = VHK["EG"]["v"]
for i in ("H2V", "H2R"): LTG[i].v = VHK["KG"]["v"]
LTG["H-VBV"].v = LTG["H-VBR"].v = VHK["EG"]["v"]+VHK["KG"]["v"]
VWP = .239                                            # l/s = 860 l/h
T_EX = {"H-WPV": 0, "H-WPR": 1.3, "H-PUV": 1.5, "H-PUR": 1.5, "H-SPV": 1.5, "H-SPR": 1.5+1.3, "H-VBV": 1.5+1.3, "H-VBR": 1.5+1.3, "H1V": .6, "H1R": .6, "H2V": .6, "H2R": .6, "H-WPVa": .3, "H-WPRa": .3}
TS = {l.id: strecke(l, l.v, T_EX.get(l.id, 0), k=7e-6 if l.dim == "X32" else 1.5e-6) for l in LEITUNGEN if l.gw == "H" and l.v}
DP_RV = 2000.; DP_WMZ = 1500.                         # Annahme: Rückflussverhinderer 20 mbar, Schmutzfänger/Luftabscheider 15 mbar
def kreis_dp(g):
    a, b = ("H1V", "H1R") if g == "EG" else ("H2V", "H2R")
    t = [("Verteiler Vorlauf "+a, TS[a]["dp"]), ("Verteiler Rücklauf "+b, TS[b]["dp"]), ("Pufferanbindung H-VBV + H-VBR", TS["H-VBV"]["dp"]+TS["H-VBR"]["dp"]),
         ("Pumpengruppe: Rückflussverhinderer", DP_RV), ("Schmutzfänger/Luftabscheider", DP_WMZ)]
    k = max((k for k in KR if k["g"] == g), key=lambda k: k["dpges"])
    t += [(f"Heizkreis {k['id']} ({k['L']:.0f} m)", k["dpk"]), (f"Verteilerventile {k['id']}", k["dpv"])]
    return t, sum(x[1] for x in t), k
# --- Pumpenkennlinie DAB EVOSTA 2 40-70/180 (maximale Drehzahl) [H5]
DAB = ([0, .3, .6, .9, 1.8, 2.4, 3.0, 3.6], [6.9, 6.9, 5.8, 5.1, 3.4, 2.4, 1.6, .8])
DABZ = ([0, .1, .2, .3, .4, .5, .6], [1.1, 1.0, .87, .73, .58, .40, .23])
def hmax(V, c=DAB): return float(np.interp(V, *c))
def pumpe(g):
    t, dp, k = kreis_dp(g); V = VHK[g]["V"]; H = dp/(RHO*G9)
    lo, hi = .05, 1.0                                 # Drehzahlverhältnis nach Affinitätsgesetz
    for _ in range(60):
        n = (lo+hi)/2
        if n*n*hmax(V/n) < H: lo = n
        else: hi = n
    lo, hi = V, 3.6                                   # Schnittpunkt Anlagenkennlinie mit Maximalkennlinie
    for _ in range(60):
        q = (lo+hi)/2
        if H*(q/V)**2 < hmax(q): lo = q
        else: hi = q
    return dict(g=g, teile=t, dp=dp, V=V, H=H, n=n, qmax=q, hqmax=hmax(q), krit=k["id"], hmaxV=hmax(V), phyd=dp*V/3600)
PU = {g: pumpe(g) for g in ("EG", "KG")}
# --- Erzeugerkreis (Pumpe in der Wärmepumpe, Restförderhöhe 600 mbar bei 860 l/h) [H1]
DP_WT = 10000.                                       # Annahme Glattrohr-WT 100 mbar bei 860 l/h
ERZ = dict(heiz=sum(TS[i]["dp"] for i in ("H-WPVa", "H-WPV", "H-PUV", "H-PUR", "H-WPR", "H-WPRa"))+DP_WMZ, tww=sum(TS[i]["dp"] for i in ("H-WPVa", "H-WPV", "H-SPV", "H-SPR", "H-WPR", "H-WPRa"))+DP_WMZ+DP_WT, frei=60000.)
# --- Wärmeerzeuger
WP = dict(name="Vaillant aroTHERM plus VWL 35/8.1 A 230 V", a_7=4.26, cop_7=3.04, a2=3.17, cop2=4.07, a7=2.00, cop7=4.92, k35=4.89, eer=4.76, lw=52.7, lwn=45.0, pmax=5.4, imax=14.3)
SLOPE = .10                                          # kW/K Leistungsabfall unter −7 °C, Annahme
def qwp(t): return WP["a_7"]+(t+7)*SLOPE
HG = 15.0                                            # Heizgrenztemperatur
TWW = dict(pers=4, l60=25, spez=25*4.186*50/3600)    # kWh/(P·d)
TWW["nutz"] = TWW["pers"]*TWW["spez"]; TWW["sp"] = 1.40; 
E_HEIZ = 9.0
def bivalenz():
    from .trinkwasser import ZIRK
    phi = GEB["phi"]/1000; tww = (TWW["nutz"]+TWW["sp"]+ZIRK["qd"])/24
    f_sp = 24/(24-2)                                 # 2 h/d netzorientierte Steuerung/Abtauung als Reserve
    P = (phi+tww)*f_sp
    last = lambda t: (phi*(HG+5-t-0)/(HG+5-TE) if False else phi*(20-t)/(20-TE)+tww)
    lo, hi = -15., 5.
    for _ in range(60):
        m = (lo+hi)/2
        if qwp(m) < last(m)*f_sp: lo = m
        else: hi = m
    biv = m; q93 = qwp(TE)
    return dict(phi=phi, tww=tww, fsp=f_sp, P=P, biv=biv, q=q93, stab=max(P-q93, 0), zirk=ZIRK["qd"])
# --- Wasserinhalt, MAG
def anlage():
    vr = sum(math.pi*l.di**2/4*l.L*1000 for l in LEITUNGEN if l.gw == "H")
    vf = sum(k["L"] for k in KR)*math.pi*DI**2/4*1000
    t = [("Fußbodenheizkreise", vf), ("Verteilleitungen", vr), ("Pufferspeicher VP RW 100/3 B", 100.), ("Wärmeübertrager VIH RW 300/3 BR", 20.4), ("Hydraulikstation MEH 97/6", 8.), ("Wärmepumpe", 1.5)]
    V = sum(x[1] for x in t); e = .0171              # Ausdehnung 10 → 60 °C (ρ 999,7/983,2)
    Ve = V*e; Vv = max(.005*V, 3.); h = 1.0-(-2.6)     # höchster Punkt HKV EG über MAG
    p0 = max(h/10+.3, 1.0); pe = 3-.5; Vn = (Ve+Vv)*(pe+1)/(pe-p0); Vist = 25+10
    pa = (pe+1)/(1+Ve*(pe+1)/(Vist*(p0+1)))-1
    return dict(t=t, V=V, e=e, Ve=Ve, Vv=Vv, h=h, p0=p0, pe=pe, Vn=Vn, Vist=Vist, pa=pa, spez=V/WP["a_7"], abtau=100+8)
ANL = anlage()
# --- Schall
from .basis import GRUND
def schall():
    x, y = WPA["x0"]+WPA["b"]/2, WPA["y0"]+WPA["t"]/2; o = []
    for n, s in (("Nord (Straße)", GRUND["y1"]-y), ("Ost (Nachbar)", GRUND["x1"]-x), ("West (Nachbar)", x-GRUND["x0"])):
        for z, lw, kr, irw in (("Tag, Volllast", WP["lw"], 6, 55), ("Nacht, reduziert", WP["lwn"], 0, 40), ("Nacht, Volllast (ungünstig)", WP["lw"], 0, 40)):
            o.append(dict(ort=n, s=s, zeit=z, lw=lw, dom=6-3, k0=3, kr=kr, lr=lw+6-20*math.log10(s)-11+kr, irw=irw))
    return o
SCH = schall()
KUEHL_P = sum(c["phi"] for c in KK)
QA = dict(gt=2400.)                                  # Gradtagzahl Kd/a, Annahme
QA["qh"] = GEB["phi"]/(20-TE)*24*QA["gt"]/1000*.75   # nutzbare Gewinne pauschal 25 %, Annahme
if __name__ == "__main__":
    for t in TS.values(): print(t["id"], t["dim"], "v%.3f L%.1f w%.2f R%.0f z%.1f dp%.0f" % (t["v"], t["L"], t["w"], t["R"], t["zeta"], t["dp"]))
    for p in PU.values(): print(p)
    print(ERZ); print(bivalenz()); print(ANL); print([(s["ort"], s["zeit"], round(s["lr"], 1)) for s in SCH]); print("Kühl", KUEHL_P, QA)

"""Bauteilaufbauten, U-Werte, Feuchte, Erdreich nach DIN EN ISO 13370, sommerlicher Wärmeschutz."""
import math
from .haus import *
RSI = {"w": .13, "d": .10, "b": .17}; RSE = .04
# Schicht: (Bezeichnung, d [m], λ [W/mK], µ, ρ [kg/m³])
BT = {
 "AW": dict(name="Außenwand EG (WDVS)", art="w", rse=.04, s=[("Gipsputz", .015, .51, 10, 1200), ("KS-Planstein 20-2,0", .175, 1.1, 15, 2000), ("Klebemörtel", .01, 1.0, 25, 1800), ("Mineralwolle-Putzträgerplatte WLS 035", .18, .035, 1, 100), ("Unterputz + mineral. Oberputz", .01, 1.0, 20, 1800)]),
 "DA": dict(name="Flachdach, extensiv begrünt", art="d", rse=.04, s=[("Gipsputz", .015, .51, 10, 1200), ("Stahlbeton C25/30", .20, 2.3, 100, 2400), ("Bitumen-Dampfsperrbahn mit Alu-Einlage", .004, .17, 375000, 1100), ("PIR-Gefälledämmung 023, i. M.", .235, .023, 60, 30), ("Bitumenbahnen 2-lagig, wurzelfest", .009, .17, 50000, 1100)]),
 "KW": dict(name="Kellerwand erdberührt", art="w", rse=0, s=[("Gipsputz", .015, .51, 10, 1200), ("Stahlbeton C25/30", .25, 2.3, 100, 2400), ("PMBC 2-lagig (DIN 18533-3)", .004, .17, 20000, 1100), ("XPS-Perimeterdämmung 036", .12, .036, 100, 33)]),
 "BP": dict(name="Bodenplatte KG", art="b", rse=0, s=[("Bodenbelag Feinsteinzeug", .010, 1.3, 200, 2300), ("Zementestrich CT-F4 mit Heizrohr", .070, 1.4, 25, 2000), ("Trittschalldämmung EPS DES 035 (Klett)", .030, .035, 40, 20), ("EPS DEO 035, 2-lagig mit Installationsebene", .120, .035, 60, 20), ("Abdichtung Bitumenbahn KSK/G200 S4 Al", .004, .17, 375000, 1100), ("Stahlbeton C25/30", .25, 2.3, 100, 2400), ("XPS 300 036, lastabtragend", .12, .036, 100, 33)]),
 "DK": dict(name="Decke über KG", art="b", rse=.17, s=[("Bodenbelag Parkett/Fliese", .014, .17, 50, 700), ("Zementestrich CT-F4 mit Heizrohr", .066, 1.4, 25, 2000), ("Trittschalldämmung EPS DES 035 (Klett)", .030, .035, 40, 20), ("EPS DEO 035", .050, .035, 60, 20), ("Stahlbeton C25/30", .22, 2.3, 100, 2400)]),
 "IT": dict(name="Innenwand tragend 17,5", art="w", rse=.13, s=[("Gipsputz", .015, .51, 10, 1200), ("KS-Planstein 20-2,0", .175, 1.1, 15, 2000), ("Gipsputz", .015, .51, 10, 1200)]),
 "IN": dict(name="Innenwand nichttragend 11,5", art="w", rse=.13, s=[("Gipsputz", .015, .51, 10, 1200), ("KS-Planstein 12-1,8", .115, .99, 15, 1800), ("Gipsputz", .015, .51, 10, 1200)]),
}
def r_wert(k): return sum(s[1]/s[2] for s in BT[k]["s"])
def u_wert(k): return 1/(RSI[BT[k]["art"]] + r_wert(k) + BT[k]["rse"])
U = {k: u_wert(k) for k in BT}
UF, UT, UKF = .80, 1.0, .90
DUWB = .05
AG_ = W*D; P_ = 2*(W+D); B_ = AG_/(.5*P_)
LG, Z = 2.0, GOK - OKRD["KG"]      # Erdreich λ, Tiefe Bodenplatte unter Gelände
def u_erd():
    """DIN EN ISO 13370 beheizter Keller: (U_bf, U_bw)"""
    w = AWD["KG"] + DAEMM["KG"]
    dt = w + LG*(.17 + r_wert("BP") + .04); dw = LG*(.13 + r_wert("KW") + .04)
    if dt + .5*Z < B_: ubf = 2*LG/(math.pi*B_+dt+.5*Z)*math.log(math.pi*B_/(dt+.5*Z)+1)
    else: ubf = LG/(.457*B_+dt+.5*Z)
    ubw = 2*LG/(math.pi*Z)*(1+.5*dt/(dt+Z))*math.log(Z/dw+1)
    return ubf, ubw, dt, dw
UBF, UBW, DT, DW = u_erd()

def glaser(k, ti=20, phii=.5, te=-5, phie=.8):
    """Tauperiode DIN 4108-3 (90 d). Rückgabe: Tauwasser kg/m² je Grenzschicht, Temperaturen"""
    ps = lambda t: 610.5*math.exp(17.269*t/(237.3+t)) if t >= 0 else 610.5*math.exp(21.875*t/(265.5+t))
    s = BT[k]["s"]; R = .25 + r_wert(k) + .04; q = (ti-te)/R; T = [ti-q*.25]; sd = [0]
    for _, d, l, mu, _r in s: T.append(T[-1]-q*d/l); sd.append(sd[-1]+max(mu*d, 1e-4))
    pi, pe = phii*ps(ti), phie*ps(te); p = [pi+(pe-pi)*x/sd[-1] for x in sd]
    kond = [i for i in range(1, len(T)-1) if p[i] > ps(T[i])]
    if not kond: return 0.0, T, None
    i = max(kond, key=lambda i: p[i]-ps(T[i])); d0 = 2e-10
    g = d0*((pi-ps(T[i]))/sd[i] - (ps(T[i])-pe)/(sd[-1]-sd[i]))
    return max(g*90*86400, 0), T, i

def fRsi_wand(u): return 1 - u*.25     # ungestörter Bereich, Rsi 0,25

def sommer():
    """Vereinfachter Nachweis: S_vorh je Raum; S_zul-Kennwerte am Original zu prüfen."""
    out = []
    for nr in ("E01", "E08", "E09", "E10", "E02"):
        r = RAUM[nr]; aw = [(o.b*o.hoehe, o.id in RAFF) for o in OEFFNUNGEN if o.w.typ == "AW" and o.art in ("F", "FT") and r.poly.buffer(.2).contains(box(*o.rect).centroid)]
        A = sum(a for a, _ in aw); A0 = sum(a for a, m in aw if not m); s = ((A-A0)*.25+A0)*.50/r.nrf
        out.append(dict(nr=nr, name=r.name, aw=A, aw0=A0, ag=r.nrf, fwg=A/r.nrf, svorh=s))
    return out
if __name__ == "__main__":
    for k in BT: print(k, round(U[k], 3), "Tauwasser", round(glaser(k)[0], 3), glaser(k)[2])
    print("Ubf %.3f Ubw %.3f dt %.2f dw %.2f B' %.2f z %.2f" % (UBF, UBW, DT, DW, B_, Z)); print(sommer())

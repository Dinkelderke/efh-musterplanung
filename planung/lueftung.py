"""Lüftung nach DIN 1946-6: Konzept, Kanalnetz, Druckverlust, Abgleich, Schall."""
import math
import numpy as np
from .netz import *
RHO_L, NU_L = 1.2, 1.5e-5
ANE = NRF["EG"]+sum(RAUM[n].nrf for n in ("K01", "K03", "K04", "K05", "K08", "K09"))
def q_nl(a): return -.002*a*a+1.15*a+11
LK = dict(A=ANE, nl=q_nl(ANE), rl=.7*q_nl(ANE), il=1.3*q_nl(ANE), fl=.3*q_nl(ANE))
QZ = sum(l.v for l in LEITUNGEN if l.sys == "ZUL" and l.dim == "CT90"); QAB = sum(l.v for l in LEITUNGEN if l.sys == "ABL" and l.dim == "CT90")
LK["inf"] = .5*.05*sum(r.vol for r in RAEUME)*1.0; LK["vol"] = sum(r.vol for r in RAEUME)
def kanal(l, eps=.15e-3):
    w = l.v/3600/(math.pi*l.di**2/4); Re = w*l.di/NU_L
    if l.dim == "CT90": R = 1.7*(l.v/45)**1.8; z = .45                  # Herstellerwert 1,7 Pa/m bei 45 m³/h [L2], hochgerechnet
    else: R = .3164/Re**.25/l.di*RHO_L*w*w/2*1.15; z = .30
    zs = l.boegen*z; pz = zs*RHO_L*w*w/2
    return dict(id=l.id, v=l.v, w=w, L=l.L, bog=l.boegen, R=R, zeta=zs, dpr=R*l.L, dpz=pz, dp=R*l.L+pz, von=l.von, nach=l.nach, sys=l.sys, dim=l.dim)
LT = {l.id: kanal(l) for l in LEITUNGEN if l.gw == "L"}
DP_AUS, DP_FILT, DP_HAUBE, DP_SD, DP_VT = 8., 0., 12., 5., 6.       # Pa Annahmen: Auslass offen, Haube, Schalldämpfer, Verteiler
def netz(s):
    k = [t for t in LT.values() if t["sys"] == s and t["dim"] == "CT90"]
    m = max(t["dp"] for t in k)
    for t in k: t["drossel"] = m-t["dp"]; t["dpaus"] = DP_AUS+t["drossel"]; t["krit"] = t["dp"] == m
    st = LT["ZUL-1" if s == "ZUL" else "ABL-1"]["dp"]; au = LT["AUL-1" if s == "ZUL" else "FOL-1"]["dp"]
    teile = [("Dachhaube", DP_HAUBE), ("Außen-/Fortluftleitung", au), ("Anschlussleitung", st), ("Schalldämpfer", DP_SD), ("Verteiler", DP_VT), ("ungünstigster Kanal "+next(t["id"] for t in k if t["krit"]), m), ("Ventil/Auslass offen", DP_AUS)]
    return dict(k=k, teile=teile, dp=sum(x[1] for x in teile))
LN = {s: netz(s) for s in ("ZUL", "ABL")}
# Schall: Herstellerwerte Lw bei 200 m³/h/50 Pa ~ 52/42 dB(A) (interpoliert zwischen 25 und 100 Pa, gekennzeichnet) [L1]
LWG = {"ZUL": 52.0, "ABL": 42.0}; DS = {"ZUL": 9.0, "ABL": 9.0}
def schall():
    o = []
    for s in ("ZUL", "ABL"):
        qg = QZ if s == "ZUL" else QAB
        for t in LN[s]["k"]:
            l = LTG[t["id"]]; rn = l.nach if s == "ZUL" else l.von; r = RAUM[rn]
            ds = DS[s]; teilg = 10*math.log10(qg/t["v"]); rohr = min(t["L"]*.5, 6); umlenk = min(t["bog"]*1.0, 6); muend = 10.
            ant = 10*math.log10(sum(1 for x in LN[s]["k"] if (LTG[x["id"]].nach if s == "ZUL" else LTG[x["id"]].von) == rn))
            lw = LWG[s]-ds-teilg-rohr-umlenk-muend+ant; A = .16*r.vol/.5; lp = lw+10*math.log10(4/A)
            o.append(dict(id=t["id"], raum=rn, name=r.name, lw=lw, lp=lp, teilg=teilg, rohr=rohr, umlenk=umlenk, muend=muend, ds=ds, A=A, grenz=25 if r.nutz.startswith("NUF 1") else 30))
    return o
LS = schall()
# Überströmung
UEB = [("E01", 50, "Durchgang D01 (offen) + T02"), ("E08", 30, "T08"), ("E09", 25, "T07"), ("E10", 25, "T09"), ("E07", 40, "T06"), ("E06", 20, "T05"), ("K05", 25, "T21"), ("K03", 20, "T23"), ("K04", 40, "T27"), ("K08", 15, "T24"), ("K09", 10, "T25")]
def spalt(q): return q/3600/(.6*math.sqrt(2*1.5/RHO_L))/.80*1000        # Türspalt mm bei 1,5 Pa, Breite 0,80 m
if __name__ == "__main__":
    print(LK, QZ, QAB)
    for t in LT.values(): print(t["id"], t["v"], "L%.1f b%d w%.2f dp%.1f" % (t["L"], t["bog"], t["w"], t["dp"]), "dr %.1f" % t.get("drossel", 0))
    for s in LN: print(s, LN[s]["dp"], LN[s]["teile"])
    for x in LS: print(x["id"], x["raum"], round(x["lp"], 1), x["grenz"])
    print([(a, round(spalt(b), 1)) for a, b, _ in UEB])

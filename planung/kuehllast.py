"""Kühllast: gekennzeichnetes Näherungsverfahren – stündliches Ein-Kapazitäten-Modell (RC, periodisch
eingeschwungen, 14 Tage identischer Auslegungstag) mit Klarhimmelstrahlung nach Ineichen/Perez (pvlib)."""
import math, functools
from .heizlast import *
FC, G = .25, .50               # Raffstore, Verglasung
TI_K = 26.0
ALB = .2
AZ = {"S": 180, "N": 0, "W": 270, "O": 90, "H": 180}
NUTZ = {  # (Personen, [Stunden], Geräte W/m² Tag, Geräte W/m² Nacht) – Annahme
 "E01": (4, range(12, 23), 5, 1), "E02": (1, range(11, 14), 8, 4), "E08": (2, list(range(22, 24))+list(range(0, 7)), 2, 1),
 "E09": (1, range(14, 24), 4, 1), "E10": (1, range(14, 24), 4, 1)}
@functools.lru_cache
def strahlung():
    import pandas as pd, pvlib
    loc = pvlib.location.Location(51.92, 7.68, "Etc/GMT-1", 57); t = pd.date_range("2026-07-21", periods=24, freq="h", tz="Etc/GMT-1") + pd.Timedelta("30min")
    sp = loc.get_solarposition(t); cs = loc.get_clearsky(t, linke_turbidity=3.5); out = {}
    for k, az in AZ.items():
        p = pvlib.irradiance.get_total_irradiance(0 if k == "H" else 90, az, sp.apparent_zenith, sp.azimuth, cs.dni, cs.ghi, cs.dhi, albedo=ALB)
        out[k] = [float(max(x, 0)) for x in p.poa_global.fillna(0)]
    return out
def t_aussen(h): return TE_KUEHL - 6 + 6*math.cos((h-15)/24*2*math.pi)      # Max 32 °C um 15 Uhr, Amplitude 6 K
def cm_raum(r):
    """wirksame Speicherfähigkeit Wh/K: Umschließungsflächen, wirksame Dicke 10 cm bzw. Estrich"""
    p = r.poly; aw = p.length*r.lh; 
    return (aw*.10*1800*.28 + p.area*.066*2000*.28 + p.area*.10*2400*.28)*.75
def raumkuehl(r, kuehlen=True, nacht=False):
    S = strahlung(); H = sum(b["a"]*(b["u"]+DUWB) for b in bauteile(r) if b["kat"] == "e")
    fe = [b for b in bauteile(r) if b["kat"] == "e" and b["bt"].startswith("F")]; op = [b for b in bauteile(r) if b["kat"] == "e" and b["bt"] in ("AW", "DA")]
    pers, std, gt, gn = NUTZ[r.nr]; C = cm_raum(r); Hv = Hv0 = .34*(max(r.zul, 0) + .1*r.vol)
    G_ = []
    for h in range(24):
        sol = sum(b["a"]*.7*G*(FC if S[b["ori"]][h] > 150 and b["ori"] != "N" else 1)*S[b["ori"]][h] for b in fe)      # Rahmenanteil 0,3
        opak = sum(b["a"]*b["u"]*.04*.6*S[b["ori"]][h] for b in op)
        inn = (70*pers if h in std else 0) + r.nrf*(gt if 7 <= h < 23 else gn)
        G_.append((sol, opak, inn))
    A = 6.0*(r.poly.length*r.lh+2*r.poly.area)*.6    # Kopplung Speicher–Luft W/K
    tm = 25.; res = []
    for tag in range(14):
        res = []
        for h in range(24):
            ta = t_aussen(h); sol, opak, inn = G_[h]; q_l = .5*inn+.3*sol; q_m = .5*inn+.7*sol+opak
            ql = q_l
            Hv = Hv0+(.34*2*r.vol if nacht and (h >= 22 or h < 7) and ta < tm and tm > 22 else 0)      # Fensterlüftung n = 2 1/h
            Pk = H*(ta-TI_K)+Hv*(ta-TI_K)+A*(tm-TI_K)+ql
            if not kuehlen or Pk < 0: Pk = 0
            tl = (H*ta+Hv*ta+A*tm+ql-Pk)/(H+Hv+A)
            tm = tm + (A*(tl-tm)+q_m)/C
            res.append(dict(h=h, ta=ta, sol=sol, opak=opak, inn=inn, pk=Pk, tl=tl, tm=tm))
    mx = max(res, key=lambda x: x["pk"])
    return dict(r=r, H=H, Hv=Hv0, C=C, A=A, std=res, phi=mx["pk"], h=mx["h"], tmax=max(x["tl"] for x in res), solmax=max(x["sol"] for x in res))
def einfach(r):
    """Kontrollweg: quasistationär ohne Speicherung = Obergrenze"""
    S = strahlung(); k = KL[r.nr]
    return max(x["sol"]+x["opak"]+x["inn"]+(k["H"]+k["Hv"])*(x["ta"]-TI_K) for x in k["std"])
KL = {n: raumkuehl(RAUM[n]) for n in NUTZ}
KL_FREI = {n: raumkuehl(RAUM[n], False) for n in NUTZ}
KL_NACHT = {n: raumkuehl(RAUM[n], False, True) for n in NUTZ}      # ohne Kühlung, mit Nachtlüftung n = 2 1/h
KL_GES = max(sum(KL[n]["std"][h]["pk"] for n in KL) for h in range(24))
if __name__ == "__main__":
    for n, k in KL.items(): print(n, round(k["phi"]), "W h", k["h"], round(k["phi"]/k["r"].nrf, 1), "W/m² einfach", round(einfach(k["r"])), "frei tmax", round(KL_FREI[n]["tmax"], 1), "sol", round(k["solmax"]))
    print("ges", round(KL_GES)); print({k: round(max(v)) for k, v in strahlung().items()})

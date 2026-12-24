"""Fußbodenheizung/-kühlung nach DIN EN 1264: Verlegegeometrie, Leistung, Hydraulik, Abgleich."""
import math
import numpy as np
from shapely.geometry import LineString
from .kuehllast import *
LMIN = .5                        # l/min Mindestdurchfluss je Kreis (ablesbar am Durchflussmesser)
TV = 32.0; SIG_MIN = 4.0         # Auslegungs-Vorlauf, kleinste Spreizung
DA, S_R = .016, .002; DI = DA-2*S_R
TVK = 18.0                       # Kühl-Vorlauf (Tauregelung)
RHO, CP = 995., 4180.
NU = {"H": .80e-6, "K": 1.03e-6}
# --- DIN EN 1264-2 Tabellen (Sekundärquelle, am Original zu prüfen)
_RT = [0, .05, .10, .15]; _AT = [1.23, 1.188, 1.156, 1.134]
_T = [.05, .075, .10, .15, .20, .225, .30, .375]
_AD = [[1.013, 1.021, 1.029, 1.040, 1.046, 1.049, 1.053, 1.056], [1.013, 1.019, 1.025, 1.034, 1.040, 1.043, 1.049, 1.051],
       [1.012, 1.016, 1.022, 1.029, 1.035, 1.038, 1.044, 1.046], [1.011, 1.014, 1.018, 1.024, 1.030, 1.033, 1.039, 1.042]]
SU, LE = .045, 1.2
def faktoren(T, R):
    aB = (1/10.8+SU/1.0)/(1/10.8+SU/LE+R); aT = float(np.interp(R, _RT, _AT)); mT = 1-T/.075
    aD = float(np.interp(R, _RT, [np.interp(T, _T, z) for z in _AD])); mD = 250*(DA-.020)
    return dict(aB=aB, aT=aT, mT=mT, aD=aD, mD=mD, KH=6.7*aB*aT**mT*aD**mD)
RL = {"Eiche-Fertigparkett 14 mm": .10, "Feinsteinzeug 10 mm": .01, "Vinyl 5 mm": .03, "Feinsteinzeug R10": .01}
def kh_kuehl(T, R):
    """Kühlung DIN EN 1264-5 vereinfacht: Reihenwiderstand 1/αK (6,5) statt 1/αH (10,8)"""
    return 1/(1/faktoren(T, R)["KH"] + 1/6.5 - 1/10.8)

# ---------------- Geometrie
def spirale(x0, y0, x1, y1, T, corner, trans=False):
    """bifilare Schnecke; Rückgabe (Vorlauf-, Rücklaufpolylinie) als eine durchgehende Linie"""
    w, h = x1-x0, y1-y0
    if trans: w, h = h, w
    def sp(a0):
        P = []; a = a0; first = True
        while w-2*a > .02 and h-2*a > .02:
            if not first: P.append((a, a))
            else: P.append((a if a0 == 0 else a, a)); first = False
            P += [(w-a, a), (w-a, h-a)]
            if w-2*a > T*.9 and h-a > a+2*T*.98:
                P += [(a, h-a), (a, a+2*T)]
            else: break
            a += 2*T
        return P
    A, B_ = sp(0), sp(T)
    pts = A + B_[::-1]
    out = []
    for u, v in pts:
        if trans: u, v = v, u
        X = x0+u if corner[1] == "W" else x1-u; Y = y0+v if corner[0] == "S" else y1-v
        out.append((X, Y))
    return out
def laenge(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
def paar(path, d=.025):
    l = LineString(path); a = l.offset_curve(d, join_style=2); b = l.offset_curve(-d, join_style=2)
    return list(a.coords), list(b.coords)
def kreis(path, zone, T, corner, trans):
    s = spirale(*zone, T, corner, trans); path = list(path)
    if trans:
        xc = zone[2]-T/2 if corner[1] == "E" else zone[0]+T/2; ye = zone[3]+.02 if corner[0] == "N" else zone[1]-.02
        path += [(xc, path[-1][1]), (xc, ye)]
    else:
        yc = zone[1]+T/2 if corner[0] == "S" else zone[3]-T/2; xe = zone[2]+.02 if corner[1] == "E" else zone[0]-.02
        path += [(path[-1][0], yc), (xe, yc)]
    q = [path[0]]
    for i in range(1, len(path)):
        if math.dist(q[-1], path[i]) > .004: q.append(path[i])
    path = [q[0]]+[q[i] for i in range(1, len(q)-1) if abs((q[i][0]-q[i-1][0])*(q[i+1][1]-q[i][1])-(q[i][1]-q[i-1][1])*(q[i+1][0]-q[i][0])) > 1e-9]+[q[-1]]
    a, b = paar(path)
    # freie Enden ohne Überkreuzung zuordnen
    def bau(u, v): return u + s + v[::-1]
    c1, c2 = bau(a, b), bau(b, a)
    k1, k2 = LineString(c1).is_simple, LineString(c2).is_simple
    c = c1 if (k1 and (not k2 or laenge(c1) <= laenge(c2))) else c2
    return c
HKV = {"EG": dict(x0=8.18, x1=9.38, y=7.375, z=OKFF["EG"]+.25, raum="E05", n=11), "KG": dict(x0=8.00, x1=8.80, y=6.485, z=OKFF["KG"]+.25, raum="K02", n=6)}
def _eg():
    X = lambda i: 8.27+.10*i; y0 = 7.25
    return [
     ("HK01", "E06", [(X(0), y0), (X(0), 6.30), (7.95, 6.30), (7.95, 9.30), (8.195, 9.30)], (8.24, 8.18, 9.34, 9.74), .10, "NW", False),
     ("HK02", "E04", [(X(1), y0), (X(1), 6.20), (7.85, 6.20), (7.85, 6.50)], (6.56, 6.60, 7.75, 9.70), .15, "SE", True),
     ("HK03", "E02", [(X(2), y0), (X(2), 6.10), (3.62, 6.10), (3.62, 5.6)], (.86, 5.22, 3.52, 9.12), .15, "SE", False),
     ("HK04", "E01", [(X(3), y0), (X(3), 6.00), (7.10, 6.00), (7.10, 4.80), (3.2, 4.80)], (.26, .26, 2.68, 4.50), .15, "NE", True),
     ("HK05", "E01", [(X(4), y0), (X(4), 5.90), (7.20, 5.90), (7.20, 4.70), (5.6, 4.70)], (2.80, .26, 5.12, 4.50), .15, "NE", True),
     ("HK06", "E01", [(X(5), y0), (X(5), 5.80), (7.30, 5.80), (7.30, 4.62)], (5.24, .26, 7.42, 4.50), .15, "NE", True),
     ("HK07", "E09", [(X(6), y0), (X(6), 5.77), (10.6, 5.77), (10.6, 4.90)], (7.96, .26, 11.07, 4.76), .20, "NE", True),
     ("HK08", "E08", [(X(7), y0), (X(7), 5.87), (11.60, 5.87), (11.60, 4.68)], (11.36, .26, 13.24, 4.56), .15, "NW", True),
     ("HK09", "E08", [(X(8), y0), (X(8), 5.97), (11.80, 5.97), (11.80, 4.74), (13.0, 4.74)], (13.36, .26, 15.24, 4.56), .15, "NW", True),
     ("HK10", "E10", [(X(9), y0), (X(9), 6.09), (12.55, 6.09), (12.55, 5.6)], (12.72, 5.20, 15.24, 9.74), .15, "SW", False),
     ("HK11", "E07", [(X(10), y0), (X(10), 6.25), (11.60, 6.25), (11.60, 7.40)], (9.80, 7.56, 11.42, 9.74), .10, "SE", False)]
def _kg():
    X = lambda i: 8.15+.10*i; y0 = 6.55
    return [
     ("HK21", "K05", [(X(0), y0), (X(0), 6.28), (4.40, 6.28), (4.40, 4.78), (3.0, 4.78)], (.32, .32, 2.52, 4.58), .20, "NE", True),
     ("HK22", "K05", [(X(1), y0), (X(1), 6.18), (4.55, 6.18), (4.55, 4.68)], (2.72, .32, 4.92, 4.58), .20, "NE", True),
     ("HK23", "K01", [(X(2), y0), (X(2), 6.08), (8.30, 6.08)], (4.80, 5.19, 8.22, 5.97), .15, "NE", True),
     ("HK24", "K03", [(X(3), y0), (X(3), 4.86)], (7.96, .32, 11.06, 4.76), .20, "NW", True),
     ("HK25", "K01", [(X(4), y0), (X(4), 6.04)], (8.60, 5.19, 11.95, 5.96), .15, "NW", True),
     ("HK26", "K04", [(X(5), y0), (X(5), 6.18), (12.12, 6.18), (12.12, 6.06), (12.50, 6.06), (12.50, 5.6)], (12.62, 5.20, 14.22, 6.80), .10, "SW", False)]
def druck_rohr(v_ls, L, art="H", di=DI):
    A = math.pi*di**2/4; w = v_ls/1000/A; Re = w*di/NU[art]
    lam = 64/Re if Re < 2320 else .3164/Re**.25
    return lam*L/di*RHO*w*w/2, w, Re, lam*RHO*w*w/2/di

def rechne():
    K = []
    for g, L in (("EG", _eg()), ("KG", _kg())):
        for id_, rn, path, zone, T, c, tr in L:
            r = RAUM[rn]; geo = kreis(path, zone, T, c, tr)
            az = (zone[2]-zone[0]+T*.6)*(zone[3]-zone[1]+T*.6)
            K.append(dict(id=id_, g=g, r=r, zone=zone, T=T, path=path, geo=geo, L=laenge(geo)+2*(1.0 if g == "EG" else 1.2), Lz=2*laenge(path), a=az))
    # Leistungsverteilung je Raum nach Fläche
    for k in K:
        r = k["r"]; A = sum(q["a"] for q in K if q["r"].nr == r.nr); k["Araum"] = A
        R = RL[r.belag]; k["R"] = R; k["fk"] = faktoren(k["T"], R); KH = k["fk"]["KH"]
        t = ti(r); soll = max(HL[r.nr]["phi"], 40)/A
        # Zuleitungen in Flur EG decken den Flur; Diele, Flur und WC teilen sich die Last nicht
        gr = (33 if r.ti == 24 else 29); qG = 8.92*(gr-t)**1.1
        def dH(sig): return sig/math.log((TV-t)/(TV-sig-t))
        qmax = KH*dH(SIG_MIN)
        q = min(soll, qmax, qG); sig = SIG_MIN
        if q < qmax*.999:                                   # Spreizung aus q
            lo, hi = SIG_MIN, TV-t-.05
            for _ in range(60):
                m = (lo+hi)/2
                if KH*dH(m) > q: lo = m
                else: hi = m
            sig = min((lo+hi)/2, 6.0 if g == 'EG' else 8.0)
        k["q"], k["sig"], k["qsoll"], k["dH"] = q, sig, soll, dH(sig)
        k["ueberleistung"] = KH*dH(sig)
        # Wärmestrom nach unten
        Ro = 1/10.8+R+SU/LE; g = k["g"]
        Ru = (AUFBAU[g]-.08)/.035 + (.22/2.3+.17 if g == "EG" else .25/2.3 + .12/.036 + .5*DT/LG)
        tu = 20 if g == "EG" else TME
        qeff = KH*dH(sig); k["qeff"] = qeff; k["qu"] = (Ro*qeff + t-tu)/Ru
        k["phi"] = qeff*k["a"]; k["m"] = k["a"]*(qeff+k["qu"])/(sig*CP)*3600       # kg/h
        if k["m"]/RHO*1000/60 < LMIN:                       # Mindestdurchfluss: Spreizung, bei der Massenstrom und Leistung zusammenpassen
            mm_ = LMIN*60*RHO/1000; lo, hi = .2, sig
            for _ in range(60):
                s_ = (lo+hi)/2; qe = KH*dH(s_); mi = k["a"]*(qe+(Ro*qe+t-tu)/Ru)/(s_*CP)*3600
                if mi > mm_: lo = s_
                else: hi = s_
            qeff = qe; k.update(sig=s_, qeff=qe, qu=(Ro*qe+t-tu)/Ru, phi=qe*k["a"], m=mm_, mind=True)
        k["v"] = k["m"]/RHO*1000/3600                                              # l/s
        k["tfm"] = t+(qeff/8.92)**(1/1.1); k["tfmax"] = t + ((KH*(TV-t))/8.92)**(1/1.1)
        k["dpr"], k["w"], k["Re"], k["Rl"] = druck_rohr(k["v"], k["L"])
        k["zeta"] = .5*len(k["geo"])*.5; k["dpz"] = k["zeta"]*RHO*k["w"]**2/2
        k["dpk"] = k["dpr"]+k["dpz"]
        V = k["v"]*3.6                                        # m³/h
        k["V"] = V; k["dpv"] = (V/1.1)**2*1e5 + (V/3.1)**2*1e5            # Ventile voll offen
        k["dpges"] = k["dpk"]+k["dpv"]
        # Kühlung (nur EG, ohne Bad/WC)
        if g == "EG" and r.nr in KL:
            KK = kh_kuehl(k["T"], R); k["KK"] = KK
    for g in ("EG", "KG"):
        mx = max(k["dpges"] for k in K if k["g"] == g)
        for k in K:
            if k["g"] == g:
                rest = mx-k["dpk"]-(k["V"]/3.1)**2*1e5           # am VL-Regulierventil zu drosseln
                k["dpdros"] = rest; k["kv"] = k["V"]/math.sqrt(rest/1e5); k["lmin"] = k["v"]*60; k["unguenst"] = abs(k["dpges"]-mx) < 1
    return K
KR = rechne()
def summe(g): return dict(v=sum(k["v"] for k in KR if k["g"] == g), V=sum(k["V"] for k in KR if k["g"] == g), dp=max(k["dpges"] for k in KR if k["g"] == g), phi=sum(k["phi"] for k in KR if k["g"] == g), L=sum(k["L"] for k in KR if k["g"] == g),
        tr=TV-sum(k["sig"]*k["m"] for k in KR if k["g"] == g)/sum(k["m"] for k in KR if k["g"] == g))
def raumbilanz():
    out = []
    for r in RAEUME:
        if r.ti is None: continue
        ph = sum(k["phi"] for k in KR if k["r"].nr == r.nr); z = 0
        if not ph or r.nr in ("K01",):
            # Zuleitungen als Heizfläche (Teilung 5 cm → Belegungsbreite) mit KH(T=0,10)
            l = sum(LineString(k["path"]).intersection(r.poly).length for k in KR if k["g"] == r.g and k["r"].nr != r.nr)
            z = l*.10*faktoren(.10, .01)["KH"]*(TV-3-20)*.8
        if r.nr in ("E05",): z = 0
        n = HL[r.nr]["phi"]; e = max(n-ph-z, 0)
        out.append(dict(nr=r.nr, name=r.name, soll=n, fbh=ph, zul=z, rest=e, el=600 if r.nr in ("E07", "K04") else 0))
    return out
# ---- Kühlbetrieb
def kuehlkreise():
    """Kühlbetrieb: Volumenstrom wie Heizbetrieb (keine Verstellung), Vorlauf 18 °C, Raum 26 °C"""
    out = []
    for k in KR:
        if "KK" not in k: continue
        sig = 3.0
        for _ in range(30):
            q = k["KK"]*(TI_K-(TVK+sig/2)); sig = q*k["a"]*1.08/(k["m"]/3600*CP)
        tf = TI_K-q/6.5
        out.append(dict(k=k, q=q, phi=q*k["a"], sig=sig, tf=tf))
    return out
KK = kuehlkreise()
def kuehl_begrenzt():
    """Raumtemperatur am Auslegungstag mit begrenzter Flächenkühlleistung (Stützkühlung)"""
    out = {}
    for nr in KL:
        UA = sum(c["phi"] for c in KK if c["k"]["r"].nr == nr)/(TI_K-(TVK+1.5))
        k = KL[nr]; tm = 25.; C, A, H, Hv = k["C"], k["A"], k["H"], k["Hv"]; res = []
        for tag in range(14):
            res = []
            for x in k["std"]:
                Hq = H+Hv; ql = .5*x["inn"]+.3*x["sol"]; qm = .5*x["inn"]+.7*x["sol"]+x["opak"]
                tl = (Hq*x["ta"]+A*tm+ql)/(Hq+A)
                if tl > 24: tl = (Hq*x["ta"]+A*tm+ql+UA*19.5)/(Hq+A+UA)
                tl = max(tl, 23.5); tm += (A*(tl-tm)+qm)/C; res.append((x["h"], tl, UA*(tl-19.5)))
        out[nr] = dict(tmax=max(a[1] for a in res), pmax=max(a[2] for a in res), soll=k["phi"])
    return out
KB = kuehl_begrenzt()
TAU = lambda t, phi: (lambda g: 237.3*g/(17.269-g))(math.log(phi)+17.269*t/(237.3+t))
if __name__ == "__main__":
    for k in KR:
        print(k["id"], k["r"].nr, "T%.0f a%.1f L%.0f zul%.0f q%.0f/%.0f σ%.1f m%.0f l/min%.2f w%.2f dp%.0f+%.0f kv%.2f tfm%.1f" % (k["T"]*1000, k["a"], k["L"], k["Lz"], k["qeff"], k["qsoll"], k["sig"], k["m"], k["lmin"], k["w"], k["dpk"]/100, k["dpv"]/100, k["kv"], k["tfm"]), LineString(k["geo"]).is_simple)
    for g in ("EG", "KG"):
        ks = [k for k in KR if k["g"] == g]
        for i, a in enumerate(ks):
            for b in ks[i+1:]:
                x = LineString(a["geo"]).intersection(LineString(b["geo"]))
                if not x.is_empty: print("KREUZT", a["id"], b["id"], x.wkt[:100])
        print(g, summe(g))
    for x in raumbilanz(): print(x["nr"], {k: round(v) for k, v in x.items() if isinstance(v, (int, float))})
    for c in KK: print(c["k"]["id"], c["k"]["r"].nr, round(c["q"], 1), round(c["phi"]), round(c["sig"], 1), round(c["tf"], 1))
    print(KB)
    print("Taupunkt 26/50", TAU(26, .5), "26/60", TAU(26, .6))

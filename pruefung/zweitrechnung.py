"""Unabhängige Zweitrechnung. Geometrie nur aus den IFC-Dateien, Rechenwege getrennt von planung/ (Eingangsdaten wie Schichtaufbauten und Kennlinien gemeinsam)."""
import math, os, sys
import numpy as np, ifcopenshell, ifcopenshell.util.element as ue
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt
from matplotlib.path import Path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from planung.bauphysik import BT, TE, TME, UF, UT, UKF, LG       # Eingangsdaten
A = ifcopenshell.open(os.path.join(ROOT, "modell", "EFH_Architektur.ifc")); T = ifcopenshell.open(os.path.join(ROOT, "modell", "EFH_TGA.ifc"))
PS = lambda e: ue.get_psets(e)
HKG = 3.205       # OK Rohboden KG bis ±0,00, aus Schnitt A-201 abgelesen
def profil(e):
    it = e.Representation.Representations[0].Items[0]; return [p.Coordinates for p in it.SweptArea.OuterCurve.Points], it.Depth
def abw(a, b): return (b-a)/a*100
def u(k, rsi, rse): return 1/(rsi+sum(s[1]/s[2] for s in BT[k]["s"])+rse)
RAUM = {}
for s in A.by_type("IfcSpace"):
    p = PS(s)["EFH_Raum"]; P, h = profil(s); RAUM[s.Name] = dict(P=P, h=h, ti=p.get("Norm_Innentemperatur_C") or 17., beh=p.get("Norm_Innentemperatur_C") is not None, zul=p.get("Zuluft_m3h") or 0, abl=p.get("Abluft_m3h") or 0, g=s.Name[0]+"G", name=s.LongName)
def flaeche(P): x, y = np.array(P).T; return abs(np.dot(x[:-1], y[1:])-np.dot(x[1:], y[:-1]))/2
for r in RAUM.values(): r["A"] = flaeche(r["P"]); r["V"] = r["A"]*r["h"]
def heizlast():
    """Rasterverfahren 2 cm: jede Zelle bis Außenkante Dämmung gehört zum nächstgelegenen Raum; Bauteilflächen durch Auszählen."""
    W, D, h = 15.49, 9.99, .02; dae = {"EG": .20, "KG": .13}; o = {}; LB = {}; F = [(e, PS(e), e.ObjectPlacement) for e in A.by_type("IfcWindow")+A.by_type("IfcDoor")]
    hoehe = {"EG": 2.80, "KG": HKG}; Phi = {n: dict(e=0., g=0., i=0., l=0.) for n in RAUM}; g0 = 1.2
    dw, db = LG*(.13+sum(s[1]/s[2] for s in BT["KW"]["s"])+.04), .25+.12+LG*(.17+sum(s[1]/s[2] for s in BT["BP"]["s"])+.04); z = HKG-.30; Bs = W*D/(W+D)
    ug = 2*LG/(math.pi*Bs+db+z/2)*math.log(math.pi*Bs/(db+z/2)+1); uw = 2*LG/(math.pi*z)*(1+.5*db/(db+z))*math.log(z/dw+1)
    U = dict(AW=u("AW", .13, .04), DA=u("DA", .10, .04), IN=u("IN", .13, .13), DK=u("DK", .10, .17), KWo=u("KW", .13, .04))
    for g in ("EG", "KG"):
        a = dae[g]; x = np.arange(-a+h/2, W+a, h); y = np.arange(-a+h/2, D+a, h); X, Y = np.meshgrid(x, y); pt = np.c_[X.ravel(), Y.ravel()]; lab = np.zeros(X.shape, int); ns = [n for n in RAUM if RAUM[n]["g"] == g]
        for i, n in enumerate(ns, 1): lab[Path(RAUM[n]["P"]).contains_points(pt).reshape(X.shape)] = i
        ix = distance_transform_edt(lab == 0, return_distances=False, return_indices=True); L = lab[ix[0], ix[1]]; LB[g] = (L, ns, x, y)
        fl = {n: 0. for n in ns}
        for e, p, _ in F:
            if ue.get_container(e).Name[:2] not in (g, {"EG": "Er", "KG": "Ke"}[g]) : continue
            P, _h = profil(e); c = np.mean(P[:-1], axis=0)
            if not (min(c[0], W-c[0]) < .3 or min(c[1], D-c[1]) < .3): continue
            ax = min((c[0], (1, 0)), (W-c[0], (-1, 0)), (c[1], (0, 1)), (D-c[1], (0, -1))); q = (c[0]+ax[1][0]*.5, c[1]+ax[1][1]*.5); n = ns[L[np.abs(y-q[1]).argmin(), np.abs(x-q[0]).argmin()]-1]
            f_ = e.OverallHeight*e.OverallWidth; uu = next(v["ThermalTransmittance"] for k, v in p.items() if k.endswith("Common")); fl[n] += f_; Phi[n]["e"] += f_*(uu+.05)*(RAUM[n]["ti"]-TE); RAUM[n]["fen"] = True
        for i, n in enumerate(ns, 1):
            m = L == i; r = RAUM[n]; t = r["ti"]; ag = m.sum()*h*h; kl = (m[0].sum()+m[-1].sum()+m[:, 0].sum()+m[:, -1].sum())*h
            if g == "EG": Phi[n]["e"] += (kl*hoehe[g]-fl[n])*(U["AW"]+.05)*(t-TE)+ag*(U["DA"]+.05)*(t-TE)
            else:
                ob = kl*.30; Phi[n]["e"] += ob*(U["KWo"]+.05)*(t-TE); Phi[n]["g"] += ((kl*hoehe[g]-ob-fl[n])*uw+ag*ug)*1.45*(t-TME)
            for S, T_ in ((L[:, :-1], L[:, 1:]), (L[:-1], L[1:])):
                for j in np.unique(np.r_[T_[S == i], S[T_ == i]]):
                    if j != i: k = (((S == i) & (T_ == j)) | ((S == j) & (T_ == i))).sum()*h; Phi[n]["i"] += k*2.6*U["IN"]*(t-RAUM[ns[j-1]]["ti"])
    (Le, ne, xe, ye), (Lk, nk, xk, yk) = LB["EG"], LB["KG"]; ii = np.clip(np.round((ye-yk[0])/h).astype(int), 0, len(yk)-1); jj = np.clip(np.round((xe-xk[0])/h).astype(int), 0, len(xk)-1); K = Lk[np.ix_(ii, jj)]
    in_ = (ye > -.13) & (ye < D+.13); inx = (xe > -.13) & (xe < W+.13); M = in_[:, None] & inx[None]
    for a in range(1, len(ne)+1):
        for b in range(1, len(nk)+1):
            c = ((Le == a) & (K == b) & M).sum()*h*h
            if c: q = c*U["DK"]*(RAUM[ne[a-1]]["ti"]-RAUM[nk[b-1]]["ti"]); Phi[ne[a-1]]["i"] += q; Phi[nk[b-1]]["i"] -= q
    for n, r in RAUM.items():
        t = r["ti"]; Phi[n]["l"] = .34*((2*.05*r["V"]*(.5 if r["g"] == "KG" else 1) if r.get("fen") else 0)*(t-TE)+r["zul"]*(t-(TE+.85*(20-TE)))+max(r["abl"]-r["zul"], 0)*max(t-20, 0)*(1 if r["beh"] else 0))
    ges = {n: sum(p.values()) for n, p in Phi.items()}
    geb = sum(p["e"]+p["g"] for p in Phi.values())+.34*(.05*(sum(r["V"] for r in RAUM.values() if r["g"] == "EG")+.5*sum(r["V"] for r in RAUM.values() if r["g"] == "KG"))+.15*sum(r["zul"] for r in RAUM.values()))*(20-TE)
    return dict(raum=ges, geb=geb, teile=Phi)
def segl():
    """Leitungslängen und Bogenzahl aus IFC"""
    o = {}
    for e in T.by_type("IfcFlowSegment"):
        p = PS(e).get("EFH_Leitung")
        if not p: continue
        d = o.setdefault(p["Nr"], dict(p, L=0., bog=0, zz=[])); q = PS(e); d["L"] += next(v["Length"] for k, v in q.items() if k.startswith("Qto")); d["zz"] += [q["EFH_Lage"]["RA_Anfang_m"], q["EFH_Lage"]["RA_Ende_m"]]
    for e in T.by_type("IfcFlowFitting"):
        if e.Tag in o and "Bogen" in (e.Name or ""): o[e.Tag]["bog"] += 1
    return o
def reib(w, d, k, nu):
    """Churchill (1977), gültig für laminar, Übergang und turbulent"""
    Re = w*d/nu; a = (2.457*math.log(1/((7/Re)**.9+.27*k/d)))**16; b = (37530/Re)**16; return 8*((8/Re)**12+1/(a+b)**1.5)**(1/12)
def fbh_laengen():
    o = {}
    for e in T.by_type("IfcPipeSegment"):
        if (e.Name or "").startswith("FBH"):
            it = e.Representation.Representations[0].Items[0]; P = np.array([p.Coordinates for p in it.Directrix.Points]); d = np.diff(P, axis=0); b = 0
            for a, c in zip(d, d[1:]):
                if abs(np.dot(a, c)) < .7*np.linalg.norm(a)*np.linalg.norm(c): b += 1
            o[e.Name[4:]] = (float(np.linalg.norm(d, axis=1).sum()), b)
    return o
def strang(soll):
    """soll: {Kreis: l/min}. Druckverlust je Kreis und je Verteilstrang, ungünstigster Kreis."""
    L = fbh_laengen(); S = segl(); o = {}
    for k, v in soll.items():
        l, b = L[k]; l += 2.0 if k < "HK20" else 2.4; q = v/60000; w = q/(math.pi*.012**2/4); lam = reib(w, .012, 7e-6, .8e-6); V = q*3600
        o[k] = lam*l/.012*995*w*w/2+.25*b*995*w*w/2+(V/1.1)**2*1e5+(V/3.1)**2*1e5
    out = {}
    for hk, ks, rohr in (("EG", [k for k in soll if k < "HK20"], ("H1V", "H1R")), ("KG", [k for k in soll if k > "HK20"], ("H2V", "H2R"))):
        kr = max(ks, key=lambda k: o[k]); V = sum(soll[k] for k in ks)*.06; dp = o[kr]+2000+1500
        for i, z, vv in ((rohr[0], .6, V), (rohr[1], .6, V), ("H-VBV", 2.8, sum(soll.values())*.06), ("H-VBR", 2.8, sum(soll.values())*.06)):
            s = S[i]; d = s["Innendurchmesser_m"]; w = vv/3600/(math.pi*d*d/4); dp += (reib(w, d, 1.5e-6, .8e-6)*s["L"]/d+z+.7*s["bog"])*995*w*w/2
        out[hk] = dict(krit=kr, V=V, dp=dp, H=dp/995/9.81)
    return o, out
def pumpe(V, H, kennlinie):
    """Drehzahl aus Ähnlichkeitsgesetz mit monotoner kubischer Interpolation der Kennlinie (Hauptrechnung: linear)"""
    f = PchipInterpolator(*kennlinie); n = brentq(lambda n: n*n*float(f(min(V/n, kennlinie[0][-1])))-H, max(V/kennlinie[0][-1], .05), 1.); return n, float(f(V))
def trinkwasser(weg, svr, pv, z_entn, z0, wz_hws):
    """weg: Teilstrecken, svr: Summe Berechnungsdurchflüsse je Teilstrecke"""
    S = segl(); dp = 0; T_ = []
    for i in weg:
        s = S[i]; d = s["Innendurchmesser_m"]; v = svr[i]; vs = v if v <= .2 else min(v, 1.48*v**.19-.94); w = vs/1000/(math.pi*d*d/4); nu = .51e-6 if i[0] == "W" else 1.31e-6
        r = reib(w, d, 7e-6, nu)*s["L"]/d*999.7*w*w/2; z = (s["bog"]+1.8)*999.7*w*w/2; dp += r+z; T_.append((i, vs, w, r+z))      # je Teilstrecke pauschal 1,8 für Abzweig und Absperrung
    vv = T_[0][1]*3.6; return dict(dp=dp/1e5, pf=pv-dp/1e5-(z_entn-z0)*.0981-wz_hws(vv), t=T_)
def lueftung():
    """Reibungsbeiwert aus Herstellerpunkt 1,7 Pa/m bei 45 m³/h, konstant angesetzt; Sammelleitungen nach Churchill"""
    S = segl(); d = .077; w0 = 45/3600/(math.pi*d*d/4); lam = 1.7*d/(.6*w0*w0); o = {}
    for i, s in S.items():
        if s["System"] in ("Zuluft", "Abluft", "Außenluft", "Fortluft"):
            di = s["Innendurchmesser_m"]; w = s["Volumenstrom"]/3600/(math.pi*di*di/4); f = lam if di < .1 else reib(w, di, .15e-3, 1.5e-5); o[i] = dict(dp=(f*s["L"]/di+(.45 if di < .1 else .30)*s["bog"])*.6*w*w, w=w, sys=s["System"], v=s["Volumenstrom"], dn=di)
    out = {}
    for n, s, au, st in (("ZUL", "Zuluft", "AUL-1", "ZUL-1"), ("ABL", "Abluft", "FOL-1", "ABL-1")):
        k = {i: x for i, x in o.items() if x["sys"] == s and x["dn"] < .1}; kr = max(k, key=lambda i: k[i]["dp"]); out[n] = dict(krit=kr, dp=k[kr]["dp"]+o[au]["dp"]+o[st]["dp"]+12+5+6+8, sum=sum(x["v"] for x in k.values()))
    return o, out

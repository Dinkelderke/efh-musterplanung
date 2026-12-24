"""Zweidimensionale Wärmebrückenberechnung der eigenen Details (stationär, Finite-Volumen, angelehnt an DIN EN ISO 10211).
Außenmaßbezug wie Heizlast. Erdberührte Ränder konservativ gegen Außenluft gerechnet."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from .bauphysik import *
KS, STB, MW, XPS, PIR, EST, EPS, PU, HO = 1.1, 2.3, .035, .036, .023, 1.4, .035, .51, .13
RAHMEN = .08/(1/1.0-.17)            # Blendrahmen 80 mm mit Uf = 1,0 W/(m²K) als Ersatzblock
def netz(kanten, h=.010):
    k = sorted(set(round(x, 5) for x in kanten)); o = [k[0]]
    for a, b in zip(k, k[1:]):
        n = max(int(np.ceil((b-a)/(h if b-a < .35 else .02))), 1); o += [a+(b-a)*i/n for i in range(1, n+1)]
    return np.array(o)
def rechne(R, xr, yr, innen, aussen, ti=20., te=-5., rsi=.13, h=.010):
    """R: Rechtecke (x0,y0,x1,y1,λ), spätere überschreiben; innen/aussen: Luftrechtecke. Rückgabe (Q W/m, min. Oberflächentemperatur innen)"""
    X = netz([xr[0], xr[1]]+[c for q in list(R)+innen+aussen for c in (q[0], q[2]) if xr[0] < c < xr[1]], h); Y = netz([yr[0], yr[1]]+[c for q in list(R)+innen+aussen for c in (q[1], q[3]) if yr[0] < c < yr[1]], h)
    xm, ym = (X[1:]+X[:-1])/2, (Y[1:]+Y[:-1])/2; dx, dy = np.diff(X), np.diff(Y); nx, ny = len(dx), len(dy); lam = np.zeros((ny, nx)); art = np.zeros((ny, nx), int)
    for q in R: lam[np.ix_((ym > q[1]) & (ym < q[3]), (xm > q[0]) & (xm < q[2]))] = q[4]
    for L, c in ((innen, 1), (aussen, 2)):
        for q in L: art[np.ix_((ym > q[1]) & (ym < q[3]), (xm > q[0]) & (xm < q[2]))] = c
    if ((lam == 0) & (art == 0)).any(): j, i = np.argwhere((lam == 0) & (art == 0))[0]; raise ValueError(f"Lücke bei {xm[i]:.3f}/{ym[j]:.3f}")
    idx = -np.ones((ny, nx), int); fest = art == 0; idx[fest] = np.arange(fest.sum()); n = fest.sum(); I, J, V = [], [], []; b = np.zeros(n); ri, luftk = [], []
    for ax in (0, 1):
        A = (slice(None), slice(0, -1)) if ax == 0 else (slice(0, -1), slice(None)); B = (slice(None), slice(1, None)) if ax == 0 else (slice(1, None), slice(None))
        d = np.broadcast_to(dx, (ny, nx)) if ax == 0 else np.broadcast_to(dy[:, None], (ny, nx)); l = np.broadcast_to(dy[:, None], (ny, nx)) if ax == 0 else np.broadcast_to(dx, (ny, nx))
        a1, a2, i1, i2, l1, l2, d1, d2, br = art[A].ravel(), art[B].ravel(), idx[A].ravel(), idx[B].ravel(), lam[A].ravel(), lam[B].ravel(), d[A].ravel(), d[B].ravel(), l[A].ravel()
        for x1, x2, j1, j2, m1, m2, e1, e2, w in zip(a1, a2, i1, i2, l1, l2, d1, d2, br):
            if x1 == 0 and x2 == 0:
                g = w/(e1/2/m1+e2/2/m2); I += [j1, j2, j1, j2]; J += [j1, j2, j2, j1]; V += [g, g, -g, -g]
            elif (x1 == 0) != (x2 == 0):
                k, m, e, luft = (j1, m1, e1, x2) if x1 == 0 else (j2, m2, e2, x1); rs = rsi if luft == 1 else .04; g = w/(e/2/m+rs); T = ti if luft == 1 else te; I.append(k); J.append(k); V.append(g); b[k] += g*T; luftk.append((k, g, luft, rs, w))
    M = coo_matrix((V, (I, J)), (n, n)).tocsc(); T = spsolve(M, b); Q = sum(g*(ti-T[k]) for k, g, a, rs, w in luftk if a == 1); Qa = sum(g*(T[k]-te) for k, g, a, rs, w in luftk if a == 2)
    ts = min(ti-g*(ti-T[k])/w*rs for k, g, a, rs, w in luftk if a == 1); return Q, Qa, ts
def u(s, ri=.13, ra=.04): return 1/(ri+ra+sum(d/l for d, l in s))
AWs = [(.015, PU), (.175, KS), (.01, 1.0), (.18, MW), (.01, 1.0)]; KWs = [(.015, PU), (.25, STB), (.014, .17), (.12, XPS)]
UAW, UKW = u(AWs), u(KWs)
def aw(y0, y1): return [(-.204, y0, -.194, y1, 1.), (-.194, y0, -.014, y1, MW), (-.014, y0, 0, y1, 1.), (0, y0, .175, y1, KS), (.175, y0, .19, y1, PU)]
def details():
    o = {}
    # 1 Außenecke EG (Horizontalschnitt, symmetrisch)
    L = 1.2; R = []
    for a, b, l in ((-.204, .19, PU), (-.204, .175, KS), (-.204, 0, 1.), (-.204, -.014, MW), (-.204, -.194, 1.)): R += [(a, -.204, b, L, l), (-.204, a, L, b, l)]
    # Schichten von innen nach außen überschreiben: Ecke aus L-Formen
    R = []
    for a, l in ((.19, PU), (.175, KS), (0, 1.), (-.014, MW), (-.194, 1.)): R += [(-.204, -.204, a, L, l), (-.204, -.204, L, a, l)]
    o["WB1 Außenecke EG"] = dict(R=R, x=(-.204-.001, L), y=(-.204-.001, L), i=[(.19, .19, L, L)], a=[(-1, -1, -.204, 2), (-1, -1, 2, -.204)], ref=2*UAW*(L+.204), l=4*2.80, dt=1.)
    # 2 Attika / Flachdach (Dämmdicke am Tiefpunkt)
    B, y0 = 1.5, 1.4; ud = u([(.015, PU), (.20, STB), (.004, .17), (DA_TIEF, PIR), (.009, .17)], .10); dt_ = 2.804+DA_TIEF; R = aw(y0, 3.29)
    R = [(-.204, y0, B, 3.35, 1.)]+aw(y0, 2.6)+[(.0, 2.6, B, 2.8, STB), (0, 2.8, .175, 3.29, STB), (-.204, y0, -.194, 3.29, 1.), (-.194, y0, -.014, 3.29, MW), (-.014, y0, 0, 3.29, 1.), (.175, 2.8, .255, 3.29, PIR), (-.204, 3.29, .255, 3.32, HO), (.255, 2.8, B, 2.804, .17), (.255, 2.804, B, dt_, PIR), (.255, dt_, B, dt_+.009, .17), (.19, 2.585, B, 2.6, PU)]
    o["WB2 Attika"] = dict(R=R, x=(-.205, B), y=(y0, 3.36), i=[(.19, y0, B, 2.585)], a=[(-1, 0, -.204, 9), (-1, 3.32, 2, 9), (.255, dt_+.009, 2, 9)], ref=UAW*(2.8-y0)+ud*(B+.204), l=2*(W+D)+8*.204, dt=1.)
    # 3 Sockel / Decke über KG (Außenluft bis Unterkante, konservativ)
    y0, y1, B = -1.6, 1.3, 1.5; R = [(-.134, y0, -.014, 0, XPS), (-.014, y0, 0, 0, .17), (0, y0, .25, -.38, STB), (.25, y0, .265, -.38, PU), (0, -.38, B, -.16, STB), (.19, -.16, B, -.08, EPS), (.175, -.16, .19, 0, EPS), (.19, -.08, B, 0, EST), (0, -.16, .175, y1, KS), (.175, 0, .19, y1, PU), (-.014, 0, 0, y1, 1.), (-.194, 0, -.014, y1, MW), (-.204, 0, -.194, y1, 1.)]
    o["WB3 Sockel / Decke KG"] = dict(R=R, x=(-.205, B), y=(y0, y1), i=[(.265, y0, B, -.38), (.19, 0, B, y1)], a=[(-1, 0, -.204, 9), (-1, -9, -.134, 0)], ref=UAW*y1+UKW*(0-y0), l=2*(W+D)+8*.17, dt=1.)
    # 4 Kellerwand / Bodenplatte (gegen Außenluft statt Erdreich)
    y1, B, k = 1.5, 1.6, 0.; ub = u([(.01, 1.3), (.07, 1.4), (.15, EPS), (.004, .17), (.25, STB), (.12, XPS)], .17); R = [(-.134, -.37, B, -.25, XPS), (-.134, -.25, -.014, y1, XPS), (-.014, -.25, 0, y1, .17), (0, -.25, B, 0, STB), (0, 0, .25, y1, STB), (.25, 0, .275, .23, EPS), (.275, 0, B, .15, EPS), (.275, .15, B, .23, EST), (.25, .23, .265, y1, PU)]
    o["WB4 Kellerwand / Bodenplatte"] = dict(R=R, x=(-.135, B), y=(-.371, y1), i=[(.265, .23, B, y1)], a=[(-1, -9, -.134, 9), (-1, -9, 9, -.37)], ref=UKW*(y1-0)+ub*(B+.134), l=2*(W+D)+8*.134, dt=1.)
    # 5 Fenster Laibung (Horizontalschnitt; x quer zur Wand, y entlang)
    L = 1.0; R = [(-.204, -L, -.194, .03, 1.), (-.194, -L, -.014, .03, MW), (-.014, -L, 0, 0, 1.), (0, -L, .175, 0, KS), (.175, -L, .19, 0, PU), (-.014, 0, .02, .03, MW), (.02, 0, .10, .09, RAHMEN), (.10, 0, .10+1e-9, 0, 1.)]; R = R[:-1]
    ff = 1.0*.09; o["WB5 Fenster Laibung"] = dict(R=R, x=(-.205, .60), y=(-L, .09), i=[(.19, -9, 1, 0), (.10, 0, 1, .09)], a=[(-1, -9, -.204, 9), (-1, .03, .02, 9)], ref=UAW*L+ff, l=None, dt=1.)
    # 6 Brüstung (Vertikalschnitt), Dämmprofil unter Rahmen
    R = [(-.204, -L, -.194, -.04, 1.), (-.194, -L, -.014, -.04, MW), (-.014, -L, 0, 0, 1.), (0, -L, .175, 0, KS), (.175, -L, .19, 0, PU), (-.014, -.04, 0, 0, MW), (0, -.045, .10, 0, XPS), (.02, 0, .10, .09, RAHMEN)]
    o["WB6 Fenster Brüstung"] = dict(R=R, x=(-.205, .60), y=(-L, .09), i=[(.19, -9, 1, 0), (.10, 0, 1, .09)], a=[(-1, -9, -.204, 9), (-1, -.04, -.014, 9), (-1, 0, .02, 9)], ref=UAW*L+ff, l=None, dt=1.)
    # 7 Sturz mit Raffstorekasten: Restdämmung 6 cm über 26 cm Höhe, Stahlbetonsturz 34 cm
    H = 1.0; R = [(-.204, .24, -.194, H, 1.), (-.194, .24, -.014, H, MW), (-.074, -.02, -.014, .24, MW), (-.014, 0, 0, H, 1.), (0, 0, .175, .34, STB), (0, .34, B, .54, STB), (0, .54, .175, H, STB), (.175, 0, .19, .325, PU), (.175, .325, B, .34, PU), (.175, .54, .255, H, PIR), (.255, .54, B, .70, PIR), (-.014, -.02, .02, 0, MW), (.02, -.09, .10, 0, RAHMEN)]
    R7 = [(-.204, .24, -.194, H, 1.), (-.194, .24, -.014, H, MW), (-.074, -.02, -.014, .24, MW), (-.014, 0, 0, H, 1.), (0, 0, .175, .34, STB), (0, .34, .175, H, KS), (.175, 0, .19, H, PU), (-.014, -.02, .02, 0, MW), (.02, -.09, .10, 0, RAHMEN)]
    o["WB7 Fenster Sturz mit Raffstorekasten"] = dict(R=R7, x=(-.205, .60), y=(-.09, H), i=[(.19, 0, 1, 9), (.10, -.09, 1, 0)], a=[(-1, -9, -.204, 9), (-1, -9, -.074, .24), (-1, -9, .02, -.02)], ref=UAW*H+ff, l=None, dt=1.)
    fe = [o_ for o_ in OEFFNUNGEN if o_.w.id.startswith("EG-AW")]; o["WB5 Fenster Laibung"]["l"] = sum(2*x.hoehe for x in fe); o["WB6 Fenster Brüstung"]["l"] = sum(x.b for x in fe); o["WB7 Fenster Sturz mit Raffstorekasten"]["l"] = sum(x.b for x in fe)
    return o
def alle(h=.010):
    out = []
    for n, d in details().items():
        Q, Qa, _ = rechne(d["R"], d["x"], d["y"], d["i"], d["a"], h=h); _, _, ts = rechne(d["R"], d["x"], d["y"], d["i"], d["a"], rsi=.25, h=h); L2 = Q/25; psi = L2-d["ref"]
        out.append(dict(name=n, L2D=L2, ref=d["ref"], psi=psi, l=d["l"], bil=abs(Q-Qa)/Q, ts=ts, frsi=(ts+5)/25))
    return out
def huelle():
    from .heizlast import bauteile
    return sum(b["a"] for r in RAEUME for b in bauteile(r) if b["kat"] in "eg")
WB = alle(); A_H = huelle(); DU_VORH = sum(w["psi"]*w["l"] for w in WB)/A_H
if __name__ == "__main__":
    for w in WB: print(w["name"], {k: round(v, 4) for k, v in w.items() if k != "name"})
    print("A Hülle", A_H, "ΔU_WB", DU_VORH); w2 = alle(.005); print("Netzverfeinerung", [round(a["psi"]-b["psi"], 4) for a, b in zip(WB, w2)])

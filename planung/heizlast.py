"""Raumweise Heizlast nach DIN EN 12831-1 / DIN/TS 12831-1 (Außenmaßbezug, Erdreich nach ISO 13370)."""
from .bauphysik import *
FANN, FGW, N50, ETA_WRG = 1.45, 1.0, 1.0, .85
F_QV = .05
TU = 17.0      # Rechentemperatur unbeheizter Räume in der Hülle; Kontrolle: Gleichgewicht ≥ TU (tu_bilanz)
def ti(r): return TU if r.ti is None else r.ti

def _brutto(r):
    """Raumpolygon bis Außenkante Dämmung / Wandmitte erweitert (Außenmaßbezug)."""
    return _BR[r.g][r.nr]
def _mk():
    """Kacheln: Wandflächen den Räumen nach geringstem Abstand zuordnen (halbe Innenwände)."""
    out = {}
    for g in ("EG", "KG"):
        a = DAEMM[g]+KLEB+PUTZ_A
        ges = box(-a, -a, W+a, D+a); res = {}
        rs = raeume(g)
        for r in rs:
            p = r.poly
            if r.nr == "E05": p = box(8.15, 6.485, 9.41, 7.80)       # Schacht dem Abstellraum zugeordnet
            res[r.nr] = p
        # Erweiterung je Raum: rechteckige Pufferung um halbe Wanddicke, Außenrand bis Dämmung
        for r in rs:
            p = res[r.nr].buffer(.0875, join_style=2)
            x0, y0, x1, y1 = p.bounds
            ex = [p]
            e = AWD[g]
            rx = res[r.nr]
            bx0, by0, bx1, by1 = rx.bounds
            if abs(bx0-e) < .01: ex.append(box(-a, max(by0-.0875, -a), bx0+.01, by1+.0875).intersection(ges))
            if abs(bx1-(W-e)) < .01: ex.append(box(bx1-.01, by0-.0875, W+a, by1+.0875))
            if abs(by0-e) < .01: ex.append(box(bx0-.0875, -a, bx1+.0875, by0+.01))
            if abs(by1-(D-e)) < .01:
                n = rx.intersection(box(-1, by1-.05, W+1, by1+.05)).bounds
                ex.append(box(n[0]-.0875, by1-.01, n[2]+.0875, D+a))
            if abs(bx0-e) < .01 and abs(by0-e) < .01: ex.append(box(-a, -a, e+.01, e+.01))
            if abs(bx1-(W-e)) < .01 and abs(by0-e) < .01: ex.append(box(W-e-.01, -a, W+a, e+.01))
            if abs(bx0-e) < .01 and abs(by1-(D-e)) < .01: ex.append(box(-a, D-e-.01, e+.01, D+a))
            if abs(bx1-(W-e)) < .01 and abs(by1-(D-e)) < .01: ex.append(box(W-e-.01, D-e-.01, W+a, D+a))
            res[r.nr] = unary_union(ex)
        # Überlappungen/Lücken nach nächstem Raum bereinigen
        nrs = list(res); fin = {}
        for i, n in enumerate(nrs):
            q = res[n]
            for m in nrs[:i]: q = q.difference(fin[m])
            fin[n] = q
        rest = ges.difference(unary_union(list(fin.values())))
        for t in (rest.geoms if hasattr(rest, "geoms") else [rest]):
            if t.is_empty or t.area < 1e-6: continue
            m = min(nrs, key=lambda n: (-t.buffer(.002).intersection(fin[n]).area, n))
            fin[m] = fin[m].union(t.buffer(1e-6))
        out[g] = fin
    return out
_BR = _mk()

GH = {"EG": OK_DD - OKFF["EG"] + 0.0, "KG": OKFF["EG"] - OKRD["KG"]}   # Außenmaß-Höhen (EG: OKFF bis OK Rohdecke)
def _kante(p, g, seite):
    a = DAEMM[g]+KLEB+PUTZ_A
    l = {"S": box(-1, -a-.001, W+1, -a+.001), "N": box(-1, D+a-.001, W+1, D+a+.001), "W": box(-a-.001, -1, -a+.001, D+1), "O": box(W+a-.001, -1, W+a+.001, D+1)}[seite]
    b = p.intersection(l)
    if b.is_empty: return 0
    x0, y0, x1, y1 = b.bounds
    return (x1-x0) if seite in "SN" else (y1-y0)
def fenster(r): return [o for o in OEFFNUNGEN if o.w.typ == "AW" and o.w.g == r.g and r.poly.buffer(.3).contains(box(*o.rect).centroid) and not any(q.nr != r.nr and q.poly.buffer(.3).contains(box(*o.rect).centroid) and q.poly.distance(box(*o.rect)) < r.poly.distance(box(*o.rect)) for q in raeume(r.g))]

def bauteile(r):
    """Liste (Bauteil, Orientierung, A, U, U_eff-Kategorie, Temperatur Gegenseite)"""
    L = []; p = _brutto(r); g = r.g
    fe = fenster(r)
    for s in "SNWO":
        l = _kante(p, g, s)
        if l < .02: continue
        A = l*GH[g]
        for o in fe:
            if o.wand.endswith("-"+s):
                af = o.b*o.hoehe; A -= af
                L.append(dict(bt=o.id, name=o.bez.split(",")[0], ori=s, a=af, u=UF if o.art in ("F", "FT") else (UT if o.art == "HT" else UKF), kat="e"))
        if g == "EG": L.append(dict(bt="AW", name="Außenwand", ori=s, a=A, u=U["AW"], kat="e"))
        else:
            frei = l*(OKFF["EG"]-GOK)      # Streifen über Gelände
            L.append(dict(bt="KWo", name="Kellerwand über Gelände", ori=s, a=frei, u=1/(1/U["KW"]+.04), kat="e"))
            L.append(dict(bt="KW", name="Kellerwand erdberührt", ori=s, a=A-frei, u=UBW, kat="g"))
    if g == "EG": L.append(dict(bt="DA", name="Dach", ori="H", a=p.area, u=U["DA"], kat="e"))
    else: L.append(dict(bt="BP", name="Bodenplatte", ori="H", a=p.area, u=UBF, kat="g"))
    # Innenbauteile zu Räumen anderer Temperatur
    for q in raeume(g):
        if q.nr == r.nr or abs(ti(q)-ti(r)) < .1: continue
        b = p.buffer(.002).intersection(_brutto(q).buffer(.002)); 
        if b.is_empty: continue
        lg = b.area/.004
        if lg < .1: continue
        k = "IT" if any(w.typ == "TW" and w.poly.buffer(.01).intersects(b) and w.poly.buffer(.01).intersection(b).area > .5*b.area for w in waende(g)) else "IN"
        L.append(dict(bt=k, name=f"Innenwand zu {q.nr}", ori="I", a=lg*(UKD[g]-OKFF[g]), u=U[k], kat="i", tg=ti(q)))
    for q in RAEUME:
        if q.g == g or abs(ti(q)-ti(r)) < .1: continue
        a = _brutto(q).intersection(p).area
        if a > .05: L.append(dict(bt="DK", name=f"Decke KG zu {q.nr}", ori="H", a=a, u=U["DK"], kat="i", tg=ti(q)))
    return L

def raumlast(r, theta=None):
    t = theta if theta is not None else ti(r); H = []; PhiT = 0
    for b in bauteile(r):
        if b["kat"] == "e": h = b["a"]*(b["u"]+DUWB); ph = h*(t-TE)
        elif b["kat"] == "g": h = b["a"]*b["u"]*FANN*FGW; ph = h*(t-TME)
        else: h = b["a"]*b["u"]; ph = h*(t-b["tg"])
        b.update(h=h, phi=ph); H.append(b); PhiT += ph
    trec = TE + ETA_WRG*(20-TE)
    qinf = 2*F_QV*N50*r.vol if fenster(r) else 0
    if r.g == "KG": qinf *= .5
    ph_inf = .34*qinf*(t-TE); ph_zu = .34*r.zul*(t-trec)
    qub = max(r.abl-r.zul, 0); ph_ub = .34*qub*max(t-20, 0) if r.ti else 0
    PhiV = ph_inf+ph_zu+ph_ub
    return dict(r=r, ti=t, bt=H, phiT=PhiT, qinf=qinf, qzu=r.zul, trec=trec, qub=qub, ph_inf=ph_inf, ph_zu=ph_zu, ph_ub=ph_ub, phiV=PhiV, phi=PhiT+PhiV)

def tu_bilanz():
    """Gleichgewichtstemperatur der unbeheizten Räume ohne Eigenwärme (Kontrolle von TU)"""
    out = {}
    for r in RAEUME:
        if r.ti is None:
            a, b = raumlast(r, 10.0)["phi"], raumlast(r, 20.0)["phi"]; out[r.nr] = 10 - a*10/(b-a)
    return out
HL = {r.nr: raumlast(r) for r in RAEUME}
def gebaeude():
    """Gebäudeheizlast: Transmission nach außen/Erdreich, Lüftung ohne interne Überströmung, Infiltration einfach."""
    T = E = 0
    for r in RAEUME:
        for b in HL[r.nr]["bt"]:
            if b["kat"] == "e": E += b["h"]*(ti(r)-TE)
            elif b["kat"] == "g": T += b["h"]*(ti(r)-TME)
    qinf = F_QV*N50*sum(r.vol for r in RAEUME if r.g == "EG") + .5*F_QV*N50*sum(r.vol for r in RAEUME if r.g == "KG")
    qz = sum(r.zul for r in RAEUME); tab = 20
    inf = .34*qinf*(20-TE); luft = .34*qz*(1-ETA_WRG)*(tab-TE)
    return dict(e=E, g=T, inf=inf, luft=luft, phi=E+T+inf+luft, qinf=qinf, qz=qz)
GEB = gebaeude()
if __name__ == "__main__":
    for n, h in HL.items():
        r = h["r"]; print(n, r.name, h["ti"], "T %.0f V %.0f = %.0f W  %.1f W/m²" % (h["phiT"], h["phiV"], h["phi"], h["phi"]/r.nrf))
    print("Summe beheizt", round(sum(h["phi"] for h in HL.values() if h["r"].ti)), "Geb", {k: round(v) for k, v in GEB.items()})
    print("tu", {k: round(v, 1) for k, v in tu_bilanz().items()})
    for g in ("EG", "KG"): print(g, sum(p.area for p in _BR[g].values()), aussen(g).area)

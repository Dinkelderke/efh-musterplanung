"""Grundrissroutinen für alle Gewerke."""
from .zeichner import *
from .haus import *
from .ausstattung import *
from .basis import f as z_
KSF, STF = (.72, .72, .72), (.62, .62, .62)
def tuer(f, o, grau=False):
    x0, y0, x1, y1 = o.rect; h = o.w.richtung == "x"; L = "A-GRAU" if grau else "A-TUER"; n = o.auf; b = o.b
    if o.art == "DG":
        for k in ((y0, y1) if h else (x0, x1)): f.linie([(x0, k), (x1, k)] if h else [(k, y0), (k, y1)], "A-GRAU" if grau else "A-VERDECKT")
        return
    ax = (x0 if o.anschlag == "L" else x1) if h else (y0 if o.anschlag == "L" else y1); s = 1 if o.anschlag == "L" else -1
    if h: p = (ax, y1 if n > 0 else y0); e = (ax, p[1]+n*b); a0 = 90*n; a1 = 0 if s > 0 else 180*n
    else: p = (x1 if n > 0 else x0, ax); e = (p[0]+n*b, ax); a0 = 0 if n > 0 else 180; a1 = 90*s if n > 0 else (90 if s > 0 else 270)
    f.linie([p, e], L, .25); 
    if h and s < 0 and n < 0: a0, a1 = -90, -180
    f.bogen(p[0], p[1], b, a0, a1, L)
def fenster_gr(f, o, grau=False):
    x0, y0, x1, y1 = o.rect; h = o.w.richtung == "x"; L = "A-GRAU" if grau else "A-FENSTER"; g = o.w.g; aus = {"S": -1, "N": 1, "W": -1, "O": 1}[o.wand[-1]]
    t = .08; a = (y1 if aus > 0 else y0) if h else (x1 if aus > 0 else x0)
    i0, i1 = (a-aus*t, a) if o.art != "LS" else (a-aus*.10-aus*t, a-aus*.10)
    if h: f.rechteck(x0, min(i0, i1), x1, max(i0, i1), L); f.linie([(x0, (i0+i1)/2), (x1, (i0+i1)/2)], L); f.linie([(x0, y0), (x1, y0)], L); f.linie([(x0, y1), (x1, y1)], L)
    else: f.rechteck(min(i0, i1), y0, max(i0, i1), y1, L); f.linie([((i0+i1)/2, y0), ((i0+i1)/2, y1)], L); f.linie([(x0, y0), (x0, y1)], L); f.linie([(x1, y0), (x1, y1)], L)
def lichtschacht(o):
    s = o.wand[-1]; c = o.a+o.b/2; b = 1.25 if o.hoehe < 1 else 1.50; t = .60 if o.hoehe < 1 else .90; e = DAEMM["KG"]+.02
    return {"S": box(c-b/2, -e-t, c+b/2, -e), "N": box(c-b/2, D+e, c+b/2, D+e+t), "W": box(-e-t, c-b/2, -e, c+b/2), "O": box(W+e, c-b/2, W+e+t, c+b/2)}[s]
def treppe(f, g, grau=False):
    t = TREPPE; L = "A-GRAU" if grau else "A-TREPPE"; x0, x1, y0, yp = t["x0"], t["x1"], t["y0"], t["podest_y"]; x0, x1 = x0+t["fuge"], x1-t["fuge"]; xm = x0+t["lauf_b"]; yn = D-.25 if g == "KG" else D-.175
    for i in range(9): f.linie([(x0, y0+.28*i), (xm, y0+.28*i)], L)
    for i in range(8): f.linie([(x1-t["lauf_b"], yp-.28*i), (x1, yp-.28*i)], L)
    f.rechteck(xm, y0, x1-t["lauf_b"], yp, L); f.linie([(x0, yp), (x1, yp)], L)
    f.linie([(x0+.5, y0+.05), (x0+.5, yp+.5), (x1-.5, yp+.5), (x1-.5, y0+.35)], L); f.linie([(x1-.58, y0+.52), (x1-.5, y0+.35), (x1-.42, y0+.52)], L)
def sanitaer(f, g, grau=True):
    L = "A-GRAU-F" if grau == 2 else "A-MOEBEL"
    for s in SAN:
        if RAUM[s["raum"]].g != g: continue
        a, b, c, d = s["r"]; f.rechteck(a, b, c, d, L)
        if s["art"] == "WC":
            r = min(c-a, d-b)/2; mx, my = (a+c)/2, (b+d)/2; f.kreis(mx, my, r*.7, L)
        elif s["art"] in ("WT", "Spüle", "Ausguss"): f.rechteck(a+.05, b+.05, c-.05, d-.05, L)
        elif s["art"] == "Wanne": f.rechteck(a+.07, b+.07, c-.07, d-.07, L)
        elif s["art"] == "Dusche": f.linie([(a, b), (c, d)], L); f.linie([(a, d), (c, b)], L)
    for v in VORWAND:
        if v[0] == g: f.schraffur(box(*v[1:5]), "HOLZ"); f.rechteck(*v[1:5], L)
def grund(f, g, art="arch", stempel=True):
    """art: 'arch' oder 'tga' (grau hinterlegt)"""
    G = art != "arch"; LW = "A-GRAU-F" if G else "A-WAND-F"; r = aussen(g); innen = box(0, 0, W, D)
    wp = wandpoly(g); dm = r.difference(innen)
    for o in oeff(g):
        if o.w.typ == "AW":
            a, b, c, d = o.rect; e = .3; s = o.wand[-1]
            dm = dm.difference({"S": box(a, -e, c, .001), "N": box(a, D-.001, c, D+e), "W": box(-e, b, .001, d), "O": box(W-.001, b, W+e, d)}[s])
    if G:
        f.fuell(dm, (.95, .95, .95)); f.fuell(wp, (.86, .86, .86), marke=0); f.umriss(wp, LW); f.umriss(r, "A-GRAU")
    else:
        f.schraffur(dm, "DAEMM" if g == "EG" else "XPS"); f.umriss(dm, "A-DAEMM")
        aw = unary_union([w.poly for w in waende(g) if w.mat.startswith("Stahl")]).intersection(wp) if g == "KG" else Polygon(); ks = wp.difference(aw)
        f.fuell(ks, (.93, .93, .93), marke=40); f.schraffur(ks, "KS")
        if g == "KG": f.fuell(aw, (.86, .86, .86), marke=40); f.schraffur(aw, "STB"); f.umriss(aw, LW)
        f.umriss(ks, LW)
    for o in oeff(g):
        (tuer if o.art in ("IT", "DG", "HT") else fenster_gr)(f, o, G)
        if o.art == "LS":
            l = lichtschacht(o); f.umriss(l, "A-GRAU" if G else "A-FENSTER"); f.umriss(l.buffer(.05, join_style=2), "A-GRAU" if G else "A-FENSTER")
    treppe(f, g, G); sanitaer(f, g)
    if not G:
        for n, m in (MOEB if g == "EG" else MOEB_KG): f.rechteck(*m, "A-MOEBEL")
    if g == "EG":
        for s in (SCHACHT, SCHACHT2):
            b = box(s["x0"], s["y0"], s["x1"], s["y1"])
            if s["id"] == "S1": q = box(8.15, 7.375, 9.41, 7.45); f.schraffur(q, "HOLZ"); f.rechteck(8.15, 7.375, 9.41, 7.45, "A-GRAU-F" if G else "A-WAND")
            else: f.umriss(b.difference(b.buffer(-.0125, join_style=2)), "A-GRAU-F" if G else "A-WAND")
            f.linie([(s["x0"], s["y0"]), (s["x1"], s["y1"])], "A-GRAU" if G else "A-VERDECKT", lt="")
            f.linie([(s["x0"], s["y1"]), (s["x1"], s["y0"])], "A-GRAU" if G else "A-VERDECKT", lt="")
        q = SCH_K; f.linie([(q["x0"], q["y1"]), (q["x0"], q["y0"]), (q["x1"], q["y0"])], "A-GRAU-F" if G else "A-WAND"); f.linie([(q["x0"]+.075, q["y1"]), (q["x0"]+.075, q["y0"]+.075), (q["x1"], q["y0"]+.075)], "A-GRAU" if G else "A-FENSTER"); q = ABK_K; f.linie([(q["x0"], q["y1"]), (q["x0"], q["y0"]), (q["x1"], q["y0"]), (q["x1"], q["y1"])], "A-GRAU" if G else "A-VERDECKT")
        f.linie([(3.86, 6.46), (4.91, 6.46), (4.91, 8.725)], "A-GRAU" if G else "A-TREPPE", .5)
    else:
        q = GRUBE; f.rechteck(q["x0"], q["y0"], q["x1"], q["y1"], "A-GRAU" if G else "A-VERDECKT")
STP = {"E01": (3.9, 1.9), "E02": (1.9, 6.35), "E03": (7.05, 5.72), "E04": (7.0, 7.7), "E05": (8.78, 6.98), "E06": (8.62, 8.90), "E07": (10.95, 8.05), "E08": (13.6, 3.5), "E09": (9.6, 3.0), "E10": (13.65, 7.0),
       "K01": (8.6, 5.42), "K02": (8.9, 8.05), "K03": (9.5, 2.4), "K04": (13.75, 5.72), "K05": (2.6, 2.4), "K06": (6.6, 2.4), "K07": (13.75, 9.32), "K08": (13.2, 2.4), "K09": (2.0, 7.4)}
def stempel(f, g, kurz=False, extra=None):
    for r in raeume(g):
        z = [f"{r.nr} {r.name}"]
        if not kurz:
            z += [f"A = {z_(r.nrf)} m²   U = {z_(r.fertig.length)} m", f"LH = {z_(r.lh)} m   {r.belag}", f"OKFF {kote(OKFF[g])} / OKRD {kote(OKRD[g])}"]
        if extra and extra.get(r.nr): z += extra[r.nr]
        x, y = STP[r.nr]; h = 1.9 if not kurz else 1.8
        if r.nr in ("E04", "E05", "E06", "E07", "K04") and not kurz: z = [f"{r.nr}", r.name, f"{z_(r.nrf)} m²"]
        f.notiz([(x, y)], z, h, nah=False, linie=False, rahmen=not kurz, prio=2, fett=False)
def achsen(f, g, ex=1.9):
    for n, x in ACHSEN_X: f.achse(x, n, "x", -.45, D+ex)
    for n, y in ACHSEN_Y: f.achse(y, n, "y", -ex, W+.45)
def mk(n): return 1.0
def oeffmass(f, g):
    """Brüstung/Höhe je Öffnung"""
    for o in oeff(g):
        x0, y0, x1, y1 = o.rect; c = ((x0+x1)/2, (y0+y1)/2)
        t = [o.id, f"{cm(o.b)}/{cm(o.hoehe)}"]
        if o.art in ("F", "LS", "FT"): t.append(f"BRH {cm(o.br) if o.br else '0'}")
        f.notiz([c], t, 1.7, prio=3)
def bemassung(f, g):
    """Umlaufende Maßketten: Öffnungen, Wandachsen/-anschlüsse, Gesamt"""
    s = 1/f.k
    for seite, k0, v in (("S", -.24, -1), ("N", D+.24, 1)):
        os_ = [o for o in oeff(g) if o.wand == f"{g}-AW-{seite}"]; ls = [lichtschacht(o).bounds[1 if seite == "S" else 3] for o in os_ if o.art == "LS"]; k = (min(ls) if seite == "S" else max(ls)) if ls else k0
        k += v*6.5*s; f.kette([0, W]+[p for o in os_ for p in (o.a, o.a+o.b)], "x", k, bez="Öffnungen")
        q = [w for w in waende(g) if w.richtung == "y" and w.typ != "AW" and (w.y0 < 1 if seite == "S" else w.y1 > 9)]; k += v*6.5*s
        f.kette([0, AWD[g], W-AWD[g], W]+[p for w in q for p in (w.x0, w.x1)], "x", k, bez="Wände"); k += v*6.5*s; f.kette([0, W], "x", k, bez="Rohbau"); 
        if seite == "S": k += v*6.5*s; a = aussen(g).bounds; f.kette([a[0], 0, W, a[2]], "x", k, bez="mit Dämmung")
    for seite, k0, v in (("W", -.24, -1), ("O", W+.24, 1)):
        os_ = [o for o in oeff(g) if o.wand == f"{g}-AW-{seite}"]; ls = [lichtschacht(o).bounds[0 if seite == "W" else 2] for o in os_ if o.art == "LS"]; k = (min(ls) if seite == "W" else max(ls)) if ls else k0
        k += v*6.5*s; f.kette([0, D]+[p for o in os_ for p in (o.a, o.a+o.b)], "y", k)
        q = [w for w in waende(g) if w.richtung == "x" and w.typ != "AW" and (w.x0 < 1 if seite == "W" else w.x1 > W-1)]; k += v*6.5*s
        f.kette([0, AWD[g], D-AWD[g], D]+[p for w in q for p in (w.y0, w.y1)], "y", k); k += v*6.5*s; f.kette([0, D], "y", k)
        if seite == "O": k += v*6.5*s; a = aussen(g).bounds; f.kette([a[1], 0, D, a[3]], "y", k)
    # Innenketten
    def innen_x(y, g=g):
        q = sorted((max(w.x0, 0), min(w.x1, W)) for w in waende(g) if w.richtung == "y" and w.y0 < y < w.y1); f.kette([p for a in q for p in a], "x", y)
    def innen_y(x):
        q = sorted((w.y0, w.y1) for w in waende(g) if w.richtung == "x" and w.x0 < x < w.x1); f.kette([p for a in q for p in a], "y", x)
    if g == "EG": innen_x(1.25); innen_x(8.30); innen_y(1.35); innen_y(7.45); innen_y(11.0); innen_y(13.05)
    else: innen_x(1.25); innen_x(8.60); innen_y(1.35); innen_y(7.45); innen_y(11.35); innen_y(14.55)
    # Treppe, Lichtschächte, Schächte
    t = TREPPE; f.kette([t["x0"], t["x0"]+t["fuge"], t["x0"]+t["fuge"]+t["lauf_b"], t["x1"]-t["fuge"]-t["lauf_b"], t["x1"]-t["fuge"], t["x1"]], "x", 6.62, h=1.7); f.kette([5.11, t["y0"], t["podest_y"], D-AWD[g]], "y", 5.45 if g == "EG" else 4.62, h=1.7)
    if g == "KG":
        for o in oeff(g):
            if o.art != "LS": continue
            b = lichtschacht(o).bounds; s_ = o.wand[-1]; e = f.m(3)
            if s_ in "SN": k_ = b[1]+e if s_ == "S" else b[3]-e; f.kette([b[0], b[2]], "x", k_, h=1.7); f.kette([b[1], b[3]], "y", b[2]-e, h=1.7)
            else: k_ = b[0]+e if s_ == "W" else b[2]-e; f.kette([b[1], b[3]], "y", k_, h=1.7); f.kette([b[0], b[2]], "x", b[3]-e, h=1.7)
        f.kette([6.485, GRUBE["y0"], GRUBE["y1"], D-AWD[g]], "y", GRUBE["x0"]-.15, h=1.7); f.kette([GRUBE["x0"], GRUBE["x1"], 12.285], "x", GRUBE["y1"]+.45, h=1.7)
    else:
        f.kette([D-.255-.02+.02, D-.175], "y", 3.25, h=1.7) if False else None
        f.kette([6.485, 7.375, 7.45, 7.80, 7.915, 8.115, D-.175], "y", 9.30, h=1.7); f.kette([SCHACHT2["y0"], SCHACHT2["y1"], D-.175], "y", 6.62, h=1.7); f.kette([6.135, SCHACHT2["x1"]], "x", 8.04, h=1.7)
        f.kette([3.155, 3.685], "x", 9.02, h=1.7); f.kette([9.085, 9.465, 9.815], "y", 3.06, h=1.7)
    # Türen in Innenwänden: Lage zu nächster Wandecke
    for o in oeff(g):
        if o.w.typ == "AW": continue
        w = o.w; h = w.richtung == "x"; an = sorted(p for x in waende(g) if x.richtung != w.richtung for p in ((x.x0, x.x1) if h else (x.y0, x.y1)) if (x.y0 <= w.y1+.02 and x.y1 >= w.y0-.02 if h else x.x0 <= w.x1+.02 and x.x1 >= w.x0-.02))
        l = [p for p in an if p <= o.a+.001]; r_ = [p for p in an if p >= o.a+o.b-.001]
        k = (w.y0-.16 if o.auf > 0 else w.y1+.16) if h else (w.x0-.10 if o.auf > 0 else w.x1+.22); pos = [o.a, o.a+o.b]
        if l and (not r_ or o.a-l[-1] <= r_[0]-o.a-o.b): pos.insert(0, l[-1])
        elif r_: pos.append(r_[0])
        f.kette(pos, "x" if h else "y", k, h=1.8)

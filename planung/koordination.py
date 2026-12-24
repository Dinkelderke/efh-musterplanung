"""Kollisionsprüfung (Leitung/Leitung, Leitung/Gerät, Gerät/Bauwerk, Wartungsflächen) und Durchbruchsplanung."""
import math, itertools
import numpy as np
from .netz import *
MIN = .010       # Mindestabstand zwischen Außenflächen inkl. Dämmung
def _segseg(p1, q1, p2, q2):
    p1, q1, p2, q2 = map(np.array, (p1, q1, p2, q2)); d1, d2, r = q1-p1, q2-p2, p1-p2
    a, e, f_ = d1@d1, d2@d2, d2@r; c = d1@r; b = d1@d2; den = a*e-b*b
    s = np.clip((b*f_-c*e)/den, 0, 1) if den > 1e-12 else 0.
    t = (b*s+f_)/e
    if t < 0: t = 0; s = np.clip(-c/a, 0, 1)
    elif t > 1: t = 1; s = np.clip((b-c)/a, 0, 1)
    c1, c2 = p1+d1*s, p2+d2*t
    return float(np.linalg.norm(c1-c2)), c1
def _segbox(p, q, bx, n=60):
    p, q = np.array(p), np.array(q); lo, hi = np.array(bx[:3]), np.array(bx[3:])
    n = max(2, int(np.linalg.norm(q-p)/.02)); best = (9, p)
    for i in range(n+1):
        x = p+(q-p)*i/n; d = float(np.linalg.norm(np.maximum(np.maximum(lo-x, x-hi), 0)))
        if d < best[0]: best = (d, x)
    return best
def segs(l): return list(zip(l.pts, l.pts[1:]))
def rinnen_boxen():
    out = []
    for id_, p in RINNE:
        for a, b in zip(p, p[1:]):
            out.append((id_, (min(a[0], b[0])-.05, min(a[1], b[1])-.05, a[2]-.03, max(a[0], b[0])+.05, max(a[1], b[1])+.05, a[2]+.03)))
    return out
def verbunden(a, b): return b.id in a.verb or a.id in b.verb
def kollisionen():
    K = []; n = 0
    for a, b in itertools.combinations(LEITUNGEN, 2):
        best = (9, None)
        for (p, q), (u, v) in itertools.product(segs(a), segs(b)):
            if min(p[2], q[2])-a.r-b.r > max(u[2], v[2])+.2 or min(u[2], v[2])-a.r-b.r > max(p[2], q[2])+.2: continue
            d, x = _segseg(p, q, u, v)
            if d < best[0]: best = (d, x)
        n += 1; frei = best[0]-a.r-b.r
        if frei < MIN-1e-6:
            if verbunden(a, b): continue
            K.append(dict(a=a.id, b=b.id, frei=frei, ort=best[1], art="Leitung/Leitung"))
    rb = rinnen_boxen()
    for l in LEITUNGEN:
        for gid, bx, vb in [(g.id, g.box, g.id in l.verb) for g in GERAETE]+[(i, b, False) for i, b in rb]:
            n += 1
            d = min((_segbox(p, q, bx) for p, q in segs(l)), key=lambda t: t[0])
            if d[0]-l.r < MIN-1e-6 and not vb: K.append(dict(a=l.id, b=gid, frei=d[0]-l.r, ort=d[1], art="Leitung/Gerät"))
    for g1, g2 in itertools.combinations(GERAETE, 2):
        n += 1; a, b = g1.box, g2.box
        if all(a[i] < b[i+3]-1e-4 and b[i] < a[i+3]-1e-4 for i in range(3)): K.append(dict(a=g1.id, b=g2.id, frei=-1, ort=a[:3], art="Gerät/Gerät"))
    # Gerät/Wand und Wartungsfläche/Gerät
    for g1 in GERAETE:
        bx = g1.box
        for w in WAENDE:
            if bx[2] > w.z1 or bx[5] < w.z0: continue
            n += 1; q = box(bx[0], bx[1], bx[3], bx[4]).intersection(w.poly)
            if q.area > 1e-5: K.append(dict(a=g1.id, b=w.id, frei=-1, ort=bx[:3], art="Gerät/Wand"))
        if g1.wart:
            for g2 in GERAETE:
                if g2 is g1: continue
                n += 1; a, b = g1.wart, g2.box
                if all(a[i] < b[i+3]-1e-3 and b[i] < a[i+3]-1e-3 for i in range(3)): K.append(dict(a=g1.id+" Wartung", b=g2.id, frei=-1, ort=b[:3], art="Wartungsfläche"))
            for l in LEITUNGEN:
                n += 1
                bw = (g1.wart[0]+.02, g1.wart[1]+.02, max(g1.wart[2], FK if g1.wart[2] < -1 else 0)+.03, g1.wart[3]-.02, g1.wart[4]-.02, g1.wart[5])
                for p, q in segs(l):
                    d, x = _segbox(p, q, bw)
                    if d < 1e-6 and g1.id not in l.verb: K.append(dict(a=g1.id+" Wartung", b=l.id, frei=-1, ort=x, art="Wartungsfläche")); break
    # Leitung in/an Bauteilen: Parallelverlauf in Wand (kein Durchgang) und Türen
    for l in LEITUNGEN:
        for p, q in segs(l):
            for w in WAENDE:
                lo, hi = max(min(p[2], q[2]), w.z0), min(max(p[2], q[2]), w.z1)
                if lo > hi+1e-9: continue
                n += 1; s = LineString_(p, q)
                rr = l.r - .001
                wx = w.poly.buffer(0)
                if s.length < 1e-6:
                    if Point(p[0], p[1]).distance(wx) < rr: K.append(dict(a=l.id, b=w.id, frei=Point(p[0], p[1]).distance(wx)-rr, ort=p, art="Leitung/Wand"))
                    continue
                par = (abs(q[0]-p[0]) > abs(q[1]-p[1])) == (w.richtung == "x")
                if par and s.distance(wx) < rr and s.buffer(rr).intersection(wx).area > .02*rr: K.append(dict(a=l.id, b=w.id, frei=s.distance(wx)-rr, ort=p, art="Leitung/Wand"))
            # lichte Höhe über Türen/Fenstern
            for o in OEFFNUNGEN:
                if o.art == "DG": continue
                bx = o.rect; bb = (bx[0], bx[1], o.z0, bx[2], bx[3], o.z1); n += 1
                d, x = _segbox(p, q, bb)
                if d < l.r-1e-3 and math.dist(p, q) > 1e-6: K.append(dict(a=l.id, b=o.id, frei=d-l.r, ort=x, art="Leitung/Öffnung"))
    return K, n
from shapely.geometry import LineString, Point
def LineString_(p, q): return LineString([(p[0], p[1]), (q[0], q[1])])

# ------------------------------------------------------------ Durchbrüche
DECKEN = {"DK": ("Decke über KG", UKD["KG"], OKRD["EG"]), "DA": ("Dachdecke", UKD["EG"], OK_DD), "BP": ("Bodenplatte", UK_BP, OKRD["KG"])}
def _runde(x, r=.05): return math.ceil(x/r-1e-6)*r
def durchbrueche():
    R = []
    for l in LEITUNGEN:
        for p, q in segs(l):
            s = LineString_(p, q)
            if s.length > 1e-6:
                for w in WAENDE:
                    x = s.intersection(w.poly)
                    if x.is_empty or x.length < w.d*.6: continue
                    c = x.centroid; t = s.project(c)/s.length; z = p[2]+(q[2]-p[2])*t
                    if not (w.z0 < z < w.z1): continue
                    a = c.x if w.richtung == "x" else c.y
                    R.append(dict(wo="W", bt=w.id, g=w.g, a=a, z=z, r=l.r, l=l.id, x=c.x, y=c.y))
            if abs(q[2]-p[2]) > 1e-6 and 0 < p[1] < D:
                for k, (nm, z0, z1) in DECKEN.items():
                    lo, hi = min(p[2], q[2]), max(p[2], q[2])
                    if k == "BP" and GRUBE["x0"] < p[0] < GRUBE["x1"] and GRUBE["y0"] < p[1] < GRUBE["y1"]: continue
                    if lo < z1-.02 and hi > z0+.02 and lo <= z0+.09 and hi >= z1-.02:
                        R.append(dict(wo="D", bt=k, g="EG" if k == "DA" else "KG", x=p[0], y=p[1], r=l.r, l=l.id))
    # Gruppieren: Öffnungen mit lichtem Zwischenraum < 10 cm zusammenfassen
    DL = []
    for wo in "WD":
        for bt in dict.fromkeys(r["bt"] for r in R if r["wo"] == wo):
            G = [[r] for r in R if r["wo"] == wo and r["bt"] == bt]
            def bb(gr):
                if wo == "W": return (min(r["a"]-r["r"] for r in gr), min(r["z"]-r["r"] for r in gr), max(r["a"]+r["r"] for r in gr), max(r["z"]+r["r"] for r in gr))
                return (min(r["x"]-r["r"] for r in gr), min(r["y"]-r["r"] for r in gr), max(r["x"]+r["r"] for r in gr), max(r["y"]+r["r"] for r in gr))
            ch = True
            while ch:
                ch = False
                for a, b in itertools.combinations(G, 2):
                    A_, C = bb(a), bb(b)
                    if max(A_[0], C[0])-min(A_[2], C[2]) < .10 and max(A_[1], C[1])-min(A_[3], C[3]) < .10:
                        a.extend(b); G.remove(b); ch = True; break
            for gr in G:
                x0, y0, x1, y1 = bb(gr); lt = sorted({r["l"] for r in gr})
                DL.append(dict(wo=wo, bt=bt, g=gr[0]["g"], bb=(x0, y0, x1, y1), l=lt, gr=gr))
    # FBH-Schlitze im Wandfuß
    DL.append(dict(wo="W", bt="EG-IW5", g="EG", bb=(8.20, -.155, 9.36, -.07), l=["FBH HK01–HK11"], gr=[], fest=(8.19, 1.18, -.16, .11)))
    DL.append(dict(wo="W", bt="KG-IW5", g="KG", bb=(8.10, FK-.155, 8.70, FK-.07), l=["FBH HK21–HK26"], gr=[], fest=(8.10, .60, FK-.09, .11)))
    DL.append(dict(wo="W", bt="KG-AW-N", g="KG", bb=(12.93, 0, 13.27, 0), l=["Mehrsparteneinführung (PWC, Strom, Telekom)"], gr=[], kern=(13.00, -1.45, .20)))
    DL.append(dict(wo="W", bt="KG-IW9", g="KG", bb=(8.55, 0, 8.75, 0), l=["Kabelrinne R1"], gr=[], fest=(8.55, .20, -.84, .14)))
    aus = []; zl = {"W": 0, "D": 0}
    for d in sorted(DL, key=lambda d: (d["wo"] != "W", d["g"] != "KG", d["bt"], d["bb"][0])):
        x0, y0, x1, y1 = d["bb"]; gws = sorted({LTG[i].gw for i in d["l"] if i in LTG}) or (["H"] if "FBH" in d["l"][0] else ["E"] if "rinne" in d["l"][0] else ["T", "E"])
        einzel = len(d["gr"]) == 1; aw = d["bt"].startswith("KG-AW"); art = "eckig"
        if d["bt"] == "KG-AW-N" and any(LTG[i].id == "C1" for i in d["l"] if i in LTG): continue
        if "kern" in d: a, z, dm = d["kern"]; art = "Kernbohrung"; b = h = dm; ma, mz = a, z
        elif "fest" in d: a, b, z, h = d["fest"]; ma, mz = a+b/2, z+h/2
        elif d["wo"] == "W" and einzel and d["g"] == "KG" and y0 < OKRD["KG"]+.10:            # Wandfuß: Aussparung auf OK Bodenplatte, keine Bohrung in die Platte
            r = d["gr"][0]; b = _runde(2*r["r"]+.05); h = .13; ma, mz = r["a"], OKRD["KG"]+.065
        elif aw or (einzel and (d["wo"] == "D" or d["gr"][0]["r"] < .13) and d["bt"] != "DA" and not d["bt"].startswith("KG-AW")):
            r = d["gr"][0]; art = "Kernbohrung"
            roh = 2*r["r"]+(.05 if not aw else .04)
            stufen = [.05, .08, .10, .12, .15, .16, .18, .20, .25, .30, .35]
            b = h = next(s for s in stufen if s >= roh-1e-6)
            ma, mz = (r["a"], r["z"]) if d["wo"] == "W" else (r["x"], r["y"])
        else:
            sp = .025
            b, h = _runde(x1-x0+2*sp), _runde(y1-y0+2*sp); ma, mz = (x0+x1)/2, (y0+y1)/2
            if d["wo"] == "W" and mz+h/2 > UKD[d["g"]]: mz = UKD[d["g"]]-h/2
            if d["wo"] == "W" and mz+h/2 > UKD[d["g"]]-.03: 
                h = round(UKD[d["g"]]-(mz-h/2), 3); mz = UKD[d["g"]]-h/2
        zl[d["wo"]] += 1; e = dict(nr=f"{'W' if d['wo']=='W' else 'D'}{zl[d['wo']]:02d}", wo=d["wo"], bt=d["bt"], g=d["g"], gw="/".join(gws), art=art, b=b, h=h, ltg=d["l"], einzel=einzel)
        if d["wo"] == "W":
            w = WAND[d["bt"]]; m = (w.x0+w.x1)/2 if w.richtung == "y" else (w.y0+w.y1)/2
            e.update(a=ma, z=mz, x=ma if w.richtung == "x" else m, y=ma if w.richtung == "y" else m, t=w.d, uk=mz-h/2, trag=w.typ != "NT")
        else: e.update(x=ma, y=mz, t=DECKEN[d["bt"]][2]-DECKEN[d["bt"]][1], trag=True)
        aus.append(e)
    return aus
DB = durchbrueche()
DBL = {l: [d for d in DB if l in d['ltg']] for l in LTG}
def dbnr(l, wo, bt=None): return next(d['nr'] for d in DB if l in d['ltg'] and d['wo'] == wo and (bt is None or d['bt'] == bt))
def quert_ohne_db():
    """Prüfung: jede Leitungsquerung muss vollständig in einem Durchbruch liegen"""
    f = []
    for l in LEITUNGEN:
        for p, q in segs(l):
            s = LineString_(p, q)
            for w in WAENDE:
                if s.length < 1e-6: break
                x = s.intersection(w.poly)
                if x.is_empty or x.length < .05: continue
                c = x.centroid; t = s.project(c)/s.length; z = p[2]+(q[2]-p[2])*t
                if not (w.z0 < z < w.z1): continue
                a = c.x if w.richtung == "x" else c.y
                if any(o.wand == w.id and o.a <= a-l.r and o.a+o.b >= a+l.r and o.z0 <= z-l.r and o.z1 >= z+l.r for o in OEFFNUNGEN): continue
                ok = any(d["wo"] == "W" and d["bt"] == w.id and abs(d["a"]-a) <= d["b"]/2-l.r+1e-3 and abs(d["z"]-z) <= d["h"]/2-l.r+1e-3 or (d["art"] == "Kernbohrung" and d["wo"] == "W" and d["bt"] == w.id and math.hypot(d["a"]-a, d["z"]-z) <= d["b"]/2-min(l.r, d["b"]/2)+1e-3 and l.id == "C1") for d in DB)
                if not ok: f.append((l.id, w.id, round(a, 3), round(z, 3)))
            if abs(q[2]-p[2]) > 1e-6 and s.length < 1e-6 and 0 < p[1] < D:
                for k, (nm, z0, z1) in DECKEN.items():
                    lo, hi = min(p[2], q[2]), max(p[2], q[2])
                    if lo < z1-.02 and hi > z0+.02 and lo <= z0+.09:
                        ok = any(d["wo"] == "D" and d["bt"] == k and abs(d["x"]-p[0]) <= d["b"]/2-l.r+1e-3 and abs(d["y"]-p[1]) <= d["h"]/2-l.r+1e-3 for d in DB)
                        if not ok and not (k == "BP"): f.append((l.id, k, round(p[0], 3), round(p[1], 3)))
    return f
def engstellen(n=15):
    """kleinste lichte Abstände nicht verbundener Leitungen (inkl. Dämmung)"""
    R = []
    for a, b in itertools.combinations(LEITUNGEN, 2):
        if verbunden(a, b): continue
        d, x = min((_segseg(p, q, u, v) for (p, q), (u, v) in itertools.product(segs(a), segs(b))), key=lambda t: t[0]); R.append((d-a.r-b.r, a.id, b.id, tuple(float(v) for v in x)))
    return sorted(R)[:n]
if __name__ == "__main__":
    K, n = kollisionen(); print(n, "Prüfungen,", len(K), "Kollisionen")
    for k in K: print(k["art"], k["a"], k["b"], round(k["frei"], 3), [round(float(x), 2) for x in k["ort"]])
    print(len(DB), "Durchbrüche"); 
    for d in DB: print(d["nr"], d["bt"], d["art"], round(d["b"], 2), "x", round(d["h"], 2), "x%.2f y%.2f" % (d["x"], d["y"]), "UK %.3f" % d["uk"] if "uk" in d else "", d["ltg"])
    print("ohne DB:", quert_ohne_db())

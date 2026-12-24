"""Schnitte und Wandansichten der TGA aus dem 3D-Modell."""
from .grundriss import *
from .netz import *
from .armaturen import ARM
from .ausstattung import lage, ACHSEN_X, ACHSEN_Y
from .koordination import DB, DECKEN, rinnen_boxen
BL = {"N": ("y", 1, 1), "S": ("y", -1, -1), "O": ("x", 1, -1), "W": ("x", -1, 1)}     # Blick: Ebene normal zu, Tiefenrichtung, Vorzeichen u
class Schnitt:
    """Blick 'N','S','O','W' von Ebene s bis Tiefe t; u = sgn * Weltkoordinate"""
    def __init__(s, f, blick, ebene, tiefe): s.f, s.b, s.s, s.t = f, blick, ebene, tiefe; s.n, s.d, s.v = BL[blick]
    def u(s, p): return s.v*(p[0] if s.n == "y" else p[1])
    def tief(s, p): return s.d*((p[1] if s.n == "y" else p[0])-s.s)
    def rect(s, u0, z0, u1, z1): return box(min(s.v*u0, s.v*u1), z0, max(s.v*u0, s.v*u1), z1)
    def architektur(s, daecher=False, fb=True, boden=True):
        f = s.f; W_ = []; ks = []
        for w in WAENDE:
            a0, a1, q0, q1 = (w.y0, w.y1, w.x0, w.x1) if s.n == "y" else (w.x0, w.x1, w.y0, w.y1)
            if not a0 <= s.s <= a1: continue
            p = s.rect(q0, w.z0, q1, w.z1)
            for o in OEFFNUNGEN:
                if o.wand != w.id: continue
                x = o.rect; c0, c1, d0, d1 = (x[1], x[3], x[0], x[2]) if s.n == "y" else (x[0], x[2], x[1], x[3])
                if c0 <= s.s <= c1: p = p.difference(s.rect(d0, o.z0, d1, o.z1))
            for d in DB:
                if d["wo"] == "W" and d["bt"] == w.id and abs((d["y"] if s.n == "y" else d["x"])-s.s) <= d["b"]/2 and (w.richtung == "x") != (s.n == "y"): p = p.difference(s.rect(q0-.01, d["z"]-d["h"]/2, q1+.01, d["z"]+d["h"]/2))
            (W_ if w.mat.startswith("Stahl") else ks).append(p)
        U_ = W if s.n == "y" else D
        for k, (nm, z0, z1) in DECKEN.items():
            if k == "DA" and not daecher: continue
            p = s.rect(0, z0, U_, z1)
            if k == "DK":
                b = DECKENLOCH.bounds; c = (b[1], b[3], b[0], b[2]) if s.n == "y" else (b[0], b[2], b[1], b[3])
                if c[0] < s.s < c[1]: p = p.difference(s.rect(c[2], z0-1, c[3], z1+1))
            if k == "BP":
                q = GRUBE; c = (q["y0"], q["y1"], q["x0"], q["x1"]) if s.n == "y" else (q["x0"], q["x1"], q["y0"], q["y1"])
                if c[0] < s.s < c[1]: p = p.union(s.rect(c[2]-.25, z0-GRUBE["t"], c[3]+.25, z0)).difference(s.rect(c[2], OKRD["KG"]-GRUBE["t"], c[3], OKRD["KG"]+1))
            for d in DB:
                if d["wo"] == "D" and d["bt"] == k:
                    c, h, m, b = (d["y"], d["h"], d["x"], d["b"]) if s.n == "y" else (d["x"], d["b"], d["y"], d["h"])
                    if abs(c-s.s) <= h/2: p = p.difference(s.rect(m-b/2, z0-1, m+b/2, z1+1))
            W_.append(p)
        ksu = unary_union(ks) if ks else Polygon(); stb = unary_union(W_)
        if fb:
            for g in ("KG", "EG"):
                z = OKFF[g]; r = s.rect(AWD[g], z-AUFBAU[g], U_-AWD[g], z).difference(unary_union([ksu.buffer(.002), stb.buffer(.0005)]))
                if g == "KG" and ((GRUBE["y0"] < s.s < GRUBE["y1"]) if s.n == "y" else (GRUBE["x0"] < s.s < GRUBE["x1"])): r = r.difference(s.rect(*((GRUBE["x0"], -4, GRUBE["x1"], 0) if s.n == "y" else (GRUBE["y0"], -4, GRUBE["y1"], 0))))
                b = DECKENLOCH.bounds; c = (b[1], b[3], b[0], b[2]) if s.n == "y" else (b[0], b[2], b[1], b[3])
                if g == "EG" and c[0] < s.s < c[1]: r = r.difference(s.rect(c[2], -1, c[3], 1))
                f.fuell(r, (.96, .95, .90)); f.umriss(r, "A-GRAU"); 
        f.fuell(ksu, (.92, .92, .92)); f.schraffur(ksu, "KS"); f.umriss(ksu, "A-WAND"); f.fuell(stb, (.85, .85, .85)); f.schraffur(stb, "STB"); f.umriss(stb, "A-WAND")
    def oeffnungen(s):
        """Öffnungen in der Rückwand der Ansicht"""
        for o in OEFFNUNGEN:
            w = o.w; h = w.richtung == "x"
            if h != (s.n == "y"): continue
            m = (w.y0+w.y1)/2 if h else (w.x0+w.x1)/2
            if 0 < s.d*(m-s.s) < s.t+.25: s.f.umriss(s.rect(o.a, o.z0, o.a+o.b, o.z1), "A-FENSTER")
    def geraete(s, gws="HTALE", text=True, maxz=9, minz=-9):
        for G in sorted(GERAETE, key=lambda g: -max(s.tief(g.box[:3]), s.tief(g.box[3:]))):
            t0, t1 = sorted((s.tief(G.box[:3]), s.tief(G.box[3:])))
            if G.gw not in gws or t1 < .001 or t0 > s.t or G.box[2] > maxz or G.box[5] < minz: continue
            p = s.rect(s.v*s.u(G.box[:3]), G.box[2], s.v*s.u(G.box[3:]), G.box[5]); s.f.fuell(p, (1, 1, 1) if t0 > -.001 else (.9, .9, .9)); s.f.umriss(p, "T-GERAET")
            if text: c = p.centroid; s.f.notiz([(c.x, c.y)], [f"{G.pos}  {G.name}"]+([G.typ] if G.typ else []), 1.9, rahmen=True, prio=2)
        for i, c in rinnen_boxen():
            t0, t1 = sorted((s.tief(c[:3]), s.tief(c[3:])))
            if "E" in gws and t1 > 0 and t0 < s.t: s.f.umriss(s.rect(s.v*s.u(c[:3]), c[2], s.v*s.u(c[3:]), c[5]), "T-RINNE")
    def leitungen(s, gws="HTALE", text=1, z=False, zmin=-9, zmax=9, nur=None):
        f = s.f; I = []
        for l in LEITUNGEN:
            if l.gw not in gws or (nur and l.id not in nur): continue
            for p, q in zip(l.pts, l.pts[1:]):
                a, b = s.tief(p), s.tief(q)
                if max(a, b) < 0 or min(a, b) > s.t: continue
                if abs(b-a) > 1e-9:
                    t0, t1 = sorted(((0-a)/(b-a), (s.t-a)/(b-a))); t0, t1 = max(0, t0), min(1, t1)
                    if t1 <= t0: continue
                    P = [tuple(p[k]+(q[k]-p[k])*t for k in range(3)) for t in (t0, t1)]
                else: P = [p, q]
                I.append((min(a, b), l, P, a*b < 0 or min(abs(a), abs(b)) < .02))
        lab = {}
        for t, l, (p, q), schn in sorted(I, key=lambda i: -i[0]):
            L = "L-"+l.sys; c = LY[L][0]; A_, B = (s.u(p), p[2]), (s.u(q), q[2]); d = math.dist(A_, B)
            if d < .02:
                if l.iso > .004: f.kreis(*A_, l.r, L, .09)
                f.kreis(*A_, l.da/2, L, .3, lt="", fill=tuple(int(255-(255-v)*.35) for v in c) if schn else (255, 255, 255))
            else:
                g = LineString([A_, B])
                if l.da/2*f.k > .9:
                    q_ = g.buffer(l.da/2, cap_style=2); f.fuell(q_, tuple(1-(1-v/255)*.22 for v in c)); f.umriss(q_, L, .25, lt=""); f.linie([A_, B], L, .13, lt="S")
                else: f.linie([A_, B], L)
                if l.iso > .004: f.umriss(g.buffer(l.r, cap_style=2), L, .09, tuple(int(v*.5+127) for v in c), "")
            if zmin <= min(p[2], q[2]) or max(p[2], q[2]) <= zmax: lab.setdefault(l.id, []).append((d, A_, B, p, q))
        if text:
            for i, v in lab.items():
                l = LTG[i]; d, A_, B, p, q = max(v, key=lambda x: x[0]); t = f"{i}  {DIM[l.dim][2]}" if text > 1 else i
                if z: t += (f"  RA {kote(p[2])}/{kote(p[2]-OKFF['KG'])}" if d < .02 or abs(p[2]-q[2]) < .01 else f"  RA {kote(min(p[2], q[2]))}…{kote(max(p[2], q[2]))}")+("  ["+(lage(x=p[0]) if s.n == 'y' else lage(y=p[1]))+"]" if d < .02 or abs(A_[0]-B[0]) < .01 else "")
                f.notiz([((x[1][0]+x[2][0])/2, (x[1][1]+x[2][1])/2) for x in v], t, 1.8, LY["L-"+l.sys][0], parallel=[(x[1], x[2]) for x in sorted(v, key=lambda x: -x[0]) if x[0] > .3])
    def armaturen(s, gws="HTA"):
        f = s.f
        for a in ARM:
            if a["gw"] in gws and 0 <= s.tief(a["p"]) <= s.t:
                x, y = s.u(a["p"]), a["p"][2]; r = f.m(1.0); c = LY["L-"+LTG[a["l"]].sys][0]
                if a["art"] in ("KH", "KW", "ABS"): f.fuell(Polygon([(x-r, y-r*.6), (x-r, y+r*.6), (x, y)]), c); f.fuell(Polygon([(x+r, y-r*.6), (x+r, y+r*.6), (x, y)]), c)
                else: f.kreis(x, y, r*.8, "T-GERAET", .25, c, fill=(255, 255, 255))
                f.notiz([(x, y)], a["pos"], 1.7, c)

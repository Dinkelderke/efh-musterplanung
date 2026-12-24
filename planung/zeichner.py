"""Zeichen-Engine: jede Primitive wird gleichzeitig als PDF (Papier, Maßstab) und DXF (Modellbereich 1:1 in mm,
Layout mit Ansichtsfenstern) ausgegeben. Beschriftungen werden kollisionsfrei über eine Rasterkarte platziert."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA_
from shapely.geometry import Polygon, MultiPolygon, LineString, box
from .basis import *
_D = "/usr/share/fonts/truetype/"
def _find(n):
    for r, _, fs in os.walk("/usr/share/fonts"):
        if n in fs: return os.path.join(r, n)
pdfmetrics.registerFont(TTFont("N", _find("LiberationSans-Regular.ttf"))); pdfmetrics.registerFont(TTFont("F", _find("LiberationSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DV", _find("DejaVuSans.ttf")))
MM = 72/25.4
FMT = {"A0": (1189, 841), "A1": (841, 594), "A2": (594, 420), "A3": (420, 297)}
# Layer: (RGB, Strichstärke mm, Linientyp)
LY = {"A-WAND": ((0, 0, 0), .35, None), "A-WAND-F": ((0, 0, 0), .50, None), "A-DAEMM": ((60, 60, 60), .18, None), "A-FENSTER": ((0, 0, 0), .18, None), "A-TUER": ((0, 0, 0), .18, None),
      "A-MOEBEL": ((130, 130, 130), .13, None), "A-TREPPE": ((0, 0, 0), .18, None), "A-VERDECKT": ((60, 60, 60), .18, "D"), "A-ACHSE": ((150, 0, 0), .13, "S"), "A-MASS": ((0, 0, 0), .13, None), "A-TEXT": ((0, 0, 0), .18, None),
      "A-GRAU": ((165, 165, 165), .13, None), "A-GRAU-F": ((150, 150, 150), .18, None), "A-GELAENDE": ((90, 60, 20), .35, None), "A-HOEHE": ((0, 0, 0), .13, None), "A-ABDICHT": ((0, 0, 200), .50, "D"), "A-GRENZE": ((200, 0, 0), .50, "S"),
      "T-GERAET": ((0, 0, 0), .35, None), "T-WARTUNG": ((0, 120, 200), .18, "D"), "T-DB": ((200, 0, 160), .35, None), "T-RINNE": ((90, 90, 90), .25, None), "E-INST": ((0, 60, 160), .25, None), "RAHMEN": ((0, 0, 0), .35, None), "HILF": ((120, 120, 120), .13, None)}
from .netz import SYS
for k, (_, _, c) in SYS.items(): LY["L-"+k] = (c, .5 if k not in ("PWH-C", "ENT") else .35, {"HR": "D", "PWH": "D", "PWH-C": "P", "ENT": "D"}.get(k))
LY["L-RW"] = ((0, 90, 160), .5, "D")
DASH = {"D": (2.4, 1.2), "S": (6, 1.2, .8, 1.2), "P": (.6, 1.0)}
def bw(s, h, fett=False): return pdfmetrics.stringWidth(s, "F" if fett else "N", 100)/100*h*1.38/MM*MM   # Breite in mm bei Schrifthöhe h (Versalhöhe)
FS = 1.38      # Schriftgrad = Versalhöhe × 1,38

class Blatt:
    PX = 2
    def __init__(s, nr, titel, fmt="A1", massstab="1:50", gewerk="Architektur", dname=None):
        s.nr, s.titel, s.fmt, s.massstab, s.gewerk = nr, titel, fmt, massstab, gewerk
        s.w, s.h = FMT[fmt]; s.name = dname or f"{nr}_{titel}".replace(" ", "_").replace("/", "-").replace(":", "").replace("–", "-").replace(",", "").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss").replace("Ä", "Ae").replace("Ö", "Oe").replace("Ü", "Ue").replace("(", "").replace(")", "").replace("__", "_").replace("+", "u")
        s.pdf = pfad("plaene", "pdf", s.name+".pdf"); s.c = canvas.Canvas(s.pdf, pagesize=(s.w*MM, s.h*MM)); s.c.setTitle(f"{nr} {titel}"); s.c.setLineJoin(0)
        s.doc = ezdxf.new("R2018", setup=True); s.doc.units = 4; s.doc.header["$INSUNITS"] = 4
        for lt, pat in (("EFH_D", [3.6, 2.4, -1.2]), ("EFH_S", [9.2, 6, -1.2, .8, -1.2]), ("EFH_P", [1.6, .6, -1.0])): s.doc.linetypes.add(lt, pat)
        s.doc.styles.add("EFH", font="LiberationSans-Regular.ttf"); s.doc.styles.add("EFHB", font="LiberationSans-Bold.ttf")
        for k, (c, lw, lt) in LY.items():
            l = s.doc.layers.add(k); l.rgb = c; l.dxf.lineweight = min((5, 9, 13, 15, 18, 20, 25, 30, 35, 40, 50, 53, 60, 70), key=lambda x: abs(x-lw*100))
            if lt: l.dxf.linetype = "EFH_"+lt
        s.msp = s.doc.modelspace(); s.psp = s.doc.paperspace(); s.psp.page_setup(size=(s.w, s.h), margins=(0, 0, 0, 0), units="mm")
        s.geo = Image.new("L", (s.w*s.PX, s.h*s.PX), 0); s.txt = Image.new("L", (s.w*s.PX, s.h*s.PX), 0); s.dg = ImageDraw.Draw(s.geo); s.dt = ImageDraw.Draw(s.txt)
        s.felder = []; s.p = Feld(s, 0, 0, s.w, s.h, 1, 0, 0, papier=True); s.warn = []; s.koll = 0; s.ntext = 0; s.ausser = 0
        s._rahmen()
    def feld(s, x, y, w, h, M, x0, y0, titel=None):
        f = Feld(s, x, y, w, h, M, x0, y0); s.felder.append(f)
        f.off = (len(s.felder)-1)*200000.0
        s.psp.add_viewport(center=(x+w/2, y+h/2), size=(w, h), view_center_point=((x0*1000+f.off+w*M/2), y0*1000+h*M/2), view_height=h*M)
        if titel: s.p.text(x+w/2, y-5, titel, 3.5, "m", fett=True)
        return f
    def _rahmen(s):
        p = s.p; p.rechteck(20, 10, s.w-10, s.h-10, "RAHMEN", .7)
        for i in range(1, int(s.w//210)): p.linie([(210*i, 0), (210*i, 5)], "HILF")
    def kopf(s, hinweise=(), b=180):
        """Plankopf rechts unten; Rückgabe y-Oberkante"""
        p = s.p; x1 = s.w-10; x0 = x1-b; y = 10
        p.fuell(box(x0, y, x1, y+88), (1, 1, 1)); p.rechteck(x0, y, x1, y+88, "RAHMEN", .7)
        for yy in (y+12, y+24, y+45, y+59, y+73): p.linie([(x0, yy), (x1, yy)], "RAHMEN", .25)
        def z(x, yy, l, v, h=2.5, fett=False): p.text(x+1.5, yy+7.6, l, 1.6, "l", farbe=(90, 90, 90)); p.text(x+1.5, yy+2.4, v, h, "l", fett=fett)
        z(x0, y, "Plan-Nr.", s.nr, 3.5, True); z(x0+62, y, "Index", PROJEKT["index"], 3.5, True); z(x0+80, y, "Maßstab", s.massstab, 2.8, True); z(x0+126, y, "Format", s.fmt, 2.5); z(x0+146, y, "Datum", PROJEKT["datum"], 2.5)
        for xx in (62, 80, 126, 146): p.linie([(x0+xx, y), (x0+xx, y+12)], "RAHMEN", .18)
        z(x0, y+12, "Leistungsphase / Gewerk", f"LPH 5 Ausführungsplanung – {s.gewerk}"); z(x0+126, y+12, "Höhenbezug", "±0,00 = 57,15 m ü. NHN", 2.2); p.linie([(x0+126, y+12), (x0+126, y+24)], "RAHMEN", .18)
        p.text(x0+1.5, y+41.5, "Planinhalt", 1.6, "l", farbe=(90, 90, 90))
        zl = p.umbruch(s.titel, 4.0, b-6, True)
        for i, t in enumerate(zl[:2]): p.text(x0+1.5, y+34.5-6.6*i, t, 4.0, "l", fett=True)
        p.text(x0+1.5, y+55.8, "Projekt", 1.6, "l", farbe=(90, 90, 90)); p.text(x0+1.5, y+50.8, PROJEKT["name"], 2.8, "l", fett=True); p.text(x0+1.5, y+46.6, PROJEKT["ort"], 2.0, "l")
        p.text(x0+1.5, y+69.8, "Bauherr / Planer", 1.6, "l", farbe=(90, 90, 90)); p.text(x0+1.5, y+65.2, PROJEKT["bauherr"], 2.0, "l"); p.text(x0+1.5, y+61.2, PROJEKT["planer"], 2.0, "l")
        p.text(x0+1.5, y+84.6, "Index", 1.6, "l", farbe=(90, 90, 90))
        p.text(x0+1.5, y+80, PROJEKT["indextext"], 1.9, "l"); p.text(x0+1.5, y+75.4, "Musterplanung – vor Ausführung durch Berechtigte zu prüfen und freizugeben", 1.9, "l", fett=True)
        yy = y+88
        if hinweise:
            zz = []
            for i, t in enumerate(hinweise): zz += [("" if j else f"{i+1}.", q) for j, q in enumerate(p.umbruch(t, 1.9, b-10))]
            hh = len(zz)*3.3+8; p.rechteck(x0, yy, x1, yy+hh, "RAHMEN", .35); p.text(x0+1.5, yy+hh-4.2, "Hinweise", 2.5, "l", fett=True)
            for i, (n, q) in enumerate(zz): p.text(x0+1.5, yy+hh-8.3-3.3*i, n, 1.9, "l"); p.text(x0+7, yy+hh-8.3-3.3*i, q, 1.9, "l")
            yy += hh
        s.kopf_x0 = x0
        return yy
    def legende(s, y, eintr, b=180, titel="Legende", sp=2):
        """eintr: (Art, Layer/Farbe, Text) Art: L Linie, F Fläche, S Symbol-Text; Rückgabe y"""
        p = s.p; x1 = s.w-10; x0 = x1-b; n = math.ceil(len(eintr)/sp); hh = n*5.2+9
        p.rechteck(x0, y, x1, y+hh, "RAHMEN", .35); p.text(x0+1.5, y+hh-5, titel, 2.5, "l", fett=True)
        for i, (a, l, t) in enumerate(eintr):
            cx = x0+2+(i//n)*(b/sp); cy = y+hh-10.5-5.2*(i % n)
            if a == "L": p.linie([(cx, cy+1), (cx+12, cy+1)], l)
            elif a == "F": p.fuell(box(cx, cy-.4, cx+12, cy+2.6), l); p.rechteck(cx, cy-.4, cx+12, cy+2.6, "HILF")
            elif a == "H": p.schraffur(box(cx, cy-.4, cx+12, cy+2.6), l); p.rechteck(cx, cy-.4, cx+12, cy+2.6, "HILF")
            else: p.text(cx+6, cy, l, 2.2, "m", fett=True)
            p.text(cx+14, cy, t, min(1.9, (b/sp-16.5)/max(bw(t, 1), 1e-6)), "l")
        return y+hh
    def nord(s, x, y, r=9):
        p = s.p; p.kreis(x, y, r, "RAHMEN"); p.fuell(Polygon([(x, y+r), (x-r*.35, y-r*.75), (x, y-r*.4)]), (0, 0, 0)); p.linie([(x, y+r), (x+r*.35, y-r*.75), (x, y-r*.4)], "RAHMEN"); p.text(x, y+r+1.5, "N", 4, "m", fett=True)
    def leiste(s, x, y, M):
        """Maßstabsleiste"""
        p = s.p; e = 1000/M; n = 5 if M >= 50 else (2 if M >= 20 else 1); u = {100: 2, 200: 5, 250: 5, 50: 1, 20: .5, 10: .2, 5: .1, 25: .5}.get(M, 1)
        for i in range(5): p.fuell(box(x+i*u*e, y, x+(i+1)*u*e, y+2), (0, 0, 0) if i % 2 == 0 else (1, 1, 1)); p.rechteck(x+i*u*e, y, x+(i+1)*u*e, y+2, "HILF")
        for i in (0, 1, 2, 3, 4, 5): p.text(x+i*u*e, y+3, f(i*u, 0 if u >= 1 else 1), 1.8, "m")
        p.text(x+5*u*e+4, y, f"m   M 1:{M}", 2.2, "l")
    def speichern(s):
        for f_ in s.felder: f_.setze()
        s.p.setze(); s.c.showPage(); s.c.save(); s.doc.saveas(pfad("plaene", "dxf", s.name+".dxf"))
        return dict(nr=s.nr, titel=s.titel, fmt=s.fmt, massstab=s.massstab, gewerk=s.gewerk, datei=s.name, koll=s.koll, ntext=s.ntext, ausser=s.ausser, warn=s.warn)

class Feld:
    def __init__(s, b, x, y, w, h, M, x0, y0, papier=False):
        s.b, s.x, s.y, s.w, s.h, s.M, s.x0, s.y0, s.papier = b, x, y, w, h, M, x0, y0, papier; s.k = 1 if papier else 1000/M; s.off = 0; s.lab = []; s.nur = None; s.aus = None
        s.sp = b.psp if papier else b.msp; s.dw = {}
    # --- Ausschnitt: Zeichnung auf das Feld begrenzen
    def __enter__(s):
        s._g = s.b.geo.copy(); s.b.c.saveState(); pa = s.b.c.beginPath(); pa.rect(s.x*MM, s.y*MM, s.w*MM, s.h*MM); s.b.c.clipPath(pa, stroke=0, fill=0); s.nur = (s.x0, s.y0, s.x0+s.w/s.k, s.y0+s.h/s.k); return s
    def __exit__(s, *a):
        s.b.c.restoreState(); PX = s.b.PX; r = (int(s.x*PX), int((s.b.h-s.y-s.h)*PX), int((s.x+s.w)*PX), int((s.b.h-s.y)*PX)); s._g.paste(s.b.geo.crop(r), r[:2]); s.b.geo = s._g; s.b.dg = ImageDraw.Draw(s.b.geo); s.rechteck(*s.nur, "RAHMEN", .35)
    # --- Transformation
    def P(s, p): return (s.x+(p[0]-s.x0)*s.k, s.y+(p[1]-s.y0)*s.k)
    def X(s, p): return (p[0], p[1]) if s.papier else (p[0]*1000+s.off, p[1]*1000)
    def u(s, mm): return mm if s.papier else mm*s.M           # Papier-mm → DXF
    def m(s, mm): return mm/s.k                               # Papier-mm → Weltmaß
    def _stift(s, layer, lw, farbe, lt):
        c, l, t = LY[layer]; c = farbe or c; l = lw or l; t = t if lt is None else (lt or None); g = s.b.c
        g.setStrokeColorRGB(*[v/255 for v in c]); g.setLineWidth(l*MM); g.setDash([q*MM for q in DASH[t]] if t else [])
        a = {"layer": layer}
        if farbe: a["true_color"] = ezdxf.colors.rgb2int(farbe)
        if lw: a["lineweight"] = min((5, 9, 13, 15, 18, 20, 25, 30, 35, 40, 50, 53, 60, 70, 80, 100), key=lambda x: abs(x-lw*100))
        if lt is not None: a["linetype"] = "EFH_"+lt if lt else "CONTINUOUS"
        a["ltscale"] = s.u(1); return a
    def _px(s, p): return (p[0]*s.b.PX, (s.b.h-p[1])*s.b.PX)
    def linie(s, pts, layer="A-WAND", lw=None, farbe=None, lt=None, zu=False, marke=True):
        pts = [tuple(q[:2]) for q in pts]
        if zu: pts = pts+[pts[0]]
        a = s._stift(layer, lw, farbe, lt); q = [s.P(p) for p in pts]; pa = s.b.c.beginPath(); pa.moveTo(q[0][0]*MM, q[0][1]*MM)
        for z in q[1:]: pa.lineTo(z[0]*MM, z[1]*MM)
        s.b.c.drawPath(pa); s.sp.add_lwpolyline([s.X(p) for p in pts], dxfattribs=a)
        if marke: s.b.dg.line([s._px(z) for z in q], fill=90, width=2)
    def rechteck(s, x0, y0, x1, y1, layer="A-WAND", lw=None, farbe=None, lt=None): s.linie([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, lw, farbe, lt, zu=True)
    def kreis(s, x, y, r, layer="A-WAND", lw=None, farbe=None, lt=None, fill=None):
        a = s._stift(layer, lw, farbe, lt); q = s.P((x, y)); rr = r*s.k
        if fill: s.b.c.setFillColorRGB(*[v/255 for v in fill])
        s.b.c.circle(q[0]*MM, q[1]*MM, rr*MM, fill=1 if fill else 0)
        s.sp.add_circle(s.X((x, y)), r if s.papier else r*1000, dxfattribs=a)
        if fill: h = s.sp.add_hatch(dxfattribs={"layer": layer, "true_color": ezdxf.colors.rgb2int(fill)}); h.paths.add_edge_path().add_arc(s.X((x, y)), r if s.papier else r*1000, 0, 360)
        e = s._px(q); R = rr*s.b.PX; s.b.dg.ellipse([e[0]-R, e[1]-R, e[0]+R, e[1]+R], outline=90, fill=90 if fill else None)
    def bogen(s, x, y, r, a0, a1, layer="A-TUER", lw=None):
        a = s._stift(layer, lw, None, None); n = max(6, int(abs(a1-a0)/6)); q = [s.P((x+r*math.cos(math.radians(a0+(a1-a0)*i/n)), y+r*math.sin(math.radians(a0+(a1-a0)*i/n)))) for i in range(n+1)]
        pa = s.b.c.beginPath(); pa.moveTo(q[0][0]*MM, q[0][1]*MM)
        for z in q[1:]: pa.lineTo(z[0]*MM, z[1]*MM)
        s.b.c.drawPath(pa); s.sp.add_arc(s.X((x, y)), r if s.papier else r*1000, min(a0, a1), max(a0, a1), dxfattribs=a); s.b.dg.line([s._px(z) for z in q], fill=60, width=1)
    def _polys(s, g):
        if g.is_empty: return []
        return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > 0]
    def _pfad(s, p):
        pa = s.b.c.beginPath()
        for r in [p.exterior]+list(p.interiors):
            q = [s.P(z) for z in r.coords]; pa.moveTo(q[0][0]*MM, q[0][1]*MM)
            for z in q[1:]: pa.lineTo(z[0]*MM, z[1]*MM)
            pa.close()
        return pa
    def fuell(s, g, rgb, layer="A-WAND", marke=0):
        """Vollfläche, rgb 0..1 oder 0..255"""
        if max(rgb) > 1: rgb = [v/255 for v in rgb]
        for p in s._polys(g):
            s.b.c.setFillColorRGB(*rgb); s.b.c.drawPath(s._pfad(p), stroke=0, fill=1, fillMode=0)
            if min(rgb) < .995:
                h = s.sp.add_hatch(dxfattribs={"layer": layer, "true_color": ezdxf.colors.rgb2int([int(v*255) for v in rgb])})
                h.paths.add_polyline_path([s.X(z) for z in p.exterior.coords], is_closed=True, flags=1)
                for r in p.interiors: h.paths.add_polyline_path([s.X(z) for z in r.coords], is_closed=True, flags=16)
            if marke: s.b.dg.polygon([s._px(s.P(z)) for z in p.exterior.coords], fill=marke)
    def schraffur(s, g, art, layer="A-WAND"):
        """art: STB (doppelt 45°), KS (45° eng), DAEMM (Zickzack-Näherung kreuz), ERDE, HOLZ, XPS, KIES"""
        defs = {"STB": [(45, 2.2, .13, None), (45, 2.2, .13, (2.2, 1.0))], "KS": [(45, 1.6, .13, None)], "DAEMM": [(60, 1.8, .10, None), (-60, 1.8, .10, None)], "XPS": [(45, 1.8, .10, None), (-45, 1.8, .10, None)], "ERDE": [(45, 3.0, .13, (3, 1.2))], "KIES": [(0, 1.6, .18, (.25, 1.4))], "HOLZ": [(0, 1.0, .10, None)], "EST": [(90, 1.2, .10, (.5, .9))]}[art]
        c = s.b.c
        for p in s._polys(g):
            c.saveState(); c.clipPath(s._pfad(p), stroke=0, fill=0); q = [s.P(z) for z in p.exterior.coords]; xs = [z[0] for z in q]; ys = [z[1] for z in q]; mx, my = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2; R = math.hypot(max(xs)-min(xs), max(ys)-min(ys))/2+1
            for i, (w, d, lw, da) in enumerate(defs):
                c.setStrokeColorRGB(.25, .25, .25); c.setLineWidth(lw*MM); c.setDash([v*MM for v in da] if da else []); a = math.radians(w); n = int(R/d)+1; o = d/2 if i == 1 and art == "STB" else 0
                nx, ny = -math.sin(a), math.cos(a); phase = (mx*nx+my*ny) % d
                for j in range(-n, n+1):
                    t = j*d+o-phase; c.line((mx+nx*t-math.cos(a)*R)*MM, (my+ny*t-math.sin(a)*R)*MM, (mx+nx*t+math.cos(a)*R)*MM, (my+ny*t+math.sin(a)*R)*MM)
            c.restoreState()
            nm, sc, an = {"STB": ("ANSI33", .25, 0), "KS": ("ANSI31", .45, 0), "DAEMM": ("ANSI37", .3, 0), "XPS": ("ANSI37", .4, 0), "ERDE": ("EARTH", .3, 45), "KIES": ("AR-SAND", .03, 0), "HOLZ": ("ANSI31", .25, -45), "EST": ("AR-SAND", .02, 0)}[art]
            h = s.sp.add_hatch(dxfattribs={"layer": layer, "color": 8}); h.set_pattern_fill(nm, scale=s.u(sc), angle=an); h.paths.add_polyline_path([s.X(z) for z in p.exterior.coords], is_closed=True, flags=1)
            for r in p.interiors: h.paths.add_polyline_path([s.X(z) for z in r.coords], is_closed=True, flags=16)
    def umriss(s, g, layer="A-WAND", lw=None, farbe=None, lt=None):
        for p in s._polys(g):
            s.linie(list(p.exterior.coords), layer, lw, farbe, lt)
            for r in p.interiors: s.linie(list(r.coords), layer, lw, farbe, lt)
    # --- Text
    def _bbox(s, q, b, h, anker, w):
        """Papierrechteck des Texts als Polygon"""
        dx = {"l": 0, "m": -b/2, "r": -b}[anker]; a = math.radians(w); c, n = math.cos(a), math.sin(a)
        return [(q[0]+u*c-v*n, q[1]+u*n+v*c) for u, v in ((dx, -.25*h), (dx+b, -.25*h), (dx+b, 1.15*h), (dx, 1.15*h))]
    def text(s, x, y, t, h=2.5, anker="l", w=0, fett=False, farbe=None, layer="A-TEXT", grund=False, pruef=True):
        if not t: return
        t = str(t); q = s.P((x, y)); b = bw(t, h, fett); c = s.b.c; bb = s._bbox(q, b, h, anker, w); s.b.ntext += 1
        if any(not (0 <= z[0] <= s.b.w and 0 <= z[1] <= s.b.h) for z in bb) or (not s.papier and any(not (s.x-.5 <= z[0] <= s.x+s.w+.5 and s.y-.5 <= z[1] <= s.y+s.h+.5) for z in bb)): s.b.ausser += 1; s.b.warn.append("außerhalb: "+t)
        px = [s._px(z) for z in bb]
        if pruef:
            ar = np.asarray(s.b.txt); m = Image.new("L", s.b.txt.size, 0) if False else None
            x0, x1 = int(min(z[0] for z in px))+1, int(max(z[0] for z in px)); y0, y1 = int(min(z[1] for z in px))+1, int(max(z[1] for z in px))
            if x1 > x0 and y1 > y0 and w % 90 == 0 and (ar[max(y0, 0):y1, max(x0, 0):x1] > 0).mean() > .06: s.b.koll += 1; s.b.warn.append("Überlappung: "+t)
        if grund:
            c.setFillColorRGB(1, 1, 1); pa = c.beginPath(); pa.moveTo(bb[0][0]*MM, bb[0][1]*MM); [pa.lineTo(z[0]*MM, z[1]*MM) for z in bb[1:]]; pa.close(); c.drawPath(pa, stroke=0, fill=1)
        c.saveState(); c.translate(q[0]*MM, q[1]*MM); c.rotate(w); c.setFillColorRGB(*[v/255 for v in (farbe or LY[layer][0])]); c.setFont("F" if fett else "N", h*FS*MM)
        {"l": c.drawString, "m": c.drawCentredString, "r": c.drawRightString}[anker](0, 0, t); c.restoreState()
        a = {"layer": layer, "style": "EFHB" if fett else "EFH", "rotation": w, "height": s.u(h)}
        if farbe: a["true_color"] = ezdxf.colors.rgb2int(farbe)
        s.sp.add_text(t, dxfattribs=a).set_placement(s.X((x, y)), align={"l": TA_.LEFT, "m": TA_.CENTER, "r": TA_.RIGHT}[anker])
        s.b.dt.polygon(px, fill=255)
    def umbruch(s, t, h, b, fett=False):
        o = []
        for abs_ in str(t).split("\n"):
            z = ""
            for w in abs_.split(" "):
                n = (z+" "+w).strip()
                if bw(n, h, fett) > b and z: o.append(z); z = w
                else: z = n
            o.append(z)
        return o
    # --- Bemaßung
    def mass(s, a, b, lage, text=None, h=2.2, stufe=0, dxf=True):
        """a, b: Punkte; lage: ('x', y) waagerecht auf Höhe y / ('y', x) senkrecht"""
        r, k = lage; ho = r == "x"; l = abs(b[0]-a[0]) if ho else abs(b[1]-a[1])
        if l < 1e-4: return
        t = text or cm(l); p1, p2 = ((a[0], k), (b[0], k)) if ho else ((k, a[1]), (k, b[1])); d = s.m(1.0); st = s._stift("A-MASS", None, None, None); g = s.b.c
        q1, q2 = s.P(p1), s.P(p2); g.line(q1[0]*MM, q1[1]*MM, q2[0]*MM, q2[1]*MM); s.b.dg.line([s._px(q1), s._px(q2)], fill=90, width=1)
        for q in (q1, q2): g.setLineWidth(.35*MM); g.line((q[0]-.9)*MM, (q[1]-.9)*MM, (q[0]+.9)*MM, (q[1]+.9)*MM); g.setLineWidth(.13*MM); (g.line(q[0]*MM, (q[1]-1.6)*MM, q[0]*MM, (q[1]+1.6)*MM) if ho else g.line((q[0]-1.6)*MM, q[1]*MM, (q[0]+1.6)*MM, q[1]*MM))
        mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2; o = s.m(.7+stufe*(h+.7)); n0 = len(s.sp) if False else 0
        g.saveState(); s._t = None
        xt, yt = (mx, my+o) if ho else (mx-o, my)
        q = s.P((xt, yt)); g.translate(q[0]*MM, q[1]*MM); g.rotate(0 if ho else 90); g.setFillColorRGB(0, 0, 0); g.setFont("N", h*FS*MM); g.drawCentredString(0, 0, t); g.restoreState()
        bb = s._bbox(q, bw(t, h), h, "m", 0 if ho else 90); px = [s._px(z) for z in bb]; s.b.ntext += 1
        ar = np.asarray(s.b.txt); X0, X1, Y0, Y1 = int(min(z[0] for z in px))+1, int(max(z[0] for z in px)), int(min(z[1] for z in px))+1, int(max(z[1] for z in px))
        if X1 > X0 and Y1 > Y0 and (ar[max(Y0, 0):Y1, max(X0, 0):X1] > 0).mean() > .10: s.b.koll += 1; s.b.warn.append("Maßtext: "+t)
        s.b.dt.polygon(px, fill=255)
        if dxf:
            nm = f"EFH_{s.M}"
            if nm not in s.b.doc.dimstyles:
                ds = s.b.doc.dimstyles.new(nm); ds.dxf.dimtxt = s.u(h); ds.dxf.dimtsz = s.u(.9); ds.dxf.dimexe = s.u(1.5); ds.dxf.dimexo = s.u(1.5); ds.dxf.dimgap = s.u(.6); ds.dxf.dimtad = 1; ds.dxf.dimtxsty = "EFH"; ds.dxf.dimtih = 0; ds.dxf.dimtoh = 0; ds.dxf.dimse1 = 1; ds.dxf.dimse2 = 1; ds.dxf.dimtix = 1
            s.sp.add_linear_dim(base=s.X(p1), p1=s.X(p1), p2=s.X(p2), angle=0 if ho else 90, dimstyle=nm, text=t, dxfattribs={"layer": "A-MASS"}).render()
    def kette(s, pos, r, k, h=2.2, bez=None):
        pos = sorted(set(round(p, 4) for p in pos)); st = 0
        for a, b in zip(pos, pos[1:]):
            l = (b-a)*s.k; eng = bw(cm(b-a), h) > l-.6; st = (st % 2)+1 if eng else 0
            s.mass((a, 0) if r == "x" else (0, a), (b, 0) if r == "x" else (0, b), (r, k), h=h, stufe=st)
        if bez:
            q = pos[0]-s.m(3)
            s.text(*((q, k-s.m(.8)) if r == "x" else (k+s.m(.8), q)), bez, 1.8, "r", 0 if r == "x" else 90, farbe=(90, 90, 90))
    def kote(s, x, z, roh=False, l=None, text=None, h=2.2, seite=1, oben=True):
        """Höhenkote im Schnitt: Dreieck auf Höhe z"""
        d = s.m(2.0); v = 1 if oben else -1; P = [(x, z), (x-d*.6, z+v*d), (x+d*.6, z+v*d)]
        if roh: s.fuell(Polygon(P), (0, 0, 0), "A-HOEHE")
        else: s.linie(P, "A-HOEHE", zu=True)
        if l: s.linie([(x-(s.m(1)), z), (x+l, z)], "A-HOEHE")
        t = (text+" " if text else "")+kote(z); s.text(x+seite*s.m(2.0), z+v*s.m(1.0 if v > 0 else 2.6), t, h, "l" if seite > 0 else "r", layer="A-HOEHE")
    def achse(s, p, bez, r, l0, l1, rk=4.0):
        """Achse mit Kreis: r 'x' = Achse bei x=p (senkrecht)"""
        a, b = ((p, l0), (p, l1)) if r == "x" else ((l0, p), (l1, p)); s.linie([a, b], "A-ACHSE", marke=False); o = s.m(rk)
        c = (p, l1+o) if r == "x" else (l0-o, p); s.kreis(c[0], c[1], o, "A-ACHSE", lt=""); s.text(c[0], c[1]-s.m(1.3), bez, 2.8, "m", fett=True, farbe=(150, 0, 0))
    # --- Beschriftung (verzögert, kollisionsfrei)
    def notiz(s, anker, zeilen, h=1.9, farbe=None, parallel=None, fett=False, linie=True, nah=False, rahmen=False, prio=5):
        """anker: Liste möglicher Bezugspunkte (Welt); parallel: Liste von Segmenten (Welt) für Text entlang der Leitung"""
        if isinstance(zeilen, str): zeilen = [zeilen]
        an = anker if isinstance(anker, list) else [anker]; rin = lambda q, r: r[0] <= q[0] <= r[2] and r[1] <= q[1] <= r[3]
        if s.nur:
            an = [q for q in an if rin(q, s.nur)]
            if not an: return
            anker = an; parallel = [(c1, c2) for c1, c2 in ((tuple(min(max(q[k], s.nur[k]), s.nur[k+2]) for k in (0, 1)) for q in g) for g in (parallel or [])) if math.dist(c1, c2) > s.m(12)]
        elif s.aus and prio >= 5 and all(rin(q, s.aus) for q in an): return
        s.lab.append(dict(a=anker if isinstance(anker, list) else [anker], z=zeilen, h=h, f=farbe or (0, 0, 0), par=parallel or [], fett=fett, linie=linie, nah=nah, rahmen=rahmen, prio=prio, n=len(s.lab)))
    def setze(s):
        PX = s.b.PX; H = s.b.h
        for L in sorted(s.lab, key=lambda l: (l["prio"], l["n"])):
            geo = np.asarray(s.b.geo, dtype=np.float32)/90; txt = np.asarray(s.b.txt) > 0; h = L["h"]; zh = h*1.55; b = max(bw(z, h, L["fett"]) for z in L["z"])+.6; hh = zh*len(L["z"])-.2*h+.5
            best = (1e9, None)
            def kosten(x0, y0, x1, y1):
                if x0 < s.x+.5 or y0 < s.y+.5 or x1 > s.x+s.w-.5 or y1 > s.y+s.h-.5: return 1e6
                i0, i1, j0, j1 = int((H-y1)*PX), int((H-y0)*PX)+1, int(x0*PX), int(x1*PX)+1; t = txt[i0:i1, j0:j1].mean() if i1 > i0 and j1 > j0 else 0; g = geo[i0:i1, j0:j1].mean()
                return (300+2000*t if t > .004 else 0)+g*45
            if len(L["z"]) == 1:
                for a, c in L["par"]:
                    pa, pc = s.P(a), s.P(c); l = math.dist(pa, pc)
                    if l < b+1: continue
                    ho = abs(pc[0]-pa[0]) > abs(pc[1]-pa[1]); lo = min(pa[0], pc[0]) if ho else min(pa[1], pc[1])
                    for i in range(max(2, int((l-b)/3)+1)):
                        t0 = lo+(l-b)*i/max(1, max(2, int((l-b)/3)+1)-1)
                        for v in (.7, -h-.8):
                            if ho: x0, y0 = t0, pa[1]+v; q = (x0, y0-.2, x0+b, y0+h+.2)
                            else: x0 = pa[0]-v; y0 = t0; q = (x0-h-.2, y0, x0+.2, y0+b)
                            k = kosten(*q)-1.5*(1 if l > b*1.5 else 0)
                            if k < best[0]: best = (k, ("p", ho, x0, y0))
            if best[0] > 9 or not L["par"]:
                for a in L["a"]:
                    p = s.P(a)
                    if not L["linie"]:
                        for dx in range(-22, 23, 2):
                            for dy in range(-22, 23, 2):
                                x0, y0 = p[0]+dx-b/2, p[1]+dy-hh/2; k = kosten(x0, y0, x0+b, y0+hh)+.25*math.hypot(dx, dy)
                                if k < best[0]: best = (k, ("f", x0, y0, p, p, 0))
                        continue
                    for r in ((0,) if L["nah"] == 2 else (1.2, 3, 5, 7.5, 10.5, 14, 18, 23, 29, 36, 44, 55, 70)):
                        for w in range(0, 360, 15):
                            c, n = math.cos(math.radians(w)), math.sin(math.radians(w)); x = p[0]+r*c; y = p[1]+r*n
                            x0 = x if c > .2 else (x-b if c < -.2 else x-b/2); y0 = y if n > .2 else (y-hh if n < -.2 else y-hh/2); k = kosten(x0, y0, x0+b, y0+hh)+r*.45
                            if k >= best[0]: continue
                            if r > 2:
                                ez = [(p[0]+(x-p[0])*i/12, p[1]+(y-p[1])*i/12) for i in range(1, 12)]; k += 40*sum(bool(txt[min(max(int((H-e[1])*PX), 0), txt.shape[0]-1), min(max(int(e[0]*PX), 0), txt.shape[1]-1)]) for e in ez)
                            if k < best[0]: best = (k, ("f", x0, y0, p, (x, y), r))
            if best[1] is None or best[0] > 330: s.b.koll += 1; s.b.warn.append("Beschriftung eng: "+L["z"][0])
            if best[1] is None: continue
            iW = lambda x, y: ((x-s.x)/s.k+s.x0, (y-s.y)/s.k+s.y0)
            if best[1][0] == "p":
                _, ho, x0, y0 = best[1]; s.text(*iW(x0+.3 if ho else x0, y0 if ho else y0+.3), L["z"][0], h, "l", 0 if ho else 90, L["fett"], L["f"], pruef=False, grund=True)
            else:
                _, x0, y0, p, e, r = best[1]
                if L["linie"] and r > 2:
                    n = (min(max(p[0], x0), x0+b), min(max(p[1], y0), y0+hh)); s.linie([iW(*p), iW(*n)], "HILF", farbe=L["f"], marke=False); s.kreis(*iW(*p), s.m(.35), "HILF", farbe=L["f"], fill=L["f"]); s.b.dg.line([s._px(p), s._px(n)], fill=60, width=1)
                if L["rahmen"]: s.fuell(box(*iW(x0, y0), *iW(x0+b, y0+hh)), (1, 1, 1)); s.rechteck(*iW(x0, y0), *iW(x0+b, y0+hh), "HILF", farbe=L["f"])
                for i, z in enumerate(L["z"]): s.text(*iW(x0+.3, y0+hh-.25-h*1.1-zh*i), z, h, "l", 0, L["fett"], L["f"], pruef=False, grund=not L["rahmen"])
        s.lab = []
    # --- Tabelle (Papierfeld)
    def tabelle(s, x, y, sp, zeilen, h=1.9, titel=None, kopf=True, zh=None, aus=None):
        """y = Oberkante; sp Spaltenbreiten; Rückgabe Unterkante"""
        if titel: s.text(x, y-3.6, titel, 2.6, "l", fett=True); y -= 5.6
        yo = y; ab = h*1.62
        for i, z in enumerate(zeilen):
            ft = kopf and i == 0; zz = [s.umbruch(c, h, w-1.6, ft) for c, w in zip(z, sp)]; hz = max(len(q) for q in zz)*ab+1.1
            if ft: s.fuell(box(x, y-hz, x+sum(sp), y), (.88, .88, .88))
            xx = x
            for j, (q, w) in enumerate(zip(zz, sp)):
                for k, t in enumerate(q):
                    re = aus and aus[j] == "r" and not ft; s.text(xx+(w-.8 if re else .8), y-ab*(k+1)+.45, t, h, "r" if re else "l", fett=ft, pruef=False)
                xx += w
            y -= hz; s.linie([(x, y), (x+sum(sp), y)], "HILF", .13)
        xx = x; s.linie([(x, yo), (x+sum(sp), yo)], "HILF", .25)
        for w in [0]+list(sp): xx += w; s.linie([(xx, yo), (xx, y)], "HILF", .13)
        return y

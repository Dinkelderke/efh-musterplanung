"""Strang-, Anlagen-, Regel- und Verteilerschemata (Papierkoordinaten in mm)."""
from .plaene_tga import *
from .lueftung import LN, LK, UEB
from .elektro import SK, PV, DP, I_GL, P_GL, RCDG
from .abwasser import HEB, TA, RW, ERDLTG
from .trinkwasser import TT, ZIRK, TN
from .hydraulik import PU, TS, ANL, WP, KR, KK, VHK, HKV, ERZ, bivalenz, VWP
A_ = {a["pos"]: a for a in ARM}
SW_ = (0, 0, 0); GR_ = (175, 175, 175)
class Sch:
    """Zeichenhilfen; aus = Menge ausgeblendeter (grauer) Systeme"""
    def __init__(s, p): s.p = p; s.grau = False
    def c(s, sy): return GR_ if s.grau else LY["L-"+sy][0]
    def rohr(s, pts, sy, t=None, i=0, seite=1, h=1.8, pf=None, an=.5):
        s.p.linie(pts, "L-"+sy, farbe=s.c(sy))
        a, b = pts[i], pts[i+1]; m = (a[0]+(b[0]-a[0])*an, a[1]+(b[1]-a[1])*an)
        if t:
            t = [t] if isinstance(t, str) else t
            for k, z in enumerate(t):
                if abs(a[1]-b[1]) < .1: s.p.text(m[0], m[1]+(1.2+(len(t)-1-k)*2.9 if seite > 0 else -3.2-k*2.9), z, h, "m", farbe=s.c(sy), pruef=False)
                else: s.p.text(m[0]+(1.4 if seite > 0 else -1.4), m[1]+1-k*2.9, z, h, "l" if seite > 0 else "r", farbe=s.c(sy), pruef=False)
        if pf is not None:
            a, b = pts[pf], pts[pf+1]; d = math.dist(a, b); e = ((b[0]-a[0])/d, (b[1]-a[1])/d); m = (a[0]+(b[0]-a[0])*.72, a[1]+(b[1]-a[1])*.72); s.p.fuell(Polygon([(m[0]+e[0]*2.4, m[1]+e[1]*2.4), (m[0]-e[1]*1.1, m[1]+e[0]*1.1), (m[0]+e[1]*1.1, m[1]-e[0]*1.1)]), s.c(sy))
    def kn(s, x, y, sy): s.p.kreis(x, y, .8, "L-"+sy, fill=s.c(sy), farbe=s.c(sy))
    def bez(s, x, y, t, seite, r=3.4, h=1.8):
        s.p.text(x+{"r": r, "l": -r}.get(seite, 0), y+{"o": r-.6, "u": -r-1.4}.get(seite, -.8), t, h, {"r": "l", "l": "r"}.get(seite, "m"), pruef=False, farbe=GR_ if s.grau else SW_)
    def arm(s, pos, x, y, w=True, seite="o"):
        """Armatur nach DIN EN ISO 10628-2 / DIN 2429 sinngemäß; w = waagerechte Leitung"""
        a = A_.get(pos) or dict(art=pos.split(":")[1]); art = a["art"]; p = s.p; c = GR_ if s.grau else SW_; r = 2.2; L = "T-GERAET"
        q = lambda u, v: (x+u, y+v) if w else (x-v, y+u)
        if art in ("KH", "KW", "ABS", "SGR", "TMV"):
            for k in (-1, 1): g = Polygon([q(k*r, -r*.55), q(k*r, r*.55), q(0, 0)]); p.fuell(g, (1, 1, 1)); p.umriss(g, L, .25, c)
            if art == "KW": p.linie([q(0, 0), q(0, r)], L, .25, c); p.rechteck(q(-.8, r)[0], q(-.8, r)[1], q(.8, r+1)[0], q(.8, r+1)[1], L, .25, c)
            if art == "ABS": p.linie([q(0, 0), q(0, r)], L, .25, c); p.linie([q(-1, r), q(1, r)], L, .25, c)
            if art == "SGR": p.linie([q(0, 0), q(0, r+1)], L, .25, c); p.kreis(*q(0, r+1.9), .9, L, .25, c)
        elif art in ("RV", "RKS"): g = Polygon([q(-r, -r*.55), q(-r, r*.55), q(r*.8, 0)]); p.fuell(g, (1, 1, 1)); p.umriss(g, L, .25, c); p.linie([q(r*.8, -r*.6), q(r*.8, r*.6)], L, .35, c)
        elif art in ("TF", "TW", "TM", "MA", "PR", "ENT", "KFE", "SV", "SFA", "REI"):
            t = {"TF": "T", "TW": "TW", "TM": "T°", "MA": "P", "PR": "PN", "ENT": "E", "KFE": "KFE", "SV": "SV", "SFA": "BA", "REI": "RR"}[art]; o = {"o": (0, 3.6), "u": (0, -3.6), "r": (3.6, 0), "l": (-3.6, 0)}[seite]
            p.linie([(x, y), (x+o[0]*.5, y+o[1]*.5)], L, .18, c); p.kreis(x+o[0], y+o[1], 1.9, L, .25, c, fill=(255, 255, 255)); p.text(x+o[0], y+o[1]-.65, t, 1.3, "m", farbe=c, pruef=False)
            if pos in A_: s.bez(x+o[0]*1.6, y+o[1]*1.6-(0 if seite in "lr" else 0), pos, seite, 1.6 if seite in "ou" else .8, 1.7)
            return
        elif art == "DUR":
            p.kreis(x, y, 1.7, L, .25, c, fill=(255, 255, 255)); p.linie([q(-1.7, 0), q(1.7, 0)], L, .5, c); g = Polygon([(x+1.7, y-1.0), (x+1.7, y+1.0), (x+3.4, y)]) if seite != "l" else Polygon([(x-1.7, y-1.0), (x-1.7, y+1.0), (x-3.4, y)]); p.fuell(g, (1, 1, 1)); p.umriss(g, L, .25, c)
        else: p.fuell(box(x-r, y-r*.8, x+r, y+r*.8), (1, 1, 1)); p.rechteck(x-r, y-r*.8, x+r, y+r*.8, L, .25, c); p.text(x, y-.6, {"LA": "LA", "SF": "SF"}.get(art, "?"), 1.4, "m", farbe=c, pruef=False)
        if pos in A_: s.bez(x, y+(3.0 if art == "DUR" else 0), pos, seite, 3.2 if seite in "ou" else 2.6, 1.7)
    def rvab(s, pos, x, y, seite="r"):
        """Rückflussverhinderer mit Durchlass nach unten"""
        c = GR_ if s.grau else SW_; r = 2.2; g = Polygon([(x-r*.55, y+r), (x+r*.55, y+r), (x, y-r*.8)]); s.p.fuell(g, (1, 1, 1)); s.p.umriss(g, "T-GERAET", .25, c); s.p.linie([(x-r*.6, y-r*.8), (x+r*.6, y-r*.8)], "T-GERAET", .35, c); s.bez(x, y, pos, seite, 2.6, 1.7)
    def pumpe(s, x, y, auf=True, t="", seite="r"):
        c = GR_ if s.grau else SW_; s.p.kreis(x, y, 3.6, "T-GERAET", .35, c, fill=(255, 255, 255)); v = 1 if auf else -1
        s.p.umriss(Polygon([(x-3.1, y-1.8*v), (x+3.1, y-1.8*v), (x, y+3.6*v)]), "T-GERAET", .25, c)
        if t: s.bez(x, y, t, seite, 4.6, 1.9)
    def ger(s, x0, y0, x1, y1, t, h=2.0, fett0=True, oben=True):
        c = GR_ if s.grau else SW_; s.p.fuell(box(x0, y0, x1, y1), (1, 1, 1)); s.p.rechteck(x0, y0, x1, y1, "T-GERAET", .35, c)
        n = len(t); m = (x0+x1)/2; yy = (y1-3.4 if oben else (y0+y1)/2+(n-1)*1.55-.9)
        for i, z in enumerate(t): s.p.text(m, yy-i*3.1, z, h, "m", fett=fett0 and i == 0, farbe=c, pruef=False)
def leg_arm():
    return [("S", "KH", "Kugelhahn (Doppeldreieck)"), ("S", "RV", "Rückflussverhinderer"), ("S", "TF/TW", "Fühler / Temperaturwächter"), ("S", "E", "Schnellentlüfter"), ("S", "KFE", "Füll-/Entleerungshahn"), ("S", "SF/LA", "Schmutzfänger / Luftabscheider"), ("S", "BA", "Systemtrenner BA mit Füllarmatur"), ("S", "PN", "Probenahmeventil")]
def anlage_z(b, kuehl=False):
    S = Sch(b.p); R = S.rohr; V = lambda i: [f"{i}  {DIM[LTG[i].dim][2]}", f"{z_(LTG[i].v*3600, 0)} l/h"] if LTG[i].v else f"{i}  {DIM[LTG[i].dim][2]}"
    b.p.linie([(122, 240), (122, 545)], "A-WAND", 1.0); b.p.text(119, 540, "außen", 2.2, "r"); b.p.text(125, 540, "Technikzentrale K02", 2.2, "l")
    # TWW-Zweig
    S.grau = kuehl
    R([(250, 430), (270, 430), (270, 380), (292, 380)], "HV", V("H-SPV"), 1, -1, pf=1); S.arm("H28", 270, 392, False, "l"); S.arm("H43", 270, 424, False, "r")
    S.ger(292, 300, 338, 400, ["T01", "VIH RW 300/3 BR", "281 l", "WT 3,12 m²"]); b.p.linie([(292, 380), (322, 380), (300, 372), (322, 364), (300, 356), (322, 348), (300, 340), (322, 332), (292, 320)], "L-HV", .35, S.c("HV")); S.arm("M03:TF", 338, 365, True, "r"); S.bez(343, 365, "M03", "r", 2)
    R([(292, 320), (270, 320), (270, 285)], "HR", V("H-SPR"), 1, -1); S.arm("H29", 281, 320, True, "u")
    S.grau = False
    R([(315, 300), (315, 252)], "PWC", "C10 25 x 2,7", 0, 1); S.arm("T23", 315, 262, False, "r"); b.p.text(315, 247, "von T-201", 1.8, "m"); S.arm("T42", 315, 280, False, "l"); b.p.linie([(311.6, 280), (306, 280)], "L-PWC", .35); b.p.kreis(301, 280, 5, "T-GERAET", .35); b.p.text(301, 279, "T02", 1.8, "m")
    R([(315, 400), (315, 505)], "PWH", "W1 25 x 2,7", 0, 1); S.arm("T31", 315, 480, False, "l"); S.arm("T32", 315, 490, False, "r"); b.p.text(315, 508, "PWH zu T-201", 1.8, "m")
    R([(355, 505), (355, 385), (338, 385)], "PWH-C", "Z-C1 16 x 2,2", 0, 1); S.arm("T41", 355, 440, False, "r"); S.arm("T40", 355, 433.5, False, "r"); S.arm("T39", 355, 427, False, "r"); S.pumpe(355, 416, False, "T05"); S.rvab("T38", 355, 404); S.arm("T43", 355, 394, False, "r"); b.p.text(355, 508, "PWH-C", 1.8, "m")
    # Erzeugerkreis
    S.ger(35, 395, 95, 452, ["H01 Wärmepumpe", "aroTHERM plus", "VWL 35/8.1 A 230 V", f"A−7/W35: {z_(WP['a_7'])} kW", f"COP {z_(WP['cop_7'])}", f"A35/W18: {z_(WP['k35'])} kW", "R290 0,6 kg", "Umwälzpumpe integriert"], 1.9)
    R([(95, 440), (122, 440)], "HV", ["H-WPVa", "32 x 2,9"], 0, 1); R([(122, 440), (205, 440)], "HV", V("H-WPV"), 0, 1, pf=0); S.arm("H20", 140, 440, True, "u"); S.arm("H24", 188, 440, True, "u")
    S.ger(205, 415, 250, 490, ["H02", "Hydraulikstation", "VWZ MEH 97/6", "E-Heizung 8,6 kW", "(3 x 400 V)", "SV 3 bar", "MAG 10 l", "Umschaltventil", ("Kühlen: Heizweg" if kuehl else "Heizen / TWW")], 1.8)
    R([(250, 470), (378, 470), (378, 430), (392, 430)], "HV", V("H-PUV"), 0, 1, pf=0); S.arm("H26", 280, 470, True, "u")
    S.ger(392, 320, 428, 442, ["H03", "VP RW 100/3 B", "100 l", "Trennspeicher"]); S.arm("M02:TF", 410, 442, True, "o"); S.bez(410, 451, "M02", "o", 0.8)
    R([(392, 335), (372, 335), (372, 285), (270, 285)], "HR", "H-PUR 28 x 1,2", 1, 1); S.kn(270, 285, "HR")
    R([(270, 285), (165, 285), (165, 408), (122, 408)], "HR", V("H-WPR"), 1, -1, pf=1); R([(122, 408), (95, 408)], "HR", ["H-WPRa", "32 x 2,9"], 0, -1); S.arm("H23", 256, 285, True, "u"); S.arm("H25", 243, 285, True, "u"); S.arm("H46", 165, 318, False, "r"); S.arm("H22", 165, 340, False, "r"); S.arm("H21", 165, 378, False, "r"); S.arm("M18:MA", 215, 285, True, "o"); S.bez(215, 292, "M18", "o", 2)
    R([(232, 285), (232, 266)], "HR", "H-MAG 22 x 1,2", 0, -1); S.kn(232, 285, "HR"); S.arm("H40", 232, 274, False, "r"); b.p.kreis(232, 259, 7, "T-GERAET", .35); b.p.text(232, 259, "H07", 1.9, "m", fett=True); b.p.text(232, 256, f"25 l p0 {z_(ANL['p0'], 1)} bar", 1.5, "m", pruef=False); b.p.linie([(225.5, 262), (238.5, 262)], "T-GERAET", .25)
    # Verteilerbalken
    R([(428, 430), (470, 430)], "HV", V("H-VBV"), 0, 1, pf=0); R([(470, 418), (448, 418), (448, 335), (428, 335)], "HR", V("H-VBR"), 1, 1, pf=1); b.p.rechteck(470, 414, 620, 434, "T-GERAET"); b.p.text(545, 409, "H04 Verteilerbalken 2 Heizkreise, Achsabstand 125 mm, wärmegedämmt", 1.9, "m"); b.p.linie([(470, 430), (612, 430)], "L-HV", 1.0); b.p.linie([(470, 418), (612, 418)], "L-HR", 1.0)
    for g, x, vl, rl, k in (("EG", 495, "H1V", "H1R", ("H30", "H32", "H36", "H38", "H41", "H31", "H05", "M04", "M09")), ("KG", 565, "H2V", "H2R", ("H33", "H35", "H37", "H39", "H42", "H34", "H06", "M05", "M10"))):
        S.grau = kuehl and g == "KG"; P_ = PU[g]
        R([(x, 430), (x, 525)], "HV", None, pf=0); R([(x+26, 525), (x+26, 418)], "HR", None, pf=0); S.kn(x, 430, "HV"); S.kn(x+26, 418, "HR"); S.arm(k[0], x, 440, False, "l"); S.pumpe(x, 452, True, k[6], "l"); S.arm(k[1], x, 463, False, "l"); S.arm(k[2], x, 474, True, "r"); S.arm(k[3], x, 484, True, "l"); S.arm(k[4], x, 512, True, "l"); S.arm(k[5], x+26, 452, False, "r"); S.arm("H44" if g == "EG" else "H45", x+26, 512, True, "r")
        S.p.text(x+1.6, 497, f"{vl} {DIM[LTG[vl].dim][2]}", 1.8, "l", farbe=S.c("HV"), pruef=False); S.p.text(x+27.5, 480, f"{rl}", 1.8, "l", farbe=S.c("HR"), pruef=False)
        if not S.grau: S.p.text(x+1.6, 493.6, f"{z_(P_['V']*1000, 0)} l/h", 1.8, "l", farbe=S.c("HV"), pruef=False)
        S.ger(x-14, 525, x+44, 553, [f"{'H08' if g == 'EG' else 'H09'} Heizkreisverteiler {g}", f"{sum(1 for q in KR if q['g'] == g)} Kreise, Vario S", f"H = {z_(P_['H'])} m, Δp = {z_(P_['dp']/100, 0)} mbar" if not S.grau else "im Kühlbetrieb außer Betrieb", f"Pumpenstellung n/nmax ≈ {z_(P_['n'])}" if not S.grau else "Pumpe HK2 gesperrt", "Δp-konstant" if not S.grau else ""], 1.9)
    S.grau = False; return S
def pos_tab(b, x, y, gws="H"):
    t = [["Pos.", "Bauteil", "Dim. / Einstellung", "Leitung", "Bemerkung"]]+[[a["pos"], a["name"], a["dn"], a["l"], a["bem"]] for a in ARM if a["gw"] in gws]; return b.p.tabelle(x, y, [9, 42, 24, 16, 78], t, 1.6, "Armaturen und Messstellen")
def ger_tab(b, x, y, gws="H"):
    t = [["Pos.", "Gerät", "Fabrikat / Typ"]]+([["H01", "Wärmepumpe Außeneinheit", "Vaillant aroTHERM plus VWL 35/8.1 A 230 V"]] if "H" in gws else [])+[[g.pos, g.name, g.typ or "bauseits/Systemteil"] for g in GER.values() if g.gw in gws]; return b.p.tabelle(x, y, [10, 62, 70], t, 1.6, "Geräte")
def fertig(b, h, l):
    y = b.kopf(h); b.legende(y+2, l); return b.speichern()
def h301():
    b = Blatt("H-301", "Anlagenschema Wärmeerzeugung und Verteilung", "A1", "ohne", "Heizung"); anlage_z(b); y = ger_tab(b, 28, 232); pos_tab(b, 178, 232)
    bv = bivalenz(); t = [["Kennwert", "Einstellung"], ["Heizkurve HK1/HK2", "Vorlauf 32 °C bei −9,3 °C, 24 °C bei +15 °C, Heizgrenze 15 °C"], ["Speicherladung", SOLL["tww"]+", Vorrang mit Laufzeitbegrenzung 60 min; Aufheizung "+SOLL["aufheiz"]], ["Bivalenzpunkt", f"{z_(bv['biv'], 1)} °C, E-Heizung max. {z_(bv['stab'])} kW erforderlich bei −9,3 °C"], ["Anlagenvolumen", f"{z_(ANL['V'], 0)} l, Fülldruck {z_(ANL['pa'], 1)} bar, p0 {z_(ANL['p0'], 1)} bar, SV 3 bar"], ["Mindestwasservolumen", "≥ 30 l für Abtauung: Trennspeicher 100 l, unabhängig von Zonenventilen"], ["Volumenstrom Erzeuger", f"{z_(VWP*3600, 0)} l/h, Δp {z_(ERZ['heiz']/100, 0)} mbar Heizen / {z_(ERZ['tww']/100, 0)} mbar TWW (frei 600 mbar)"], ["Füllwasser", "VDI 2035 Bl. 1: ≤ 0,05 mol/m³ Summe Erdalkalien, pH 8,2–10; Füllung über VE-Patrone"]]; b.p.tabelle(360, 232, [40, 110], t, 1.7, "Betriebs- und Einstellwerte")
    return fertig(b, ["Schema ohne Maßstab; Leitungsführung H-101/H-102, Aufstellung TZ-101/TZ-102.", "Sicherheitsventil 3 bar, 10-l-MAG und Umschaltventil sind Bestandteil von H02; H07 ergänzt das Ausdehnungsvolumen.", "Abblaseleitungen sichtbar zum Bodenablauf BA1 führen.", "H20, H21 und H46 sitzen zwischen Wärmepumpe und Sicherheitsventil: nur als Kugelhahn mit Kappe, gegen unbeabsichtigtes Schließen gesichert (DIN EN 12828, Freigabe des Herstellers einholen).", "Frostschutz bei Stromausfall: Regler schützt nur mit Strom. Je ein Frostschutzventil an Vor- und Rücklauf der Außeneinheit, sofern der Hersteller es freigibt; sonst H20/H21 schließen und Außenleitung entleeren (Bedarfsposition LV)."], lg("HV", "HR", "PWC", "PWH", "PWH-C")+leg_arm()[:7])
def k301():
    b = Blatt("K-301", "Anlagenschema Kühlbetrieb", "A1", "ohne", "Kälte"); anlage_z(b, True)
    t = [["Kreis", "Raum", "V̇ l/h", "Kühlleistung W", "Stellantrieb im Kühlbetrieb"]]; kk = {k["k"]["id"]: k for k in KK}
    for k in KR:
        if k["g"] == "EG": q = kk.get(k["id"]); t.append([k["id"], f"{k['r'].nr} {k['r'].name}", z_(k["V"]*1000, 0), z_(q["phi"], 0) if q else "–", "auf (Regler)" if q and q["phi"] > 0 else "zwangsweise zu"])
    b.p.tabelle(28, 232, [14, 48, 16, 26, 44], t, 1.8, "Kreise im Kühlbetrieb")
    t = [["Schutz gegen Tauwasser", "Festlegung"], ["Vorlaufsollwert", "18 °C, Regler hebt an auf mindestens Taupunkt + 2 K (ungünstigster Messraum E01/E08)"], ["Auslegung", "Raumluft 26 °C / 50 % r. F.: Taupunkt 14,8 °C; Abstand zu 18 °C = 3,2 K"], ["Wächter", "M08 Taupunktwächter am Vorlaufbalken HKV-EG sperrt Pumpe HK1 und Anforderung hardwareseitig"], ["Dämmung", "alle Kaltwasserleitungen, Pumpen, Balken, Speicher diffusionsdicht, geschlossenzellig, Nähte verklebt"], ["Räume ohne Kühlung", "Bad E07 (HK11), WC E06 (HK01), Diele E04 (HK02) und gesamtes KG: Stellantriebe zwangsweise zu über M19, HK2 aus"], ["Grenze", "Stützkühlung: keine Entfeuchtung, keine zugesicherte Raumtemperatur; Sommerfall siehe Bericht Kühllast"]]; b.p.tabelle(190, 232, [40, 150], t, 1.8, "Taupunkt und Freigabe")
    return fertig(b, ["Grau dargestellte Anlagenteile sind im Kühlbetrieb außer Betrieb.", "Umschaltung Heizen/Kühlen zentral über M19, Freigabe: "+SOLL["kuehl"]+"."], [("L", "L-HV", "Kaltwasser Vorlauf 18 °C"), ("L", "L-HR", "Kaltwasser Rücklauf 21 °C"), ("L", "A-GRAU-F", "außer Betrieb")]+leg_arm()[:4])
def gesch(b, x0, x1, ys):
    """Geschosslinien im Strangschema: [(y, text)]"""
    for y, t in ys: b.p.fuell(box(x0, y-3, x1, y), (.88, .88, .88)); b.p.linie([(x0, y), (x1, y)], "A-WAND", .25); b.p.linie([(x0, y-3), (x1, y-3)], "A-WAND", .25); b.p.text(x0+2, y+1.6, t, 2.4, "l", fett=True)
def h201():
    b = Blatt("H-201", "Strangschema Heizung und Kühlung", "A1", "ohne", "Heizung"); S = Sch(b.p); R = S.rohr; gesch(b, 28, 630, [(545, "OK Dachdecke +2,80"), (400, "Erdgeschoss OKFF ±0,00"), (255, "Kellergeschoss OKFF −2,975")])
    for g, y0, vl, rl, xp, pu, a in (("EG", 415, "H1V", "H1R", 60, "H05", ("H30", "H32", "H36", "H41", "H31")), ("KG", 270, "H2V", "H2R", 130, "H06", ("H33", "H35", "H37", "H42", "H34"))):
        P_ = PU[g]; k = [q for q in KR if q["g"] == g]; x1 = 170; yv, yr = y0+45, y0+28; yy = 300
        R([(xp, yy), (xp, yv), (x1, yv)], "HV", f"{vl} {DIM[LTG[vl].dim][2]}, {z_(P_['V']*1000, 0)} l/h, {z_(TS[vl]['w'])} m/s, Dämmung {LTG[vl].iso*1000:.0f}", 1, 1, pf=1) if g == "EG" else R([(xp, yy), (xp, 375), (x1-8, 375), (x1-8, yv), (x1, yv)], "HV", f"{vl} {DIM[LTG[vl].dim][2]}", 1, 1)
        R([(x1, yr), (xp+14, yr), (xp+14, yy)], "HR", f"{rl} {DIM[LTG[rl].dim][2]}", 0, 1) if g == "EG" else R([(x1, yr), (x1-14, yr), (x1-14, 365), (xp+14, 365), (xp+14, yy)], "HR", None)
        S.arm(a[0], xp, 308, False, "l"); S.pumpe(xp, 318, True, pu, "l"); S.arm(a[1], xp, 328, False, "l"); S.arm(a[2], xp, 340, True, "r"); S.arm(a[3], xp, 370 if g == "EG" else 372, True, "l"); S.arm(a[4], xp+14, 312, False, "r")
        n = len(k); dx = 440/max(n, 15); b.p.linie([(x1, yv), (x1+dx*n, yv)], "L-HV", 1.1); b.p.linie([(x1, yr), (x1+dx*n, yr)], "L-HR", 1.1); b.p.rechteck(x1-3, yr-5, x1+dx*n+3, yv+6, "T-GERAET"); b.p.text(x1, yr-10, f"{'H08' if g == 'EG' else 'H09'} Verteiler {g} Uponor Vario S, {n} Kreise  ·  Σ {z_(P_['V']*1000, 0)} l/h  ·  H {z_(P_['H'])} m", 2.2, "l", fett=True)
        for i, q in enumerate(k):
            x = x1+dx*(i+.35); yo = yv+20+(i % 2)*0; R([(x, yv), (x, yv+14)], "HV"); b.p.linie([(x, yv+14), (x, yv+22), (x+3, yv+22), (x+3, yv+16), (x+6, yv+16), (x+6, yv+22), (x+9, yv+22), (x+9, yv+14)], "L-HV", .25); R([(x+9, yv+14), (x+9, yv+2)], "HR"); R([(x+9, yv-2), (x+9, yr)], "HR"); S.arm("x:KH", x, yv-8.5, False) if False else None; S.p.kreis(x+9, yr+6, 1.6, "T-GERAET", .25, fill=(255, 255, 255)); 
            for j, z in enumerate((q["id"], f"{q['r'].nr}", f"{z_(q['L'], 0)} m", f"T {q['T']*1000:.0f}", f"{z_(q['V']*1000, 0)} l/h", f"{z_(q['V']*1000/60, 1)} l/min")): b.p.text(x+4.5, yv+42-j*3, z, 1.8, "m", fett=j == 0, pruef=False)
    S.ger(50, 285, 154, 300, ["H04 Verteilerbalken / H03 Trennspeicher 100 l", "Erzeugeranlage siehe H-301"], 1.9)
    t = [["Kreis", "Raum", "L m", "V̇ l/h", "Δp Kreis mbar", "Δp Ventil offen mbar", "abzudrosseln mbar", "Δp am Regulierventil mbar", "Einstellwert l/min"]]+[[k["id"], f"{k['r'].nr} {k['r'].name}"+(" (ungünstigster)" if k["unguenst"] else ""), z_(k["L"], 0), z_(k["V"]*1000, 0), z_(k["dpk"]/100, 1), z_(k["dpv"]/100, 1), z_(max(max(q["dpges"] for q in KR if q["g"] == k["g"])-k["dpges"], 0)/100, 1), z_(k["dpdros"]/100, 1), z_(k["V"]*1000/60, 2)] for k in KR]; m = 14
    b.p.tabelle(28, 238, [12, 52, 11, 12, 18, 22, 22, 24, 22], t[:m+1], 1.7, "Hydraulischer Abgleich"); b.p.tabelle(230, 238, [12, 52, 11, 12, 18, 22, 22, 24, 22], [t[0]]+t[m+1:], 1.7)
    return fertig(b, ["Einstellung je Kreis am Durchflussmesser im Vorlauf (0–5 l/min) bei Auslegungsdrehzahl, alle Stellantriebe offen.", "Abzudrosseln: Differenz zum ungünstigsten Kreis bei voll geöffnetem Ventil (B-05). Δp am Regulierventil enthält zusätzlich dessen Eigenwiderstand; daraus folgt der kv-Wert.", "Kreisgeometrie und Verlegeabstände siehe H-111/H-112, Pumpenauslegung siehe B-05. Entlüfter der Rückläufe H44/H45 und Fühler H38/H39 siehe H-301."], lg("HV", "HR")+leg_arm()[:4]+[("S", "○", "Rücklaufventil mit Stellantrieb")])
def h401():
    b = Blatt("H-401", "Regelschema, Funktionsbeschreibung und Datenpunkte", "A1", "ohne", "MSR"); p = b.p; ein = [d for d in DP if d[2] in ("AI", "DI", "DI/BUS")]; aus = [d for d in DP if d not in ein]
    p.fuell(box(215, 330, 335, 555), (.95, .96, 1)); p.rechteck(215, 330, 335, 555, "T-GERAET", .5); p.text(275, 546, "Systemregler / MSR-Verteiler K02", 2.8, "m", fett=True); p.text(275, 541, "Vaillant sensoCOMFORT + Funktionsmodul, Stromkreis F3", 2.0, "m")
    fb = [("R1", "Heizkurve HK1/HK2, Heizgrenze"), ("R2", "Umschaltung Heizen / Kühlen / TWW"), ("R3", "Taupunktführung Kühl-Vorlauf"), ("R4", "Speicherladung, Vorrang"), ("R5", "E-Heizung / Bivalenz / § 14a"), ("R6", "Pumpen HK1, HK2, Zirkulation"), ("R7", "Einzelraumregelung EG / KG"), ("R8", "Störmeldungen, Alarme"), ("R9", "Lüftung, Raffstores")]
    for i, (k, t) in enumerate(fb): y = 528-i*21; p.fuell(box(230, y-7, 320, y+7), (1, 1, 1)); p.rechteck(230, y-7, 320, y+7, "T-GERAET", .25); p.text(234, y-1, k, 2.4, "l", fett=True); p.text(243, y-1, t, 2.0, "l")
    ZU = {"M01": "R1", "M02": "R1", "M03": "R4", "M04": "R1", "M05": "R1", "M06": "R3", "M07": "R3", "M08": "R3", "M09": "R8", "M10": "R8", "M11": "R6", "M12": "R6", "M13": "R6", "M14": "R2", "M15": "R5", "M16": "R2", "M17": "R5", "M18": "R8", "M19": "R7", "M20": "R7", "M21": "R9", "M22": "R8", "M23": "R8", "M24": "R5", "M25": "R9"}
    yf = {k: 528-i*21 for i, (k, _) in enumerate(fb)}
    for L_, x0, x1, xr, s in ((ein, 30, 160, 230, 1), (aus, 400, 530, 320, -1)):
        L_ = sorted(L_, key=lambda d: (ZU[d[0]], d[0])); dy = 220/len(L_)
        for i, d in enumerate(L_):
            y = 548-i*dy; p.rechteck(x0, y-4.6, x1, y+4.6, "E-INST"); p.text(x0+2, y+.6, f"{d[0]}  {d[1]}", 2.0, "l", fett=True); p.text(x0+2, y-3.4, f"{d[2]} · {d[3]}", 1.7, "l", pruef=False); xa = x1 if s > 0 else x0; yz = yf[ZU[d[0]]]; xm = (165+(i % 9)*5) if s > 0 else (395-(i % 9)*5); p.linie([(xa, y), (xm, y), (xm, yz-3+(i % 4)*2), (xr, yz-3+(i % 4)*2)], "E-INST", .18, lt="D" if "DI" in d[2] or d[2] == "BUS" else ""); p.kreis(xr, yz-3+(i % 4)*2, .6, "E-INST", fill=(0, 60, 160))
    t = [["Funktion", "Beschreibung"], ["R1 Heizen", "Freigabe bei gedämpfter Außentemperatur < 15 °C. Vorlaufsollwert gleitend 24 °C (+15 °C) bis 32 °C (−9,3 °C). Wärmepumpe regelt auf Puffer oben (M02) = max(HK1, HK2) + 1 K. Raumaufschaltung max. ±2 K."],
      ["R2 Betriebsart", "Priorität: Störung > § 14a-Begrenzung > TWW > Heizen > Kühlen. Umschaltung Heizen/Kühlen nur nach 24 h Sperrzeit. Umschaltventil in H02 fährt vor Pumpenstart (Laufzeit nach Hersteller)."],
      ["R3 Kühlen", "Freigabe bei Tagesmittel außen > 22 °C und Raum E01 > 24,5 °C. Vorlauf 18 °C, mindestens höchster Taupunkt aus M06/M07 + 2 K. M08 sperrt hardwareseitig. HK2 aus; Kreise HK01 (E06), HK02 (E04), HK11 (E07) zu: M19 steuert die Stellantriebe direkt an, auch ohne Raumregler im WC."],
      ["R4 Trinkwarmwasser", "Ein bei M03 ≤ 50 °C, Aus 55 °C; Aufheizung 1 x wöchentlich 60 °C; Ladung bevorzugt 11–16 Uhr (PV). Ladezeitbegrenzung 60 min, dann 30 min Heizen. Kleinanlage nach DVGW W 551 (Speicher < 400 l; Leitungsinhalt Speicher–Entnahme > 3 l nur mit Zirkulation)."],
      ["R5 E-Heizung", "Freigabe bei außen < −7 °C und Vorlauf-Unterschreitung > 3 K über 60 min; begrenzt auf 2 kW. Bei Signal M17 Gesamtleistung ≤ 4,2 kW: E-Heizung gesperrt."],
      ["R6 Pumpen", "HK1/HK2 Δp-konstant, Ein bei mindestens einem offenen Stellantrieb, Nachlauf 3 min. Zirkulation: "+SOLL["zirk"]+". Blockierschutz 1 x je Woche."],
      ["R7 Räume", "Raumthermostat mit Zweipunkt-Stellantrieb 230 V stromlos zu; Kühlumkehr über Zentralsignal. Referenzraum E01 dauerhaft offen."],
      ["R8 Alarme", "M09/M10 > 50 °C schalten HK-Pumpe direkt ab. M18 < 1,0 bar Meldung, < 0,5 bar Abschaltung WP. M22/M23 akustischer Alarm und Meldung App. TW nicht über Software überbrückbar."],
      ["R9 Lüftung/Sonnenschutz", "Nennlüftung 170 m³/h Tag, reduziert nachts nach Wunsch; Intensiv 30 min per Taster. Sommerbypass Automatik. Raffstores zu ab 150 W/m² oder Raum > 24 °C, Windwächter hat Vorrang."]]
    b.p.tabelle(28, 315, [34, 350], t, 1.8, "Funktionsbeschreibung")
    m = [["Zustand", "WP", "Umschaltventil", "HK1", "HK2", "E-Heizung", "Bad/WC-Kreise"], ["Heizen", "Heizen", "Heizkreis", "ein", "ein", "nur R5", "Regler"], ["TWW", "Heizen 55 °C", "Speicher", "Puffer", "Puffer", "nur R5", "Regler"], ["Kühlen", "Kühlen 18 °C", "Heizkreis", "ein", "aus", "gesperrt", "zu"], ["Störung TW", "aus", "–", "aus", "aus", "gesperrt", "–"], ["§ 14a aktiv", "reduziert", "wie zuvor", "ein", "ein", "gesperrt", "Regler"], ["Aus/Frostschutz", "Frostschutz", "Heizkreis", "< 5 °C ein", "< 5 °C ein", "Frostschutz", "auf"]]; b.p.tabelle(425, 315, [30, 28, 28, 22, 22, 24, 26], m, 1.8, "Betriebsartenmatrix")
    return fertig(b, ["Temperaturgrenzen sind Anfangswerte, bei Inbetriebnahme nach Protokoll P-07 dokumentieren.", "Kabel und Orte der Datenpunkte siehe E-103; Datenpunktliste zusätzlich in listen/Datenpunkte.xlsx.", "Reglerfunktionen vor Bestellung mit dem Regelungshersteller abgleichen; nicht unterstützte Funktionen (z. B. Taupunktführung mit zwei Räumen) extern realisieren."], [("L", "E-INST", "Analogsignal / Schaltausgang"), ("S", "- - -", "Digitaleingang / Bus"), ("S", "AI/DI/DO", "Analogein-, Digitalein-, Digitalausgang")])
def t201():
    b = Blatt("T-201", "Strangschema Trinkwasser", "A1", "ohne", "Sanitär"); S = Sch(b.p); R = S.rohr; gesch(b, 28, 632, [(555, "OK Dachdecke +2,80"), (440, "Erdgeschoss OKFF ±0,00"), (262, "Kellergeschoss OKFF −2,975")])
    def T(i, v=None): d = LTG[i]; t = TT.get(i); return [f"{i}  {DIM[d.dim][2]}", f"L {z_(d.L, 1)} m · Vs {z_(t['v'])} l/s · {z_(t['w'], 1)} m/s" if t else f"L {z_(d.L, 1)} m"]
    yk, yw, yz = 405, 385, 365
    R([(32, 330), (48, 330)], "PWC"); S.ger(28, 318, 38, 342, ["HA", "W06"], 1.8); S.arm("T20", 46, 330, True, "u"); S.ger(52, 324, 64, 336, ["T04", "WZ"], 1.8); R([(64, 330), (68, 330)], "PWC"); S.ger(68, 318, 88, 342, ["T03", "HS10S", "Filter", "DM 3,5 bar"], 1.8); R([(88, 330), (98, 330), (98, yk), (120, yk)], "PWC", T("C1"), 1, -1); S.arm("T21", 98, 350, False, "r"); S.arm("T22", 98, 362, False, "l")
    xs = {"T1": 120, "T2": 215, "T3": 265, "T4": 362, "T5": 480}
    for i, a, e in (("C2", "T1", "T2"), ("C3", "T2", "T3"), ("C4", "T3", "T4"), ("C5", "T4", "T5")): R([(xs[a], yk), (xs[e], yk)], "PWC", T(i)[:1] if i == "C3" else T(i), 0, 1, pf=0, an=.5 if i != "C5" else .72)
    for k, x in xs.items(): S.kn(x, yk, "PWC")
    S.arm("T24", 238, yk, True, "u"); S.arm("T44", 172, yk, True, "u")
    # Speicher
    S.ger(180, 285, 212, 345, ["T01", "VIH RW 300/3", "281 l"]); R([(215, yk), (215, 300), (212, 300)], "PWC", T("C10"), 0, 1); S.arm("T23", 215, 338, False, "r"); S.arm("T42", 215, 316, False, "r"); b.p.linie([(218.4, 316), (224, 316)], "L-PWC", .35); b.p.kreis(229, 316, 5, "T-GERAET", .35); b.p.text(229, 315, "T02", 1.8, "m"); b.p.text(229, 307, "18 l, p0 3,3 bar, durchströmt", 1.7, "l")
    xw = {"TW1": 150, "TW2": 285, "TW3": 385, "TW4": 515}
    R([(196, 345), (196, yw)], "PWH", None); S.kn(196, yw, "PWH"); S.arm("T31", 196, 352, False, "l"); S.arm("T32", 196, 360, False, "r"); b.p.text(194, 374, "W1  25 x 2,7", 1.8, "r", farbe=S.c("PWH"), pruef=False)
    R([(196, yw), (150, yw)], "PWH"); 
    for i, a, e in (("W2", 196, 285), ("W3", 285, 385), ("W4", 385, 515)): R([(a, yw), (e, yw)], "PWH", T(i)[:1], 0, 1, pf=0)
    for x in (285, 385, 515): S.kn(x, yw, "PWH")
    # EG-Stränge
    def obj(x, y, t): S.ger(x-11, y, x+11, y+11, t, 1.7)
    R([(120, yk), (120, 500)], "PWC", T("C9"), 0, -1, an=.75); S.arm("T29", 120, 418, False, "l"); R([(150, yw), (150, 500)], "PWH", T("W9"), 0, 1, an=.75); S.arm("T37", 150, 418, False, "r"); S.ger(112, 500, 158, 512, ["E07.4 Badewanne", "KW/WW 0,15 l/s"], 1.8)
    R([(265, yk), (265, 470)], "PWC", T("C11"), 0, -1, an=.75); S.arm("T25", 265, 418, False, "l"); R([(285, yw), (285, 480)], "PWH", T("W11"), 0, 1, an=.8); S.arm("T33", 285, 418, False, "r")
    R([(265, 470), (205, 470), (205, 500)], "PWC", T("C15"), 0, 1); R([(235, 470), (235, 500)], "PWC"); S.kn(235, 470, "PWC"); R([(265, 470), (345, 470), (345, 500)], "PWC", ["C16, C19, C20  16 x 2,2"], 0, -1); S.kn(265, 470, "PWC"); R([(320, 470), (320, 500)], "PWC"); S.kn(320, 470, "PWC"); R([(250, 470), (250, 485), (262, 485), (262, 500)], "PWC", None); S.kn(250, 470, "PWC"); b.p.text(264, 488, "C18", 1.8, "l", farbe=S.c("PWC"), pruef=False)
    R([(285, 480), (212, 480), (212, 500)], "PWH", None); b.p.text(222, 482, "W15 16 x 2,2", 1.8, "m", farbe=S.c("PWH"), pruef=False); R([(285, 480), (327, 480), (327, 500)], "PWH", ["W16, W17"], 0, 1); S.kn(285, 480, "PWH")
    obj(208, 500, ["E07.1", "Dusche", "0,15"]); obj(235, 500, ["E07.2", "WC", "0,13"]); obj(262, 500, ["E06.1", "WC", "0,13"]); obj(324, 500, ["E07.3", "2 x WT", "je 0,07"]); obj(349, 500, ["E06.2", "HWB kalt", "0,07"])
    # KG
    R([(362, yk), (362, 330), (425, 330), (425, 322)], "PWC", None); S.kn(362, yk, "PWC"); b.p.text(360, 372, "C12  20 x 2,8", 1.8, "r", farbe=S.c("PWC"), pruef=False); S.arm("T26", 362, 393, False, "l"); R([(385, yw), (385, 327), (418, 327), (418, 322)], "PWH", None); b.p.text(387, 356, "W12  20 x 2,8", 1.8, "l", farbe=S.c("PWH"), pruef=False); S.arm("T34", 385, 372, False, "r")
    R([(370, 330), (370, 322)], "PWC"); S.kn(370, 330, "PWC"); R([(395, 330), (395, 322)], "PWC"); S.kn(395, 330, "PWC"); R([(400, 327), (400, 322)], "PWH"); S.kn(400, 327, "PWH")
    obj(370, 311, ["K04.1", "WC", "0,13"]); obj(397, 311, ["K04.2", "WT", "0,07"]); obj(422, 311, ["K04.3", "Dusche", "0,15"])
    R([(480, yk), (480, 322)], "PWC", T("C13"), 0, -1, an=.75); S.arm("T27", 480, 396, False, "l"); R([(480, 332), (508, 332), (508, 322)], "PWC", ["C17"], 0, 1); S.kn(480, 332, "PWC"); R([(515, yw), (515, 322)], "PWH", T("W13")[:1], 0, 1); S.arm("T35", 515, 376, False, "r"); obj(480, 311, ["K03.1", "WM", "0,15"]); obj(511, 311, ["K03.2", "Ausguss", "0,15"])
    # Küche
    R([(480, yk), (560, yk), (560, 500)], "PWC", T("C6"), 1, -1, an=.6); S.arm("T28", 492, yk, True, "u"); R([(515, yw), (575, yw), (575, 500)], "PWH", None); b.p.text(577, 400, "W5  16 x 2,2", 1.8, "l", farbe=S.c("PWH"), pruef=False); S.arm("T36", 540, yw, True, "o"); R([(575, 490), (590, 490), (590, yz), (170, yz), (170, 320), (180, 320)], "PWH-C", None); S.kn(575, 490, "PWH"); b.p.text(330, yz+1.2, f"Z-C1  16 x 2,2 · L {z_(LTG['Z-C1'].L, 1)} m · {z_(ZIRK['V']*1000, 0)} l/h · {z_(ZIRK['w'])} m/s", 1.8, "m", farbe=S.c("PWH-C"), pruef=False)
    S.arm("T41", 170, 361, False, "l"); S.arm("T40", 170, 355.5, False, "l"); S.arm("T39", 170, 350, False, "l"); S.pumpe(170, 341, False, "T05", "l"); S.rvab("T38", 170, 332.5, "l"); S.arm("T43", 170, 326, False, "l")
    obj(568, 500, ["E02.1", "Spüle", "0,07"]); obj(540, 500, ["E02.2", "GSP kalt", "0,07"]); R([(560, 488), (540, 488), (540, 500)], "PWC"); S.kn(560, 488, "PWC"); R([(560, 478), (612, 478)], "PWC", ["C7  20 x 2,8"], 0, 1); S.kn(560, 478, "PWC"); S.ger(612, 472, 632, 484, ["Außenzapf-", "stelle frostsicher"], 1.6); S.arm("T30", 604, 478, True, "u")
    t = [["Fließweg", "Entnahmestelle", "Leitungen", "Δp Rohr bar", "Δp geod. bar", "WZ + HWS bar", "Fließdruck bar", "Mindest bar", "Reserve bar"]]+[[n["art"], n["e"], "-".join(n["weg"]), z_(n["rohr"]), z_(n["geo"]), z_(n["wz"]+n["hws"]), z_(n["pf"]), z_(n["pmin"], 1), z_(n["res"])] for n in TN[:12]]; y = b.p.tabelle(28, 238, [14, 40, 78, 18, 18, 20, 20, 16, 16], t, 1.7, "Druckbilanz (12 ungünstigste Entnahmestellen, Versorgungsdruck 4,0 bar)")
    t = [["Hygiene / Betrieb", "Festlegung"], ["PWC", "≤ 25 °C, nach 30 s Ablauf; Trennung von Heizungsleitungen, Dämmung 13 mm"], ["PWH", "Speicher 50 bis 55 °C, Zirkulation ΔT ≤ 5 K; Zapftemperatur ≥ 50 °C bei Speicher 55 °C; Probenahme T21, T32, T40"], ["Wasserwechsel", "vollständig spätestens nach 72 h, Endstränge durchgeschleift (WC/Dusche); Betriebsunterbrechung > 7 d: Spülplan"], ["Außenzapfstelle", "T30 absperren und entleeren im Winter; Inhalt C7 < 0,1 l"], ["Verbrühschutz", SOLL["verbrueh"]], ["Zirkulation", SOLL["zirk"]], ["Desinfektion", SOLL["desinf"]]]; b.p.tabelle(290, 238, [28, 150], t, 1.7, "Hygiene DVGW W 551 / DIN 1988-200, VDI 6023")
    return fertig(b, ["Berechnung differenziert nach DIN 1988-300, siehe Bericht und XLSX Trinkwasser.", "Zahl im Objektfeld = Berechnungsdurchfluss VR in l/s je Seite (KW/WW).", "Rohrsystem Viega Raxofix; Anbindungen WT/WC über Doppelwandscheiben durchgeschleift."], lg("PWC", "PWH", "PWH-C")+leg_arm()[:2]+[("S", "PN", "Probenahmeventil")])
def s201():
    GZ = GRUBE_OK
    b = Blatt("S-201", "Strangschema Entwässerung", "A1", "1:50 (Höhen)", "Entwässerung"); f = b.feld(28, 255, 600, 300, 50, 0, -3.75); S = Sch(f); LN_ = "A-WAND"; P0, X0 = f.P, f.X; tr = lambda p: (5+(p[0]-5)*1.45 if p[0] > 5 else p[0], p[1]); f.P = lambda p: P0(tr(p)); f.X = lambda p: X0(tr(p))
    f.fuell(box(4.2, -4, 30, GOK), (.955, .93, .89)) if False else None
    for z0, z1 in ((OKRD["KG"]-.25, OKRD["KG"]), (UKD["KG"], OKRD["EG"])): f.fuell(box(5, z0, 22, z1), (.88, .88, .88)); f.umriss(box(5, z0, 22, z1), LN_, .25)
    f.fuell(box(5, UKD["EG"], 30, 2.25), (.88, .88, .88)) if False else None
    f.fuell(box(4.75, -3.6, 5, 2.3), (.88, .88, .88)); f.umriss(box(4.75, -3.6, 5, 2.3), LN_, .25); f.linie([(0, GOK-.3), (4.75, GOK)], "A-GELAENDE"); f.linie([(0, RSE), (22, RSE)], "L-RW", .35, lt="S"); f.text(.1, RSE+.05, "Rückstauebene −0,65", 2.0, "l", farbe=(0, 90, 160)); f.text(21.9, .06, "Erdgeschoss OKFF ±0,00", 2.2, "r", fett=True); f.text(21.9, OKFF["KG"]+.03, "Kellergeschoss OKFF −2,975", 2.2, "r", fett=True); f.linie([(5, 0), (22, 0)], LN_, .18); f.linie([(5, OKFF["KG"]), (22, OKFF["KG"])], LN_, .18)
    def R(p, sy, t=None, i=0, o=(.08, .06), a="l", h=1.8):
        f.linie(p, "L-"+sy); q, r = p[i], p[i+1]
        if t: 
            for k, z in enumerate([t] if isinstance(t, str) else t): f.text((q[0]+r[0])/2+o[0], (q[1]+r[1])/2+o[1]-k*.15, z, h, a, farbe=LY["L-"+sy][0], pruef=False)
    def T(i): t = TA[i]; return [f"{i}  {t['dim']}", f"ΣDU {z_(t['du'], 1)} · {z_(t['q'], 1)} l/s"+(f" · J {z_(t['J']*100, 1)} %" if t["J"] else "")]
    def O(x, z, t, n): f.fuell(box(x-.42, z, x+.42, z+.5), (1, 1, 1)); f.rechteck(x-.42, z, x+.42, z+.5, "T-GERAET"); f.text(x, z+.30, n, 2.0, "m", fett=True, pruef=False); f.text(x, z+.12, t, 1.7, "m", pruef=False)
    # Sammelleitung S1
    zs = lambda x: -.665-(14.2-x)*.003; R([(14.2, -.665), (5, -.692), (3.9, -.75), (3.9, -1.375), (2.9, -1.45)], "SW", T("S1"), 0, (-1.7, -.22), "m")
    for n, x, zt, nm, t in (("S5", 7.4, .50, "E07.3", "Doppel-WT"), ("S6", 8.9, -.08, "E07.4", "Wanne"), ("S4", 10.4, .23, "E06.1", "WC"), ("S3", 11.9, .23, "E07.2", "WC"), ("S2", 13.4, -.16, "E07.1", "Dusche")):
        R([(x, zt), (x, zs(x))], "SW", T(n), 0, (.07, .22 if n in ("S5",) else .08)); O(x, max(zt, .02)+.02, t, nm)
    R([(6.5, .50), (7.25, .48)], "SW"); f.text(6.15, .38, "S10 DN 50", 1.8, "l", farbe=LY["L-SW"][0], pruef=False); O(6.5, .52, "HWB", "E06.2"); f.text(7.4, 1.10, "S11/S12 DN 50 je Becken, S10 in S12", 1.8, "m", farbe=LY["L-SW"][0], pruef=False)
    R([(14.2, -.665), (14.8, -.66), (14.8, 2.25)], "ENT", ["S7  DN 100", "über Dach +3,75"], 1, (.08, .6)); S.p.fuell(Polygon([(14.8, 2.27), (14.7, 2.1), (14.9, 2.1)]), LY["L-ENT"][0])
    f.rechteck(14.68, .30, 14.92, .55, "T-GERAET", .25); f.notiz([(14.92, .42)], "A25 Reinigungsrohr", 1.8); f.rechteck(5.35, -.78, 5.6, -.60, "T-GERAET", .25); f.notiz([(5.5, -.78)], "A23 Reinigungsrohr", 1.8)
    # Küche
    R([(18.5, .447), (18.5, -.70), (17.3, -.71)], "SW", T("S8"), 0, (.08, -.1)); R([(16.9, .475), (18.5, .447)], "SW", T("S8a"), 0, (-.1, -.12), "m"); R([(18.5, .447), (18.5, 2.25)], "ENT", ["S9  DN 70", "über Dach +3,75"], 0, (.08, .1)); O(16.4, .50, "Spüle", "E02.1"); O(17.3, .50, "GSP", "E02.2"); f.text(17.2, -.66, "zu GL2 → KS", 1.8, "r", farbe=LY["L-SW"][0], pruef=False); f.rechteck(18.38, -.62, 18.62, -.46, "T-GERAET", .25); f.notiz([(18.62, -.54)], "A24", 1.8)
    # KG: Grube, Hebeanlage, Zuläufe oben (G1, G2), seitlich (G7), Kondensat (N1 bis N3)
    k = OKRD["KG"]; f.fuell(box(8.6, GZ-.25, 11.5, k), (.88, .88, .88)); f.umriss(box(8.6, GZ-.25, 11.5, k), LN_, .25); f.fuell(box(8.8, GZ, 11.3, k+.01), (1, 1, 1)); f.linie([(8.8, k), (8.8, GZ), (11.3, GZ), (11.3, k)], LN_, .35); hz = GZ+.53
    f.fuell(box(9.0, GZ, 10.4, hz), (.95, .95, .95)); f.rechteck(9.0, GZ, 10.4, hz, "T-GERAET", .5); f.text(9.7, GZ+.30, "A01 compli 300 E", 1.9, "m", fett=True, pruef=False); f.text(9.7, GZ+.10, f"{z_(HEB['Q'], 1)} m³/h, {z_(HEB['H'])} m", 1.8, "m", pruef=False)
    R([(9.9, hz), (9.9, -.47), (6.4, -.475), (6.4, -1.30), (5, -1.32), (3.4, -1.36), (2.9, -1.38)], "SWD", ["D1  90 x 5,4 (DN 80)", f"{z_(HEB['w'])} m/s"], 0, (-.08, .55), "r"); f.notiz([(7.8, -.47)], f"Sohle Schleife {kote(HEB['sohle'])} > RSE", 1.8)
    f.rechteck(9.78, -2.45, 10.02, -2.32, "T-GERAET", .25); f.notiz([(9.78, -2.38)], "A21 Schieber (RV in A01)", 1.8); R([(10.2, hz), (10.2, -.555), (14.8, -.545)], "ENT", ["D2  DN 70", "an S7"], 0, (.08, .75))
    dn = lambda i: f"{i}  {DIM[LTG[i].dim][2]}"
    R([(5.75, -3.119), (9.15, -3.147), (9.15, hz)], "SW", dn("G2"), 0, (-.2, .04)); R([(7.75, -2.745), (9.35, -2.769), (9.35, hz)], "SW", dn("G1"), 0, (-.25, .06)); R([(6.75, -2.5), (6.75, -2.70), (7.75, -2.725)], "SW", dn("G6"), 1, (-.3, -.17))
    O(5.75, -2.95, "Dusche", "K04.3"); O(6.75, -2.48, "WT", "K04.2"); O(7.75, -2.70, "WC", "K04.1"); f.rechteck(8.55, -2.82, 8.75, -2.70, "T-GERAET", .25); f.notiz([(8.65, -2.70)], "A22 Schieber", 1.8)
    R([(15.2, -3.114), (11.0, -3.147), (11.0, -3.565), (10.4, -3.575)], "SW", dn("G7"), 1, (.07, -.02))
    for n, x, zt, nm, t in (("G4", 12.3, -2.45, "K03.1", "WM"), ("G3", 13.75, -2.695, "K03.2", "Ausguss"), ("G5", 15.2, -2.95, "BA1", "Bodenabl.")): R([(x, zt), (x, -3.114-(15.2-x)*.0079)], "SW", dn(n) if n != "G5" else None, 0, (.07, .05)); O(x, zt+.02, t, nm)
    f.text(14.55, -3.08, dn("G5"), 1.8, "m", farbe=LY["L-SW"][0], pruef=False)
    R([(17.0, -1.83), (17.0, -2.89), (15.62, -2.925)], "KON", dn("N1"), 0, (.07, 0)); R([(18.7, -1.95), (18.7, -2.2), (17.9, -2.222), (17.9, -2.94), (15.62, -2.95)], "KON", dn("N2"), 2, (.07, 0)); R([(20.4, -1.03), (20.4, -2.19), (18.7, -2.21)], "KON", dn("N3"), 0, (.07, 0))
    O(17.0, -1.81, "Kondensat", "L01"); O(18.7, -1.93, "Trichter SV", "H02"); O(20.4, -1.01, "Trichter SV", "T23")
    f.fuell(box(2.3, -1.55, 2.9, -.62), (1, 1, 1)); f.rechteck(2.3, -1.55, 2.9, -.62, "T-GERAET", .5); f.text(2.6, -.55, "KS DN 800", 1.9, "m", fett=True); R([(2.3, -1.45), (.2, -1.526)], "SW", ["AK  DN 150", "zum SW-Kanal"], 0, (0, -.2), "m"); f.text(3.25, -1.62, "GL1  DN 150", 1.8, "l", farbe=LY["L-SW"][0], pruef=False)
    f.P, f.X = P0, X0
    for L in f.lab: L["a"] = [tr(q) for q in L["a"]]
    t = [["Leitung", "Objekte", "ΣDU l/s", "Qww l/s", "Dim.", "J %", "h/d", "v m/s"]]+[[i, ", ".join(x["l"]), z_(x["du"], 1), z_(x["q"]), x["dim"], z_(x["J"]*100, 1) if x["J"] else "–", z_(x["hd"]) if "hd" in x else "–", z_(x["v"]) if "v" in x else "–"] for i, x in TA.items()]; b.p.tabelle(28, 245, [14, 104, 16, 16, 16, 12, 12, 14], t, 1.8, "Bemessung DIN EN 12056-2 / DIN 1986-100 (K = 0,5)")
    t = [["Regenwasser", "Wert"], ["Dachfläche / Abflussbeiwert", f"{z_(RW['A'], 0)} m² / {z_(RW['C'], 1)}"], ["Bemessung r(5,5) 370 l/(s·ha)", f"{z_(RW['q5'])} l/s → 2 Attikaabläufe DN 100 je 4,5 l/s"], ["Notentwässerung r(5,100)", f"{z_(RW['not'])} l/s → 4 Notabläufe je 2,5 l/s, 2 je Dachhälfte"], ["Ableitung", "2 Fallrohre DN 100 außen → RW1/RW2 DN 125 → Filterschacht → Rigole (S-103)"]]; b.p.tabelle(290, 245, [60, 110], t, 1.8, "Regenwasser (außenliegend, getrennt)")
    t = [["Leitung KG", "von", "nach", "Dim.", "Achse Anfang ±0,00", "Achse Ende ±0,00", "Ende ü. OKFF KG", "L m"]]+[[l.id, l.von, l.nach, DIM[l.dim][2], kote(l.pts[0][2]), kote(l.pts[-1][2]), z_(l.pts[-1][2]-OKFF["KG"], 3).replace("-", "−"), z_(l.L, 1)] for l in LEITUNGEN if l.id in ("G1", "G2", "G3", "G4", "G5", "G6", "G7", "D1", "D2", "N1", "N2", "N3")]; b.p.tabelle(290, 198, [18, 40, 36, 26, 24, 24, 22, 12], t, 1.8, "Höhen der Leitungen im Kellergeschoss (Bemessung siehe links, Stutzenplan A-408)")
    return fertig(b, ["Höhen maßstäblich 1:50, waagerecht unmaßstäblich. OKFF KG −2,975, OK Rohdecke −3,205, Aufstellfläche Grube "+kote(GZ)+", Rohsohle "+kote(OKRD["KG"]-GRUBE["t"])+".", "Kondensat und Abblaseleitungen enden mit freiem Auslauf ≥ 20 mm in Trichter bzw. seitlich im Aufsatz von BA1; keine starre Verbindung.", "Entlüftung über Dach ohne Reduzierung; Belüftung der Hebeanlage über D2 in S7.", "Geruchsverschlüsse ≥ 50 mm Sperrwasserhöhe; Bodenablauf BA1 monatlich nachfüllen."], lg("SW", "SWD", "ENT", "KON")+[("L", "L-RW", "Rückstauebene / Regenwasser")])
def l201():
    b = Blatt("L-201", "Strangschema Lüftung", "A1", "ohne", "Lüftung"); S = Sch(b.p); R = S.rohr; p = b.p
    S.ger(60, 360, 130, 440, ["L01 ComfoAir Q350", "Zehnder, 170/170 m³/h", "WRG bis 92 %", "Vorheizregister", "Filter ISO ePM1 / Grob", "Sommerbypass", f"Δp ZUL {z_(LN['ZUL']['dp'], 0)} Pa", f"Δp ABL {z_(LN['ABL']['dp'], 0)} Pa"], 2.1)
    for sy, x, t in (("AUL", 80, "Außenluft, Haube OK +4,15"), ("FOL", 112, "Fortluft, Haube OK +4,35")): R([(x, 440), (x, 525)], sy, [f"{sy}-1", "DN 160 EPP 43", f"L {z_(LTG[sy+'-1'].L, 1)} m"], 0, 1); p.fuell(Polygon([(x-6, 525), (x+6, 525), (x, 533)]), (.9, .9, .9)); p.umriss(Polygon([(x-6, 525), (x+6, 525), (x, 533)]), "T-GERAET"); p.text(x, 536, t, 1.9, "m")
    p.linie([(30, 515), (150, 515)], "A-WAND", .5); p.text(32, 517, "Dach", 2, "l")
    R([(95, 360), (95, 348)], "SW"); p.text(97, 350, "N1 Kondensat DN 32 → BA1", 1.8, "l")
    for s, y, sd, vt in (("ZUL", 420, "L02", "L04"), ("ABL", 340, "L03", "L05")):
        k = LN[s]["k"]; ys = (555, 415) if s == "ZUL" else (375, 262); st = "ZUL-1" if s == "ZUL" else "ABL-1"; ym = sum(ys)/2; pt = [(130, 425), (155, 425), (155, ym), (175, ym)] if s == "ZUL" else [(130, 375), (155, 375), (155, ym), (175, ym)]
        R(pt if s == "ZUL" else pt[::-1], s, [f"{st} DN 160"], 2 if s == "ZUL" else 0, 1); S.ger(175, ym-10, 205, ym+10, [sd, "Schalldämpfer", "ComfoWell"], 1.9); R([(205, ym), (225, ym)], s); S.ger(225, ys[1], 245, ys[0], [vt, "Verteiler" if s == "ZUL" else "Sammler", "8 x DN 90"], 1.9); n = len(k); d = (ys[0]-ys[1])/n
        for i, t in enumerate(sorted(k, key=lambda t: t["id"])):
            y_ = ys[0]-d*(i+.5); rn = LTG[t["id"]].nach if s == "ZUL" else LTG[t["id"]].von; r = RAUM[rn]; ln = [(245, y_), (420, y_)]; R(ln if s == "ZUL" else ln[::-1], s, f"{t['id']}  DN 90 · L {z_(t['L'], 1)} m · {z_(t['w'], 1)} m/s · Δp {z_(t['dp'], 1)} Pa · Drossel {z_(t['drossel'], 1)} Pa"+("  (ungünstigster)" if t["krit"] else ""), 0, 1, pf=0); p.kreis(255, y_, 1.6, "T-GERAET", .25, fill=(255, 255, 255)); p.linie([(253.9, y_-1.1), (256.1, y_+1.1)], "T-GERAET", .25)
            S.ger(420, y_-5.5, 520, y_+5.5, [f"{rn} {r.name}", f"{t['v']:.0f} m³/h  ·  {'Bodenauslass' if s == 'ZUL' and r.g == 'EG' else 'Tellerventil DN 125'}"], 1.9, oben=False)
    t = [["Lüftungsstufe DIN 1946-6", "m³/h"], ["Feuchteschutz FL (0,3)", z_(LK["fl"], 0)], ["Reduzierte Lüftung RL (0,7)", z_(LK["rl"], 0)], ["Nennlüftung NL", z_(LK["nl"], 0)], ["Intensivlüftung IL (1,3)", z_(LK["il"], 0)], ["Anlagenvolumenstrom (Auslegung)", "170"]]; p.tabelle(28, 240, [58, 18], t, 1.8, "Luftvolumenströme")
    t = [["Druckverlust", "ZUL Pa", "ABL Pa"]]+[[a[0].split(" Z")[0], z_(a[1], 1), z_(c[1], 1)] for a, c in zip(LN["ZUL"]["teile"], LN["ABL"]["teile"])]+[["Summe extern", z_(LN["ZUL"]["dp"], 1), z_(LN["ABL"]["dp"], 1)]]; p.tabelle(125, 240, [52, 18, 18], t, 1.8, "Druckverlust")
    t = [["Von Raum", "m³/h", "Überströmung", "Türspalt mm"]]+[[f"{r} {RAUM[r].name}", str(q), x, z_(spalt(q), 0)] for r, q, x in UEB]; p.tabelle(235, 240, [44, 14, 52, 20], t, 1.8, "Überströmung (Δp ≤ 1,5 Pa)")
    return fertig(b, ["Alle Rohre zugfest verbunden, Dichtheitsklasse nach Systemnachweis; Reinigung über Verteiler und Ventile.", "Drosselscheiben im Verteiler nach Protokoll P-06 einstellen: Die Pa-Werte sind Sollwerte; Scheibengröße aus der Einstelltabelle des gelieferten Verteilers wählen, danach Volumenstrom messen."], lg("ZUL", "ABL", "AUL", "FOL")+[("S", "Ø", "Drosselelement im Verteiler")])
def e201():
    b = Blatt("E-201", "Übersichtsschaltplan Zähler- und Verteilerschrank", "A1", "ohne", "Elektro"); p = b.p; L = "E-INST"; S = Sch(p)
    x = 60; S.ger(45, 525, 75, 545, ["HAK", "3 x 63 A", "TN-C-S"], 2.0); p.linie([(x, 525), (x, 505)], L, .5); S.ger(45, 490, 75, 505, ["SLS 3 x 50 A", "vor Zähler"], 1.9); p.linie([(x, 490), (x, 478)], L, .5); S.ger(45, 460, 75, 478, ["Zähler", "Zweirichtung", "Smart Meter"], 1.9); S.ger(85, 460, 118, 478, ["APZ / RfZ", "Steuerbox § 14a", "Signal an H-401"], 1.8); p.linie([(75, 469), (85, 469)], L, .25, lt="D"); p.linie([(x, 460), (x, 448)], L, .5); S.ger(45, 433, 75, 448, ["Hauptschalter", "4 x 63 A"], 1.9); p.linie([(x, 440), (630, 440)], L, 1.0) if False else None; p.linie([(75, 440), (625, 440)], L, 1.0); p.text(350, 443, "Sammelschiene L1–L3, N  (TN-S ab HES)", 2.0, "m"); S.ger(85, 415, 118, 430, ["SPD Typ 1+2", "Up ≤ 1,5 kV"], 1.9); p.linie([(101, 440), (101, 430)], L); p.linie([(101, 415), (101, 408)], L, .25, (0, 130, 60)); p.text(103, 408, "HES", 1.8, "l", farbe=(0, 130, 60))
    gr = []; 
    for s_ in SK:
        if s_["rcd"].startswith("RCD 30"): continue
    norm = [s_ for g_ in RCDG for s_ in g_[2]]; ein = [s_ for s_ in SK if s_ not in norm]; n = math.ceil(len(norm)/3); gr = [(f"{q} RCD 63/0,03 A", l) for q, _, l in RCDG]
    dx = (625-128)/len(SK); i = 0
    def abg(s_, y0, i):
        x = 128+dx*(i+.5); p.linie([(x, y0), (x, y0-6)], L); p.rechteck(x-3.2, y0-15, x+3.2, y0-6, "T-GERAET", .25); p.text(x, y0-11.6, s_["ls"].replace(" ", ""), 1.6, "m", pruef=False); p.linie([(x, y0-15), (x, 352)], L); p.text(x, 348, s_["nr"], 2.1, "m", fett=True)
        for k in range(s_["ph"] == 3 and 3 or 1): p.linie([(x-1.5, 366-k*1.6), (x+1.5, 367.5-k*1.6)], L, .25)
    for nm, l in gr:
        xa, xe = 128+dx*(i+.5), 128+dx*(i+len(l)-.5); xm = (xa+xe)/2; p.linie([(xm, 440), (xm, 430)], L); S.ger(xm-18, 418, xm+18, 430, [nm, "Typ A, 4-polig"], 1.8); p.linie([(xm, 418), (xm, 410)], L); p.linie([(xa, 410), (xe, 410)], L, .5)
        for s_ in l: abg(s_, 410, i); i += 1
    for s_ in ein: x = 128+dx*(i+.5); p.linie([(x, 440), (x, 410)], L); abg(s_, 410, i); p.text(x, 398, "FI" if False else "", 1.5, "m"); i += 1
    p.text(625, 443, "Einzelstromkreise mit RCBO bzw. eigenem RCD, siehe Tabelle", 1.9, "r")
    t = [["Kreis", "Verbraucher", "P kW", "Ph", "LS", "Fehlerstromschutz", "Leitung", "L m", "I A", "ΔU %"]]+[[s_["nr"], s_["bez"], z_(s_["p"], 2), str(s_["ph"]), s_["ls"], s_["rcd"], s_["ltg"], str(s_["l"]), z_(s_["i"], 1), z_(s_["du"])] for s_ in SK]; h = 14
    for k, xx in ((t[:h+1], 28), ([t[0]]+t[h+1:], 330)): b.p.tabelle(xx, 330, [11, 100, 12, 8, 13, 60, 26, 10, 11, 12], k, 1.8)
    b.p.tabelle(28, 235, [60, 60], [["Leistungsbilanz", "Wert"], ["Gleichzeitig wirkende Leistung", f"{z_(P_GL, 1)} kW"], ["Betriebsstrom (cos φ 0,95)", f"{z_(I_GL, 0)} A je Außenleiter < 50 A"], ["Fehlerstromschutz", "Q1 bis Q4 je 63 A Bemessungsstrom ≥ SLS 50 A: ohne weitere Vorsicherung zulässig, Kurzschlussfestigkeit nach Herstellertabelle"], ["Reserveplätze", "≥ 20 % im Verteilerfeld"], ["Leiterfarbe / System", "TN-C-S ab HAK, TN-S im Gebäude"], ["Schutzpotentialausgleich", "HES, Fundament-/Ringerder DIN 18014"]], 1.9, "Bilanz")
    return fertig(b, ["Anschluss und Zählerplatz nach VDE-AR-N 4100 und TAB des Netzbetreibers; Anmeldung PV nach VDE-AR-N 4105.", SOLL["p14a"], "Selektivität, Kurzschluss- und Abschaltbedingungen sind durch den Elektroerrichter nachzurechnen und zu messen (DIN VDE 0100-600).", "Typ B-RCD für WP nur, wenn Herstellerangabe dies fordert; Wallbox F26 nur vorgerüstet."], [("L", L, "Leitung / Sammelschiene"), ("S", "///", "dreiphasig"), ("S", "LS", "Leitungsschutzschalter")])
def e301():
    b = Blatt("E-301", "PV-Anlage Übersichtsschaltplan", "A1", "ohne", "Elektro"); p = b.p; S = Sch(p); L = "E-INST"; rot = (200, 0, 0); bl = (0, 60, 200)
    for s_ in range(2):
        y = 520-s_*45; p.text(30, y+18, f"String {s_+1}: 13 x Trina TSM-NEG9R.28 445 W ({'West' if s_ == 0 else 'Ost'}, 10°)", 2.2, "l", fett=True)
        for i in range(13): x = 32+i*17; p.rechteck(x, y, x+13, y+14, "T-GERAET", .25); p.linie([(x, y), (x+6.5, y+5), (x+13, y)], "T-GERAET", .18); p.linie([(x+13, y+7), (x+17, y+7)], L, .25) if i < 12 else None
        p.linie([(249, y+7), (330, y+7)], L, .35, rot); p.linie([(32, y+7), (28, y+7), (28, y-5), (330, y-5)], L, .35, bl); p.text(290, y+9, "Solarkabel 1 x 6 mm² DC +", 1.8, "m"); p.text(290, y-3.5, "DC −", 1.8, "m")
    S.ger(330, 455, 365, 540, ["GAK im HAR", "2 x DC-SPD", "Typ 1+2", "1000 V DC", "Freischalter"], 2.0)
    for y in (521, 476): p.linie([(365, y), (400, y)], L, .35, rot); p.linie([(365, y-3), (400, y-3)], L, .35, bl)
    S.ger(400, 440, 465, 545, ["E02 Wechselrichter", "Fronius Symo GEN24", "10.0 Plus, 10 kW", "MPPT 1: String 1", "MPPT 2: String 2", "NA-Schutz intern", "(VDE-AR-N 4105)"], 2.1); S.ger(400, 385, 465, 415, ["E03 Batteriespeicher", "BYD HVS 7.7, 7,68 kWh"], 2.1); p.linie([(430, 440), (430, 415)], L, .35, rot); p.linie([(434, 440), (434, 415)], L, .35, bl); p.text(437, 427, "DC, BMS-Kommunikation", 1.8, "l")
    p.linie([(465, 490), (500, 490)], L, .5); p.text(482, 492, "NYM-J 5x4", 1.8, "m"); S.ger(500, 475, 540, 505, ["F27 C 20", "RCD 300 mA", "E01 Verteiler"], 2.0); p.linie([(540, 490), (565, 490)], L, .5); S.ger(565, 475, 605, 505, ["Zähler", "Zweirichtung"], 2.0); p.linie([(605, 490), (625, 490)], L, .5); p.text(622, 493, "Netz", 1.9, "r"); S.ger(500, 425, 540, 445, ["Smart Meter", "Energiefluss"], 1.9); p.linie([(465, 455), (482, 455), (482, 435), (500, 435)], L, .25, lt="D"); p.linie([(520, 475), (520, 445)], L, .25, lt="D")
    p.linie([(150, 475), (150, 440), (330, 440), (330, 400), (385, 400)], L, .35, (0, 130, 60)) if False else None; p.text(30, 440, "Potentialausgleich Modulgestell 1 x 16 mm² Cu über Trasse E-ST zur HES", 2.0, "l", farbe=(0, 130, 60))
    t = [["Nachweis", "Rechnung", "Ergebnis"], ["Generatorleistung", f"{PV['n']} x {PV['pm']} W", f"{z_(PV['kwp'])} kWp"], ["Modulfläche", f"26 x {z_(PV['b'], 3)} x {z_(PV['h'], 3)} m", f"{z_(PV['a'], 1)} m²"], ["Leerlaufspannung −10 °C", f"13 x {z_(PV['voc'], 1)} V x (1 + 0,0024 x 35)", f"{z_(PV['voc10'], 0)} V < 1000 V"], ["MPP-Spannung +70 °C", f"13 x {z_(PV['vmp'], 1)} V x (1 − 0,0029 x 45)", f"{z_(PV['vmp70'], 0)} V > 80 V"], ["Strangstrom", f"Isc {z_(PV['isc'])} A x 1,25", f"{z_(PV['isc']*1.25, 1)} A (Eingang nach Datenblatt prüfen)"], ["Dimensionierung DC/AC", f"{z_(PV['kwp'])} / 10,0", z_(PV["kwp"]/10)], ["Jahresertrag (Annahme)", "850 kWh/(kWp·a)", f"{z_(850*PV['kwp'], 0)} kWh/a"]]
    p.tabelle(28, 365, [50, 80, 62], t, 1.9, "Auslegung")
    t = [["Thema", "Festlegung"], ["Unterkonstruktion", "ballastierte Ost/West-Aufständerung auf Gründach, durchdringungsfrei; Ballast und Windsog nach Herstellerstatik; Dachreserve siehe Tragwerk"], ["Leitungsführung", "DC in Metallkanal am Dach, Schwanenhals, Trasse E-ST im Schacht S1 getrennt von FOL-1; Kennzeichnung DC"], ["Blitz-/Überspannungsschutz", "SPD DC und AC; kein äußerer Blitzschutz gefordert (GK 1), Entscheidung Bauherrschaft/Versicherer"], ["Brandschutz", "Batterie im HAR auf nichtbrennbarem Untergrund, Abstände nach Hersteller, Feuerwehr-Kennzeichnung am HAK"], ["Netzanschluss", "Anmeldung nach VDE-AR-N 4105, MaStR-Eintrag, Steuerbarkeit nach Vorgabe Netzbetreiber"]]; p.tabelle(240, 365, [44, 160], t, 1.9, "Ausführung")
    return fertig(b, ["Modulbelegung siehe Dachaufsicht A-105.", "Datenblattwerte vor Bestellung am Original prüfen; Stringauslegung mit Herstellerwerkzeug bestätigen."], [("F", rot, "DC +"), ("F", bl, "DC −"), ("L", L, "AC-Leitung"), ("F", (0, 130, 60), "Potentialausgleich")])
def alle(): return [x() for x in (h201, h301, h401, k301, t201, s201, l201, e201, e301)]
if __name__ == "__main__":
    for r in alle(): print(r["nr"], r["koll"], r["ausser"], r["ntext"], r["warn"][:8])

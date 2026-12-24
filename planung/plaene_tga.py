"""TGA-Grundrisse je Gewerk 1:50."""
from .grundriss import *
from .netz import *
from .armaturen import ARM, ART
from .hydraulik import TS, KR, KK, PU, TAU, HL
from .trinkwasser import TT, ZIRK
from .abwasser import TA, HEB
from .lueftung import LT, LN, LS, UEB, spalt
from .elektro import SK, DP, PVM, PV
from .ausstattung import achsbezug, lage
from .netz import BA1
from .koordination import rinnen_boxen
X = 432
GN = {"H": "Heizung", "T": "Trinkwasser", "A": "Entwässerung", "L": "Lüftung", "E": "Elektro/MSR", "K": "Kälte"}
def im_geschoss(z, g): return (z <= -.16+1e-6 and z > -3.6) if g == "KG" else (z >= -.17 and z < 2.79)
def hoehe(z, g): return z_(z-OKFF[g], 3 if abs(round((z-OKFF[g])*1000) % 10) else 2)
def fluss(l): return l.pts[::-1] if l.sys in ("ABL", "AUL") else l.pts      # Punkte in Fließrichtung
def ausschnitt(b, f, r, y=172, M=20, x=None):
    """Vergrößerter Ausschnitt r = (x0, y0, x1, y1) rechts unter den Tabellen"""
    fa = b.feld(x or X, y, (r[2]-r[0])*1000/M, (r[3]-r[1])*1000/M, M, r[0], r[1], f"Ausschnitt Technik 1:{M}"); f.aus = r; f.rechteck(*r, "T-DB", .25, lt="D"); f.notiz([(r[2], r[3])], f"Armaturen und Steighöhen: Ausschnitt 1:{M}", 1.8, (200, 0, 160), prio=2); return fa
def clip(l, g):
    """2D-Läufe und Steigpunkte einer Leitung im Geschoss"""
    H, V = [], []
    q_ = fluss(l)
    for a, b in zip(q_, q_[1:]):
        d = math.dist(a[:2], b[:2])
        if d > .02:
            if im_geschoss((a[2]+b[2])/2, g): H.append((a, b))
        elif abs(a[2]-b[2]) > .05:
            lo, hi = min(a[2], b[2]), max(a[2], b[2])
            if (lo < -.2 if g == "KG" else hi > 0.0): V.append((a[0], a[1], lo, hi, b[2] > a[2]))
    return H, V
def leitung(f, l, g, grau=False, label=True, fett=False):
    L = "A-GRAU-F" if grau else "L-"+l.sys; H, V = clip(l, g); farbe = LY[L][0]; breit = l.da >= .074
    # zusammenhängende Läufe
    lauf = []
    for a, b in H:
        if lauf and lauf[-1][-1] == a: lauf[-1].append(b)
        else: lauf.append([a, b])
    for p in lauf:
        q = [x[:2] for x in p]; q = [q[0]]+[c for k, c in zip(q, q[1:]) if k != c]
        if breit:
            u = LineString(q).buffer(l.da/2, cap_style=2, join_style=2)
            if not grau: f.fuell(u, tuple(1-(1-c/255)*.18 for c in farbe))
            f.umriss(u, L, .25 if not grau else .13, lt=""); f.linie(q, L, .13, lt="S")
        else: f.linie(q, L, .13 if grau else None)
        if l.iso and l.iso > .012 and not grau and not breit: f.umriss(LineString(q).buffer(l.r, cap_style=2, join_style=2), L, .09, tuple(int(c*.5+255*.5) for c in farbe), "")
    for x, y, lo, hi, auf in V:
        r = max(l.da/2, .035); f.kreis(x, y, r, L, .25, lt="", fill=None if grau or breit else (255, 255, 255)); 
        if not grau: f.linie([(x-r*.7, y-r*.7), (x+r*.7, y+r*.7)], L, .18, lt="")
    if grau: return
    # Fließrichtung
    if H:
        a, b = max(H, key=lambda s: math.dist(s[0][:2], s[1][:2])); d = math.dist(a[:2], b[:2])
        if d > .35:
            u = ((b[0]-a[0])/d, (b[1]-a[1])/d); m = (a[0]+(b[0]-a[0])*.62, a[1]+(b[1]-a[1])*.62); k = f.m(1.6); w = f.m(.8)
            if l.sys != "ENT": f.fuell(Polygon([(m[0]+u[0]*k, m[1]+u[1]*k), (m[0]-u[1]*w, m[1]+u[0]*w), (m[0]+u[1]*w, m[1]-u[0]*w)]), farbe, L)
    if label:
        par = sorted([(a[:2], b[:2]) for a, b in H], key=lambda s: -math.dist(*s)); t = f"{l.id}  {DIM[l.dim][2]}"; extra = ""
        if H:
            a, b = max(H, key=lambda s: math.dist(s[0][:2], s[1][:2])); extra = f"  RA +{hoehe(a[2], g)}" if abs(a[2]-b[2]) < .004 else f"  RA +{hoehe(a[2], g)}→+{hoehe(b[2], g)}"
            if hoehe(a[2], g).startswith("-"): extra = extra.replace("+-", "−")
            if math.dist(a[:2], b[:2]) > .25: extra += f"  [{lage(x=a[0])}]" if abs(a[0]-b[0]) < .006 else f"  [{lage(y=a[1])}]" if abs(a[1]-b[1]) < .006 else ""
            if l.gw == "A" and l.sys == "SW" and abs(a[2]-b[2]) > .001: extra += f"  J {z_(abs(a[2]-b[2])/math.dist(a[:2], b[:2])*100, 1)} %"
        an = [((a[0]+b[0])/2, (a[1]+b[1])/2) for a, b in H] or [(V[0][0], V[0][1])] if (H or V) else None
        if an: f.notiz(an, t+extra, 1.7, farbe, parallel=[p for p in par if math.dist(*p) > .5], prio=4)
        for x, y, lo, hi, auf in V:
            z = ("↑" if auf else "↓") if False else ""
            hz = f"{'steigt' if auf else 'fällt'} +{hoehe(lo, g)} … +{hoehe(hi, g)}".replace("+-", "−"); f.notiz([(x, y)], f"{l.id} {hz} [{lage(x, y)}]", 1.5, farbe, prio=6)
def geraete(f, g, gws, text=True, wart=True):
    for G in GERAETE:
        if G.gw not in gws or (G.box[2] < -.2) != (g == "KG"): continue
        b = G.box
        if G.rund: f.kreis((b[0]+b[3])/2, (b[1]+b[4])/2, (b[3]-b[0])/2, "T-GERAET")
        else: f.rechteck(b[0], b[1], b[3], b[4], "T-GERAET")
        if wart and G.wart: f.rechteck(*G.wart[:2], *G.wart[3:5], "T-WARTUNG")
        if text: f.notiz([((b[0]+b[3])/2, (b[1]+b[4])/2)], [f"{G.pos}  {G.name}"], 1.8, prio=3, rahmen=True)
def armaturen(f, g, gw):
    for a in ARM:
        if a["gw"] != gw or not im_geschoss(a["p"][2], g): continue
        x, y = a["p"][:2]; r = f.m(1.1); c = LY["L-"+LTG[a["l"]].sys][0]
        if a["art"] in ("KH", "KW", "ABS", "TMV"): f.fuell(Polygon([(x-r, y-r*.6), (x-r, y+r*.6), (x, y)]), c); f.fuell(Polygon([(x+r, y-r*.6), (x+r, y+r*.6), (x, y)]), c)
        elif a["art"] == "RV": f.linie([(x-r, y-r*.6), (x+r, y), (x-r, y+r*.6)], "T-GERAET", .25, c, zu=True)
        else: f.kreis(x, y, r*.8, "T-GERAET", .25, c, fill=(255, 255, 255))
        f.notiz([(x, y)], a["pos"], 1.6, c, prio=5)
def tab_leitung(b, x, y, ls, g, werte):
    t = [["Nr.", "System", "Dimension", "Dämm. mm", f"RA Anf./Ende über OKFF {g}", "L m", werte, "von → nach"]]
    for l in ls:
        zs = [p[2] for p in fluss(l)]; t.append([l.id, SYS[l.sys][1].replace("Trinkwasser ", ""), DIM[l.dim][2], f"{l.iso*1000:.0f}" if l.iso else "–", f"{hoehe(zs[0], g)} / {hoehe(zs[-1], g)}", z_(l.L, 1), WERT.get(l.id, "–"), f"{l.von} → {l.nach}"])
    return b.p.tabelle(x, y, [13, 35, 22, 13, 32, 11, 27, 47], t, 1.7, f"Leitungstabelle ({g})")
WERT = {}
for i, t in TS.items(): WERT[i] = f"{z_(t['v']*3600, 0)} l/h; {z_(t['w'])} m/s"
for i, t in TT.items(): WERT[i] = f"{z_(t['v'])} l/s; {z_(t['w'])} m/s"
WERT["Z-C1"] = f"{z_(ZIRK['V']*1000, 0)} l/h; {z_(ZIRK['w'])} m/s"
for i, t in TA.items(): WERT[i] = f"{z_(t['q'])} l/s; DU {z_(t['du'], 1)}"
WERT["D1"] = f"{z_(HEB['Q'], 1)} m³/h; {z_(HEB['w'])} m/s"
for i, t in LT.items(): WERT[i] = f"{z_(t['v'], 0)} m³/h; {z_(t['w'])} m/s"
def tab_arm(b, x, y, gw, g):
    t = [["Pos.", "Armatur", "DN/Typ", "Leitung", f"Höhe ü. OKFF {g}", "Bemerkung"]]+[[a["pos"], a["name"], a["dn"], a["l"], hoehe(a["p"][2], g), a["bem"]] for a in ARM if a["gw"] == gw and im_geschoss(a["p"][2], g)]
    return b.p.tabelle(x, y, [12, 50, 22, 17, 25, 74], t, 1.7, "Armaturen") if len(t) > 1 else y
ALLG_T = ["Höhen: RA = Rohrachse in m über OKFF des dargestellten Geschosses (OKFF EG ±0,00; OKFF KG −2,975). UK Rohdecke KG = +2,595 über OKFF KG.", "Lagemaße der Rohrachsen zu den Gebäudeachsen (Rohbau): [B+1,23] = 1,23 m nördlich Achse B, [4−0,35] = 0,35 m westlich Achse 4; alle Knickpunkte in listen/Trassenpunkte.xlsx.", "Steigpunkte: Kreis mit Schrägstrich, Angabe Unter-/Oberkante des Steigabschnitts.", "Durchbrüche siehe D-101 bis D-103, Koordination X-101 bis X-103, Befestigung M-101/M-102."]
def basis(nr, titel, g, gw, fmt="A1"):
    b = Blatt(nr, titel, fmt, "1:50/1:20" if nr in ("H-101", "T-101", "S-101", "L-101", "D-103") else "1:50", GN[gw]); f = b.feld(24, 175, 400, 330, 50, -2.6, -2.6); grund(f, g, "tga"); stempel(f, g, kurz=True); achsen(f, g, 1.6); f.kette([a[1] for a in ACHSEN_X], "x", D+1.25); f.kette([a[1] for a in ACHSEN_Y], "y", -1.25); return b, f
def ende(b, hin, leg):
    y = b.kopf(ALLG_T+hin); b.legende(y+2, leg); b.nord(b.w-28, b.h-38); b.leiste(b.w-185, b.h-26, 50); return b.speichern()
def lg(*k): return [("L", "L-"+x, SYS[x][1]) for x in k]

def zoom(b, f, g, inhalt, r, y=172, M=20):
    if g == "KG":
        with ausschnitt(b, f, r, y, M) as fa: grund(fa, g, "tga"); inhalt(fa)
    inhalt(f)
def heizung(g):
    b, f = basis("H-101" if g == "KG" else "H-102", f"Heizung Leitungsführung {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "H"); ls = [l for l in LEITUNGEN if l.gw == "H" and any(clip(l, g))]
    def inhalt(q):
        geraete(q, g, ("H",))
        if g == "KG": geraete(q, g, ("T", "A", "L"), text=False, wart=False)
        for l in ls: leitung(q, l, g)
        armaturen(q, g, "H")
    zoom(b, f, g, inhalt, (6.75, 6.45, 13.05, 10.0), 166)
    if g == "KG": w = WPA; f.rechteck(w["x0"], w["y0"], w["x0"]+w["b"], w["y0"]+w["t"], "T-GERAET"); f.notiz([(w["x0"]+.6, w["y0"]+.3)], ["H01  Wärmepumpe Außeneinheit", "VWL 35/8.1 A, UK +0,25 über GOK"], 1.8, rahmen=True, prio=3)
    ex = {}
    for r in raeume(g):
        k = [q for q in KR if q["r"].nr == r.nr]
        ex[r.nr] = f"{z_(max(HL[r.nr]['phi'], 0), 0)}"
    y = tab_leitung(b, X, b.h-45, ls, g, "V; w"); y = tab_arm(b, X, y-5, "H", g)
    t = [["Raum", "θi °C", "ΦHL W", "ΦHL W/m²", "Heizkreise", "Zusatzheizung"]]+[[f"{r.nr} {r.name}", str(r.ti or "–"), z_(max(HL[r.nr]["phi"], 0), 0), z_(max(HL[r.nr]["phi"], 0)/r.nrf, 0), ", ".join(q["id"] for q in KR if q["r"].nr == r.nr) or "–", "HHK elektr. 600 W" if r.nr in ("E07", "K04") else "–"] for r in raeume(g)]
    b.p.tabelle(26, 165, [44, 14, 18, 20, 40, 34], t, 1.7, "Raumweise Heizlast DIN EN 12831-1")
    return ende(b, ["Heizung: Edelstahl-Pressrohr Viega Sanpress Inox; Heizkreise siehe FBH-Pläne H-111/H-112.", "Dämmung im Kühlfall diffusionsdicht (geschlossenzellig, µ ≥ 7000), auch Halterungen mit Kältebrückeneinlage.", "HK1 EG Vorlauf 32 °C / Rücklauf 26 °C, HK2 KG 32/26 °C bei −9,3 °C."], lg("HV", "HR")+[("L", "T-GERAET", "Gerät"), ("L", "T-WARTUNG", "Wartungsfläche")])
def fbh(g):
    b, f = basis("H-111" if g == "KG" else "H-112", f"Verlegeplan Fußbodenheizung{'/-kühlung' if g == 'EG' else ''} {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "H"); geraete(f, g, ("H",), wart=False) if g == "EG" else None
    if g == "KG": G = GER["HKV-KG"]; f.rechteck(G.box[0], G.box[1], G.box[3], G.box[4], "T-GERAET"); f.notiz([(G.box[0]+.4, G.box[1]+.1)], "H09  Heizkreisverteiler KG 6-fach", 1.8, rahmen=True, prio=3)
    ks = [k for k in KR if k["g"] == g]
    for k in ks:
        p = k["geo"]; n = laenge_teil(p); f.linie(n[0], "L-HV", .25, lt=""); f.linie(n[1], "L-HR", .25, lt=""); z = k["zone"]; f.rechteck(z[0]-.08, z[1]-.08, z[2]+.08, z[3]+.08, "A-GRAU", .18, (0, 140, 60), "D")
        f.notiz([((z[0]+z[2])/2, (z[1]+z[3])/2)], [f"{k['id']}  VA {k['T']*1000:.0f} mm", f"L = {z_(k['L'], 0)} m  {z_(k['lmin'])} l/min"], 2.0, (0, 0, 0), rahmen=True, prio=1, linie=False)
    if g == "EG":
        for i in AUSLASS: q = auslass(i); f.fuell(box(*q), (1, .93, .75)); f.rechteck(*q, "L-ZUL", .35, lt=""); f.notiz([((q[0]+q[2])/2, (q[1]+q[3])/2)], f"{i} Bodenauslass 35/13", 1.7, LY["L-ZUL"][0], prio=2)
    for o in oeff(g):
        if o.art in ("IT", "DG") and any(LineString(k["geo"]).intersects(box(*o.rect)) for k in ks):
            r = o.rect; h = o.w.richtung == "x"; m = (r[1]+r[3])/2 if h else (r[0]+r[2])/2; f.linie([(r[0], m), (r[2], m)] if h else [(m, r[1]), (m, r[3])], "T-DB", .5)
    t = [["Kreis", "Raum", "VA mm", "A m²", "L ges. m", "Zul. m", "q W/m²", "θF,m °C", "θF,max °C", "σ K", "m kg/h", "l/min", "Δp Rohr mbar", "Δp Regulierv. mbar", "kv einst."]]
    for k in ks: t.append([k["id"], f"{k['r'].nr} {k['r'].name}", f"{k['T']*1000:.0f}", z_(k["a"], 1), z_(k["L"], 1), z_(k["Lz"], 1), z_(k["qeff"], 0), z_(k["tfm"], 1), z_(k["tfmax"], 1), z_(k["sig"], 1), z_(k["m"], 0), z_(k["lmin"]), z_(k["dpk"]/100, 0), z_(k["dpdros"]/100, 0), z_(k["kv"])])
    y = b.p.tabelle(X, b.h-45, [11, 32, 10, 11, 13, 11, 12, 12, 13, 9, 12, 12, 15, 15, 13], t, 1.7, "Heizkreise: Auslegung DIN EN 1264 und Einstellwerte (hydraulischer Abgleich)")
    if g == "EG":
        t = [["Kreis", "Raum", "q Kühlen W/m²", "Φ W", "σ K", "θF °C"]]+[[c["k"]["id"], c["k"]["r"].nr, z_(c["q"], 1), z_(c["phi"], 0), z_(c["sig"], 1), z_(c["tf"], 1)] for c in KK]; y = b.p.tabelle(X, y-6, [14, 14, 28, 16, 14, 16], t, 1.7, "Kühlbetrieb Vorlauf 18 °C, Raum 26 °C")
    t = [["Schicht (von oben)", "Dicke mm"], ["Bodenbelag (Rλ,B ≤ 0,10 m²K/W Parkett, 0,01 Fliese)", "10 … 14"], ["Zementestrich CT-F4 mit Heizrohr 16x2 PE-Xa, Rohrüberdeckung ≥ 45 mm", "66 … 70"], ["Klettsystemplatte EPS DES 035 sm", "30"]]+([["EPS DEO 035 dm (Ausgleich bündig)", "50"], ["Rohdecke", "220"]] if g == "EG" else [["EPS DEO 035 dm, 2 x 60, Installationsebene DN 50/DN 70, hohlraumfrei verfüllt", "120"], ["Abdichtung G200 S4 Al auf Bodenplatte", "4 / 250"], ["K02, K07 ohne Heizkreise: DEO 035 dh 150 statt DEO 120 + DES 30", "150"]]); b.p.tabelle(26, 165, [120, 26], t, 1.8, f"Bodenaufbau {AUFBAU[g]*1000:.0f} mm")
    t = [["Schritt", "Funktionsheizen Zementestrich (DIN EN 1264-4) – Beginn frühestens 21 Tage nach Einbau"], ["1", "Vorlauf 25 °C über 3 Tage halten"], ["2", "Auslegungsvorlauf 32 °C über 4 Tage halten, ohne Nachtabsenkung"], ["3", "Estrichfeuchte vor Belag mit CM-Messung nachweisen (Fliese/Parkett je Belagshersteller)"], ["4", "Protokoll P-04 führen"]]; b.p.tabelle(185, 165, [14, 130], t, 1.8, "Funktionsheizen")
    return ende(b, ["Rohr PE-Xa 16x2 sauerstoffdicht, Uponor Klett; Verlegung schneckenförmig, Mindestbiegeradius 5 da.", "Zuleitungen im Flur gelten als Heizfläche; keine ungekürzten Rohrverbindungen im Estrich.", "Bewegungsfugen (magenta) in Türdurchgängen, Rohre dort mit 30 cm Schutzrohr.", "Druckprobe mit Wasser 6 bar, Protokoll P-02, Druck beim Estricheinbau halten."]+(["Bodenauslasskästen Z1, Z2, Z3, Z4, Z7 (350 x 130 mm, Lage L-102) vor den Heizrohren ausrichten und auf der Rohdecke fixieren; Heizrohr mindestens 5 cm, Randdämmstreifen umlaufend 10 mm."] if g == "EG" else []), [("L", "L-HV", "Vorlauf"), ("L", "L-HR", "Rücklauf (durchgezogen dargestellt)"), ("L", "T-DB", "Bewegungsfuge mit Schutzrohr"), ("S", "- -", "Kreisgrenze (grün gestrichelt)")])
def laenge_teil(p):
    L = sum(math.dist(a, b) for a, b in zip(p, p[1:]))/2; s = 0
    for i, (a, b) in enumerate(zip(p, p[1:])):
        d = math.dist(a, b)
        if s+d >= L: t = (L-s)/d; m = (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t); return list(p[:i+1])+[m], [m]+list(p[i+1:])
        s += d
def kaelte(g):
    b, f = basis("K-101" if g == "KG" else "K-102", f"Kühlung {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "K"); akt = ("H-WPV", "H-WPVa", "H-WPR", "H-WPRa", "H-PUV", "H-PUR", "H-VBV", "H-VBR", "H1V", "H1R")
    for l in LEITUNGEN:
        if l.gw == "H" and l.id not in akt: leitung(f, l, g, grau=True)
    for l in LEITUNGEN:
        if l.id in akt: leitung(f, l, g)
    for G in GERAETE:
        if G.id in ("PUF", "VB", "PG1", "MEH", "HKV-EG") and (G.box[2] < -.2) == (g == "KG"):
            c = G.box; f.rechteck(c[0], c[1], c[3], c[4], "T-GERAET"); f.notiz([((c[0]+c[3])/2, (c[1]+c[4])/2)], f"{G.pos}  {G.name}", 1.8, rahmen=True, prio=3)
    if g == "EG":
        for c in KK:
            k = c["k"]; z = k["zone"]; f.fuell(box(z[0], z[1], z[2], z[3]), (.88, .94, 1.0)); f.rechteck(z[0], z[1], z[2], z[3], "L-HR", .25, lt=""); f.notiz([((z[0]+z[2])/2, (z[1]+z[3])/2)], [f"{k['id']} aktiv", f"{z_(c['q'], 1)} W/m²  {z_(c['phi'], 0)} W", f"θF {z_(c['tf'], 1)} °C"], 1.9, (0, 60, 200), prio=1, linie=False)
        for k in KR:
            if k["g"] == "EG" and k["r"].nr in ("E07", "E06", "E04"): z = k["zone"]; f.linie([(z[0], z[1]), (z[2], z[3])], "A-GRAU-F"); f.linie([(z[0], z[3]), (z[2], z[1])], "A-GRAU-F"); f.notiz([((z[0]+z[2])/2, (z[1]+z[3])/2)], f"{k['id']} im Kühlbetrieb geschlossen", 1.8, linie=False, prio=1)
        for n, x, y_, r in (("M06", 7.64, 4.2, "E01"), ("M07", 11.33, 4.5, "E08")): f.kreis(x, y_, .09, "T-DB"); f.notiz([(x, y_)], [f"{n} Raumtemperatur/-feuchte", "+1,50 über OKFF"], 1.8, (200, 0, 160))
        G = GER["HKV-EG"].box; f.kreis(G[3]-.08, G[1]+.06, .06, "T-DB"); f.notiz([(G[3]-.08, G[1]+.06)], ["M08 Taupunktwächter", "auf Vorlaufbalken"], 1.8, (200, 0, 160))
    ls = [l for l in LEITUNGEN if l.id in akt and any(clip(l, g))]; y = tab_leitung(b, X, b.h-45, ls, g, "V; w")
    from .hydraulik import KB, KL, KUEHL_P, WP
    t = [["Raum", "Kühllast W", "Flächenkühlung W", "Deckung %", "θi,max Auslegungstag °C"]]+[[f"{n} {KL[n]['r'].name}", z_(KL[n]["phi"], 0), z_(sum(c["phi"] for c in KK if c["k"]["r"].nr == n), 0), z_(100*sum(c["phi"] for c in KK if c["k"]["r"].nr == n)/KL[n]["phi"], 0), z_(KB[n]["tmax"], 1)] for n in KL]+[["Summe", "", z_(KUEHL_P, 0), "", f"WP A35/W18: {z_(WP['k35'], 2)} kW"]]; y = b.p.tabelle(X, y-6, [40, 24, 32, 22, 44], t, 1.8, "Stützkühlung (Näherungsverfahren, gekennzeichnet)")
    t = [["Taupunktregelung", "Wert"], ["Raumluft 26 °C / 50 %", f"θτ = {z_(TAU(26, .5), 1)} °C"], ["Raumluft 26 °C / 60 %", f"θτ = {z_(TAU(26, .6), 1)} °C"], ["Sollwert Vorlauf", "max(18 °C; θτ,max + 2 K)"], ["Abschaltung Kühlen", "θτ,max > 19 °C oder M08 ausgelöst"], ["Umschaltung", "Kühlen bei Tagesmittel außen > 22 °C und Raum > 24,5 °C; Sperrzeit 24 h nach Heizen (R2, H-401)"]]; b.p.tabelle(X, y-6, [60, 102], t, 1.8, "Taupunktüberwachung")
    return ende(b, ["Aktive Teile des Heizungsnetzes im Kühlbetrieb; grau = im Kühlbetrieb außer Betrieb (HK2 KG gesperrt).", "Alle kaltgehenden Leitungen, Armaturen, Puffer und Verteiler lückenlos diffusionsdicht dämmen und verkleben.", "Die Flächenkühlung ist Stützkühlung und deckt die Kühllast nicht vollständig."], [("L", "L-HV", "Kaltwasser Vorlauf 18 °C"), ("L", "L-HR", "Kaltwasser Rücklauf ca. 21 °C"), ("L", "A-GRAU-F", "im Kühlbetrieb inaktiv"), ("F", (.88, .94, 1.0), "aktive Kühlfläche"), ("L", "T-DB", "Fühler / Wächter")])
def objekte(f, g, feld):
    for s in SAN:
        if RAUM[s["raum"]].g == g and s[feld] and s["art"] != "HHK": a, b_, c, d = s["r"]; f.notiz([((a+c)/2, (b_+d)/2)], s["id"], 1.7, fett=True, prio=3, linie=False)
def tab_san(b, x, y, g):
    t = [["Objekt", "Bezeichnung", "OK ü. OKFF", "PWC", "PWH", "SW", "Montage"]]+[[s["id"], s["name"], z_(s["ok"]), *(", ".join(q for q in [s[k]]+[m for m in s.get("mehr", ()) if m[0] == b_] if q) or "–" for k, b_ in (("kw", "C"), ("ww", "W"), ("sw", "S"))), s["el"]] for s in SAN if RAUM[s["raum"]].g == g]; return b.p.tabelle(x, y, [14, 62, 17, 12, 12, 12, 71], t, 1.7, "Sanitärobjekte")
def trinkwasser(g):
    b, f = basis("T-101" if g == "KG" else "T-102", f"Trinkwasser {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "T"); ls = [l for l in LEITUNGEN if l.gw == "T" and any(clip(l, g))]; 
    def inhalt(q):
        geraete(q, g, ("T",)); objekte(q, g, "kw")
        if g == "KG": geraete(q, g, ("H", "A", "L"), text=False, wart=False)
        for l in ls: leitung(q, l, g)
        armaturen(q, g, "T")
    zoom(b, f, g, inhalt, (8.2, 6.45, 14.6, 9.95), 178); y = tab_leitung(b, X, b.h-45, ls, g, "VS; w"); y = tab_arm(b, *((28, b.h-17) if g == "KG" else (X, y-5)), "T", g); tab_san(b, 26, 165, g)
    return ende(b, ["Mehrschichtverbundrohr Viega Raxofix; Dämmung PWC 13 mm (≥ 9 mm), PWH/PWH-C 100 % nach GModG Anlage (λ 0,035).", "Stagnation: In K04 wird das WC durchgeschleift, die Dusche liegt am Ende von C12/W12 und muss regelmäßig genutzt werden; im EG liegt das WC E06 am Ende von C18; Spülung der Außenzapfstelle mindestens alle 7 Tage oder Absperrung/Entleerung.", "PWC möglichst nicht über PWH anordnen (Ausnahme Küchenvorwand C6 über W5, beide gedämmt); parallele Führung mit ≥ 50 mm Abstand Rohr-Rohr, getrennt gedämmt.", "PWH an der Entnahme ≥ 50 °C bei Speicher 55 °C, Regelung 50 bis 55 °C, Aufheizung "+SOLL["aufheiz"]+"."], lg("PWC", "PWH", "PWH-C")+[("L", "T-GERAET", "Gerät"), ("L", "T-WARTUNG", "Wartungsfläche"), ("S", "x", "Kugelhahn (Doppelkeil)")])
def entwaesserung(g):
    b, f = basis("S-101" if g == "KG" else "S-102", f"Entwässerung {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "A"); ls = [l for l in LEITUNGEN if l.gw == "A" and any(clip(l, g))]; 
    def inhalt(q):
        geraete(q, g, ("A",)); objekte(q, g, "sw")
        for l in ls: leitung(q, l, g)
        armaturen(q, g, "A")
        if g == "KG": q.kreis(*BA1, .075, "L-SW", lt=""); q.notiz([BA1], ["BA1 Bodenablauf DN 50", "mit Geruchsverschluss, OK −2,975"], 1.8, LY["L-SW"][0])
    zoom(b, f, g, inhalt, (8.8, 4.6, 15.3, 8.9), 178)
    if g == "KG":
        from .abwasser import ERDLTG
        for n, sy, p, dm in ERDLTG[:3]:
            q = [c for c in p if c[1] < 11.6][:2]; e = (q[0][0], 11.2); f.linie([q[0][:2], e], "L-"+sy, lt=""); f.notiz([(q[0][0], 10.9)], f"{n} {dm}", 1.8, LY["L-"+sy][0])
    y = tab_leitung(b, X, b.h-45, ls, g, "Q; ΣDU"); y = tab_arm(b, X, y-5, "A", g); y = tab_san(b, 26, 165, g)
    if g == "KG":
        t = [["Hebeanlage A01 – Jung Pumpen compli 300 E", "Wert"], ["Schmutzwasserzufluss Qww (K = 0,5)", f"{z_(HEB['q'])} l/s"], ["Geodätische Förderhöhe bis Schleife", f"{z_(HEB['hg'])} m"], ["Rohr- und Einzelverluste", f"{z_(HEB['hv'])} m"], ["Betriebspunkt", f"{z_(HEB['Q'], 1)} m³/h bei {z_(HEB['H'])} m"], ["Geschwindigkeit DN 80", f"{z_(HEB['w'])} m/s (0,7 … 2,3)"], ["Sohle Rückstauschleife", f"{kote(HEB['sohle'])} > RSE {kote(RSE)}"], ["Druckleitungsinhalt", f"{z_(HEB['inh'], 0)} l > Nutzvolumen ca. 30 l: Austausch je Pumpgang nicht erreicht, Nachlauf einstellen"]]; b.p.tabelle(240, 165, [88, 60], t, 1.8)
    return ende(b, ["Liegende Leitungen: Mindestgefälle 1,0 %; h/d ≤ 0,5 gilt nur für belüftete Sammel- und Grundleitungen, unbelüftete Anschlussleitungen nach B-08.", "Rückstauebene = OK Straße −0,65. Alle Ablaufstellen im KG entwässern über Hebeanlage DIN EN 12050-1.", "Schalldämmendes Rohr Wavin SiTech+; Körperschallentkopplung aller Schellen; Reinigungsöffnungen frei zugänglich.", "Fettfreie Nutzung der Küchenleitung; Umlenkungen im Fallbereich mit 2 x 45°.", "Kondensat- und Abblaseleitungen N1 bis N3 (DN 32/40) mit freiem Auslauf auf BA1; Stutzenbelegung der Hebeanlage und Grube siehe Detail A-408."], lg("SW", "SWD", "ENT", "KON")+[("L", "T-GERAET", "Gerät"), ("L", "T-WARTUNG", "Wartungsfläche")])
def lueftung(g):
    b, f = basis("L-101" if g == "KG" else "L-102", f"Lüftung {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "L"); ls = [l for l in LEITUNGEN if l.gw == "L" and any(clip(l, g))]; 
    def inhalt(q):
        geraete(q, g, ("L",))
        for l in ls: leitung(q, l, g)
    zoom(b, f, g, inhalt, (5.9, 4.7, 12.7, 9.95), 172)
    for l in LEITUNGEN:
        if l.dim != "CT90": continue
        e = l.pts[-1]; q = l.v; c = LY["L-"+l.sys][0]; ziel = l.nach if l.sys == "ZUL" else l.von
        if RAUM[ziel].g != g: continue
        t = next(k for k in LN[l.sys]["k"] if k["id"] == l.id); (f.rechteck(*auslass(l.id), "L-ZUL", .35, lt="") if l.id in AUSLASS else f.kreis(e[0], e[1], .10, "L-"+l.sys, .35)); art = "Bodenauslass" if (l.sys == "ZUL" and g == "EG") else ("Tellerventil Zuluft" if l.sys == "ZUL" else "Tellerventil Abluft"); f.notiz([(e[0], e[1])], [f"{'ZU' if l.sys == 'ZUL' else 'AB'} {ziel}: {q:.0f} m³/h", f"{art}, Δp {z_(t['dpaus'], 0)} Pa"]+(list(achsbezug(e[0], e[1])) if art == "Bodenauslass" else []), 1.8, c, prio=3, fett=False)
    if g == "EG":
        for r, q, t in UEB:
            if RAUM[r].g != g: continue
    for r, q, t in UEB:
        if RAUM[r].g != g or t[:1] != "T": continue
        o = OEF[t]; c = box(*o.rect).centroid; h = o.w.richtung == "x"; rc = RAUM[r].poly.centroid; auf = r in ("E01", "E08", "E09", "E10", "K05", "K08"); d = ((0, 1) if h else (1, 0)); s = (1 if (rc.y > c.y if h else rc.x > c.x) else -1)*(-1 if auf else 1); a = (c.x-d[0]*s*.25, c.y-d[1]*s*.25); e = (c.x+d[0]*s*.25, c.y+d[1]*s*.25); f.linie([a, e], "T-DB", .35); k = .07; f.linie([(e[0]-d[0]*s*k-d[1]*k, e[1]-d[1]*s*k-d[0]*k), e, (e[0]-d[0]*s*k+d[1]*k, e[1]-d[1]*s*k+d[0]*k)], "T-DB", .35); f.notiz([(c.x, c.y)], f"ÜS {q} m³/h, Spalt {spalt(q):.0f} mm", 1.6, (200, 0, 160))
    y = tab_leitung(b, X, b.h-45, ls+[l for l in LEITUNGEN if g == "EG" and l.sys == "ZUL" and l not in ls and l.nach in RAUM and RAUM[l.nach].g == "EG"], g, "q; w")
    t = [["Raum", "ZUL m³/h", "ABL m³/h", "n 1/h", "Schall Lp dB(A)"]]
    for r in raeume(g): t.append([f"{r.nr} {r.name}", z_(r.zul, 0) if r.zul else "–", z_(r.abl, 0) if r.abl else "–", z_(max(r.zul, r.abl)/r.vol) if r.zul+r.abl else "–", (lambda v: z_(v, 0) if v >= 10 else "< 10")(max(x["lp"] for x in LS if x["raum"] == r.nr)) if any(x["raum"] == r.nr for x in LS) else "–"])
    t.append(["Summe "+g, z_(sum(r.zul for r in raeume(g)), 0), z_(sum(r.abl for r in raeume(g)), 0), "", ""]); t.append(["Summe Gebäude", z_(sum(r.zul for r in RAEUME), 0), z_(sum(r.abl for r in RAEUME), 0), "", ""]); b.p.tabelle(26, 165, [44, 22, 22, 18, 26], t, 1.8, "Luftmengen (Nennlüftung)")
    t = [["Kanal", "Raum", "q m³/h", "L m", "Δp Kanal Pa", "Δp Ventil/Drossel Pa"]]+[[k["id"], (LTG[k["id"]].nach if s == "ZUL" else LTG[k["id"]].von), z_(k["v"], 0), z_(k["L"], 1), z_(k["dp"], 1), z_(k["dpaus"], 1)] for s in ("ZUL", "ABL") for k in LN[s]["k"]]; b.p.tabelle(175, 165, [16, 16, 18, 14, 24, 34], t, 1.7, "Einregulierung")
    return ende(b, ["Rundrohr Zehnder ComfoTube Flow 90, zugfest und dicht (Klasse D) verlegt, Biegeradius ≥ 2 d; je Leitung ein Raumventil.", "Außen-/Fortluft in EPP-Rohr 43 mm (diffusionsdicht), Zu-/Abluft im beheizten Bereich ungedämmt.", "Drosselung am Verteiler, Einregulierung nach Protokoll P-06, zulässige Abweichung ±10 %.", "Türspalt ≥ angegebenem Maß (Überströmung Δp ≤ 1,5 Pa)."]+(["Bodenauslässe maßstäblich 350 x 130 mm: Z1, Z3, Z4 längs Ost-West, Z2, Z7 längs Nord-Süd; Maß bezieht sich auf die Kastenmitte. Einbau vor Dämmung und Heizrohr (Montageablauf F1)."] if g == "EG" else []), lg("ZUL", "ABL", "AUL", "FOL")+[("L", "T-DB", "Überströmung"), ("L", "T-WARTUNG", "Wartungsfläche")])
SY = {"SD": "Doppelsteckdose", "S": "Steckdose", "SF": "Steckdose IP44", "F": "Festanschluss", "D": "Datendose 2x RJ45", "L": "Leuchtenauslass Decke", "WL": "Wandleuchte", "A": "Ausschalter", "W": "Wechselschalter", "K": "Taster/Kreuzschaltung", "TH": "Raumthermostat", "RF": "Raffstoretaster", "RWM": "Rauchwarnmelder DIN 14676"}
def esym(f, a, x, y, c=(0, 60, 160)):
    r = f.m(1.5); L = "E-INST"
    if a in ("S", "SD", "SF"): f.bogen(x, y, r, 0, 180, L, .25); f.linie([(x-r, y), (x+r, y)], L); f.linie([(x, y+r), (x, y+r*1.7)], L); (f.linie([(x-r*.5, y+r*1.7), (x+r*.5, y+r*1.7)], L) if a == "SD" else None); (f.fuell(box(x-r*.4, y, x+r*.4, y+r*.4), c, L) if a == "SF" else None)
    elif a in ("A", "W", "K"): f.kreis(x, y, r*.5, L, fill=(255, 255, 255)); f.linie([(x, y), (x+r*1.3, y+r*1.3)], L); (f.linie([(x, y), (x-r*1.3, y-r*1.3)], L) if a != "A" else None); (f.linie([(x, y), (x-r*1.3, y+r*1.3)], L) if a == "K" else None)
    elif a in ("L", "WL"): f.linie([(x-r, y-r), (x+r, y+r)], L); f.linie([(x-r, y+r), (x+r, y-r)], L); (f.linie([(x-r*1.2, y), (x+r*1.2, y)], L) if a == "WL" else None)
    elif a == "RWM": f.kreis(x, y, r, L, farbe=(200, 0, 0)); f.fuell(box(x-r*.4, y-r*.4, x+r*.4, y+r*.4), (200, 0, 0), L)
    else: f.rechteck(x-r, y-r*.8, x+r, y+r*.8, L); f.text(x, y-r*.55, {"TH": "T", "RF": "R", "D": "D", "F": "F"}[a], 1.6, "m", farbe=c, pruef=False)
def elektro(g):
    b, f = basis("E-101" if g == "KG" else "E-102", f"Elektroinstallation {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "E"); geraete(f, g, ("E",))
    for raum, a, x, y, h, k in EI:
        if RAUM[raum].g == g: esym(f, a, x, y); f.notiz([(x, y)], f"{k}"+(f" +{z_(h)}" if h else ""), 1.4, (0, 60, 160), prio=5)
    if g == "KG":
        for i, c in rinnen_boxen(): f.rechteck(c[0], c[1], c[3], c[4], "T-RINNE"); 
        f.notiz([(10, 7.95)], "Kabelrinne 100/60, RA +2,205 ü. OKFF KG", 1.8); [leitung(f, LTG[i], g) for i in ("E-ST", "E-WP", "E-BUS")]; f.rechteck(14.7, 8.55, 14.95, 8.65, "E-INST", farbe=(0, 130, 60)); f.notiz([(14.82, 8.6)], "HES Haupterdungsschiene +0,50", 1.8, (0, 130, 60))
    if g == "EG": leitung(f, LTG["E-ST"], g)
    t = [["Kreis", "Verbraucher", "P kW", "~", "LS", "FI", "Leitung", "L m", "I A", "ΔU %"]]+[[s["nr"], s["bez"], z_(s["p"], 2), str(s["ph"]), s["ls"], s["rcd"], s["ltg"], str(s["l"]), z_(s["i"], 1), z_(s["du"])] for s in SK]; y = b.p.tabelle(X, b.h-45, [10, 66, 11, 7, 12, 40, 24, 9, 10, 11], t, 1.6, "Stromkreisliste")
    t = [["Symbol", "Bedeutung"]]
    fy = 158; n = 0
    for a, tx in SY.items(): x0 = 30+(n % 3)*75; y0 = fy-(n//3)*8; esym(b.p, a, x0, y0) if False else None; n += 1
    pf = b.feld(26, 100, 240, 62, 50, 0, 0)
    for n, (a, tx) in enumerate(SY.items()): x0 = .25+(n % 3)*4.0; y0 = 2.85-(n//3)*.5; esym(pf, a, x0, y0); pf.text(x0+.25, y0-.04, tx, 1.9, "l")
    return ende(b, ["Installation nach DIN VDE 0100, Installationszonen DIN 18015-3; Höhen = Mitte Gerät über OKFF.", "Bad/Duschbad: Schutzbereiche 0–2 nach DIN VDE 0100-701 einhalten, zusätzlicher Potentialausgleich prüfen.", "Stromkreis-Nr. siehe E-201; TGA-/MSR-Anschlüsse siehe E-103.", "Durchdringungen der luftdichten Ebene mit luftdichten Dosen.", "Einzelbohrungen ≤ Ø 50 mm für Installationsleitungen legt das Gewerk Elektro vor Ort fest; Trassen E-ST, E-WP und E-BUS siehe D-101/D-103."], [("L", "E-INST", "Installationsgerät"), ("L", "T-RINNE", "Kabelrinne"), ("L", "T-GERAET", "Verteiler/Gerät"), ("L", "T-WARTUNG", "Bedien-/Wartungsfläche")])
def elektro_tga():
    b, f = basis("E-103", "Elektro/MSR für TGA und Potentialausgleich Kellergeschoss", "KG", "E"); geraete(f, "KG", ("E",), wart=False); geraete(f, "KG", ("H", "T", "L", "A"), text=False, wart=False)
    for i, c in rinnen_boxen(): f.rechteck(c[0], c[1], c[3], c[4], "T-RINNE")
    z = [("F1", "WP Außeneinheit", [(15.0, 9.3), (15.0, 10.82)]), ("eBUS", "Regler – WP", [(14.8, 9.3), (14.8, 10.68)]), ("F2", "MEH", [(11.2, 7.95), (11.2, 9.39)]), ("F3", "MSR-Verteiler", [(10.4, 7.95), (10.4, 6.55)]), ("F4", "Lüftungsgerät", [(7.6, 7.95), (7.6, 9.75), (7.0, 9.75)]), ("F5", "Hebeanlage", [(12.06, 7.95), (12.24, 7.95), (12.24, 7.6)]), ("F6", "Alarmgerät", [(12.06, 8.05), (12.24, 8.05), (12.24, 7.85)]), ("F27", "Wechselrichter", [(14.99, 8.3), (13.3, 8.3), (13.3, 7.4)]), ("RI", "Rinne – Zählerschrank", [(13.6, 8.65), (14.99, 8.65)])]
    for n, t, p in z: f.linie(p, "E-INST"); f.kreis(*p[-1], .05, "E-INST", fill=(0, 60, 160)); f.notiz([p[-1], p[-2]], f"{n} {t}", 1.7, (0, 60, 160))
    G = (0, 130, 60); hes = (14.82, 8.6); f.rechteck(14.7, 8.55, 14.95, 8.65, "E-INST", farbe=G); f.notiz([hes], "HES Haupterdungsschiene", 1.9, G)
    for n, x, y in (("PA Wasser (nach HWS)", 14.2, 9.62), ("PA Heizung", 11.55, 9.55), ("PA Lüftung", 7.0, 9.3), ("PA Erder (Anschlussfahne)", 15.1, 9.2), ("PA PV-Gestell/WR", 13.2, 7.3), ("PA Bewehrung", 15.1, 7.6)): f.linie([hes, (hes[0], y), (x, y)], "E-INST", .25, G, "D"); f.kreis(x, y, .05, "E-INST", farbe=G); f.notiz([(x, y)], n+" 1x6 mm²" if "Erder" not in n and "PV" not in n else n+" 1x16 mm²", 1.7, G)
    for n, x, y in (("M02", 10.4, 9.35), ("M03", 9.35, 9.1), ("M04", 9.85, 8.9), ("M05", 10.51, 8.7), ("M18", 11.2, 9.5), ("M23", 8.95, 8.85), ("M23", 14.4, 9.3), ("M22", 12.2, 7.4), ("M01 +2,00 (EG-Außenwand)", 12.3, 10.2)): f.kreis(x, y, .07, "T-DB", fill=(255, 255, 255)); f.notiz([(x, y)], n, 1.8, (200, 0, 160))
    t = [["Nr.", "Datenpunkt", "Art", "Ort / Gerät", "Funktion"]]+[list(d) for d in DP]; y = b.p.tabelle(X, b.h-45, [10, 52, 17, 55, 66], t, 1.6, "Datenpunktliste"); 
    t = [["Kreis", "Verbraucher", "P kW", "LS", "FI", "Leitung", "L m", "I A", "ΔU %"]]+[[s["nr"], s["bez"], z_(s["p"], 2), s["ls"], s["rcd"], s["ltg"], str(s["l"]), z_(s["i"], 1), z_(s["du"])] for s in SK if s["gw"] in ("TGA", "PV")]; b.p.tabelle(26, 165, [10, 78, 12, 12, 42, 24, 9, 10, 11], t, 1.7, "Anschlusswerte TGA")
    return ende(b, ["Fühlerleitungen J-Y(St)Y 2x2x0,8, getrennt von Leistungskabeln in der Rinne (Trennsteg).", "Steuerbare Verbrauchseinrichtungen § 14a EnWG: Wärmepumpe mit E-Heizung, Batteriespeicher (Netzbezug) und vorgerüstete Wallbox; Steuerbox-Platz im Zählerschrank.", "Potentialausgleich DIN VDE 0100-540; Edelstahl- und Pressfittingsysteme durchgängig anschließen.", "Wärmepumpe: Leistungs- und eBUS-Leitung in je einem Leerrohr DN 50, Warnband; beide Leerrohre nach dem Kabelzug innen und außen gasdicht verschließen (R290 ist schwerer als Luft)."], [("L", "E-INST", "Leistungs-/Steuerkabel"), ("L", "T-RINNE", "Kabelrinne 100/60"), ("L", "T-DB", "Datenpunkt M.."), ("L", "T-GERAET", "Gerät")])
def alle():
    return [x(g) for x in (heizung, fbh, kaelte, trinkwasser, entwaesserung, lueftung, elektro) for g in ("KG", "EG")]+[elektro_tga()]
if __name__ == "__main__":
    for r in alle(): print(r["nr"], r["koll"], r["ausser"], r["ntext"], r["warn"][:8])

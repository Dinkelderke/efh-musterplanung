"""Technikzentrale, Bad-/Küchenansichten, Befestigung, Durchbrüche, Koordination, Grundleitungen, Öffnungsübersicht."""
from shapely.geometry import Point
from .tgaschnitt import *
from .plaene_tga import leitung, geraete, armaturen, esym, tab_san, basis, ende, X, GN, clip, hoehe, fluss
from .koordination import DB, engstellen, kollisionen
from .netz import BA1
from .abwasser import ERDLTG, SW_SCHACHT, RIG, TA
FK_ = OKFF["KG"]
def tz_gr():
    b = Blatt("TZ-101", "Technikzentrale und Hausanschlussraum Grundriss", "A1", "1:20", "TGA gesamt"); r = (5.75, 6.0, 15.95, 11.55); f = b.feld(28, 292, (r[2]-r[0])*50, (r[3]-r[1])*50-5, 20, r[0], r[1])
    with f:
        grund(f, "KG", "tga")
        for l in LEITUNGEN:
            if any(clip(l, "KG")): leitung(f, l, "KG", grau=True)
        geraete(f, "KG", "HTALE"); w = WPA; f.rechteck(w["x0"], w["y0"], w["x0"]+w["b"], w["y0"]+w["t"], "T-GERAET"); f.notiz([(w["x0"]+.6, w["y0"]+.2)], ["H01  Wärmepumpe Außeneinheit 114 kg"], 1.9, rahmen=True, prio=3); f.rechteck(w["x0"], w["y0"]+w["t"], w["x0"]+w["b"], w["y0"]+w["t"]+.5, "T-WARTUNG")
        for i, c in rinnen_boxen(): f.rechteck(c[0], c[1], c[3], c[4], "T-RINNE")
        for n, c in SOCKEL: f.rechteck(*c, "A-WAND", .5, (150, 90, 0)); f.notiz([(c[2], c[1])], n, 1.8, (150, 90, 0))
        f.kreis(*BA1, .075, "L-SW", lt=""); f.notiz([BA1], ["BA1 Bodenablauf DN 50, OK −2,975", "Gefälle Fliesenbelag 0,5 % im Umkreis 1 m"], 1.8, LY["L-SW"][0])
        f.rechteck(GRUBE["x0"], GRUBE["y0"], GRUBE["x1"], GRUBE["y1"], "A-VERDECKT"); f.notiz([(GRUBE["x1"], GRUBE["y1"])], [f"Vertiefung {(GRUBE['x1']-GRUBE['x0'])*100:.0f}/{(GRUBE['y1']-GRUBE['y0'])*100:.0f}/{GRUBE['t']*100:.0f}", "Abdeckung Tränenblech, 4-teilig, A-408"], 1.8)
        p = [(5.95, 5.9), (6.70, 6.05), (6.70, 7.05), (8.3, 8.0), (9.3, 8.4)]; f.linie(p, "T-DB", .7, (0, 140, 60), "D"); f.fuell(Polygon([(9.42, 8.45), (9.22, 8.28), (9.18, 8.42)]), (0, 140, 60)); f.notiz([(7.5, 7.52)], "Einbringweg Geräte, lichte Breite Tür T26 ca. 0,93 m", 2.0, (0, 120, 50))
        for a, t in ((K02F := [o for o in oeff("KG") if o.art == "LS" and o.rect[1] > 9 and 6 < o.a < 12][0], "Fenster mit Lichtschacht: Zu-/Abluft der Technikzentrale"),): f.notiz([((a.rect[0]+a.rect[2])/2, 9.9)], t, 1.9)
        n = lambda pos, k, r_: f.kette(pos, r_, k, 2.0)
        g = lambda i: GER[i].box
        n([6.135, g("KWL")[0], g("KWL")[3], g("REF")[0], g("REF")[3], g("SPW")[0], g("SPW")[3], g("PUF")[0], g("PUF")[3], g("MEH")[0], g("MEH")[3], g("MAG")[0], g("MAG")[3], 12.285], 10.18, "x")
        n([6.135, GRUBE["x0"], g("HEB")[0], g("HEB")[3], GRUBE["x1"], 12.285], 6.62-.35, "x"); n([6.485, g("HKV-KG")[4], g("SPW")[1], g("SPW")[4], 9.74], 9.88-1.9, "y") if False else None
        n([6.485, g("HEB")[1], g("HEB")[4], g("PUF")[1], g("PUF")[4], 9.74], 10.93, "y"); n([6.485, 7.6, g("SPW")[1], g("SPW")[4], 9.74], 7.55, "y"); n([12.40, g("WR")[0], g("WR")[3], g("BAT")[0], g("BAT")[3], 15.24], 7.83, "x"); n([12.40, g("WZ")[0], g("WZ")[3], g("HWS")[0], g("HWS")[3], 15.24], 10.18+.0, "x"); n([7.10, g("ZS")[1], g("ZS")[4], 9.74], 14.65, "y")
        f.kette([D, WPA["y0"], WPA["y0"]+WPA["t"]], "y", 13.7, 2.0); f.kette([WPA["x0"], WPA["x0"]+WPA["b"], W], "x", 11.25, 2.0)
        for i in ("K02", "K07"): r_ = RAUM[i]; f.notiz([STP[i]], [f"{i} {r_.name}", f"{z_(r_.nrf)} m²  OKFF −2,975"], 2.6, fett=True, linie=False, prio=1)
    tab = [["Pos.", "Gerät", "Fabrikat / Typ", "B x T x H mm", "UK ü. OKFF", "Gewicht kg", "Bedien-/Wartungsfläche"]]
    for G in GERAETE:
        if G.box[2] < -.2: tab.append([G.pos, G.name, G.typ or "–", " x ".join(f"{(G.box[k+3]-G.box[k])*1000:.0f}" for k in range(3)), z_(G.box[2]-FK_, 3), GEW.get(G.id, "–"), f"{(G.wart[3]-G.wart[0])*1000:.0f} x {(G.wart[4]-G.wart[1])*1000:.0f}" if G.wart else "–"])
    y = b.p.tabelle(28, 280, [12, 82, 66, 32, 20, 28, 34], tab, 1.8, "Geräteaufstellung")
    t = [["Einbringen", "Nachweis"], ["Größtes Teil", "Trinkwasserspeicher T01: Aufstellmaß 650 x 755 x 1804 mm, 141 kg leer"], ["Weg", "Haustür (Rohbau 1,26 m) → Diele → Treppe (Laufbreite "+f"{TREPPE['lauf_b']:.2f}".replace(".", ",")+" m, Podest 1,00 m tief) → Flur K01 → Tür T26 (Rohbau 1,01 x 2,135 m, licht ca. 0,93 x 2,07 m)"], ["Treppe", "Kopfhöhe ≥ 2,00 m; Speicher stehend/geneigt mit Treppenkarre, Isolierung vor Transport abnehmbar prüfen"], ["Zeitpunkt", "T01, H03 nach Estrich und Sockel, vor Fliesen und vor Einbau der Tür T26 einbringen (Haltepunkt F4 im Montageablauf)"], ["Lastverteilung", "T01 gefüllt 422 kg auf 0,49 m² = 8,5 kN/m² über Sockel und Estrich auf EPS DEO 150 kPa (dh), ohne Trittschalldämmung; Estrichplatte unter den Sockeln bewehren, Nachweis Estrichleger"]]
    y = b.p.tabelle(320, 280, [26, 150], t, 1.8, "Einbringung und Aufstellung")
    t = [["Lüftung / Raumklima", "Festlegung"], ["Zu- und Abluft K02", "Fenster 1,00 x 0,50 m mit Lichtschacht, öffenbar; keine Verbrennungsluft erforderlich (kein Gerät mit Feuerstätte)"], ["Kältemittel R290", "Kältekreis vollständig außen, keine Kältemittelleitung im Gebäude; Sicherheitsabstand 1,0 m um H01 frei von Öffnungen und Schächten"], ["Entwässerung", "BA1 DN 50 zur Hebeanlage; Kondensat L01 = N1 (DN 32, Kugelsiphon), Abblaseleitung H02 = N2 und Sicherheitsgruppe T23 = N3 (DN 40, Trichter mit freiem Auslauf) an der Nordwand auf BA1 geführt"], ["Beleuchtung/Steckdosen", "2 Leuchten, Steckdosen F3/F4/F5, Leckagemelder M23"]]
    b.p.tabelle(320, y-6, [34, 142], t, 1.8)
    y = b.kopf(["Aufstellmaße auf Rohbau-Innenkanten; Putz 15 mm berücksichtigen.", "Sockel: Beton 87,5 mm auf dem Estrich, darüber Elastomerlager 12,5 mm; Aufstandsfläche T01 und H03 = +0,100 m über OKFF KG (−2,875). In K02 und K07 liegt unter dem Estrich keine Trittschalldämmung.", "Außeneinheit H01: Rückseite "+f"{WPA['y0']-D-.204:.2f}".replace(".", ",")+" m vor fertiger Fassade (Mindestabstand am Herstellerblatt prüfen), Lichtschächte und Öffnungen außerhalb des Schutzbereichs 1 m.", "Leitungen grau, Einzelheiten siehe H-101, T-101, S-101, L-101, Höhen TZ-102.", "Wandlasten: H02 28 kg, E02 und L01 50 kg an KS/StB mit zugelassenen Dübeln."]); b.legende(y+2, [("L", "T-GERAET", "Gerät"), ("L", "T-WARTUNG", "Wartungs-/Bedienfläche"), ("L", "A-GRAU-F", "Leitungen (Orientierung)"), ("L", "T-RINNE", "Kabelrinne"), ("F", (150, 90, 0), "Sockelkante"), ("F", (0, 140, 60), "Einbringweg")]); b.nord(b.w-28, b.h-38); b.leiste(b.w-215, 236, 20); return b.speichern()
SOCKEL = [("Sockel SO1 750/800/87,5", (9.00, 8.855, 9.75, 9.655)), ("Sockel SO2 550/550/87,5", (10.16, 9.11, 10.71, 9.66))]
GEW = {"SPW": "141 / 422 gefüllt", "PUF": "126 / 226 gefüllt", "MEH": "20 / 28 gefüllt", "KWL": "50", "HEB": "31", "BAT": "129"}
def tz_schnitte():
    b = Blatt("TZ-102", "Technikzentrale Wandansichten und Schnitte", "A1", "1:20", "TGA gesamt"); z0, z1 = -3.62, .28; h = (z1-z0)*50
    def feld(x, y, u0, u1, blick, eb, t, titel, gws="HTALE", extra=None, text=1, arm=True):
        v = BL[blick][2]; a, e = sorted((v*u0, v*u1)); f = b.feld(x, y, (e-a)*50, h, 20, a, z0, titel)
        with f:
            s = Schnitt(f, blick, eb, t); s.architektur(); s.oeffnungen(); s.geraete(gws, maxz=-.2); s.leitungen(gws, text); (s.armaturen() if arm else None)
            for z, tx, ro, ob in ((FK_, "OKFF KG", False, True), (UKD["KG"], "UKRD", True, False)): f.kote(a+.42, z, ro, text=tx, oben=ob)
            if extra: extra(f, s)
        return f
    g = lambda i: GER[i].box
    def n(f, s):
        f.kette([FK_, g("PUF")[2], g("PUF")[5], g("VB")[2], g("PG1")[5], UKD["KG"]], "y", 10.82, 1.9); f.kette([FK_, g("SPW")[2], g("SPW")[5], UKD["KG"]], "y", 8.52, 1.9); f.kette([FK_, g("KWL")[2], g("KWL")[5], UKD["KG"]], "y", 7.75, 1.9); f.kette([FK_, g("MEH")[2], g("MEH")[5], UKD["KG"]], "y", 11.75, 1.9)
    feld(28, 384, 6.0, 12.55, "N", 8.42, 1.33, "Wandansicht 1: K02 Blick nach Norden", extra=n)
    feld(375, 384, 6.0, 12.55, "S", 8.30, 1.80, "Wandansicht 2: K02 Blick nach Süden", extra=lambda f, s: f.kette([FK_, g("HKV-KG")[2], g("HKV-KG")[5], UKD["KG"]], "y", -7.7, 1.9))
    feld(28, 172, 6.2, 9.95, "W", 9.9, 3.75, "Schnitt 3: x = 9,90 Blick nach Westen", extra=lambda f, s: f.kette([OKRD["KG"], FK_, UKD["KG"], OKRD["EG"], 0], "y", 6.42, 1.9))
    feld(232, 172, 6.2, 9.95, "O", 9.9, 2.4, "Schnitt 4: x = 9,90 Blick nach Osten")
    feld(436, 172, 6.95, 9.95, "O", 12.6, 2.65, "Ansicht 5: K07 Blick nach Osten", extra=lambda f, s: f.kette([FK_, g("ZS")[2], g("ZS")[5], UKD["KG"]], "y", -7.55, 1.9))
    feld(600, 172, 12.3, 15.35, "S", 8.4, 1.30, "Ansicht 6: K07 Blick nach Süden", gws="E", arm=False, extra=lambda f, s: (f.kette([FK_, g("WR")[2], g("WR")[5], UKD["KG"]], "y", -13.65, 1.9), f.kette([FK_, g("BAT")[2], g("BAT")[5]], "y", -14.75, 1.9)))
    f = feld(28, 0, 0, 0, "N", 0, 0, "") if False else None
    t = [["Montagehöhen über OKFF KG", "UK m", "OK m"]]+[[f"{G.pos} {G.name}", z_(G.box[2]-FK_, 3), z_(G.box[5]-FK_, 3)] for G in GERAETE if G.box[2] < -.2]; half = (len(t)+1)//2
    b.p.tabelle(28, 155, [96, 18, 18], t[:half+1], 1.7); b.p.tabelle(170, 155, [96, 18, 18], [t[0]]+t[half+1:], 1.7)
    b.p.tabelle(312, 155, [30, 120], [["Freiraum", "Festlegung"], ["Kopfhöhe", "Rohrachsen Lage B −0,545: UK Rohr/Kanal ≥ 2,10 m über OKFF im Verkehrsweg (Unterzüge: keine)"], ["Vor Geräten", "≥ 0,60 m, vor Zählerschrank 1,20 m (TAB/VDE-AR-N 4100)"], ["Über T01", "0,69 m bis UKRD: Anodenwechsel mit Kettenanode/Fremdstromanode"], ["L01", "Tür- und Filterzugang 0,70 m frontal, Siphon zugänglich"]], 1.7)
    y = b.kopf(["Höhen bezogen auf OKFF EG ±0,00; Montagehöhen in Tabelle über OKFF KG (−2,975).", "Leitungen in der Ansicht nach Tiefe sortiert, geschnittene Rohre gefüllt; Positionsnummern wie H-301, T-201.", "Alle Geräte vor Montage mit den Herstellerunterlagen auf Mindestabstände prüfen."]); b.legende(y+2, [("L", "L-HV", "Heizung Vorlauf"), ("L", "L-HR", "Heizung Rücklauf"), ("L", "L-PWC", "PWC"), ("L", "L-PWH", "PWH"), ("L", "L-PWH-C", "PWH-C"), ("L", "L-SW", "Schmutzwasser"), ("L", "L-ZUL", "Zuluft"), ("L", "L-ABL", "Abluft"), ("L", "L-AUL", "Außenluft"), ("L", "L-FOL", "Fortluft")]); b.leiste(480, 90, 20); return b.speichern()
def vorwand_el(f, s, SA, g):
    """Vorwandelemente und Objekte in der Wandansicht"""
    z = OKFF[g]
    for o in SAN:
        if o["id"] not in SA: continue
        a, c, d, e = o["r"]; u0, u1 = sorted((s.u((a, c)), s.u((d, e)))); m = (u0+u1)/2
        if o["art"] == "WC": f.rechteck(m-.25, z, m+.25, z+1.12, "A-VERDECKT"); f.rechteck(m-.18, z+.07, m+.18, z+.42, "A-WAND"); f.rechteck(m-.12, z+.95, m+.12, z+1.08, "A-WAND"); f.notiz([(m, z+1.02)], "Betätigungsplatte", 1.7)
        elif o["id"] == "E06.2": f.rechteck(u0, z+o["ok"]-.14, u1, z+o["ok"], "A-WAND"); f.rechteck(m-.25, z+1.15, m+.25, z+1.95, "A-MOEBEL"); f.notiz([(m, z+o["ok"]-.07)], "Stockschrauben M10 in KS-Wand, kein Vorwandelement", 1.7)
        elif o["art"] == "WT":
            for q in ((m-.30, m+.30) if u1-u0 > 1.0 else (m,)): f.rechteck(q-.25, z, q+.25, z+1.12, "A-VERDECKT"); f.rechteck(q-.23, z+o["ok"]-.12, q+.23, z+o["ok"]-.02, "A-WAND")
            f.rechteck(u0, z+o["ok"]-.14, u1, z+o["ok"], "A-WAND"); f.rechteck(m-min(.5, (u1-u0)/2), z+1.05+.0, m+min(.5, (u1-u0)/2), z+1.95, "A-MOEBEL")
        elif o["art"] == "Dusche": f.linie([(u0, z), (u1, z)], "A-WAND", .7); f.linie([(m, z+1.10), (m, z+2.10)], "A-WAND"); f.rechteck(m-.15, z+1.07, m+.15, z+1.13, "A-WAND"); f.kreis(m, z+2.10, .06, "A-WAND")
        elif o["art"] == "Wanne": f.rechteck(u0, z, u1, z+.58, "A-WAND")
        elif o["art"] in ("Spüle",): f.rechteck(u0, z+.86, u1, z+.91, "A-WAND"); f.linie([(m-.12, z+.91), (m-.12, z+1.2), (m+.08, z+1.2)], "A-WAND")
        elif o["art"] in ("GSP", "WM"): f.rechteck(u0, z, u1, z+o["ok"], "A-WAND")
        elif o["art"] == "Ausguss": f.rechteck(u0, z+.35, u1, z+.65, "A-WAND")
        elif o["art"] == "HHK": f.rechteck(u0, z+.60, u1, z+1.80, "A-WAND")
        f.notiz([(m, z+max(o["ok"], .3)-.1)], [f"{o['id']} {o['art']}"], 1.9, fett=True, prio=2, linie=False)
def ansichten_blatt(nr, titel, g, gr, sichten, ids, extra=None):
    b = Blatt(nr, titel, "A1", "1:20", "Sanitär"); z = OKFF[g]; x0, y0, x1, y1 = gr; gy = min(330, 576-(y1-y0)*50); f = b.feld(30, gy, (x1-x0)*50, (y1-y0)*50, 20, x0, y0, "Grundriss "+("Erdgeschoss" if g == "EG" else "Kellergeschoss"))
    with f:
        grund(f, g, "tga"); ls = [l for l in LEITUNGEN if l.gw in "TA" and any(clip(l, g))]
        for l in ls: leitung(f, l, g)
        for o in SAN:
            if o["id"] in ids: a, c, d, e = o["r"]; f.notiz([((a+d)/2, (c+e)/2)], o["id"], 2.2, fett=True, linie=False, prio=1)
        for r, k, pos in extra or (): f.kette(pos, r, k, 2.0)
        if nr == "B-102":
            for q0, q1, q2, tx in ((5.6, 8.0, .60, "Unterschränke"), (8.0, 9.015, .60, "Hochschränke")): f.rechteck(.19, q0, .19+q2, q1, "A-MOEBEL"); f.notiz([(.49, q1-.25)], tx, 1.9, linie=False, prio=1)
            f.notiz([(3.3, 9.125)], ["Abkofferung S9 ab +1,90 m", "bis Decke, Detail A-410"], 1.9); f.rechteck(.26, 5.9, .72, 6.7, "A-MOEBEL"); f.notiz([(.49, 6.3)], "Kochfeld", 1.9, linie=False, prio=1)
    for (xx, yy, blick, u0, u1, eb, t, tit, SA, km, kz) in sichten:
        v = BL[blick][2]; a, e = sorted((v*u0, v*u1)); f = b.feld(xx, yy, (e-a)*50, 2.95*50, 20, a, z-.22, tit)
        with f:
            s = Schnitt(f, blick, eb, t); s.architektur(); s.oeffnungen(); vorwand_el(f, s, SA, g); s.leitungen("TA", 2)
            if nr == "B-102" and blick == "N":
                q, k_ = SCH_K, ABK_K; f.rechteck(q["x0"], z, q["x1"], z+2.6, "A-WAND"); f.rechteck(k_["x0"], z+k_["uk"], k_["x1"], z+2.6, "A-WAND-F"); f.notiz([(3.28, z+2.2)], ["Abkofferung S9,", "steht 34 cm vor Schacht"], 1.7); f.kreis(3.58, z+2.30, .0625, "L-ABL"); f.notiz([(3.58, z+2.30)], "Abluftventil A1 Ø 125", 1.7); f.notiz([(3.5, z+1.2)], "Eckschacht 53/35, A-410", 1.7)
            if SA == () and g == "EG":
                for u0_, u1_, h0, h1, tx in ((5.6, 8.0, .10, .86, "Unterschränke"), (5.6, 8.0, .86, .91, ""), (5.9, 6.7, .91, .93, "Kochfeld F10 +0,30"), (5.9, 6.7, 1.56, 1.76, "Dunstabzug Umluft"), (8.0, 9.015, 0, 2.3, ["Hochschränke", "Backofen F11 +0,30", "Kühl/Gefrier F13 +0,30"])): f.rechteck(s.v*u0_, z+h0, s.v*u1_, z+h1, "A-MOEBEL"); f.notiz([(s.v*(u0_+u1_)/2, z+(h0+h1)/2)], tx, 1.9, linie=False) if tx else None
            for v_ in VORWAND:
                if v_[0] != g: continue
                q0, q1, c0, c1 = (v_[2], v_[4], v_[1], v_[3]) if s.n == "y" else (v_[1], v_[3], v_[2], v_[4])
                if 0 < s.d*((q0+q1)/2-s.s) < t and (c1-c0) > .5: f.umriss(s.rect(c0, z, c1, z+v_[5]), "A-FENSTER", .25, (150, 90, 0))
                elif q0 <= s.s <= q1 or 0 < s.d*((q0+q1)/2-s.s) < t: f.schraffur(s.rect(c0, z, c1, z+v_[5]), "HOLZ"); f.umriss(s.rect(c0, z, c1, z+v_[5]), "A-WAND")
            f.kette(sorted(v*u for u in km), "x", z+2.42, 2.0)
            for k, (u, hs) in enumerate(kz): f.kette([z+q for q in hs], "y", v*u, 1.9)
            f.kote(a+.16, z, text="OKFF")
    rows = [["Objekt", "Leitung", "Dim.", "Achse x", "Achse y", "Höhe ü. OKFF m", "Anschluss"]]
    for l in LEITUNGEN:
        for o in SAN:
            if o["id"] in ids and l.id in (o["kw"], o["ww"], o["sw"])+o.get("mehr", ()):
                P, art = ANSCHL.get((o["id"], l.id), (l.pts[-1] if l.gw == "T" else l.pts[0], {"T": "Wandscheibe", "A": "Anschlussbogen"}[l.gw])); ax = achsbezug(*P[:2]); rows.append([o["id"]+" "+o["art"], l.id, DIM[l.dim][2], ax[0], ax[1], z_(P[2]-z, 3), art])
    y = b.p.tabelle(30, gy-20, [30, 14, 20, 46, 46, 26, 46], rows, 1.8, "Anschlussmaße (Übergabepunkt je Objekt)")
    tab_san(b, 30, y-7, g)
    y = b.kopf(["Vorwandelemente (gestrichelt) 0,50 m breit, Bauhöhe 1,12 m, selbsttragend, an Rohboden und Wand schallentkoppelt; Fabrikat: Viega Prevista Dry oder gleichwertig. Steigleitungen liegen neben den Elementen (Maßkette: "+{"B-101": "W11 y 8,35, C11 y 8,45, S5 y 9,05 zwischen den Waschtischelementen 8,75 und 9,35", "B-103": "C12 x 12,50 und W12 x 12,64 links vom WC-Element 12,95", "B-102": "S9 und A1 im Eckschacht A-410"}[nr]+").", "WC: Abflussachse +0,23, Betätigung +1,02; Waschtisch: Eckventile +0,55, Abfluss nach Tabelle Anschlussmaße; Dusche: Thermostat +1,10; Wanne +0,60.", "Verbundabdichtung DIN 18534: Dusche/Wanne W2-I, übrige Bodenflächen W1-I (Einstufung prüfen).", "Vorwandtiefe (EG 20 cm, K04 23 cm) gilt von der Rohwand bis zur fertigen Fliesenfläche einschließlich 2 x 12,5 mm Platte und 10 mm Fliese mit Kleber. Wandscheiben und Abflussstutzen auf diese Fertigfläche ausrichten: Wandscheibe bündig, Toleranz nach Armaturenhersteller; am Musterfeld mit dem Fliesenleger festlegen.", "Fliesenraster und Objektwahl vor Montage mit Bauherrschaft festlegen, danach Achsmaße bestätigen."]+({"B-102": ["Spültischarmatur umklappbar (Unterfenstermontage): Der Auslauf liegt sonst mit +1,20 m vor dem öffnenden Flügel F07 (Brüstung +1,10 m)."], "B-103": ["Fenster K07F (Brüstung +1,85 m) überdeckt die Dusche um rund 0,60 m: Verbundabdichtung in Leibung und Fensterbank führen, Bank mit 5 % Gefälle nach innen, Dichtband an den Blendrahmen, Beschläge korrosionsgeschützt."]}.get(nr, []))); b.legende(y+2, [("L", "L-PWC", "PWC"), ("L", "L-PWH", "PWH"), ("L", "L-PWH-C", "PWH-C"), ("L", "L-SW", "Schmutzwasser"), ("L", "L-ENT", "Entlüftung"), ("L", "A-VERDECKT", "Vorwandelement"), ("F", (150, 90, 0), "Vorwandkante"), ("L", "A-WAND", "Objekt")]); b.nord(b.w-28, b.h-38); b.leiste(b.w-215, 14, 20) if False else b.leiste(300, 18, 20); return b.speichern()
def bad(): return ansichten_blatt("B-101", "Bad und WC Erdgeschoss Grundriss und Wandansichten", "EG", (8.0, 6.3, 12.6, 10.05),
    [(290, 370, "W", 6.35, 9.95, 10.75, 1.4, "Bad E07 Blick nach Westen (Vorwand)", ("E07.1", "E07.2", "E07.3"), [6.485, 6.985, 7.485, 8.0, 8.35, 8.45, 8.75, 9.05, 9.35, 9.815], [(6.62, [0, 1.10, 2.10]), (7.68, [0, .23, .42, 1.12]), (9.72, [0, .55, .86, 1.12])]),
     (480, 370, "O", 6.35, 9.95, 11.0, 1.4, "Bad E07 Blick nach Osten (Wanne)", ("E07.4", "E07.5"), [6.485, 7.36, 7.96, 8.8, 9.815], [(8.05, [0, .58]), (7.2, [0, .60, 1.80])]),
     (290, 190, "S", 8.05, 9.55, 9.0, 1.2, "WC E06 Blick nach Süden", ("E06.1",), [8.15, 8.95, 9.41], [(8.4, [0, .23, .42, 1.12])]),
     (390, 190, "O", 7.8, 9.95, 8.6, 1.0, "WC E06 Blick nach Osten", ("E06.2",), [8.115, 9.15, 9.20, 9.815], [(9.6, [0, .49, .55, .86])])],
    ("E07.1", "E07.2", "E07.3", "E07.4", "E07.5", "E06.1", "E06.2"), [("y", 9.72+.75, [6.485, 6.985, 7.485, 8.0, 8.35, 8.45, 8.75, 9.05, 9.35, 9.815]), ("x", 9.88, [8.15, 9.41, 9.525, 9.725, 10.205, 11.485, 12.285])])
def kueche(): return ansichten_blatt("B-102", "Küche Erdgeschoss Grundriss und Wandansichten", "EG", (-.25, 5.0, 4.0, 10.20),
    [(290, 370, "N", .0, 4.0, 9.0, .8, "Küche E02 Blick nach Norden (Installationswand)", ("E02.1", "E02.2"), [.175, 1.45, 1.85, 2.25, 2.57, 2.87, 3.155, 3.415, 3.685], [(1.3, [0, .25, .35, .47, .91]), (3.05, [0, .47, .91, 1.90, 2.30])]),
     (505, 370, "W", 5.0, 9.95, 1.2, 1.0, "Küche E02 Blick nach Westen (Kochfeld, Hochschränke)", (), [5.11, 5.60, 5.9, 6.7, 8.0, 9.015, 9.615, 9.815], [(5.35, [0, .86, .91, 1.56, 2.30])])],
    ("E02.1", "E02.2"), [("x", 8.85, [.175, 1.45, 2.25, 2.27, 2.87, 3.155, 3.685]), ("y", 1.1, [5.11, 5.60, 8.0, 9.015, 9.615, 9.815])])
def duschbad(): return ansichten_blatt("B-103", "Duschbad und Waschraum Kellergeschoss Grundriss und Wandansichten", "KG", (8.9, 3.6, 15.6, 7.35),
    [(400, 370, "N", 12.25, 15.5, 6.0, 1.09, "Duschbad K04 Blick nach Norden", ("K04.1", "K04.2", "K04.3"), [12.40, 12.50, 12.64, 12.95, 13.75, 14.325, 15.24], [(12.62, [0, .23, .42, 1.12]), (13.35, [0, .55, .86]), (14.45, [0, 1.10, 2.10])]),
     (400, 190, "N", 8.9, 11.4, 4.2, .8, "Waschraum K03 Blick nach Norden", ("K03.1", "K03.2"), [9.20, 9.80, 10.55, 10.80, 11.05, 11.17], [(9.05, [0, 1.03, 1.75]), (11.1, [0, .28, .65, 1.03])])],
    ("K04.1", "K04.2", "K04.3", "K04.4", "K03.1", "K03.2"), [("x", 5.9, [12.40, 12.50, 12.64, 12.95, 13.75, 14.325, 15.24]), ("x", 4.15, [7.86, 9.20, 9.80, 10.55, 11.05, 11.17])])
# ---------------------------------------------------------------- Befestigung
AB = {"E22": 2.0, "E28": 2.25, "R16": 1.0, "R20": 1.0, "R25": 1.5, "R32": 1.5, "DN50": .75, "DN70": 1.10, "DN90": 1.35, "DN100": 1.65, "PE90": .90, "CT90": 1.5, "WF160": 2.0, "CP160": 1.0, "LR80": .8}
ALPHA = {"E": (.0165, "Edelstahl, konservativ wie 1.4401; am Datenblatt zu prüfen"), "R": (.026, "Mehrschichtverbund"), "D": (.11, "PP (SiTech+)"), "P": (.18, "PE 100"), "W": (.012, "Stahl verzinkt")}
DT = {"HV": 40, "HR": 40, "PWC": 15, "PWH": 50, "PWH-C": 50, "SW": 40, "SWD": 20, "ENT": 30, "ZUL": 15, "ABL": 15}
def halter(l):
    """Halterungen: (Punkt, 'F'|'G') auf waagerechten und senkrechten Strecken, Dehnung längste Gerade"""
    R = []; a = 1.0 if l.id in ("N1", "N2", "N3") else AB.get(l.dim, 1.5)
    for p, q in zip(l.pts, l.pts[1:]):
        if q[1] > D-.25 > p[1]: t_ = (D-.25-p[1])/(q[1]-p[1]); q = tuple(p[k]+(q[k]-p[k])*t_ for k in range(3))
        d = math.dist(p, q)
        if d < .30: continue
        ho = math.dist(p[:2], q[:2]) > .02
        if not ho and l.sys in ("SW",) and max(p[2], q[2]) < -2.4: continue
        if max(p[2], q[2]) < -3.0 or max(p[1], q[1]) > D: continue        # im Fußbodenaufbau bzw. außen
        n = max(1, math.ceil((d-.2)/a)); R += [(tuple(p[k]+(q[k]-p[k])*((i+.5)/n) for k in range(3)), "G", ho) for i in range(n)]
    if R:
        L = [(math.dist(p, q), p, q) for p, q in zip(l.pts, l.pts[1:])]; d, p, q = max(L); m = tuple((p[k]+q[k])/2 for k in range(3))
        i = min(range(len(R)), key=lambda i: math.dist(R[i][0], m)); R[i] = (R[i][0], "F", R[i][2])
    return R
def traversen():
    """Anzahl Traversen (≥ 2 Rohre nebeneinander) und Einzelabhängungen unter der KG-Decke, Raster 1,00 m"""
    from collections import defaultdict as dd
    F = dd(set)
    for l in LEITUNGEN:
        if l.gw not in ("H", "T"): continue
        for p, q in zip(l.pts, l.pts[1:]):
            if min(p[2], q[2]) < -.70 or max(p[2], q[2]) > -.2 or math.dist(p[:2], q[:2]) < .5: continue
            r = 1 if abs(q[1]-p[1]) > abs(q[0]-p[0]) else 0; u, v = sorted((p[r], q[r])); n = "A (Nord-Süd)" if r else "B (Ost-West)"
            for i in range(math.ceil(u-1e-9), math.floor(v+1e-9)+1): F[(n, i, round(p[1-r]/.75))].add(l.id)
    T = dd(int); E = 0
    for (n, i, c), s in F.items():
        if len(s) > 1: T[n] += 1
        else: E += 1
    return dict(sorted(T.items())), E
def festpunkte():
    from collections import Counter
    return dict(Counter({"H": "Heizung/Kälte", "T": "Trinkwasser", "A": "Entwässerung"}[l.gw] for l in LEITUNGEN if l.gw in "HTA" and any(h[1] == "F" for h in halter(l))))
def dehnung(l):
    k = "P" if l.dim == "PE90" else l.dim[0]
    if k not in ALPHA or l.sys not in DT: return None
    d = max(math.dist(p, q) for p, q in zip(l.pts, l.pts[1:])); return d, ALPHA[k][0], DT[l.sys], ALPHA[k][0]*d*DT[l.sys]
def befestigung(nr, gws, titel):
    b, f = basis(nr, titel, "KG", "H"); b.gewerk = "TGA gesamt"; T = [["Leitung", "Dim.", "Halterabstand m", "Anzahl", "längste Gerade m", "α mm/(m·K)", "ΔT K", "Δl mm", "Δl je Seite Festpunkt"]]
    for l in LEITUNGEN:
        if l.gw not in gws: continue
        H = halter(l)
        if not H: continue
        if any(clip(l, "KG")): leitung(f, l, "KG", label=False)
        for p, a, ho in H:
            if p[2] > -.2: continue
            c = LY["L-"+l.sys][0]; r = f.m(1.1)
            if a == "F": f.fuell(box(p[0]-r, p[1]-r, p[0]+r, p[1]+r), c); f.linie([(p[0]-r, p[1]-r), (p[0]+r, p[1]+r)], "A-WAND", .18, (255, 255, 255)); f.notiz([p[:2]], "FP "+l.id, 1.6, c)
            else: f.kreis(p[0], p[1], r*.75, "T-GERAET", .2, c, fill=(255, 255, 255))
        d = dehnung(l); T.append([l.id, DIM[l.dim][2], z_(1.0 if l.id in ("N1", "N2", "N3") else AB.get(l.dim, 1.5)), str(len(H))]+([z_(d[0], 1), z_(d[1], 4), str(d[2]), z_(d[3], 1), z_(d[3]/2, 1)] if d else ["–"]*5))
    n = 42; b.p.tabelle(X, b.h-45, [17, 28, 20, 14, 22, 20, 13, 14, 22], T[:n], 1.7, "Halterungen und Längenausdehnung (gesamte Leitung KG + EG)")
    if len(T) > n: b.p.tabelle(X+176, b.h-60, [17, 28, 20, 14, 22, 20, 13, 14, 22], [T[0]]+T[n:], 1.7)
    D_ = [["Befestigungstyp", "Ausführung"], ["G  Gleitpunkt", "Schraubrohrschelle mit EPDM-Einlage, Gewindestange M8, Schiene 27/18 an StB-Decke; Rohr axial frei"], ["F  Festpunkt", "Festpunktschelle mit Doppelschelle/Sperrring, Konsole an StB; Kräfte nach Systemhersteller"], ["Kaltgehende Leitungen", "Schellen mit Kältebrückeneinlage (PUR/PIR), Dämmung und Dampfbremse durchlaufend"], ["Rohrtrassen Lage A/B", "gemeinsame Traverse 41/21 an Gewindestangen M10, UK Schiene Lage A −0,51 / Lage B −0,615; Traversen ≥ 15 cm neben kreuzenden Rohren setzen"], ["Wandleitungen Nordwand KG", "N1, N2, N3, C10, Z-C1: Wandschellen auf Schiene 27/18 an StB-Wand, Rohrachse 7,5 cm (N) bzw. nach T-101 vor Rohwand, Abstand ≤ 1,0 m; vor Aufstellung von T01, H02 und H03 montieren und prüfen"], ["SW-Fallleitung", "je Geschoss 1 Festschelle über Muffe und 1 Losschelle, schallentkoppelt (Zweischellenprinzip)"], ["Verankerung", "Dübel mit Europäischer Technischer Bewertung für gerissenen Beton, Bohrtiefe ≤ 60 mm, Bewehrung orten"]]
    b.p.tabelle(26, 165, [40, 190], D_, 1.8, "Ausführung")
    b.p.tabelle(26, 100, [70, 160], [["Berechnung", "Formel und Beispiel"], ["Längenausdehnung", f"Δl = α · l · ΔT; H1V: 0,0165 · {z_(dehnung(LTG['H1V'])[0])} m · 40 K = {z_(dehnung(LTG['H1V'])[3], 2)} mm" if "H" in gws else f"Δl = α · l · ΔT; S1: 0,11 · {z_(dehnung(LTG['S1'])[0])} m · 40 K = {z_(dehnung(LTG['S1'])[3], 1)} mm"], ["Biegeschenkel Edelstahl", "Aufnahme durch Richtungswechsel; Mindestschenkel nach Tabelle Systemhersteller, hier alle Δl je Seite < 5 mm" if "H" in gws else "Aufnahme durch Muffen mit 10 mm Einstecktiefe-Rückzug je Muffe; PE-Druckleitung mit Festpunkt an Schleife"], ["Kennzeichnung", "Abstände Edelstahl aus Herstellertabelle [Q-HALT]; Verbundrohr, PP und Lüftungsrohr als Erfahrungswert angenommen: vor Montage am Systemdatenblatt prüfen"]], 1.8)
    return ende(b, ["Halterung direkt neben Armaturen und Pumpen ergänzen; keine Aufhängung an anderen Leitungen.", "EG: Anbindungen in Vorwand am Element bzw. mit Schellen im Abstand der Tabelle befestigen."], [("S", "■", "Festpunkt FP"), ("S", "○", "Gleitpunkt"), ("L", "L-HV", "Leitungsfarben wie Gewerkepläne")])
# ---------------------------------------------------------------- Durchbrüche
FARB = {"H": (200, 0, 0), "T": (0, 130, 60), "A": (120, 70, 20), "L": (190, 120, 0), "E": (0, 60, 160)}
def massn(d):
    """Abdichtung, Brand-/Schallschutz, Freigabe"""
    if d["bt"] == "KG-AW-N": a = "Ringraumdichtung druckwasserdicht W1.1-E, PMBC-Manschette, Dämmung anarbeiten; Leerrohre innen zusätzlich gasdicht"
    elif d["bt"] == "EG-AW-N": a = "Fugenabdichtung, luft- und schlagregendicht, Hülse mit Gefälle nach außen"
    elif d["bt"] == "DA": a = "Dampfsperre + Abdichtung mit Manschette, Anschluss ≥ 15 cm"
    elif d["bt"] == "DK": a = "Vermörteln, luftdicht; im Bad/WC in Verbundabdichtung einbinden"
    else: a = "Vermörteln bzw. Mineralwolle"
    br = "GK 1: keine Anforderung EI; Restspalt mit Mineralwolle A1 (> 1000 °C) schließen"
    sch = "Rohr in Dämmschlauch ≥ 9 mm / Entkopplung, keine Körperschallbrücke"
    return a, br, sch
def db_text(d, g=None):
    gr = f"Ø {d['b']*1000:.0f}" if d["art"] == "Kernbohrung" else f"{d['b']*100:.0f}/{d['h']*100:.0f}"
    return gr
def db_zeilen(L):
    BTN = {"DK": "Decke KG", "DA": "Dachdecke"}; t = [["Nr.", "Bauteil", "Größe B/H cm", "Gewerk", "Leitungen", "Achsbezug Mitte", "UK ü. OKFF", "Mitte ü. OKFF", "Mitte ü. OKRD", "TWP"]]
    for d in L:
        ax = achsbezug(d["x"], d["y"]); w = d["wo"] == "W"; g = d["g"]
        t.append([d["nr"], BTN.get(d["bt"], d["bt"]), db_text(d), d["gw"], ", ".join(d["ltg"]), (ax[0] if not w or WAND[d["bt"]].richtung == "x" else ax[1]) if w else "; ".join(ax), z_(d["uk"]-OKFF[g], 3) if w else "–", z_(d["z"]-OKFF[g], 3) if w else "–", z_(d["z"]-OKRD[g], 3) if w else "–", "ja" if d["trag"] else "nein"])
    return t
def db_plan(nr, titel, g, L, dach=False, decke=False):
    b, f = basis(nr, titel, g, "H"); b.gewerk = "Schlitze und Durchbrüche"
    for d in L:
        c = {"H": (200, 0, 0), "T": (0, 130, 60), "A": (120, 70, 20), "L": (190, 120, 0), "E": (0, 60, 160)}[d["gw"][0]]
        if d["wo"] == "W":
            w = WAND[d["bt"]]; t = w.d/2+.03; r = (d["x"]-d["b"]/2, d["y"]-t, d["x"]+d["b"]/2, d["y"]+t) if w.richtung == "x" else (d["x"]-t, d["y"]-d["b"]/2, d["x"]+t, d["y"]+d["b"]/2)
            f.fuell(box(*r), (1, .85, .95)); f.rechteck(*r, "T-DB", .4)
        else:
            if d["art"] == "Kernbohrung": f.kreis(d["x"], d["y"], d["b"]/2, "T-DB", .4, fill=(255, 217, 242))
            else: r = (d["x"]-d["b"]/2, d["y"]-d["h"]/2, d["x"]+d["b"]/2, d["y"]+d["h"]/2); f.fuell(box(*r), (1, .85, .95)); f.rechteck(*r, "T-DB", .4); f.linie([r[:2], r[2:]], "T-DB", .18); f.linie([(r[0], r[3]), (r[2], r[1])], "T-DB", .18)
        z = [f"{d['nr']}  {db_text(d)}  {d['gw']}"]
        if d["wo"] == "W": z.append(f"UK {kote(d['uk']-OKFF[g])} / M {kote(d['z']-OKFF[g])}")
        f.notiz([(d["x"], d["y"])], z, 1.8, c, prio=3)
    # Maßketten je Bauteilreihe
    if any(d["wo"] == "W" for d in L):
        for bt in dict.fromkeys(d["bt"] for d in L if d["wo"] == "W"):
            w = WAND[bt]; q = sorted(d["a"] for d in L if d["bt"] == bt)
            if w.richtung == "x": f.kette([ACHSEN_X[0][1]]+q+[ACHSEN_X[-1][1]], "x", {"KG-AW-N": D+.85, "EG-AW-N": D+.85, "KG-IW1": 4.55, "KG-IW5": 6.95, "KG-IW12": 7.5, "EG-IW5": 6.75, "EG-IW8": 8.3}.get(bt, w.y0-.4), 1.8)
            else: f.kette([ACHSEN_Y[1][1]]+q+[ACHSEN_Y[2][1]], "y", w.x0-.45, 1.8)
    else:
        if any(d["bt"] == "DK" for d in L):
            q = DECKENLOCH.bounds; f.rechteck(*q, "T-DB", .6); f.linie([q[:2], q[2:]], "T-DB", .18); f.linie([(q[0], q[3]), (q[2], q[1])], "T-DB", .18); f.notiz([(4.9, 8.2)], ["Treppenöffnung 2,10 x 3,255 m", "Rand: Umwehrung A-409"], 2.0, prio=2); t_ = TREPPE; xl = t_["x1"]-t_["fuge"]-t_["lauf_b"]; f.rechteck(xl, t_["y0"]-.12, t_["x1"]-t_["fuge"], t_["y0"], "T-DB", .4); f.notiz([(xl+.5, t_["y0"]-.06)], ["Ausklinkung Deckenkante oben 97 x 12 x 11,5 cm", "Auflager Treppenlauf 2, Detail A-409"], 1.8, prio=2); f.kette([0, q[0], q[2], W], "x", 9.0, 1.7); f.kette([0, q[1], q[3], D], "y", 5.0, 1.7)
        R_ = (7.9, 6.35, 12.6, 9.95); aus = [d for d in L if not (R_[0] < d["x"] < R_[2] and d["y"] > R_[1])]; inn = [d for d in L if d not in aus]
        u = lambda l: sorted({round(v, 3) for v in l}); q_ = lambda c: [d for d in aus if c(d)]
        f.kette([0]+u(d["x"] for d in q_(lambda d: d["y"] > 7.2))+[W], "x", D+.75, 1.7); f.kette([0]+u(d["x"] for d in q_(lambda d: d["y"] <= 7.2))+[W], "x", -.55, 1.7)
        f.kette([0]+u(d["y"] for d in q_(lambda d: d["x"] < 7.8))+[D], "y", -.75, 1.7); f.kette([0]+u(d["y"] for d in q_(lambda d: d["x"] > 11))+[D], "y", W+.55, 1.7)
        z = b.feld(X, 160, (R_[2]-R_[0])*50, (R_[3]-R_[1])*50, 20, R_[0], R_[1], "Ausschnitt Bad / WC / Schacht S1, 1:20")
        with z:
            grund(z, g, "tga")
            for d in inn:
                c = FARB[d["gw"][0]]
                if d["art"] == "Kernbohrung": z.kreis(d["x"], d["y"], d["b"]/2, "T-DB", .4, fill=(255, 217, 242))
                else: r = (d["x"]-d["b"]/2, d["y"]-d["h"]/2, d["x"]+d["b"]/2, d["y"]+d["h"]/2); z.fuell(box(*r), (1, .85, .95)); z.rechteck(*r, "T-DB", .4)
                z.linie([(d["x"]-.09, d["y"]), (d["x"]+.09, d["y"])], "T-DB", .13); z.linie([(d["x"], d["y"]-.09), (d["x"], d["y"]+.09)], "T-DB", .13); z.notiz([(d["x"], d["y"])], [f"{d['nr']}  {db_text(d)}  {d['gw']}", ", ".join(d["ltg"])], 1.8, c, prio=3)
            z.kette([8.15]+u(d["x"] for d in inn if d["x"] < 9.45 and d["y"] > 7.35)+[9.41], "x", 8.75, 1.7); z.kette([9.525]+u(d["x"] for d in inn if d["x"] > 9.45)+[12.285], "x", 8.35, 1.7)
            z.kette([6.485]+u(d["y"] for d in inn if d["x"] > 9.45)+[D-.175], "y", 10.9, 1.7); z.kette([6.485]+u(d["y"] for d in inn if d["x"] < 9.45)+[D-.175], "y", 8.05, 1.7)
        f.linie([R_[:2], (R_[2], R_[1]), R_[2:], (R_[0], R_[3]), R_[:2]], "A-VERDECKT")
    if nr == "D-102":
        for n, s_, a_, b_, h_, uk, zw in ATT_OEFF:
            r = (a_-b_/2, 0, a_+b_/2, .175) if s_ == "S" else (0, a_-b_/2, .175, a_+b_/2) if s_ == "W" else (W-.175, a_-b_/2, W, a_+b_/2)
            f.fuell(box(*r), (1, .85, .95)); f.rechteck(*r, "T-DB", .4); f.notiz([((r[0]+r[2])/2, (r[1]+r[3])/2)], [f"{n}  {b_*100:.0f}/{h_*100:.0f}  {zw.split()[0]}", f"UK {kote(uk)}"], 1.8, (0, 60, 160), prio=2)
        b.p.tabelle(262, 165, [12, 40, 20, 34, 24, 24], [["Nr.", "Zweck", "B/H cm", "Achse Mitte", "UK", "OK"]]+[[n, zw, f"{b_*100:.0f}/{h_*100:.0f}", "; ".join(achsbezug(a_, 0)[:1] if s_ == "S" else achsbezug(0, a_)[1:]), kote(uk), kote(uk+h_)] for n, s_, a_, b_, h_, uk, zw in ATT_OEFF], 1.8, "Aussparungen in der Attika (Planungsmaß, vor dem Schalen mit Einbaumaß des Herstellers abgleichen)")
    wd = any(d["wo"] == "W" for d in L); Z = db_zeilen(L)
    if wd: b.p.tabelle(X, b.h-45, [11, 19, 20, 15, 36, 36, 17, 17, 17, 12], Z, 1.7, "Schlitze und Durchbrüche")
    else: b.p.tabelle(X, b.h-45, [11, 22, 20, 15, 36, 72, 12], [r[:6]+[r[9]] for r in Z], 1.7, "Schlitze und Durchbrüche")
    b.p.tabelle(26, 165, [40, 190], [["Festlegung", "Text"], ["Maße", "B x H (Wand) bzw. x-Richtung x y-Richtung (Decke), Kernbohrung Ø in mm; Achsbezug auf Mitte der Öffnung"], ["Bodenplatte", "Keine Durchdringung; Grundleitungen verlassen das Gebäude durch die Kelleraußenwand (D-101). Vertiefung 125/125/63 für Hebeanlage siehe A-102 und A-408"], ["Höhen", f"über OKFF {g} ({kote(OKFF[g])}); OKRD liegt {AUFBAU[g]*1000:.0f} mm tiefer"], ["Freigabe", "TWP = ja: Freigabe durch Tragwerksplaner vor Ausführung; Öffnungen im Beton beim Schalen aussparen, Kernbohrung nur nach Bewehrungsortung"], ["Kleinbohrungen", "≤ Ø 50 mm für Elektroleitungen in Mauerwerk legt der Elektriker vor Ort fest; tragende Wände nach DIN EN 1996-1-1/NA"], ["Schlitze", "Waagerechte Schlitze in tragenden Wänden (17,5 cm) nicht vorgesehen; Installationen in Vorwand, Schacht oder Estrichebene"]], 1.8, "Allgemeine Festlegungen")
    return ende(b, ["Verschluss, Abdichtung, Brand- und Schallschutz je Durchbruch siehe Durchbruchsliste (listen/).", "Keine Öffnung ohne Nummer herstellen; Abweichungen vor Ausführung mit TGA- und Tragwerksplanung abstimmen."], [("F", (1, .85, .95), "Durchbruch mit Nummer"), ("S", "UK/M", "Unterkante / Mitte über OKFF"), ("S", "TWP", "Freigabe Tragwerksplaner")])
# ---------------------------------------------------------------- Koordination
def koord(g):
    b, f = basis("X-101" if g == "KG" else "X-102", f"Koordinationsplan alle Gewerke {'Kellergeschoss' if g == 'KG' else 'Erdgeschoss'}", g, "H"); b.gewerk = "TGA-Koordination"; b.massstab = "1:50/20"; geraete(f, g, "HTALE", text=False)
    for l in sorted((l for l in LEITUNGEN if any(clip(l, g))), key=lambda l: max(p[2] for p in l.pts)):
        leitung(f, l, g, label=False)
        H, V = clip(l, g); c = LY["L-"+l.sys][0]
        if H: a, e = max(H, key=lambda s: math.dist(s[0][:2], s[1][:2])); f.notiz([((a[0]+e[0])/2, (a[1]+e[1])/2)], l.id, 1.7, c, parallel=[(a[:2], e[:2])])
    if g == "KG":
        for i, c in rinnen_boxen(): f.rechteck(c[0], c[1], c[3], c[4], "T-RINNE")
        for n, (bl, eb, u0, u1) in HS.items():
            p = [(u0, eb), (u1, eb)] if BL[bl][0] == "y" else [(eb, u0), (eb, u1)]; f.linie(p, "T-DB", .6, (200, 0, 160), "S")
            for q in p: f.notiz([q], n, 3, (200, 0, 160), fett=True, prio=2)
        t = [["Lage", "Rohrachse ±0,00 / OKFF KG", "Richtung", "Gewerke"], ["A", "−0,440 / +2,535", "Nord–Süd", "Heizung, Trinkwasser, Lüftung"], ["B", "−0,545 / +2,430", "Ost–West", "Heizung, Trinkwasser, Lüftung, Entlüftung"], ["C", "−0,64 … −0,69", "Gefälle", "Schmutzwasser S1–S8, Trinkwasser Duschbad"], ["E", "−0,770 / +2,205", "Rinne", "Kabelrinne 100/60, darunter Verkehrsraum ≥ 2,10 m"], ["FB", "−3,11 … −3,16", "Gefälle", "Schmutzwasser DN 50/70 im Fußbodenaufbau (Dämmebene DEO 120 mm)"]]
        y = b.p.tabelle(X, b.h-45, [12, 44, 22, 82], t, 1.9, "Höhenlagen (über OKFF EG ±0,00 / über OKFF KG −2,975)")
        E = [["Leitung 1", "Leitung 2", "lichter Abstand mm", "Ort x / y / z", "Bewertung"]]+[[a, c, f"{d*1000:.0f}", f"{z_(o[0])} / {z_(o[1])} / {kote(o[2])}", "Verteileranschluss/Stutzenabstand" if o[1] > 7.1 and o[0] < 7.5 else "parallel geführt, gemeinsame Schiene" if a[0] == c[0] else "Kreuzung, Montagereihenfolge beachten"] for d, a, c, o in engstellen(20)]
        y = b.p.tabelle(X, y-6, [18, 18, 28, 40, 66], E, 1.8, "Engste Stellen (inkl. Dämmung, Sollabstand ≥ 10 mm)")
    # Ausschnitt 1:20 der dichtesten Zone
    q = (5.95, 6.15, 13.55, 10.15) if g == "KG" else (7.95, 6.95, 12.45, 10.05); w = b.feld(431, 196 if g == "KG" else 330, (q[2]-q[0])*50, (q[3]-q[1])*50, 20, q[0], q[1], "Ausschnitt 1:20 "+("Technikzentrale" if g == "KG" else "Bad, WC, Schacht"))
    with w:
        grund(w, g, "tga"); geraete(w, g, "HTALE", text=False); kern = box(*q).buffer(-.12)
        if g == "KG":
            for i, c in rinnen_boxen(): w.rechteck(c[0], c[1], c[3], c[4], "T-RINNE")
        for G in GERAETE:
            c = G.box; m = ((c[0]+c[3])/2, (c[1]+c[4])/2)
            if (c[2] < -.3) == (g == "KG") and kern.contains(Point(m)): w.notiz([m], G.pos, 2.1, fett=True, rahmen=True, prio=2)
        for l in sorted((l for l in LEITUNGEN if any(clip(l, g))), key=lambda l: max(p[2] for p in l.pts)):
            leitung(w, l, g, label=False); H, V = clip(l, g); s_ = []
            for a, e in H:
                L_ = LineString([a[:2], e[:2]]).intersection(kern) if math.dist(a[:2], e[:2]) > .01 else None
                if L_ is not None and L_.length > .05: s_.append((L_.length, L_, (a[2]+e[2])/2))
            if s_: _, L_, zz = max(s_, key=lambda t: t[0]); m = L_.interpolate(.5, normalized=True); w.notiz([(m.x, m.y)], f"{l.id}  {DIM[l.dim][2]}  {'+' if zz-OKFF[g] >= 0 else '−'}{z_(abs(zz-OKFF[g]))}", 1.7, LY["L-"+l.sys][0])
    K, n = kollisionen(); t = [["Kollisionsprüfung am 3D-Modell", "Ergebnis"], ["Prüfpaare Leitung/Leitung/Gerät/Wand/Öffnung/Wartungsfläche", f"{n}"], ["Ungelöste Kollisionen", f"{len(K)}"], ["Mindestabstand", "10 mm zwischen Außenflächen einschließlich Dämmung"]]; b.p.tabelle(26, 165, [90, 60], t, 1.9)
    M_ = [["Montagereihenfolge", "Schritt"], ["1", "Schmutzwasser unter Decke (Gefälle zwingend)"], ["2", "Luftleitungen Lage A und B, Verteiler, Außen-/Fortluft"], ["3", "Heizung und Trinkwasser auf gemeinsamer Schiene"], ["4", "Kabelrinne unter den Rohren, danach Dämmung und Kennzeichnung"]] if g == "KG" else [["Montagereihenfolge", "Schritt"], ["1", "Schmutzwasser und Entlüftung in Vorwand und Schacht"], ["2", "Abluftleitungen im Schacht"], ["3", "Vorwandelemente, Trinkwasser, Druckprobe P-03"], ["4", "Heizungssteigleitungen zum HKV-EG, Dämmung, danach Vorwand schließen"]]; b.p.tabelle(200, 165, [30, 100], M_, 1.9)
    return ende(b, ["Farben je System wie Gewerkepläne; Höhen und Dimensionen dort. Heizkreise im Estrich siehe H-111/H-112, Elektroinstallation siehe E-101/E-102.", "Schnittlagen HS1 bis HS6 siehe X-103.", "Ausschnitt 1:20: Leitung, Dimension, Rohrachse am längsten sichtbaren Abschnitt über OKFF des Geschosses."], [("L", "L-"+k, SYS[k][1]) for k in ("HV", "HR", "PWC", "PWH", "PWH-C", "SW", "SWD", "ENT", "KON", "ZUL", "ABL", "AUL", "FOL")])
HS = {"HS1": ("W", 7.18, 4.85, 6.75), "HS2": ("W", 10.40, 4.85, 6.95), "HS3": ("N", 7.10, 6.3, 8.6), "HS4": ("N", 8.62, 9.2, 12.35), "HS5": ("W", 3.95, 5.0, 6.6), "HS6": ("O", 12.10, 6.35, 9.0)}
def hoehenschnitte():
    b = Blatt("X-103", "Koordination Höhenschnitte an den engsten Stellen", "A1", "1:10", "TGA-Koordination")
    pos = [(30, 395), (255, 395), (500, 395), (30, 195), (375, 195), (560, 195)]; pos = {"HS1": (30, 400), "HS2": (245, 400), "HS3": (480, 400), "HS4": (30, 215), "HS5": (375, 215), "HS6": (560, 215)}
    TT_ = {"HS1": "Flur K01 vor Luftverteiler", "HS2": "Flur K01 / Technik östlich Hauptstrang", "HS3": "Technik K02 Verteilerabgänge", "HS4": "Technik K02 Steigbereich Bad", "HS5": "Flur K01 Übergang Vorrat", "HS6": "Technik K02 Ostseite, Rückstauschleife"}
    for n, (bl, eb, u0, u1) in HS.items():
        v = BL[bl][2]; a, e = sorted((v*u0, v*u1)); x, y = pos[n]; z0, z1 = -1.42, -.02; f = b.feld(x, y, (e-a)*100, (z1-z0)*100, 10, a, z0, f"{n} {TT_[n]} ({'y' if BL[bl][0] == 'y' else 'x'} = {z_(eb)}, Blick {bl})")
        with f:
            s = Schnitt(f, bl, eb, .12); s.architektur(); s.geraete("HTALE", text=False); s.leitungen("HTALE", 2, z=True)
            f.kote(a+.10, UKD["KG"], True, text="UKRD", oben=False); f.kote(a+.10, FK_+2.10, text="+2,10 ü. OKFF KG"); f.linie([(a, FK_+2.10), (e, FK_+2.10)], "A-VERDECKT")
    K, n = kollisionen(); b.p.tabelle(30, 195, [60, 40], [["Kollisionsprüfung", ""], ["Prüfpaare", str(n)], ["ungelöst", str(len(K))]], 1.9)
    b.p.tabelle(150, 195, [50, 150], [["Lichte Höhe", "Nachweis"], ["Flur K01", "tiefste Unterkante unter Lage B: −0,59 → 2,385 m über OKFF"], ["Technik K02 Verkehrsweg", "UK Kabelrinne −0,80 → 2,175 m über OKFF; UK SW DN 100 −0,747 → 2,23 m"], ["Tür K02 / Fluchtweg", "lichte Türhöhe ca. 2,07 m ist maßgebend, keine Leitung im Türbereich"]], 1.9)
    y = b.kopf(["Darstellung der Schnittebene mit 12 cm Tiefe; Dämmung dünn umrandet.", "RA = Rohrachse über OKFF EG ±0,00 / über OKFF KG; [B+0,35] = Lage der Achse zur Gebäudeachse (Rohbau), vollständig in listen/Trassenpunkte.xlsx; +2,10-Linie = Mindestdurchgangshöhe über OKFF KG.", "Traversen und Halter siehe M-101/M-102."]); b.legende(y+2, [("L", "L-"+k, SYS[k][1]) for k in ("HV", "HR", "PWC", "PWH", "PWH-C", "SW", "SWD", "ENT", "KON", "ZUL", "ABL", "AUL", "FOL")]); b.leiste(400, 110, 10); return b.speichern()
def t_h(n): return n*4.6+14
def grundl():
    b = Blatt("S-103", "Grundleitungen und Regenwasserbewirtschaftung", "A1", "1:100/50/25", "Entwässerung"); f = b.feld(28, 60, 330, 470, 100, -7.5, -17.5); a = aussen("KG"); f.fuell(a, (.93, .93, .93)); f.umriss(a, "A-WAND"); G = GRUND; f.rechteck(G["x0"], G["y0"], G["x1"], G["y1"], "A-GRENZE"); f.umriss(wandpoly("KG"), "A-GRAU-F")
    f.linie([(-7.4, 18.1), (25.4, 18.1)], "A-GRAU-F"); f.text(18, 18.8, "Straße, OK −0,65 = RSE", 2.5, "l")
    for n, sy, p, dm in ERDLTG:
        f.linie(p, "L-"+sy); m = [((q[0]+r[0])/2, (q[1]+r[1])/2) for q, r in zip(p, p[1:])]; f.notiz(m, [f"{n} {dm}", f"Sohle {kote(p[0][2])} → {kote(p[-1][2])}"], 2.0, LY["L-"+sy][0])
        for q in p[1:-1]: f.kreis(q[0], q[1], .08, "L-"+sy, lt="")
    s = SW_SCHACHT; f.kreis(s["x"], s["y"], .4, "L-SW", lt=""); f.notiz([(s["x"], s["y"])], ["KS Kontrollschacht DN 800", f"OK {kote(s['ds'])} geländegleich, Sohle {kote(s['sohle'])}"], 2.0)
    r = RIG; f.rechteck(r["x0"], r["y0"], r["x0"]+r["L"], r["y0"]+r["b"], "L-RW", lt=""); f.notiz([(r["x0"]+3, r["y0"]+.8)], ["Rigole", f"{z_(r['L'], 1)} x {z_(r['b'], 1)} x {z_(r['h'], 1)} m", f"Sohle {kote(r['ok']-r['h'])}"], 2.2, LY["L-RW"][0], linie=False)
    for i, xx in enumerate((r["x0"]-.6, r["x0"]+r["L"]+.6)): f.kreis(xx, r["y0"]+.8, .2, "L-RW", lt=""); f.notiz([(xx, r["y0"]+.8)], f"FS{i+1} Filterschacht DN 400", 2.0, LY["L-RW"][0])
    f.kette([0, 3.3, 9.47, 12.2, W], "x", D+.9, 2.0); f.kette([r["y0"], r["y0"]+r["b"], 0], "y", 8.3, 2.0); f.kette([G["x0"], r["x0"], r["x0"]+r["L"], G["x1"]], "x", -13.2, 2.0); f.kette([D, s["y"], G["y1"]], "y", 7.4, 2.0)
    # Längsschnitt SW
    g = b.feld(400, 330, 210, 130, 50, 9.2, -3.3, "Längsschnitt GL1 – Kontrollschacht – AK, 1:50 (y in Fließrichtung)")
    with g:
        _p = [(9.99, -.30), (16.5, -.62), (24, -.62)]; g.fuell(Polygon(_p+[(24, -4), (8, -4), (8, -.30)]), (.96, .94, .90)); g.linie(_p, "A-GELAENDE"); g.fuell(box(9.0, -4, 9.99, 0), (.85, .85, .85)); g.schraffur(box(9.0, -4, 9.99, 0), "STB")
        for n in ("GL1", "AK"):
            p = next(e[2] for e in ERDLTG if e[0] == n); q = [(c[1], c[2]) for c in p]; g.linie(q, "L-SW"); g.linie([(u, z+.15) for u, z in q], "L-SW"); g.notiz([(sum(c[0] for c in q[-2:])/2, q[-1][1])], f"{n} DN 150, J = {z_(abs(q[-1][1]-q[-2][1])/abs(q[-1][0]-q[-2][0])*100, 1)} %", 2.0, LY["L-SW"][0])
        g.rechteck(14.4, s["sohle"]-.12, 15.2, s["ds"], "A-WAND"); g.linie([(9.2, RSE), (19.6, RSE)], "L-RW", .5); g.notiz([(12.5, RSE)], "RSE −0,65", 2.0, LY["L-RW"][0]); g.kote(10.85, -1.35, text="Sohle"); g.kote(14.8, s["sohle"], text="Sohle KS", oben=False); g.kote(17.6, -1.5, text="Sohle AK", oben=False) if False else None
    # Längsschnitt GL2, abgewickelt
    ab = b.feld(368, 487, 256, 82, 50, 9.2, -2.0, "Längsschnitt GL2 – Kontrollschacht, abgewickelt 1:50")
    with ab:
        ge = gelaende; L2 = next(e[2] for e in ERDLTG if e[0] == "GL2"); u_ = [L2[0][1]]
        for c, d in zip(L2, L2[1:]): u_.append(u_[-1]+math.dist(c[:2], d[:2]))
        gl = [(9.99, GOK), (u_[2], ge(14.8)), (u_[3]+.4, ge(14.8))]; ab.fuell(Polygon(gl+[(u_[3]+.4, -2), (9.99, -2)]), (.96, .94, .90)); ab.linie(gl, "A-GELAENDE"); ab.fuell(box(9.2, -2, 9.99, -.05), (.85, .85, .85)); ab.schraffur(box(9.2, -2, 9.99, -.05), "STB"); q = [(u, c[2]) for u, c in zip(u_, L2)]; ab.linie(q, "L-SW"); ab.linie([(u, z+.10) for u, z in q], "L-SW")
        for (u, z), t_ in zip(q, ("Austritt", "nach Absturz 2 x 45°", "Richtungswechsel", "KS")): ab.kote(u+.12, z, text=t_, oben=False)
        ab.rechteck(u_[3]-.4, s["sohle"]-.12, u_[3]+.4, s["ds"], "A-WAND"); ab.linie([(9.99, RSE), (u_[3]+.4, RSE)], "L-RW", .5); ab.rechteck(9.99, -.50, 10.99, -.44, "A-ABDICHT", .35); ab.notiz([(10.6, -.47), (11.4, -.12)], "Frostschirm XPS 60 mm", 2.0)
    # Rigolenschnitt
    q = b.feld(400, 175, 210, 125, 25, 4.0, -3.0, "Schnitt Rigole 1:25")
    with q:
        q.fuell(box(4, -3, 10, -.45), (.96, .94, .90)); q.linie([(4, -.45), (10, -.45)], "A-GELAENDE"); q.schraffur(box(4, -3, 10, -.45).difference(box(5.6, r["ok"]-r["h"]-.1, 7.6, -.45)), "ERDE"); q.rechteck(5.8, r["ok"]-r["h"], 7.4, r["ok"], "L-RW", lt=""); q.linie([(5.8, r["ok"]-r["h"]), (7.4, r["ok"])], "L-RW", .18); q.rechteck(5.77, r["ok"]-r["h"]-.03, 7.43, r["ok"]+.03, "A-ABDICHT", .35); q.notiz([(6.6, -1.75)], ["Füllkörper ≥ 95 % Speichervolumen", "mit Vlies GRK 3 umhüllt"], 2.0); q.notiz([(6.6, -.9)], "Verfüllung sickerfähig, Überdeckung ≥ 0,80 m", 2.0); q.kote(8.0, r["ok"], text="OK Rigole"); q.kote(8.0, r["ok"]-r["h"], text="Sohle", oben=False); q.kette([5.8, 7.4], "x", -2.6, 2.0); q.notiz([(8.8, -2.9)], f"HGW {kote(HGW)}: Abstand {z_(r['ok']-r['h']-HGW)} m ≥ 1,00 m", 2.0)
    t = [["Leitung", "System", "Dimension", "Sohle Anfang", "Sohle Ende", "L m", "Gefälle %"]]
    for n, sy, p, dm in ERDLTG: h_ = sum(math.dist(c[:2], d[:2]) for c, d in zip(p, p[1:])); u, v = p[-2:]; t.append([n, SYS[sy][1] if sy in SYS else "Regenwasser", dm, kote(p[0][2]), kote(p[-1][2]), z_(h_, 1), z_(abs(u[2]-v[2])/math.dist(u[:2], v[:2])*100, 1)])
    b.p.tabelle(632, b.h-45, [16, 42, 42, 24, 22, 14, 18], t, 1.8, "Leitungen im Erdreich")
    ge = gelaende; DA = {"DN 150": .16, "DN 100": .11, "DN 125": .125, "DN 80 ": .09}
    t = [["Leitung", "Punkt", "x / y m", "Sohle", "Gelände", "Überdeckung m", "Gefälle ab Punkt %"]]
    for n, sy, p, dm in ERDLTG:
        for i, c in enumerate(p): o_ = c[2]+DA.get(dm[:6], .11); d = p[i+1] if i+1 < len(p) else None; J = abs(d[2]-c[2])/math.dist(c[:2], d[:2])*100 if d else 0; t.append([n, str(i+1), f"{z_(c[0])} / {z_(c[1])}".replace("-", "−"), kote(c[2]), z_(ge(c[1])).replace("-", "−"), z_(ge(c[1])-o_), "–" if not d else "Absturz 2 x 45°" if J > 20 else z_(J, 1)])
    b.p.tabelle(632, b.h-45-t_h(len(ERDLTG)+1), [16, 14, 34, 24, 22, 30, 38], t, 1.8, "Höhen je Punkt (Koordinaten bezogen auf Achsen A/1, Rohbau)")
    y = b.kopf(["Vor Ausführung Sohlhöhe des Anschlusskanals einmessen (Annahme −2,65); Anschlusshöhe anpassen.", "Rohrbettung DIN EN 1610, Sand 0/2, Warnband; Dichtheitsprüfung vor Verfüllung (Luft oder Wasser).", "Versickerung DWA-A 138-1; wasserrechtliche Anzeige/Erlaubnis bei der Unteren Wasserbehörde klären.", "Kein Anschluss von Regenwasser an den Schmutzwasserkanal.", "Hausaustritte GL1/GL2 mit weniger als 0,80 m Überdeckung: Frostschirm aus XPS 60 mm, 1,00 x 1,00 m, 5 bis 10 cm über dem Rohr. Regenwasserleitungen laufen leer und bleiben ohne Frostschirm. Die 0,80 m sind eine Annahme zur frostfreien Tiefe."]); b.legende(y+2, [("L", "L-SW", "Schmutzwasser"), ("L", "L-SWD", "SW-Druckleitung"), ("L", "L-RW", "Regenwasser"), ("L", "A-GRENZE", "Grundstücksgrenze")]); b.nord(b.w-28, 330); b.leiste(b.w-200, 300, 100); return b.speichern()
def RAUMZU(o):
    c = box(*o.rect).centroid; h = o.w.richtung == "x"; P_ = [Point(c.x+(0 if h else k), c.y+(k if h else 0)) for k in (.4, -.4)]; return "/".join(r.nr for r in raeume(o.w.g) if any(r.poly.contains(p) for p in P_))+("  fest" if "Festverglasung" in o.bez else "  RC 2" if o.art == "HT" else "  Pfeil: Schiebeflügel" if "Schiebe" in o.bez else "")
from .plaene_arch import fluegel_z
def oeffnungen():
    b = Blatt("A-501", "Fenster- und Türübersicht", "A1", "1:50", "Architektur"); O = list(OEFFNUNGEN); sp = 9; dx, dy = 86, 84; f = b.feld(28, 170, 800, 400, 50, 0, 0)
    for i, o in enumerate(o for o in O if o.art != "DG"):
        x = .75+(i % sp)*4.35; y = 16.5-(i//sp)*3.7; f.rechteck(x, y, x+o.b, y+o.hoehe, "A-WAND"); 
        if o.art in ("IT", "HT"): f.rechteck(x+.06, y, x+o.b-.06, y+o.hoehe-.06, "A-TUER"); s_, q_ = (x+.06, x+o.b-.06) if din(o) == "links" else (x+o.b-.06, x+.06); f.linie([(s_, y), (q_, y+(o.hoehe-.06)/2), (s_, y+o.hoehe-.06)], "A-VERDECKT")
        else:
            m_ = (lambda u, o=o, x=x: x+u-o.a) if o.wand[-1] in "SO" else (lambda u, o=o, x=x: x+o.a+o.b-u); fluegel_z(f, o, m_, "A-VERDECKT", y-o.z0)
        f.kette([x, x+o.b], "x", y-.25, 2.0); f.kette([y, y+o.hoehe], "y", x-.22, 2.0); f.text(x+o.b/2, y+o.hoehe+.38, o.id, 3, "m", fett=True); f.text(x+o.b/2, y+o.hoehe+.14, f"BRH {cm(o.br) if o.br else '0'}", 1.8, "m"); f.text(x+o.b/2, y-.62, RAUMZU(o)+(f"  DIN {din(o)}" if o.art in ("IT", "HT") else ""), 1.7, "m")
    y = b.kopf(["Rohbaumaße; Fertigmaße nach örtlichem Aufmaß. Fenster: Ansicht von außen. Türen: Ansicht von der Aufschlagseite (DIN 107), dort links/rechts wie Türliste.", "Rettungsfenster (Schlafräume, K05) licht ≥ 0,90 x 1,20 m, Brüstung ≤ 1,20 m; Lichtschacht vor K01F mit Steigeisen und von innen öffenbarem Rost.", "Vollständige Eigenschaften (Uw, g, RC, Beschlag, Luftspalt) siehe listen/Fenster-Tuerliste.xlsx."]); b.legende(y+2, [("L", "A-WAND", "Rohbauöffnung"), ("L", "A-VERDECKT", "Öffnungsart (Basis = Band, Spitze = Griff)")]); b.leiste(300, 60, 50); return b.speichern()
def alle():
    W_ = lambda g: [d for d in DB if d["wo"] == "W" and d["g"] == g]; Dk = lambda bt: [d for d in DB if d["wo"] == "D" and d["bt"] == bt]
    return [oeffnungen(), grundl(), tz_gr(), tz_schnitte(), bad(), kueche(), duschbad(), befestigung("M-101", "HT", "Befestigungsplan Heizung und Trinkwasser Kellergeschoss"), befestigung("M-102", "ALE", "Befestigungsplan Entwässerung, Lüftung, Elektrotrassen Kellergeschoss"),
            db_plan("D-101", "Schlitz- und Durchbruchsplan Wände Kellergeschoss", "KG", W_("KG")), db_plan("D-102", "Schlitz- und Durchbruchsplan Wände Erdgeschoss und Dachdecke", "EG", W_("EG")+Dk("DA")), db_plan("D-103", "Durchbruchsplan Decke über Kellergeschoss und Bodenplatte", "EG", Dk("DK")), koord("KG"), koord("EG"), hoehenschnitte()]
if __name__ == "__main__":
    import sys
    for r in alle(): print(r["nr"], r["koll"], r["ausser"], r["ntext"], r["warn"][:8])

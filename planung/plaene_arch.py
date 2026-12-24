"""Architekturpläne A-101 … A-302."""
from .grundriss import *
from .bauphysik import BT, U
from .abwasser import ERDLTG, SW_SCHACHT, RIG, RW
from .elektro import PVM, PV
from .netz import WPA, LEITUNGEN, LTG
from .koordination import DB
ALLG = ["Alle Maße sind am Bau zu prüfen. Rohbaumaße in m/cm, Höhenkoten in m bezogen auf OKFF EG ±0,00 = 57,15 m ü. NHN.", "Fensterbrüstungen und Türhöhen beziehen sich auf OKFF des Geschosses.", "Tragende Bauteile nur nach geprüfter Statik ausführen; hier Vorbemessung.", "Durchbrüche siehe D-101 bis D-103, TGA siehe H-, K-, T-, S-, L-, E-Pläne."]
def plan_lage():
    b = Blatt("A-101", "Lageplan mit Außenanlagen und Hausanschlüssen", "A2", "1:125"); M = 125; f = b.feld(30, 18, 350, 380, M, -13.0, -20.0); G = GRUND
    f.fuell(box(-13, G["y1"]+1.6, 30.6, G["y1"]+6.6), (.90, .90, .90)); f.fuell(box(-13, G["y1"], 30.6, G["y1"]+1.6), (.96, .96, .96)); f.linie([(-13, G["y1"]+1.6), (30.6, G["y1"]+1.6)], "A-GRAU-F")
    f.text(-12, G["y1"]+3.6, "Öffentliche Straße  OK −0,65 (56,50 m ü. NHN)", 3, "l"); f.text(20, G["y1"]+.5, "Gehweg", 2.2, "l")
    f.rechteck(G["x0"], G["y0"], G["x1"], G["y1"], "A-GRENZE"); a = aussen("EG")
    f.fuell(box(*TERR), (.93, .90, .85)); f.rechteck(*TERR, "A-FENSTER"); f.text(4.3, -2.2, "Terrasse  −0,02 … −0,07, Rinne vor F01/F02", 2.0, "m"); f.notiz([(7.6, -3.0)], ["Tiefbordkante, Gelände auf −0,12 angefüllt,", "Böschung 1:4 bis GOK; an der Hauswand", "1,00 m frei: Kiesstreifen auf GOK −0,30,", "dort Bord 40 cm hoch"], 1.8)
    q = PODEST_W; f.fuell(box(q["x0"], q["y0"], q["x1"], q["y1"]), (.86, .84, .80)); f.rechteck(q["x0"], q["y0"], q["x1"], q["y1"], "A-WAND"); f.linie([(q["x0"]-q["stufe"], q["y0"]), (q["x0"]-q["stufe"], q["y1"])], "A-WAND"); f.linie([(q["x0"]-q["stufe"], q["y0"]), (q["x0"], q["y0"])], "A-WAND"); f.linie([(q["x0"]-q["stufe"], q["y1"]), (q["x0"], q["y1"])], "A-WAND"); f.notiz([(q["x0"]+.3, q["y1"]-.3)], ["Austritt F05: Podest 2,31 x 1,10, OK −0,02", "2 Steigungen 14, Auftritt 35, auf −0,30"], 1.8); f.fuell(box(6.0, 10.2, 7.8, G["y1"]), (.93, .90, .85)); f.rechteck(6.0, 10.2, 7.8, G["y1"], "A-FENSTER"); f.fuell(box(6.0, 10.2, 7.8, 11.7), (.86, .84, .80)); f.rechteck(6.0, 10.2, 7.8, 11.7, "A-WAND"); f.linie([(6.0, 12.05), (7.8, 12.05)], "A-WAND"); f.notiz([(6.3, 11.5)], ["Eingangspodest 1,80 x 1,50, OK −0,02", f"2 Stufen 14/35, davor Belag {kote(-.30)}", f"Zuweg {kote(-.30)} … {kote(gelaende(G['y1']))}, Gefälle ca. 7 %", "Randeinfassung Tiefbord, Gelände angeglichen"], 1.8); f.fuell(box(15.9, 6.6, 21.3, G["y1"]), (.93, .93, .90)) if False else None
    f.fuell(box(16.3, 11.5, 21.5, G["y1"]), (.93, .90, .85)); f.rechteck(16.3, 11.5, 21.5, G["y1"], "A-FENSTER"); f.text(18.9, 13.9, "2 Stellplätze", 2.2, "m"); f.text(18.9, 13.4, "2,60 x 5,00", 2.0, "m"); f.text(18.9, 12.9, f"OK {kote(gelaende(11.5))} … {kote(gelaende(G['y1']))}", 2.0, "m")
    f.fuell(a, (.80, .80, .80), marke=60); f.umriss(a, "A-WAND-F"); f.rechteck(.4, .4, W-.4, D-.4, "A-VERDECKT")
    f.text(W/2, 5.6, "Neubau EFH, EG + KG, Flachdach", 3.2, "m", fett=True); f.text(W/2, 4.8, "OKFF EG ±0,00 = 57,15 m ü. NHN", 2.5, "m"); f.text(W/2, 4.1, "OK Attika +3,35   Gebäudeklasse 1", 2.5, "m")
    w = WPA; f.rechteck(w["x0"], w["y0"], w["x0"]+w["b"], w["y0"]+w["t"], "T-GERAET"); f.notiz([(w["x0"]+.5, w["y0"]+.2)], ["Wärmepumpe Außeneinheit", "R290, Schutzbereich 1,0 m"], 2.0); f.rechteck(w["x0"]-1, w["y0"]-.6, w["x0"]+w["b"]+1, w["y0"]+w["t"]+1, "T-WARTUNG")
    for o in oeff("KG"):
        if o.art == "LS": f.fuell(lichtschacht(o), (1, 1, 1)); f.umriss(lichtschacht(o), "A-FENSTER"); f.notiz([lichtschacht(o).centroid.coords[0]], "LS "+o.id+(" Notausstieg freihalten" if o.id == "K01F" else ""), 1.6)
    for n, sy, p, dm in ERDLTG:
        f.linie(p, "L-"+sy); m = [((q[0]+r[0])/2, (q[1]+r[1])/2) for q, r in zip(p, p[1:])]; J = abs(p[-2][2]-p[-1][2])/math.dist(p[-2][:2], p[-1][:2])*100
        f.notiz(m, [f"{n} {dm}", f"Sohle {kote(p[0][2])} … {kote(p[-1][2])}", f"J ≥ {z_(J if n != 'GLD' else J, 1)} %" if n != "GLD" else "Druckleitung, gedämmt"], 1.8, LY["L-"+sy][0])
    s = SW_SCHACHT; f.kreis(s["x"], s["y"], .4, "L-SW"); f.notiz([(s["x"], s["y"])], ["Kontrollschacht DN 800", f"OK {kote(s['ds'])}, Sohle {kote(s['sohle'])}"], 1.9)
    r = RIG; f.rechteck(r["x0"], r["y0"], r["x0"]+r["L"], r["y0"]+r["b"], "L-RW"); f.linie([(r["x0"], r["y0"]), (r["x0"]+r["L"], r["y0"]+r["b"])], "L-RW"); f.notiz([(r["x0"]+3, r["y0"])], [f"Kunststoffkörperrigole {z_(r['L'], 1)} x {z_(r['b'], 1)} x {z_(r['h'], 1)} m", f"OK {kote(r['ok'])}, Sohle {kote(r['ok']-r['h'])}, V = {z_(r['V'], 1)} m³"], 2.0)
    f.kreis(r["x0"]-.6, r["y0"]+.8, .2, "L-RW"); f.kreis(r["x0"]+r["L"]+.6, r["y0"]+.8, .2, "L-RW"); f.notiz([(r["x0"]-.6, r["y0"]+.8)], "Filterschacht 1", 1.8); f.notiz([(r["x0"]+r["L"]+.6, r["y0"]+.8)], "Filterschacht 2", 1.8)
    p = [(13.0, 10.05), (13.0, 19.0)]; f.linie(p, "L-PWC"); f.linie([(13.12, 10.05), (13.12, 19.4)], "E-INST"); f.linie([(13.24, 10.05), (13.24, 19.8)], "A-GRAU-F"); f.notiz([(13.1, 15.6)], ["Mehrsparten-Hausanschluss:", "Wasser DN 32, Strom 5x16, Telekom/LWL", "Überdeckung Wasser ≥ 1,10 m"], 1.8)
    for x, y, h in ((G["x0"], G["y0"], -.45), (G["x1"], G["y0"], -.45), (G["x0"], G["y1"], -.62), (G["x1"], G["y1"], -.62), (-1.5, -1.5, gelaende(-1.5)), (W+1.5, 11, gelaende(11))): f.linie([(x-.15, y), (x+.15, y)], "A-GELAENDE"); f.linie([(x, y-.15), (x, y+.15)], "A-GELAENDE"); f.notiz([(x, y)], f"{kote(h)} ({z_(NN+h)})", 1.8, (90, 60, 20))
    e = 1/f.k; ab = a.bounds
    f.mass((G["x0"], 0), (G["x1"], 0), ("x", G["y0"]-9*e)); f.mass((0, G["y0"]), (0, G["y1"]), ("y", G["x0"]-10*e)); f.mass((G["x0"], 0), (ab[0], 0), ("x", 2.2)); f.mass((ab[2], 0), (G["x1"], 0), ("x", 2.2)); f.mass((0, G["y0"]), (0, ab[1]), ("y", 12.2)); f.mass((0, ab[3]), (0, G["y1"]), ("y", 4.8)); f.mass((0, r["y0"]+r["b"]), (0, ab[1]), ("y", 9.4))
    ga = (G["x1"]-G["x0"])*(G["y1"]-G["y0"]); grz = BGF["EG"]/ga
    y = b.kopf(["Fiktives Grundstück. Vor Ausführung: amtlicher Lageplan, Absteckung, Leitungsauskunft und Kampfmittelfreigabe.", "Abstandflächen § 6 BauO NRW: 0,4 H, mindestens 3,00 m; alle Außenwände halten ≥ 5,30 m ein.", "Rigole ≥ 6,00 m vom Kellerbauwerk (DWA-A 138-1), Sohle ≥ 1,0 m über HGW.", "Rohrgräben in Lastausbreitung der Bodenplatte sind lagenweise zu verdichten."])
    y = b.legende(y+2, [("L", "A-GRENZE", "Grundstücksgrenze"), ("L", "L-SW", "Schmutzwasser"), ("L", "L-SWD", "SW-Druckleitung"), ("L", "L-RW", "Regenwasser"), ("L", "L-PWC", "Trinkwasser-Hausanschluss"), ("L", "E-INST", "Strom-Hausanschluss"), ("L", "A-GRAU-F", "Telekom/LWL"), ("L", "T-WARTUNG", "R290-Schutzbereich")])
    y = b.p.tabelle(b.w-190, y+66, [95, 85], [["Kennwert", "Wert"], ["Grundstücksfläche", f"{z_(ga, 1)} m²"], ["Grundfläche (BGF EG)", f"{z_(BGF['EG'], 1)} m²"], ["GRZ Hauptanlage", z_(grz, 2)], ["GFZ (EG)", z_(grz, 2)], ["Bemessungsgrundwasser HGW", f"{kote(HGW)} ({z_(NN+HGW)} m ü. NHN)"], ["Rückstauebene = OK Straße", f"{kote(RSE)}"], ["Wasserschutzgebiet", "Annahme: nein"]], 2.0, "Kennwerte")
    b.nord(b.w-30, b.h-40); b.leiste(b.w-185, b.h-25, 125); return b.speichern()
def std(b, y, M=50, extra=None):
    b.nord(b.w-28, b.h-38); b.leiste(b.w-185, b.h-26, M)
LEG = [("H", "KS", "KS-Mauerwerk 20-2,0/DM"), ("H", "STB", "Stahlbeton C25/30"), ("H", "DAEMM", "MW-WDVS 035, 18 cm"), ("H", "XPS", "Perimeterdämmung XPS 036, 12 cm"), ("L", "A-ACHSE", "Bauwerksachse"), ("L", "A-VERDECKT", "verdeckte / darüberliegende Kante"), ("H", "HOLZ", "Vorwand / Trockenbau"), ("S", "▼", "Rohkote (gefüllt), Fertigkote (offen)")]
def grundriss_arch(g):
    kg = g == "KG"; b = Blatt("A-103" if kg else "A-104", "Grundriss Kellergeschoss" if kg else "Grundriss Erdgeschoss", "A1", "1:50"); f = b.feld(24, 110, 420, 380, 50, -3.7, -3.9)
    grund(f, g); achsen(f, g, 3.6 if False else 2.75); bemassung(f, g); oeffmass(f, g); stempel(f, g)
    for n, (p, q, t, d) in {"A": ((9.0, -1.9), (9.0, 12.2), "x", 1), "B": ((-1.9, 3.4), (17.2, 3.4), "y", 1)}.items(): pass
    for (x0, y0), (x1, y1), n in SCHN: 
        for (x, y), v in (((x0, y0), 1), ((x1, y1), -1)):
            d = f.m(9); q = (x+(d*v if y0 == y1 else 0), y+(d*v if x0 == x1 else 0)); f.linie([(x, y), q], "A-WAND-F", .7); f.text(x+(0 if x0 == x1 else -v*f.m(4)), y+(0 if y0 == y1 else -v*f.m(4))-(f.m(1.5)), n, 4, "m", fett=True)
    f.notiz([(TREPPE["x0"]+.5, 7.8)], ["17 Stg 17,5/28", f"Lauf {z_(TREPPE['lauf_b'])} m, Auge {TREPPE['auge']*100:.0f} cm", "Fuge zur Wand 3,5 cm", "Podest "+kote(OKFF["KG"]+9*STEIG)], 1.9, prio=2)
    if kg: f.notiz([(GRUBE["x0"]+.5, GRUBE["y0"]+.5)], ["Vertiefung Hebeanlage 1,25/1,25, Detail A-408", f"OK Sohle {kote(OKRD['KG']-GRUBE['t'])}"], 1.9)
    else:
        f.notiz([(8.4, 7.7)], ["Schacht S1 i. L. 126/35"], 1.8); f.notiz([(6.3, 8.6)], ["Schacht S2 AUL"], 1.8); f.notiz([(3.45, 9.68)], ["Rohrverkleidung S8/S9/A1", "53/35 cm, Detail A-410"], 1.8); f.notiz([(4.91, 7.6)], ["Umwehrung h = 0,90 m", "Detail A-409"], 1.8); f.notiz([(4.4, 8.95)], ["Deckenöffnung 2,10 x 3,255"], 1.8); q_ = AUSKL; f.linie([(q_[0], q_[3]), (q_[0], q_[1]), (q_[2], q_[1]), (q_[2], q_[3])], "A-VERDECKT"); f.notiz([(5.55, q_[1])], ["Deckenkante ausgeklinkt 102,5 x 12 x 11,5 cm", "Auflager Lauf 2, A-409"], 1.8); f.notiz([(3.3, 9.085)], ["Abkofferung S9 ab +1,90 m", "bis Decke, A-410"], 1.8); f.notiz([(8.5, 9.1)], ["T05: Türstopper auf 85°.", "F09 bei offener Tür nur kippen,", "Drehflügel nur bei geschlossener Tür"], 1.8)
    if kg:
        f.notiz([(12.8, 7.0)], ["Rohrverkleidung 80/23 cm raumhoch", "Detail A-410"], 1.8)
        for o in oeff(g):
            if o.art == "LS": q = lichtschacht(o).bounds; ter = o.id in ("K01F", "K02F"); f.notiz([((q[0]+q[2])/2, (q[1]+q[3])/2)], [f"LS {o.id}: OK "+("−0,03 bündig Terrasse" if ter else "−0,25"), f"UK {kote(o.z0-.15)}, Rost begehbar"+(", Notausstieg" if o.id == "K01F" else "")], 1.7, prio=4)
    ko = b.p; x = 455
    t = [["Nr.", "Raum", "NRF m²", "WoFl m²", "LH m", "V m³", "DIN 277", "Belag", "θi °C"]]
    for r in flaechen():
        if r["g"] == g: t.append([r["nr"], r["name"], z_(r["a"]), z_(r["wofl"]) if not kg else "–", z_(r["lh"]), z_(r["v"], 1), r["nutz"], r["belag"], str(RAUM[r["nr"]].ti or "unbeh.")])
    t.append(["", "Summe", z_(NRF[g]), z_(WOFL) if not kg else "–", "", "", "", "", ""])
    y = ko.tabelle(x, b.h-22, [10, 30, 15, 16, 11, 14, 15, 37, 14], t, 1.8, "Raumbuch (Flächen fertig, DIN 277 / WoFlV)")
    t = [["Nr.", "Bezeichnung", "Rohbau B/H cm", "BRH"]]+[[o.id, o.bez, f"{cm(o.b)}/{cm(o.hoehe)}", cm(o.br) if o.br else "0"] for o in oeff(g)]
    y = ko.tabelle(x, y-6, [12, 84, 28, 14], t, 1.8, "Öffnungen")
    y = ko.tabelle(x, y-6, [18, 120], [["Bauteil", "Aufbau von innen nach außen / oben nach unten"]]+[[k, BT[k]["name"]+": "+" · ".join(f"{s[0]} {z_(s[1]*100, 1)}" for s in BT[k]["s"])+f" cm; U = {z_(U[k], 3)} W/(m²K)"] for k in (("KW", "BP", "IT", "IN") if kg else ("AW", "DK", "DA", "IT", "IN"))], 1.8, "Aufbauten")
    yy = b.kopf(ALLG+(["Kellerwände Stahlbeton mit Abdichtung PMBC nach DIN 18533-3, W1.1-E; HGW "+z_(UK_AUSH-HGW)+" m unter Aushubsohle, "+z_(UK_AUSH-GRUBE["t"]-HGW)+" m unter Aushub der Grube."] if kg else ["Rettungsweg: jedes Schlafzimmerfenster lichte Öffnung ≥ 0,90 x 1,20 m, Brüstung ≤ 1,20 m."])); b.legende(yy+2, LEG); std(b, 0); return b.speichern()
SCHN = [((9.75, -2.35), (9.75, 12.3), "A"), ((-2.2, 7.35), (16.9, 7.35), "B"), ((4.36, -2.35), (4.36, 12.3), "C")]
def bodenplatte():
    b = Blatt("A-102", "Fundament- und Bodenplattenplan", "A1", "1:50"); f = b.feld(24, 110, 420, 380, 50, -3.7, -3.9)
    e = .134; f.rechteck(-.30, -.30, W+.30, D+.30, "A-VERDECKT"); f.notiz([(-.30, 6.0)], "Sauberkeitsschicht, Überstand 30 cm", 1.8); f.schraffur(box(-e, -e, W+e, D+e).difference(box(0, 0, W, D)), "XPS"); f.rechteck(-e, -e, W+e, D+e, "A-DAEMM"); f.rechteck(0, 0, W, D, "A-WAND-F"); f.umriss(wandpoly("KG", -3), "A-VERDECKT")
    q = GRUBE; f.rechteck(q["x0"], q["y0"], q["x1"], q["y1"], "A-WAND"); f.rechteck(q["x0"]-.25, q["y0"]-.25, q["x1"]+.25, q["y1"]+.25, "A-VERDECKT"); f.notiz([(q["x0"]+.5, q["y0"]+.5)], ["Vertiefung 125/125/63 cm, Detail A-408", f"OK Sohle {kote(OKRD['KG']-GRUBE['t'])}, UK Platte {kote(UK_BP-GRUBE['t'])}", f"Bodenplatte örtlich abgesenkt, Aushub {kote(UK_AUSH-GRUBE['t'])}"], 2.0)
    f.rechteck(.05, .05, W-.05, D-.05, "E-INST", .5); f.rechteck(-.95, -.95, W+.95, D+.95, "E-INST", .7, (0, 130, 60))
    for x, y in ((-.95, -.95), (W+.95, -.95), (W+.95, D+.95), (-.95, D+.95)): f.linie([(max(min(x, W-.05), .05), max(min(y, D-.05), .05)), (x, y)], "E-INST", .5, (0, 130, 60))
    f.notiz([(4, -.95)], ["Ringerder V4A 1.4571, Fl 30 x 3,5 mm, ≥ 0,80 m tief", "(DIN 18014, Perimeterdämmung → Erder außen)"], 1.9, (0, 110, 50)); f.notiz([(6, .05)], ["Funktionspotentialausgleichsleiter in der Bodenplatte, Fl 30x3,5", "alle 2 m mit Bewehrung verbunden"], 1.9, (0, 60, 160)); f.notiz([(14.95, 8.9)], ["Anschlussfahne HES im HAR K07"], 1.9, (0, 110, 50)); f.linie([(W-.05, 9.2), (14.9, 9.2), (14.9, 8.9)], "E-INST", .5, (0, 130, 60))
    w = WAND["KG-IW1"]; f.rechteck(.25, w.y0-.36, W-.25, w.y1+.36, "A-GRAU-F"); f.notiz([(3, w.y0-.36)], ["Zulagebewehrung unter tragender Wand Achse B, Breite 90 cm (Statik)", "darunter XPS 500 kPa statt 300 kPa, Streifen 1,50 m breit"], 1.9)
    achsen(f, "KG", 2.75); s = 1/f.k
    f.kette([-e, 0, W, W+e], "x", -1.6); f.kette([0, W], "x", -2.0-.05); f.kette([0, q["x0"], q["x1"], W], "x", D+1.5); f.kette([-e, 0, D, D+e], "y", -1.6); f.kette([0, q["y0"], q["y1"], D], "y", W+1.6); f.kette([a[1] for a in ACHSEN_X], "x", D+1.9); f.kette([a[1] for a in ACHSEN_Y], "y", W+2.0)
    f.text(3.6, 2.6, "Bodenplatte C25/30, d = 25 cm", 3.2, "m", fett=True); f.text(3.6, 2.15, f"OKRD {kote(OKRD['KG'])}   UK {kote(UK_BP)}", 2.5, "m"); f.text(3.6, 1.75, "XC2, WU nicht erforderlich (W1.1-E)", 2.2, "m"); f.text(11.8, 2.6, "Aushubsohle "+kote(UK_AUSH), 2.8, "m", fett=True); f.text(11.8, 2.15, "Baugrubensohle verdichtet DPr ≥ 98 %", 2.2, "m")
    # Regelquerschnitt Rand 1:20
    d = b.feld(455, 380, 175, 190, 10, -.55, -3.80, "Randausbildung Bodenplatte 1:10"); d.fuell(box(0, OKRD["KG"], .25, -2.0), (.86, .86, .86)); d.schraffur(box(0, OKRD["KG"], .25, -2.0), "STB"); d.rechteck(0, OKRD["KG"], .25, -2.0)
    d.schraffur(box(0, UK_BP, 1.15, OKRD["KG"]), "STB"); d.rechteck(0, UK_BP, 1.15, OKRD["KG"]); d.schraffur(box(-.12, UK_BP-.12, 1.15, UK_BP), "XPS"); d.rechteck(-.12, UK_BP-.12, 1.15, UK_BP); d.schraffur(box(-.134, UK_BP, -.014, -2.0), "XPS"); d.rechteck(-.134, UK_BP, -.014, -2.0); d.schraffur(box(-.30, UK_AUSH, 1.15, UK_BP-.12), "EST"); d.rechteck(-.30, UK_AUSH, 1.15, UK_BP-.12)
    d.linie([(-.007, -2.0), (-.007, UK_BP+.02), (-.007, UK_BP)], "A-ABDICHT")
    for z, t, r in ((OKRD["KG"], "OKRD", True), (UK_BP, "UK Platte", True), (UK_AUSH, "Aushub", True)): d.kote(.62, z, r, text=t)
    d.notiz([(.12, -2.5)], "StB-Wand 25 cm"); d.notiz([(-.07, -2.6)], "XPS 12 cm"); d.notiz([(-.007, -2.9)], "PMBC 2-lagig, ≥ 3 mm Trockenschichtdicke", 1.9, (0, 0, 200)); d.notiz([(.3, UK_BP-.06)], "XPS 300, 12 cm lastabtragend"); d.notiz([(.5, UK_AUSH+.02)], "Sauberkeitsschicht C8/10, 5 cm"); d.notiz([(.03, OKRD["KG"])], "Arbeitsfuge aufgeraut, Hohlkehle/Dichtungskehle")
    d.kette([-.134, -.014, 0, .25], "x", -2.0+.04, 1.8)
    y = b.p.tabelle(455, 360, [32, 118], [["Gewerk", "Einbauteile vor dem Betonieren"], ["Erdung", "Ringerder, Funktionspotentialausgleichsleiter, Anschlussfahnen (HES, 2 x Blitzschutz-Reserve); Messprotokoll DIN 18014 vor dem Betonieren"], ["Entwässerung", "keine Leitungen unter der Bodenplatte; KG-Leitungen im Fußbodenaufbau zur Hebeanlage"], ["Baugrund", f"Bodenpressung Vorbemessung: Platte im Mittel {z_(__import__('planung.tragwerk', fromlist=['GR']).GR['flaechig'], 0)} kN/m², unter Achse B {z_(__import__('planung.tragwerk', fromlist=['GR']).GR['sigma'], 0)} kN/m²; Baugrundgutachten erforderlich"], ["Bewehrung", "Vorbemessung: oben/unten je Q 257 A (2,57 cm²/m), unter Achse B Zulagen; Bewehrungsplan durch Tragwerksplaner"], ["Wasserhaltung", f"HGW {kote(HGW)} liegt {z_(UK_AUSH-HGW)} m unter Aushubsohle, {z_(UK_AUSH-GRUBE['t']-HGW)} m unter Aushub der Grube ({kote(UK_AUSH-GRUBE['t'])}); keine Wasserhaltung vorgesehen, Grubenbereich im Baugrundgutachten bestätigen lassen"]], 2.0, "Hinweise für den Rohbau")
    yy = b.kopf(ALLG+["Bodenplatte schwimmend auf XPS; Lagesicherung und Fugen nach Zulassung Z-23.15-1477 (JACKODUR KF 300)."]); b.legende(yy+2, [("H", "STB", "Stahlbeton C25/30"), ("H", "XPS", "XPS-Perimeterdämmung"), ("H", "EST", "Sauberkeitsschicht"), ("L", "A-ABDICHT", "Bauwerksabdichtung"), ("L", "A-VERDECKT", "Wände KG darüber"), ("L", "E-INST", "Funktionspotentialausgleich"), ("L", "A-ACHSE", "Bauwerksachse"), ("S", "▼", "Rohkote")]); std(b, 0); return b.speichern()
def dach_basis(f, pv=True):
    a = .20; f.umriss(aussen("EG"), "A-WAND-F"); i = box(.175, .175, W-.175, D-.175); f.umriss(i, "A-WAND"); f.rechteck(.675, .675, W-.675, D-.675, "A-GRAU-F")
    f.fuell(i.difference(box(.675, .675, W-.675, D-.675)), (.90, .88, .84)); f.linie([(.175, 5.0), (W-.175, 5.0)], "A-VERDECKT") if False else None
DA_AUF = [("AUL", 6.30, 8.60, "Dachhaube AUL DN 160, OK +4,15"), ("FOL", 8.42, 7.625, "Dachhaube FOL DN 160, OK +4,35"), ("ENT", 9.29, 7.71, "Entlüftung SW DN 100, OK +3,75"), ("ENT", 3.30, 9.24, "Entlüftung Küche DN 70, OK +3,75")]
def dachplan(pv=False):
    b = Blatt("A-105", "Dachaufsicht", "A1", "1:50"); f = b.feld(24, 110, 420, 380, 50, -3.7, -3.9); dach_basis(f)
    for x in (4.0, 11.5): f.linie([(x, 8.9), (x, 1.2)], "A-HOEHE"); f.linie([(x-.12, 1.5), (x, 1.2), (x+.12, 1.5)], "A-HOEHE"); f.notiz([(x, 7.9)], "Gefälle 2 % (Gefälledämmung)", 2.0)
    f.linie([(1.0, .475), (W/2, .60), (W-1.0, .475)], "A-HOEHE"); f.linie([(W/2, .60), (W/2, 1.2)], "A-HOEHE")
    for s_ in (-1, 1): x = W/2+s_*3.2; f.linie([(x-s_*.6, .56), (x+s_*.6, .52)], "A-HOEHE"); f.linie([(x+s_*.45, .62), (x+s_*.6, .52), (x+s_*.45, .42)], "A-HOEHE")
    f.notiz([(W/2-2.2, .54)], ["Gegengefällekeil: Hochpunkt Mitte +8 cm,", "Quergefälle ≥ 1 % zu DA1 und DA2"], 1.9)
    for x, n in ((.55, "DA1"), (W-.55, "DA2")): f.kreis(x, .42, .10, "L-RW"); f.notiz([(x, .42)], [n+f" (Aussparung {next(q[0] for q in ATT_OEFF if n in q[6])})", "Attikaablauf DN 100, 4,5 l/s", "LORO-X mit Heizband"], 1.9, LY["L-RW"][0])
    for n, s_, x, y in NOTAB:
        if s_ == "S": f.rechteck(x-.15, -.21, x+.15, .35, "L-RW", lt="")
        else: v = -1 if s_ == "W" else 1; f.rechteck(x-.175 if v > 0 else -.21, y-.15, W+.21 if v > 0 else .35, y+.15, "L-RW", lt="")
        f.notiz([(x, -.2) if s_ == "S" else (x, y)], [f"{n} Notablauf 2,5 l/s ({next(q[0] for q in ATT_OEFF if n in q[6])})", f"Einlauf {kote(OK_NA)}, Detail A-411"], 1.9, LY["L-RW"][0])
    for s, x, y, t in DA_AUF: f.kreis(x, y, .16 if s != "ENT" else .06, "L-"+s); f.kreis(x, y, .25 if s != "ENT" else .15, "A-GRAU"); f.notiz([(x, y)], [t, *achsbezug(x, y)], 1.8, LY["L-"+s][0])
    f.linie([(.675, 9.0), (W-.675, 9.0)], "A-GRAU") if False else None
    for x, y, w_, h_, s in PVM: f.fuell(box(x, y, x+w_, y+h_), (.80, .84, .92)); f.rechteck(x, y, x+w_, y+h_, "E-INST")
    f.notiz([(PVM[0][0]+.5, PVM[0][1]+1)], [f"PV {PV['n']} Module, {z_(PV['kwp'], 2)} kWp, siehe E-301"], 2.0, (0, 60, 160))
    f.rechteck(13.6, 8.3, 14.4, 9.1, "A-WAND"); f.notiz([(14, 8.7)], ["Dachausstieg über Anlegeleiter,", "Sicherheitstrittfläche 80/80 (Sekurant ASP 1)"], 1.8)
    for x, y in ((2.7, 8.6), (7.4, 8.9), (12.4, 8.6), (2.7, .8), (7.3, .75), (12.7, .8)): f.kreis(x, y, .07, "A-WAND", fill=(255, 140, 0))
    f.notiz([(12.4, 8.6)], "Einzelanschlagpunkt (6 Stück)", 1.8)
    achsen(f, "EG", 2.75); f.kette([-.2, 0, .175, W-.175, W, W+.2], "x", -1.3); f.kette([-.2, 0, .175, D-.175, D, D+.2], "y", -1.3); f.kette([.175, .675, W-.675, W-.175], "x", D+1.2); f.kette([.175, .675, D-.675, D-.175], "y", W+1.2); f.kette([0, .55, 3.935, W-3.935, W-.55, W], "x", -1.75, bez="Abläufe Süd"); f.kette([0, .42, 1.15, D], "y", -2.15, bez="DA/NA West, Ost"); f.kette([0, 2.7, 7.3, 12.7, W], "x", -2.15, bez="Anschlagpunkte Süd"); f.kette([0, 2.7, 7.4, 12.4, 13.6, 14.4, W], "x", D+1.65, bez="Anschlagpunkte Nord, Trittfläche"); f.kette([0, .8, 8.6, D], "y", W+1.65); f.kette([0, 3.30, 6.30, 8.42, 9.29, W], "x", D+2.05, bez="Durchdringungen"); _px = sorted({round(m[0], 3) for m in PVM}|{round(m[0]+m[2], 3) for m in PVM}); _py = sorted({round(m[1], 3) for m in PVM}|{round(m[1]+m[3], 3) for m in PVM}); f.kette([0, _px[0], _px[-1], W], "x", -2.5, bez="PV-Feld"); f.kette([0]+_py+[D], "y", -1.75, bez="PV-Reihen")
    for x, y, z, t in ((2.1, 9.3, 3.20, "OK Kies Hochpunkt (Abdichtung +3,15)"), (9.9, .9, OK_ABD_T, "OK Abdichtung Tiefpunkt")): f.notiz([(x, y)], f"{t} {kote(z)}", 2.0)
    y = b.p.tabelle(455, b.h-22, [80, 60], [["Bemessung Dachentwässerung DIN 1986-100", "Wert"], ["Wirksame Dachfläche A (Grundrissprojektion)", f"{z_(RW['A'], 0)} m²"], ["Abflussbeiwert Cs (auf der sicheren Seite)", "1,0"], ["r(5,5) / r(5,100)", f"{z_(R55, 0)} / {z_(R5100, 1)} l/(s·ha)"], ["Qr = r(5,5) · C · A / 10 000", f"{z_(RW['q5'])} l/s"], ["Leistung 2 Abläufe", f"{z_(RW['ab'], 1)} l/s ≥ {z_(RW['q5'])} l/s"], ["QNot = (r(5,100) − r(5,5) · C) · A / 10 000", f"{z_(RW['not'])} l/s"], ["Leistung 4 Notabläufe, je Dachhälfte 2", f"{z_(RW['nab'], 1)} l/s ≥ {z_(RW['not'])} l/s; je Hälfte {z_(RW['nab']/2, 1)} ≥ {z_(RW['not']/2)} l/s"], ["Einlaufhöhe aller Notabläufe", f"{kote(OK_NA)} = 5 cm über Tiefpunkt der Abdichtung {kote(OK_ABD_T)}"], ["Größter Anstau am Tiefpunkt", f"5 + 7,5 = {z_(ANSTAU*100, 1)} cm"], ["OK Attika", "+3,35"], ["Anschlusshöhe Abdichtung über OK Belag", "≥ 10 cm (Dachneigung < 5°)"]], 2.0)
    y = b.p.tabelle(455, y-6, [12, 128], [["Nr.", "Dachaufbau von oben"], ["1", "Extensivbegrünung Sedum, Substrat 8 cm, Filtervlies, Dränage 4 cm (1,5 kN/m² wassergesättigt, Annahme)"], ["2", "Randstreifen Kies 16/32, 50 cm, d ≥ 5 cm; Module mit Gründach-Auflast nach Windlastnachweis des Systemherstellers"], ["3", "Abdichtung Bitumen 2-lagig, Oberlage wurzelfest, Anwendungsklasse K2 (DIN 18531)"], ["4", "PIR-Gefälledämmung 023, i. M. 23,5 cm (14 cm Süd, 33 cm Nord), 2 %"], ["5", "Bitumen-Dampfsperre mit Aluminiumeinlage, Voranstrich"], ["6", "Stahlbetondecke 20 cm, OK +2,80"]], 2.0)
    yy = b.kopf(ALLG[:1]+["Abstand AUL–FOL ≥ 2,0 m (vorh. 2,33 m), AUL-Ansaugung ≥ 0,70 m über Dachbelag (Haube OK +4,15).", f"Notabläufe sichtbar und frei auf das Grundstück entwässern, alle Einläufe auf gleicher Höhe {kote(OK_NA)} einmessen. Bemessungsanstau {z_(ANSTAU*1000, 0)} mm ({z_(ANSTAU*10)} kN/m²) in der Statik ansetzen.", "Arbeiten auf dem Dach nur mit Absturzsicherung DGUV Regel 112-198."]); b.legende(yy+2, [("L", "L-RW", "Dachentwässerung"), ("L", "L-AUL", "Außenluft"), ("L", "L-FOL", "Fortluft"), ("L", "L-ENT", "SW-Entlüftung"), ("L", "E-INST", "PV-Modul"), ("F", (.90, .88, .84), "Kiesstreifen 50 cm")]); std(b, 0); return b.speichern()
def schnitt(f, r, s, tga=False):
    """r='x': Schnittebene x=s (Blick nach Westen gespiegelt: u=y); r='y': Ebene y=s (u=x, Blick nach Norden)"""
    U_ = D if r == "x" else W; sch = lambda z0, z1, u0, u1: box(u0, z0, u1, z1)
    f.fuell(box(-2.2, UK_AUSH-.35, U_+2.2, GOK).difference(box(-.14, UK_AUSH, U_+.14, 5)), (.96, .94, .90)); f.schraffur(box(-2.2, UK_AUSH-.35, U_+2.2, GOK).difference(box(-.14, UK_AUSH, U_+.14, 5)), "ERDE"); f.linie([(-2.2, GOK), (-.2, GOK)], "A-GELAENDE"); f.linie([(U_+.2, GOK), (U_+2.2, GOK)], "A-GELAENDE")
    B = []; dl = DECKENLOCH.bounds; lo = (dl[1], dl[3]) if r == "x" else (dl[0], dl[2]); schn = dl[0] < s < dl[2] if r == "x" else dl[1] < s < dl[3]
    dk = sch(OKRD["EG"]-D_KG, OKRD["EG"], 0, U_); dk = dk.difference(sch(-1, 1, *lo)) if schn else dk; B += [dk, sch(UKD["EG"], OK_DD, 0, U_), sch(UK_BP, OKRD["KG"], 0, U_)]
    att = [sch(OK_DD, OK_ATT-.06, 0, .175), sch(OK_DD, OK_ATT-.06, U_-.175, U_)]; B += att
    ks = []
    for w in WAENDE:
        a0, a1, q0, q1 = (w.x0, w.x1, w.y0, w.y1) if r == "x" else (w.y0, w.y1, w.x0, w.x1)
        if not (a0 <= s <= a1): continue
        p = sch(w.z0, w.z1, q0, q1)
        for o in OEFFNUNGEN:
            if o.wand != w.id: continue
            x = o.rect; c0, c1, d0, d1 = (x[0], x[2], x[1], x[3]) if r == "x" else (x[1], x[3], x[0], x[2])
            if c0 <= s <= c1: p = p.difference(sch(o.z0, o.z1, d0, d1)); f.linie([(d0, o.z0), (d0, o.z1)], "A-FENSTER"); f.linie([(d1, o.z0), (d1, o.z1)], "A-FENSTER"); (f.linie([((d0+d1)/2, o.z0), ((d0+d1)/2, o.z1)], "A-FENSTER", .5) if w.typ == "AW" else None)
        (B if w.mat.startswith("Stahl") else ks).append(p)
    st = unary_union(B); ksu = unary_union(ks) if ks else Polygon()
    f.fuell(ksu, (.93, .93, .93)); f.schraffur(ksu, "KS"); f.umriss(ksu, "A-WAND"); f.fuell(st, (.84, .84, .84)); f.schraffur(st, "STB"); f.umriss(st, "A-WAND-F")
    # Aufbauten, Dämmungen
    x = sch(UK_BP-.12, UK_BP, -.12, U_+.12); f.schraffur(x, "XPS"); f.umriss(x, "A-DAEMM"); f.umriss(sch(UK_AUSH, UK_BP-.12, -.2, U_+.2), "A-DAEMM")
    for u0, u1, a0, a1 in ((-.14, 0, -.20, 0), (U_, U_+.14, U_, U_+.20)):
        k = sch(UK_BP, 0, u0, u1); e = sch(0, OK_ATT-.03, a0, a1); so = [o for o in OEFFNUNGEN if o.w.typ == "AW" and ((o.rect[0] <= s <= o.rect[2]) if r == "x" else (o.rect[1] <= s <= o.rect[3])) and ((o.wand[-1] in ("SW")) == (u0 < 0)) and o.wand[-1] in ("SN" if r == "x" else "WO")]
        for o in so: k = k.difference(sch(o.z0, o.z1, -1, U_+1)); e = e.difference(sch(o.z0, o.z1, -1, U_+1))
        f.schraffur(k, "XPS"); f.umriss(k, "A-DAEMM"); f.schraffur(e, "DAEMM"); f.umriss(e, "A-DAEMM")
        for o in so:
            if o.art == "LS": v = -1 if u0 < 0 else 1; b0 = u0 if v < 0 else u1; f.linie([(b0+v*.02, o.z0-.15), (b0+v*(.6 if o.hoehe < 1 else .9), o.z0-.15), (b0+v*(.6 if o.hoehe < 1 else .9), GOK)], "A-WAND")
    for g, z in (("EG", 0), ("KG", OKFF["KG"])):
        frei = sch(z-AUFBAU[g], z, AWD[g], U_-AWD[g]).difference(unary_union([ksu.buffer(.001), st.buffer(.0005)])); frei = frei.difference(sch(-1, 1, *lo)) if g == "EG" and schn else frei
        f.schraffur(frei.intersection(sch(z-AUFBAU[g], z-.08, 0, U_)), "XPS"); f.umriss(frei, "A-DAEMM"); f.umriss(frei.intersection(sch(z-.08, z-.01, 0, U_)), "A-DAEMM")
    n = OK_DD+.004; 
    if r == "x": da = Polygon([(.175, n), (U_-.175, n), (U_-.175, n+DA_HOCH), (.175, n+DA_TIEF)])
    else: h = .14+.02*(s-.175); da = sch(n, n+h, .175, U_-.175)
    f.schraffur(da, "DAEMM"); f.umriss(da, "A-WAND"); f.linie([(0, OK_ATT), (-.24, OK_ATT-.02)], "A-WAND-F"); f.linie([(-.24, OK_ATT-.01), (.20, OK_ATT)], "A-WAND-F"); f.linie([(U_+.24, OK_ATT-.01), (U_-.20, OK_ATT)], "A-WAND-F")
def treppe_schnitt(f, vers=False):
    """Schnitt durch Lauf 1 (KG → Podest), Blick nach Westen; Lauf 2 liegt hinter der Schnittebene (Richtung Betrachter) und ist nur gestrichelt eingetragen"""
    t = TREPPE; z0 = OKFF["KG"]; L = "A-TREPPE"; y0, yp, ye = t["y0"], t["podest_y"], D-.25-t["fuge"]; n = t["n1"]; zp = z0+n*STEIG; v = .19; k = STEIG/AUFTR; zr = OKRD["KG"]+.02
    p = [(y0+.25, zr), (y0, zr), (y0, z0)]
    for i in range(n): p.append((y0+AUFTR*i, z0+STEIG*(i+1))); p.append((y0+AUFTR*(i+1), z0+STEIG*(i+1))) if i < n-1 else None
    p += [(ye, zp), (ye, zp-.20), (yp+(n*STEIG-.20-(yp-y0)*k+v)/k if False else yp-.05, zp-.20), (yp-.05, z0+(yp-.05-y0)*k-v), (y0+v/k, z0), (y0+.25, z0)]
    q = Polygon(p).buffer(0); f.fuell(q, (.84, .84, .84)); f.schraffur(q, "STB"); f.umriss(q, "A-WAND-F")
    z = zp; y = yp; r = [(y, z)]
    for i in range(t["n2"]): z += STEIG; r.append((y, z)); y -= AUFTR if i < t["n2"]-1 else 0; r.append((y, z))
    f.linie(r, "A-VERDECKT"); f.linie([(yp, zp-.20), (y0+.05, -.38)], "A-VERDECKT")
    f.linie([(y0+.14, z0+STEIG+.90), (yp, zp+.90), (ye, zp+.90)], L, .35); f.linie([(y0-.02, -.16), (y0-.02, .90)], L, .5); f.linie([(y0-.06, .90), (y0+.02, .90)], L, .5)
    f.notiz([(y0-.02, .6)], "Umwehrung h = 0,90 m, A-409", 1.9); f.notiz([(y0+.12, OKRD["KG"]+.1)], ["Antrittssockel auf Rohplatte,", "schallentkoppelt, A-409"], 1.9); f.notiz([(y0+.05, -.27)], "Auflager Lauf 2, A-409", 1.9); f.notiz([(y0+1.4, z0+1.4*k-.08)], "Laufplatte d = 16 cm", 1.9); f.notiz([(y0+1.0, zp+.9)], "Lauf 2 (gestrichelt) liegt vor der Schnittebene", 1.9, linie=False)
def schnitte():
    b = Blatt("A-201", "Schnitte A-A, B-B (Technikzentrale und Treppe) und C-C (Treppe)", "A1", "1:50"); 
    fa = b.feld(24, 330, 300, 220, 50, -2.5, -4.6, "Schnitt A-A  Achse 4 + 1,98 m, Blick nach Westen"); schnitt(fa, "x", 9.75); fc = b.feld(330, 330, 300, 220, 50, -2.5, -4.6, "Schnitt C-C  Achse 2 + 59 cm durch die Treppe, Blick nach Westen"); schnitt(fc, "x", 4.36); treppe_schnitt(fc)
    fb = b.feld(30, 75, 440, 225, 50, -2.9, -4.6, "Schnitt B-B  Achse B + 2,33 m, Blick nach Norden (Treppe, Diele, Schacht, Technik, HAR)"); schnitt(fb, "y", 7.35)
    f = fb; t = TREPPE
    for x0, x1, z0, n in ((t["x0"]+t["fuge"], t["x0"]+t["fuge"]+t["lauf_b"], OKFF["KG"], 4), (t["x1"]-t["fuge"]-t["lauf_b"], t["x1"]-t["fuge"], OKFF["KG"]+9*STEIG, 5)): z = z0+n*STEIG; f.schraffur(box(x0, z-.2, x1, z), "STB"); f.rechteck(x0, z-.2, x1, z)
    G = GRUBE; f.fuell(box(G["x0"], OKRD["KG"]-G["t"], G["x1"], OKRD["KG"]+.001), (1, 1, 1)); f.linie([(G["x0"], OKRD["KG"]), (G["x0"], OKRD["KG"]-G["t"]), (G["x1"], OKRD["KG"]-G["t"]), (G["x1"], OKRD["KG"])], "A-WAND-F"); q = box(G["x0"]-.25, UK_BP-G["t"], G["x1"]+.25, UK_BP+.001).difference(box(G["x0"], OKRD["KG"]-G["t"], G["x1"], 0)); f.fuell(q, (.84, .84, .84)); f.schraffur(q, "STB"); f.umriss(q, "A-WAND"); q = box(G["x0"]-.37, UK_BP-G["t"]-.12, G["x1"]+.37, UK_BP-.12).difference(box(G["x0"]-.25, UK_BP-G["t"], G["x1"]+.25, 0)); f.fuell(q, (1, 1, 1)); f.schraffur(q, "XPS"); f.umriss(q, "A-DAEMM"); f.notiz([(G["x1"], OKRD["KG"]-.4)], ["Grube Hebeanlage, A-408", f"OK Sohle {kote(OKRD['KG']-G['t'])}"], 1.9)
    from .netz import GERAETE
    for g_ in GERAETE:
        if g_.box[2] < 0 and (g_.box[0]+g_.box[3])/2 > 6 and g_.box[4] > 7.35: fb.rechteck(g_.box[0], g_.box[2], g_.box[3], g_.box[5], "A-GRAU-F")
        if g_.box[2] < 0 and g_.box[0] < 9.75 and g_.box[0] > 6: fa.rechteck(g_.box[1], g_.box[2], g_.box[4], g_.box[5], "A-GRAU-F")
    for f, U_, rs in ((fc, D, (("E", 2.5, 1.3, "Wohnen/Essen"), ("E", 5.75, 1.3, "Flur"), ("K", 2.5, -1.7, "Hobby"), ("K", 5.75, -2.2, "Flur"))), (fa, D, (("E09/E03", 2.5, 1.3, "Kind 1"), ("E", 5.75, 1.3, "Flur"), ("E", 8.6, 1.3, "Bad"), ("K", 2.5, -1.7, "Waschen"), ("K", 5.75, -2.2, "Flur"), ("K", 7.6, -2.45, "Technik"))), (fb, W, (("E", 1.9, 1.3, "Küche"), ("E", 7.05, 1.3, "Diele"), ("E", 11.2, 1.3, "Bad"), ("E", 13.9, 1.3, "Kind 2"), ("K", 1.9, -1.7, "Vorrat"), ("K", 7.8, -2.4, "Technik"), ("K", 13.6, -1.6, "HAR")))):
        for _, u, z, t in rs: f.notiz([(u, z)], t, 2.5, linie=False, prio=1)
        for z, r_, t in ((0, False, "OKFF EG"), (OKRD["EG"], True, "OKRD"), (UKD["KG"], True, "UKD"), (OKFF["KG"], False, "OKFF KG"), (OKRD["KG"], True, "OKRD"), (UK_BP, True, "UK BP"), (UK_AUSH, True, "Aushub"), (UKD["EG"], True, "UKD"), (OK_DD, True, "OKRD"), (OK_ATT, False, "OK Attika"), (GOK, False, "GOK")): pass
        x = U_+1.0; f.kote(x-.35, 0, text="OKFF EG", oben=True); f.kote(x-.35, OKRD["EG"], True, text="OKRD", oben=False); f.kote(x-.35, UKD["KG"], True, text="UK Decke", oben=False) if False else None
        f.kote(x-.35, UKD["EG"], True, text="UKRD", oben=False); f.kote(x-.35, OK_DD, True, text="OKRD"); f.kote(x-.35, OK_ATT, text="OK Attika"); f.kote(x-.1, OKFF["KG"], text="OKFF KG"); f.kote(x-.1, OKRD["KG"], True, text="OKRD", oben=False); f.kote(x+.9, UK_BP, True, text="UK BP", oben=False, seite=-1) if False else None; f.kote(x-.1, UK_AUSH, True, text="Aushubsohle", oben=False); f.kote(-2.35, GOK, text="GOK", seite=1); f.kote(x-.1, UKD["KG"], True, text="UKRD KG", oben=False)
        f.kette([OKRD["KG"], UKD["KG"], OKRD["EG"], UKD["EG"], OK_DD, OK_ATT], "y", -.62); f.kette([UK_AUSH, UK_BP, OKRD["KG"], OKFF["KG"], UKD["KG"]], "y", -1.05); f.kette([0, UKD["EG"]], "y", -1.05)
    fa.kette([0, .25, 4.935, 5.11, 6.37, 6.485, D-.25, D], "x", OK_ATT+.35); fa.kette([0, D], "x", OK_ATT+.75); fc.kette([0, .25, 4.935, 5.11, 6.485, 8.725, D-.25, D], "x", OK_ATT+.35); fc.kette([0, D], "x", OK_ATT+.75); fb.kette([0, .25, 3.685, 3.86, 5.96, 6.135, 12.285, 12.40, W-.25, W], "x", OK_ATT+.35); fb.kette([0, W], "x", OK_ATT+.75)
    fc.notiz([(8.0, -1.9)], ["17 Stg 17,5/28, StB-Fertigteil", "auf Entkopplungslagern, Belag 1,5 cm"], 1.9); fc.notiz([(9.2, -1.40)], "Podest −1,40", 1.9)
    for u, z, t in ((3, 2.9, "Dach siehe A-105"),): fa.notiz([(u, z)], t, 1.9)
    y = b.p.tabelle(486, 296, [40, 122], [["Bauteil", "Aufbau"]]+[[f"{k} {BT[k]['name']}", " · ".join(f"{s[0]} {z_(s[1]*100, 1)}" for s in BT[k]["s"])+f" cm; U = {z_(U[k], 3)}"] for k in ("DA", "AW", "DK", "KW", "BP")], 1.8, "Aufbauten")
    from .planungsnachweise import TREPPEN_TAB
    y = b.p.tabelle(486, y-6, [92, 70], TREPPEN_TAB, 1.8, "Treppennachweis DIN 18065")
    yy = b.kopf(ALLG+["Technikgeräte sind in Ansicht grau dargestellt; Einzelheiten siehe TZ-102."]); b.legende(yy+2, LEG+[("H", "ERDE", "Gelände / Verfüllung"), ("L", "A-GELAENDE", "Geländeoberkante")]); b.leiste(b.w-185, b.h-26, 50); return b.speichern()
def fluegel_z(f, o, m, L, dz=0):
    """Flügel mit Öffnungsart: Dreieck mit Basis am Band und Spitze am Griff, Pfeil = Schiebeflügel; m bildet Wandkoordinate auf Blatt ab"""
    y0, y1 = o.z0+dz+.07, o.z1+dz-.07
    for a_, c_, art, band in fluegel(o):
        a, c = sorted((m(a_), m(c_))); a += .07; c -= .07; f.rechteck(a, y0, c, y1, "A-FENSTER"); ym = (y0+y1)/2
        if art == "DK":
            f.linie([(a, y0), ((a+c)/2, y1), (c, y0)], L); b_, g_ = (a, c) if (m(a_) < m(c_)) == (band == "L") else (c, a); f.linie([(b_, y0), (g_, ym), (b_, y1)], L)
        elif art == "HS": v = 1 if m(a_) < m(c_) else -1; p, q = (a+c)/2-v*.35, (a+c)/2+v*.35; f.linie([(p, y0+.45), (q, y0+.45)], L, .35); f.linie([(q-v*.14, y0+.53), (q, y0+.45), (q-v*.14, y0+.37)], L, .35)
def ansicht(f, s):
    U_ = W if s in "SN" else D; m = (lambda x: x) if s in "SO" else (lambda x: U_-x); bo = lambda a, b_, c, d: box(min(m(a), m(b_)), c, max(m(a), m(b_)), d)
    f.linie([(-2.5, GOK), (U_+2.5, GOK)], "A-GELAENDE", .7); k = box(-.2, GOK, U_+.2, OK_ATT); f.fuell(k, (.985, .98, .96)); f.umriss(k, "A-WAND-F"); f.fuell(box(-.2, GOK, U_+.2, 0), (.88, .88, .88)); f.linie([(-.2, 0), (U_+.2, 0)], "A-FENSTER"); f.fuell(box(-.24, OK_ATT-.06, U_+.24, OK_ATT), (.45, .47, .5)); f.rechteck(-.24, OK_ATT-.06, U_+.24, OK_ATT, "A-WAND")
    for o in oeff("EG"):
        if o.wand != "EG-AW-"+s: continue
        q = bo(o.a, o.a+o.b, o.z0, o.z1); x0, y0, x1, y1 = q.bounds; f.fuell(q, (.78, .86, .92) if o.art != "HT" else (.42, .45, .48)); f.umriss(q, "A-WAND"); fluegel_z(f, o, m, "A-GRAU-F") if o.art != "HT" else f.rechteck(x0+.07, y0+.07, x1-.07, y1-.07, "A-FENSTER")
        if o.art == "FT" or o.sonn and s in "SWO": f.rechteck(x0, y1, x1, y1+.16, "A-GRAU-F")
        f.notiz([((x0+x1)/2, (y0+y1)/2)], [o.id, f"{cm(o.b)}/{cm(o.hoehe)}"], 2.0, prio=2)
    if s == "S":
        for x in (-.32, U_+.32): f.rechteck(x-.055, GOK, x+.055, 2.75, "L-RW", lt=""); f.rechteck(x-.12, 2.75, x+.12, 3.0, "L-RW", lt="")
        for n, s_, x, _y in NOTAB:
            if s_ == "S": f.rechteck(x-.15, OK_NA, x+.15, OK_NA+.10, "L-RW", lt=""); f.notiz([(x, OK_NA+.05)], n, 1.9, prio=1)
        f.notiz([(U_+.32, 1.6)], ["Fallrohr DN 100,", "Standrohr mit", "Reinigungsöffnung"], 1.9)
    if s in "WO": x = m(.42); f.rechteck(x-.055, GOK, x+.055, 2.75, "L-RW", lt=""); f.rechteck(x-.12, 2.75, x+.12, 3.0, "L-RW", lt=""); f.notiz([(x, 1.2)], ["Fallrohr DN 100 mit", "Reinigungsöffnung"], 1.9); x = m(1.15); f.rechteck(x-.15, OK_NA, x+.15, OK_NA+.10, "L-RW", lt=""); f.notiz([(x, OK_NA+.05)], "NA1" if s == "W" else "NA4", 1.9, prio=1)
    if s == "W":
        q = PODEST_W; b_ = bo(q["y0"], q["y1"], GOK, q["ok"]); f.fuell(b_, (.7, .7, .7)); f.umriss(b_, "A-WAND"); f.umriss(bo(q["y0"], q["y1"], GOK, q["ok"]-.14), "A-WAND"); f.notiz([(b_.centroid.x, -.15)], ["Austrittspodest F05, OK −0,02", "2 Steigungen 14 cm"], 1.9)
    if s == "N":
        w = WPA; q = bo(w["x0"], w["x0"]+w["b"], w["z0"], w["z0"]+w["h"]); f.fuell(q, (.93, .93, .93)); f.umriss(q, "A-WAND"); c = q.centroid; f.kreis(c.x-.2, c.y, .28, "A-FENSTER"); f.notiz([(c.x, c.y)], ["WP-Außeneinheit", "Streifenfundamente, UK Gerät ≥ 25 cm über GOK"], 1.9); q = bo(3.02, 3.22, .25, .45); f.umriss(q, "L-PWC"); f.notiz([(q.centroid.x, .35)], "Außenzapfstelle frostsicher +0,35", 1.9)
        q = bo(6.0, 7.8, GOK, -.02); f.fuell(q, (.7, .7, .7)); f.umriss(q, "A-WAND"); q2 = bo(6.0, 7.8, GOK, -.16); f.umriss(q2, "A-WAND"); f.notiz([(q.centroid.x, -.15)], ["Eingangspodest 1,80 x 1,50, OK −0,02", "2 Stufen 14/35"], 1.9)
    for sy, x, y, t in DA_AUF:
        u = m(x if s in "SN" else y); z1 = 4.35 if sy == "FOL" else 4.15 if sy == "AUL" else 3.75; r_ = .12 if sy != "ENT" else .055; f.rechteck(u-r_, OK_ATT, u+r_, z1, "A-FENSTER")
    if s in "SN":
        for x, y, a, c, _ in PVM[::3]: q = bo(x, x+a, OK_ATT, OK_ATT+.12); f.umriss(q, "E-INST")
    else:
        for y in sorted({(round(y, 3), c) for x, y, a, c, _ in PVM}): q = bo(y[0], y[0]+y[1], OK_ATT, OK_ATT+.12); f.umriss(q, "E-INST")
    for o in oeff("KG"):
        if o.art == "LS" and o.wand[-1] == s: q = lichtschacht(o).bounds; i = 0 if s in "SN" else 1; a, c = sorted((m(q[i]), m(q[i+2]))); f.linie([(a, GOK), (a, o.z0-.15), (c, o.z0-.15), (c, GOK)], "A-VERDECKT")
    if s == "S": [f.linie([(m(x_), -.12), (m(x_+s_*.72), GOK)], "A-VERDECKT") for x_, s_ in ((TERR[0], -1), (TERR[2], 1))]; f.notiz([(m(TERR[2]+.36), -.21)], ["Anfüllung ab 1,00 m vor der Hauswand", "Böschung 1:4 bis GOK"], 1.8); q = bo(TERR[0], TERR[2], -.07, -.02); f.fuell(q, (.7, .7, .7)); f.umriss(q, "A-WAND"); f.notiz([(2.9, -.05)], "Terrasse −0,02 … −0,07 mit Rinne vor F01/F02", 1.9)
    x = U_+.9; f.kote(x, 0, text="OKFF EG"); f.kote(x, GOK, text="GOK", oben=False); f.kote(x, OK_ATT, text="OK Attika"); f.kette([GOK, 0, OK_ATT], "y", -.85); 
    q = sorted({p for o in oeff("EG") if o.wand == "EG-AW-"+s for p in (round(m(o.a), 4), round(m(o.a+o.b), 4))}); f.kette([-.2]+q+[U_+.2], "x", GOK-.55); f.kette([-.2, U_+.2], "x", GOK-1.0)
def ansichten(p):
    a, c = p; N = {"S": "Ansicht Süd", "N": "Ansicht Nord", "O": "Ansicht Ost", "W": "Ansicht West"}; b = Blatt("A-301" if a == "S" else "A-302", f"{N[a]} und {N[c]}", "A1", "1:50")
    for s, y in ((a, 330), (c, 95)): f = b.feld(40, y, 430, 185, 50, -3.2, -2.4, N[s]+" 1:50"); ansicht(f, s)
    yy = b.kopf(ALLG[:1]+["Fassade: mineralischer Oberputz 2 mm, Farbton gebrochen weiß; Sockel bis ±0,00 mit Sockelputz grau, neben bodentiefen Elementen XPS-Sockel bis +0,28 (A-407).", "Fenster: Kunststoff-Aluminium anthrazit, 3-fach-Verglasung, Uw ≤ 0,80; Raffstores im Sturzkasten.", "Haustür: Aluminium anthrazit, RC 2, UD ≤ 1,0."]); b.legende(yy+2, [("L", "A-GELAENDE", "Gelände"), ("L", "A-VERDECKT", "Lichtschacht unter Gelände"), ("L", "L-RW", "Dachentwässerung"), ("L", "E-INST", "PV-Module"), ("L", "A-GRAU-F", "Öffnungsart: Spitze = Griffseite, Pfeil = Schiebeflügel")]); b.leiste(b.w-185, b.h-26, 50); return b.speichern()
def alle(): return [plan_lage(), bodenplatte(), grundriss_arch("KG"), grundriss_arch("EG"), dachplan(), schnitte(), ansichten("SN"), ansichten("OW")]
if __name__ == "__main__":
    for r in alle(): print(r["nr"], r["koll"], r["ausser"], r["ntext"], r["warn"][:12])

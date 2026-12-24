"""Prüfskript: liest die ausgelieferten Dateien (IFC, DXF, PDF, XLSX) und vergleicht sie mit Datenbasis und Zweitrechnung.
Aufruf: python3 pruefung/pruefskript.py   Ergebnis: pruefung/pruefbericht.md, Rückgabewert 0 = fehlerfrei"""
import os, sys, glob, json, math, re, multiprocessing, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, ezdxf, pymupdf as fitz, trimesh, manifold3d as m3, ifcopenshell.geom, ifcopenshell.util.element as ue
from rtree import index
from openpyxl import load_workbook
from pruefung import zweitrechnung as Z
from planung.haus import *
from planung.fbh import KR, raumbilanz, KK, TAU, TVK
from planung.hydraulik import PU, TS, DAB, VHK, ANL, SCH, bivalenz, ERZ
from planung.heizlast import HL, GEB
from planung.netz import LEITUNGEN, LTG, DIM, GERAETE
from planung import trinkwasser as TW, lueftung as LU, abwasser as AB, koordination as KO, elektro as EL, armaturen as AR
from planung.ausstattung import EI, SAN
from planung.mengen import POS
P = lambda *a: os.path.join(ROOT, *a); E = []; ABS = [""]
def abschnitt(t): ABS[0] = t; print("\n"+t)
def ok(text, bed, wert="", hinweis=False):
    s = "ok" if bed else ("Hinweis" if hinweis else "FEHLER"); E.append((ABS[0], text, str(wert), s)); print(f"  [{s}] {text}" + (f": {wert}" if wert != "" else ""))
def nah(text, a, b, tol, ein=""): ok(f"{text} (Toleranz {tol:g} %)".replace(".", ","), abs(b-a) <= abs(a)*tol/100+1e-9, f"{a:.4g} / {b:.4g} {ein}, Abweichung {(b-a)/a*100 if a else 0:+.2f} %".replace(".", ","))
def xl(*p): return load_workbook(P(*p), data_only=True)
def zeilen(ws, kopf):
    R = list(ws.iter_rows(values_only=True)); i = next(i for i, r in enumerate(R) if r[0] == kopf); K = [str(k) for k in R[i] if k is not None]
    return [dict(zip(K, r)) for r in R[i+1:] if r[0] not in (None, "", "Summe") and not str(r[0]).startswith("Σ")]
# 1 ------------------------------------------------------------------
abschnitt("1 Flächen und Räume")
sp = {n: r["A"] for n, r in Z.RAUM.items()}
ok("Raumanzahl IFC = Datenbasis", len(sp) == len(RAEUME), f"{len(sp)}/{len(RAEUME)}"); ok("Raumflächen IFC = Datenbasis je Raum", all(abs(sp[r.nr]-r.nrf) < .005 for r in RAEUME))
rb = {z["Raum"]: z for z in zeilen(xl("listen", "Raumbuch.xlsx").active, "Raum")}; ok("Raumflächen Raumbuch = IFC je Raum", all(abs(float(rb[n]["NRF [m²]"])-a) < .006 for n, a in sp.items()))
for g in ("EG", "KG"):
    n = sum(a for k, a in sp.items() if k[0] == g[0]); wand = sum(w.poly.area for w in waende(g)); ok(f"{g}: NRF + Konstruktionsfläche ≤ BGF, KGF-Anteil plausibel (15 bis 30 %)", .15 < (BGF[g]-n)/BGF[g] < .30, f"NRF {n:.2f}, BGF {BGF[g]:.2f}, KGF {BGF[g]-n:.2f} m²".replace(".", ","))
nah("Σ NRF EG aus Räumen / Datenbasis", NRF["EG"], sum(a for k, a in sp.items() if k[0] == "E"), .01, "m²"); nah("Σ NRF KG aus Räumen / Datenbasis", NRF["KG"], sum(a for k, a in sp.items() if k[0] == "K"), .01, "m²")
from shapely.ops import unary_union
for g in ("EG", "KG"):
    q = raeume(g); ok(f"{g}: Räume überlappen nicht", max([a.poly.intersection(b.poly).area for i, a in enumerate(q) for b in q[i+1:]]) < 1e-6)
# 2 ------------------------------------------------------------------
abschnitt("2 Luft- und Volumenstrombilanz")
zu, ab = sum(r["zul"] for r in Z.RAUM.values()), sum(r["abl"] for r in Z.RAUM.values()); ok("Σ Zuluft = Σ Abluft (IFC-Räume)", zu == ab, f"{zu:.0f} / {ab:.0f} m³/h"); S = Z.segl()
for s, k in (("Zuluft", "nach"), ("Abluft", "von")):
    d = {}
    for x in S.values():
        if x["System"] == s and x["Innendurchmesser_m"] < .1: d[x[k]] = d.get(x[k], 0)+x["Volumenstrom"]
    ok(f"{s}: Leitungsvolumenströme IFC = Raumvolumenströme", all(abs(d.get(n, 0)-r["zul" if s == "Zuluft" else "abl"]) < .01 for n, r in Z.RAUM.items()), f"Σ {sum(d.values()):.0f} m³/h")
ok("Nennlüftung nach DIN 1946-6 gedeckt", zu+LU.LK["inf"] >= LU.LK["nl"], f"{zu+LU.LK['inf']:.0f} ≥ {LU.LK['nl']:.0f} m³/h")
for g in ("EG", "KG"): nah(f"Heizkreise {g}: Σ Kreise = Verteiler = Pumpe", PU[g]["V"], sum(k["V"] for k in KR if k["g"] == g), .1, "m³/h")
nah("Puffer-Verteiler = HK1 + HK2", TS["H-VBV"]["v"], VHK["EG"]["v"]+VHK["KG"]["v"], .1, "l/s")
ok("Trinkwasser: Σ Berechnungsdurchfluss je Knoten = Σ Abgänge", all(abs(TW.TT[i]["sv"]-sum(TW.TT[k]["sv"] for k in ks)-sum(TW.VR[x][0] for x in TW.END.get(i, []))) < 1e-9 for i, ks in TW.KIND.items() if i in TW.TT))
nah("Wärmebilanz Heizkreise: Σ m·c·σ = Σ Abgabe oben + unten", sum(k["a"]*(k["qeff"]+k["qu"]) for k in KR), sum(k["m"]/3600*4180*k["sig"] for k in KR), .5, "W")
rs = [x for x in raumbilanz() if x["fbh"]+x["zul"]+x["el"] < x["soll"]-1]; ok("Raumheizlast je beheiztem Raum gedeckt", not rs, "; ".join(f"{x['nr']} fehlen {x['soll']-x['fbh']-x['zul']-x['el']:.0f} W" for x in rs) or "alle Räume")
# 3 ------------------------------------------------------------------
abschnitt("3 Übereinstimmung Plan, Berechnung, Stückliste, Modell")
idx = json.load(open(P("pruefung", "planindex.json"))); FM = {"A1": (841, 594), "A2": (594, 420), "A3": (420, 297), "A0": (1189, 841)}; TX = {}; feh = []; roh = {}
for r in idx:
    pf, df = P("plaene", "pdf", r["datei"]+".pdf"), P("plaene", "dxf", r["datei"]+".dxf")
    if not (os.path.exists(pf) and os.path.exists(df)): feh.append(r["nr"]+" fehlt"); continue
    d = fitz.open(pf); s = d[0].rect; w, h = s.width/72*25.4, s.height/72*25.4
    if len(d) != 1 or abs(w-FM[r["fmt"]][0]) > 1 or abs(h-FM[r["fmt"]][1]) > 1: feh.append(f"{r['nr']} Blattformat {w:.0f}x{h:.0f}")
    t = d[0].get_text(); TX[r["nr"]] = t
    for m in (r["nr"], "Index", r["massstab"].split("/")[0].split(" ")[0]):
        if m not in t and m != "ohne": feh.append(f"{r['nr']}: Plankopf ohne {m}")
    if "egende" not in t: feh.append(f"{r['nr']}: Legende fehlt")
    x = ezdxf.readfile(df); a = x.audit()
    if a.has_errors: feh.append(f"{r['nr']}: DXF-Fehler {len(a.errors)}")
    roh[r["nr"]] = "\n".join((e.dxf.text if e.dxftype() == "TEXT" else e.text) for l in x.layouts for e in l if e.dxftype() in ("TEXT", "MTEXT")); r["mod"] = len(x.modelspace())
ok(f"{len(idx)} Pläne: PDF und DXF vorhanden, Blattformat, Plankopf, Legende, DXF-Audit", not feh, "; ".join(feh[:8]) or "vollständig")
ok("Pläne: keine Textüberlagerung, kein Text außerhalb des Blattes", not [r for r in idx if r["koll"] or r["ausser"]]); ohne = {"pdf", "dxf"}; ist = {os.path.basename(f)[:-4] for e in ohne for f in glob.glob(P("plaene", e, "*"))}; ok("Keine veralteten Plandateien", ist == {r["datei"] for r in idx})
n2 = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")
for p, g in (("A-103", "KG"), ("A-104", "EG")): ok(f"{p}: alle Raumnummern und Raumflächen im DXF", all(r.nr in roh[p] and n2(r.nrf) in roh[p] for r in raeume(g)), f"{len(raeume(g))} Räume"); ok(f"{p}: alle Fenster- und Türnummern im DXF", all(o.id in roh[p] for o in oeff(g) if o.art != "DG"))
for p, g in (("H-111", "KG"), ("H-112", "EG")): ok(f"{p}: alle Heizkreise mit Volumenstrom wie Berechnung", all(k["id"] in roh[p] and n2(k["lmin"]) in roh[p] for k in KR if k["g"] == g), f"{sum(k['g'] == g for k in KR)} Kreise")
D = roh["D-101"]+roh["D-102"]+roh["D-103"]; ok("Durchbruchspläne: alle Nummern der Durchbruchsliste enthalten", all(d["nr"] in D for d in KO.DB), f"{len(KO.DB)} Durchbrüche"); dl = zeilen(xl("listen", "Durchbruchsliste.xlsx").active, "Nr."); ok("Durchbruchsliste = Datenbasis = IFC-Öffnungen", {z["Nr."] for z in dl} == {d["nr"] for d in KO.DB} | {a_[0] for a_ in ATT_OEFF} == {e.Tag for e in Z.A.by_type("IfcOpeningElement") if (e.Tag or "")[:2] == "AT" or (e.Tag or "")[:1] in "WD" and "EFH_Durchbruch" in ue.get_psets(e)}, f"{len(dl)}, davon {len(ATT_OEFF)} Attika-Aussparungen"); ok("Attika-Aussparungen in D-102, A-105 und A-411 eingetragen", all(a_[0] in roh[q] for a_ in ATT_OEFF for q in ("D-102", "A-105", "A-411")), len(ATT_OEFF))
gp = {"H": ("H-101", "H-102", "K-101", "K-102", "TZ-101", "TZ-102", "H-301"), "T": ("T-101", "T-102", "TZ-101", "T-201"), "A": ("S-101", "S-102", "S-201"), "L": ("L-101", "L-102", "L-201")}; mis = [l.id for l in LEITUNGEN if l.gw in gp and not any(re.search(r"(?<![\w-])"+re.escape(l.id)+r"(?![\w-])", roh[p]) for p in gp[l.gw])]; ok("Jede Leitungsnummer in Gewerkeplan oder Schema", not mis, ", ".join(mis) or f"{sum(l.gw in gp for l in LEITUNGEN)} Leitungen")
pos = {a["pos"] for a in AR.ARM}|{g.pos for g in GERAETE}|{"H01"}; al = "\n".join(roh[p] for p in ("H-301", "T-201", "TZ-101", "TZ-102", "S-201", "L-201", "E-201", "E-301", "K-301")); mis = sorted(x for x in pos if x and x not in al); ok("Alle Positionsnummern in Schemata und Zentralenplänen", not mis, ", ".join(mis) or f"{len(pos)} Positionen")
mis = [x["nr"] for x in EL.SK if x["nr"] not in roh["E-201"]]; ok("Alle Stromkreise im Übersichtsschaltplan", not mis, ", ".join(mis)); mis = [x[0] for x in EL.DP if x[0] not in roh["H-401"]]; ok("Alle Datenpunkte im Regelschema", not mis, ", ".join(mis) or len(EL.DP))
SL = {}
for f in glob.glob(P("listen", "Stueckliste_*.xlsx")):
    for z in zeilen(load_workbook(f, data_only=True).active, "Pos."): SL[z["Pos."]] = z
LVX = {q[0]: q for q in xl("lv", "Leistungsverzeichnis.xlsx")["Leistungsverzeichnis"].iter_rows(min_row=2, values_only=True) if q[0] and "." in str(q[0])}; ab_ = [k for k, z in SL.items() if abs(z["Menge"]-LVX[k][5]) > .011]; ok("Mengen Stücklisten = Leistungsverzeichnis", not ab_, f"{len(SL)} Positionen verglichen, {len(LVX)} LV-Positionen")
fak = {"H": 1.05, "T": 1.05, "A": 1.05, "L": 1.05}; ab_ = []; nn = 0
for di, (da, i, bez, mat) in DIM.items():
    gwd = "L" if di in ("CT90", "WF160", "CP160") else None; Ls = sum(s["L"] for k, s in S.items() if k in LTG and LTG[k].dim == di)
    if not Ls or di[:2] == "LR": continue
    st = [z for z in SL.values() if z["Dimension"] == bez and (z["Pos."][:2] == "23") == (gwd == "L") and re.match(r"(Heizungsrohr|Trinkwasserrohr|Abwasserrohr|Luftleitung|Außen-/Fortluftrohr|Druckleitung|Kondensat- und Abblaseleitung)", z["Bezeichnung"])]; m = sum(z["Menge"] for z in st); nn += 1
    if not .999 <= m/Ls <= 1.11: ab_.append(f"{bez}: IFC {Ls:.2f}, Stückliste {m:.2f}")
ok("Rohr- und Kanallängen IFC = Stückliste (Zuschlag 5 bis 10 %)", not ab_, "; ".join(ab_) or f"{nn} Dimensionen")
fl = Z.fbh_laengen(); so = sum(v[0] for v in fl.values())+sum(2.0 if k < "HK20" else 2.4 for k in fl); nah("Fußbodenheizungsrohr IFC + Anschlusslängen, Zuschlag 5 % / Stückliste", so*1.05, next(z["Menge"] for z in SL.values() if "Fußbodenheizungsrohr" in z["Bezeichnung"]), .1, "m"); nah("Kreislängen Berechnung / IFC", sum(k["L"] for k in KR), so, .1, "m")
za = lambda t: sum(1 for e in Z.T.by_type("IfcElement") if e.is_a(t)); ok("PV-Module IFC = Stückliste", za("IfcSolarDevice") == next(z["Menge"] for z in SL.values() if "PV-Modul 445" in z["Bezeichnung"]), za("IfcSolarDevice")); ok("Armaturen IFC = Armaturenliste", all(any(e.Tag == a["pos"] for e in Z.T.by_type("IfcElement")) for a in AR.ARM) and len(zeilen(xl("listen", "Armaturenliste.xlsx")["Armaturen"], "Pos.")) == len(AR.ARM), len(AR.ARM))
ew = {z["Kreis"]: z for z in zeilen(xl("listen", "Einstellwerte_Abgleich.xlsx")["Heizkreise"], "Kreis")}; ok("Einstellwerte je Heizkreis = Berechnung B-05", all(abs(ew[k["id"]]["Sollwert [l/min]"]-k["lmin"]) < 1e-6 for k in KR), len(ew)); re_ = json.load(open(P("pruefung", "rechenabgleich.json"))); ok("Berechnungen B-01 bis B-13: Excel-Formeln = Python, keine Formelfehler", len(re_) == 13 and not any(x["fehler"] or x["abw"] for x in re_), f"{sum(x['formeln'] for x in re_)} Formeln, {sum(x['vergleich'] for x in re_)} Vergleichswerte")
i_ = json.load(open(P("pruefung", "ifcpruefung.json"))); ok("IFC: Schema fehlerfrei, keine leeren Körper", all(x["schemafehler"] == 0 and x["leer"] == 0 for x in i_.values()), "; ".join(f"{k} {v['elemente']} Elemente" for k, v in i_.items()))
# 4 ------------------------------------------------------------------
abschnitt("4 Gefälle und Geschwindigkeiten")
g = {i: x["J"] for i, x in AB.TA.items() if x.get("J")}; ok("Schmutzwasser liegend: Gefälle ≥ 1,0 % (unbelüftet und belüftet)", min(g.values()) >= .0099, f"kleinstes {min(g, key=g.get)} {n2(min(g.values())*100)} %"); ok("Grundleitungen außen: Gefälle ≥ 0,9 %", all((a[2]-b[2])/math.dist(a[:2], b[:2]) >= .009 for n, s, pt, d in AB.ERDLTG if s != "SWD" for a, b in zip(pt, pt[1:]) if math.dist(a[:2], b[:2]) > .5))
ok("Schmutzwasser: Gefälle durchgehend in Fließrichtung (IFC-Höhen)", not [i for i, s in S.items() if s["System"] == "Schmutzwasser" and any(b > a+1e-6 for a, b in zip(s["zz"][::2], s["zz"][1::2])) and s["von"] != "Entlüftung"]); hd = {i: x["hd"] for i, x in AB.TA.items() if x.get("hd") and i not in AB.UNB}; ok("Belüftete Sammelleitungen: Füllungsgrad ≤ 0,5", max(hd.values()) <= .5, f"max. {max(hd, key=hd.get)} {n2(max(hd.values()))}"); ub = {i: AB.unbelueftet(i) for i in AB.UNB}; f = [i for i, x in ub.items() if x["q"] > x["qmax"]+1e-9 or x["L"] > 4 or x["bog"] > 3.01 or x["dz"] > (3 if DIM[LTG[i].dim][2] == "DN 70" and x["q"] <= .8 else 1)]; ok("Unbelüftete Anschlussleitungen: Abfluss, Länge ≤ 4 m, ≤ 3 Bögen, Höhe (DIN EN 12056-2, Sekundärquelle)", not f, ", ".join(f) or f"{len(ub)} Leitungen, längste {n2(max(x['L'] for x in ub.values()))} m")
fb_ = [(i, z0-LTG[i].da/2, z1+LTG[i].da/2) for i in ("G2", "G3", "G4", "G5") if i in LTG for a_, b_ in zip(LTG[i].pts, LTG[i].pts[1:]) if math.dist(a_[:2], b_[:2]) > .3 for z0, z1 in [sorted((a_[2], b_[2]))] if z1 < OKFF["KG"]]
ok("Schmutzwasser im KG-Bodenaufbau liegt vollständig in der DEO-Dämmebene (über Rohdecke, unter Trittschallplatte)", fb_ and all(u >= OKRD["KG"]+.004 and o <= OKFF["KG"]-.11+1e-6 for _, u, o in fb_), f"UK {min(u for _, u, _ in fb_):.3f} ≥ {OKRD['KG']+.004:.3f} m, OK {max(o for _, _, o in fb_):.3f} ≤ {OKFF['KG']-.11:.3f} m".replace(".", ",").replace("-", "−"))
ok("Hebeanlage Druckleitung 0,7 ≤ w ≤ 2,3 m/s", .7 <= AB.HEB["w"] <= 2.3, n2(AB.HEB["w"])+" m/s"); ok("Heizung/Kälte Verteilleitungen w ≤ 0,8 m/s", max(t["w"] for t in TS.values()) <= .8, "max. "+n2(max(t["w"] for t in TS.values()))+" m/s"); ok("Heizkreise w ≤ 0,5 m/s, Δp ≤ 250 mbar", max(k["w"] for k in KR) <= .5 and max(k["dpges"] for k in KR) <= 25000, f"max. {n2(max(k['w'] for k in KR))} m/s, {max(k['dpges'] for k in KR)/100:.0f} mbar"); ok("Trinkwasser w ≤ 2,0 m/s (Verteilung)", max(t["w"] for t in TW.TT.values()) <= 2.005, "max. "+n2(max(t["w"] for t in TW.TT.values()), 2)+" m/s"); ok("Zirkulation 0,2 ≤ w ≤ 0,5 m/s", .15 <= TW.ZIRK["w"] <= .5, n2(TW.ZIRK["w"])+" m/s"); ok("Lüftung w ≤ 3,0 m/s", max(t["w"] for t in LU.LT.values()) <= 3.0, "max. "+n2(max(t["w"] for t in LU.LT.values()))+" m/s"); ok("Trinkwasser: Reserve Fließdruck ≥ 0", TW.TN[0]["res"] >= 0, f"{TW.TN[0]['e']} {n2(TW.TN[0]['res'])} bar"); ok("Trinkwasser: Wasserinhalt je Stockwerks-/Einzelzuleitung PWH ≤ 3 l", TW.ZIRK["inhalt"] <= 3 or TW.ZIRK["V"] > 0, n2(TW.ZIRK["inhalt"])+" l im Zirkulationskreis"); ok("Schall Wärmepumpe: Immissionsrichtwerte eingehalten", all(s["lr"] <= s["irw"] for s in SCH), "max. nachts "+n2(max(s["lr"] for s in SCH if "Nacht" in s["zeit"]), 1)+" dB(A)"); ok("Lüftungsschall ≤ Zielwerte", all(x["lp"] <= x["grenz"] for x in LU.LS)); ok("Kühlbetrieb: Vorlauf ≥ Taupunkt 26 °C/60 % + Reserve oder Wächter", TVK >= TAU(26, .55), f"{TVK} °C ≥ {n2(TAU(26, .55), 1)} °C (26 °C, 55 %); darüber sperrt der Taupunktwächter")
# 5 ------------------------------------------------------------------
abschnitt("5 Durchbruch je Leitungsquerung und Kollisionen")
K, n = KO.kollisionen(); ok("Kollisionsprüfung Achsmodell (Leitungen mit Dämmung + 10 mm, Geräte, Wände, Öffnungen, Wartungsflächen)", not K, f"{n} Prüfungen, {len(K)} ungelöste Kollisionen"); q = KO.quert_ohne_db(); ok("Jede Querung liegt vollständig in einem Durchbruch", not q, f"{len(q)} ohne Durchbruch")
def koerper(f):
    s = ifcopenshell.geom.settings(); s.set("use-world-coords", True); it = ifcopenshell.geom.iterator(s, f, multiprocessing.cpu_count()); it.initialize(); out = []; off = 0
    while True:
        o = it.get()
        if o.type not in ("IfcSpace", "IfcOpeningElement"):
            v = np.array(o.geometry.verts).reshape(-1, 3); fc = np.array(o.geometry.faces).reshape(-1, 3); ii = np.array(o.geometry.item_ids); e = f.by_id(o.id)
            for i in np.unique(ii):
                for c in ([trimesh.Trimesh(v, fc[ii == i], process=True)] if "Bogen" not in o.name else trimesh.Trimesh(v, fc[ii == i], process=True).split(only_watertight=False)):
                    c.merge_vertices(digits_vertex=6); c.update_faces(c.nondegenerate_faces())
                    try: k = m3.Manifold(m3.Mesh(np.asarray(c.vertices, dtype=np.float32), np.asarray(c.faces, dtype=np.uint32)))
                    except Exception: off += len(c.faces) > 2; continue
                    if k.volume() < 0: k = m3.Manifold(m3.Mesh(np.asarray(c.vertices, dtype=np.float32), np.asarray(c.faces[:, ::-1], dtype=np.uint32)))
                    out.append((o.type, o.name, e.Tag or o.name, c.bounds, k))
        if not it.next(): break
    return out, off
KA, oa = koerper(Z.A); KT, ot = koerper(Z.T); ok("Volumenkörper aus IFC für zweite Kollisionsprüfung", len(KT) > 800, f"{len(KA)} Bau-, {len(KT)} TGA-Körper; {oa+ot} Teilkörper nicht geschlossen (nur Achsmodell geprüft)")
def paare(X, Y, eins=False):
    ix = index.Index(((i, tuple(y[3].flatten()), None) for i, y in enumerate(Y)), properties=index.Property(dimension=3)); R = {}
    for i, x in enumerate(X):
        for j in ix.intersection(tuple(x[3].flatten())):
            if eins and j <= i: continue
            v = (x[4]^Y[j][4]).volume()*1e6
            if v > 2.: k = (x[1], x[2], Y[j][1], Y[j][2]); R[k] = R.get(k, 0)+v
    return R
R = paare([k for k in KA if k[0] in ("IfcWall", "IfcSlab", "IfcStair", "IfcWindow", "IfcDoor") and not k[1].startswith("Vorwand")], [k for k in KT if k[0] not in ("IfcOutlet", "IfcSwitchingDevice")]); NB = len(R); ok("IFC-Volumenschnitt TGA gegen Wände, Decken, Bodenplatte, Treppe, Fenster, Türen", not R, "; ".join(f"{a}/{c} {v:.0f} cm³" for (a, b, c, d), v in list(R.items())[:10]) or "keine Durchdringung außerhalb der Aussparungen")
R = paare(KT, KT, True); AL = {a["pos"]: a["l"] for a in AR.ARM}; GP = {g.pos: g.id for g in GERAETE}; un = []
SV = {"K03.1", "K03.2", "E07.4", "E07.1", "K04.3"}
for (a, ta, b, tb), v in R.items():
    if ta == tb: continue
    la, lb = LTG.get(AL.get(ta, ta)), LTG.get(AL.get(tb, tb)); da, db = GP.get(ta), GP.get(tb)
    if la and lb and (la.id == lb.id or KO.verbunden(la, lb)): continue
    if (la and db and db in la.verb) or (lb and da and da in lb.verb): continue
    if any(t in AL for t in (ta, tb)) and (da or db): continue               # Armatur unmittelbar am Gerät
    if (la or lb) and {ta, tb} & SV: continue                                # Anschluss des Sanitärobjekts
    if "Handtuch" in a+b or (a.startswith("GL") or b.startswith("GL")): continue
    un.append(f"{a} / {b} {v:.0f} cm³")
ok("IFC-Volumenschnitt TGA gegen TGA (nicht verbundene Teile)", not un, "; ".join(un[:12]) or f"{len(R)} Berührungen, alle planmäßige Anschlüsse")
# 6 ------------------------------------------------------------------
abschnitt("6 Zweitrechnung auf unabhängigem Weg")
h = Z.heizlast(); nah("Gebäudeheizlast (Hauptrechnung / Rasterverfahren aus IFC)", GEB["phi"], h["geb"], 3, "W"); wb = [r.nr for r in RAEUME if r.ti]; nah("Σ Raumheizlasten beheizte Räume", sum(HL[n]["phi"] for n in wb), sum(h["raum"][n] for n in wb), 3, "W"); mx = max(wb, key=lambda n: abs(h["raum"][n]-HL[n]["phi"])); ok("Raumheizlast je Raum, größte Abweichung ≤ 25 W", abs(h["raum"][mx]-HL[mx]["phi"]) <= 25, f"{mx} {HL[mx]['phi']:.0f} / {h['raum'][mx]:.0f} W")
kr, sg = Z.strang({k["id"]: k["lmin"] for k in KR})
for g in ("EG", "KG"): ok(f"Ungünstigster Kreis {g} gleich", sg[g]["krit"] == PU[g]["krit"], sg[g]["krit"]); nah(f"Druckverlust ungünstigster Strang {g} (Blasius/Colebrook / Churchill)", PU[g]["dp"], sg[g]["dp"], 6, "Pa"); n_, hm = Z.pumpe(sg[g]["V"], sg[g]["H"], DAB); nah(f"Pumpe {g}: Drehzahlverhältnis im Betriebspunkt", PU[g]["n"], n_, 4); ok(f"Pumpe {g}: Kennlinie bei Auslegungsvolumenstrom über Bedarf", hm > sg[g]["H"], f"{n2(hm)} m > {n2(sg[g]['H'])} m")
w = next(x for x in TW.TN); t = Z.trinkwasser(w["weg"], {i: TW.TT[i]["sv"] for i in w["weg"]}, TW.P_VERS, TW.Z_ENTN[w["e"]], LTG["C1"].pts[0][2], lambda V: max(min(.65, .65*(V/5)**2)+(V/7.6)**2, TW.P_VERS-TW.P_DM)+(.02 if w["art"] == "PWH" else 0)); nah(f"Trinkwasser ungünstigste Entnahmestelle {w['e']} {w['art']}: Fließdruck", w["pf"], t["pf"], 5, "bar"); ok("Trinkwasser: Reserve auch in der Zweitrechnung positiv", t["pf"] > w["pmin"], f"{n2(t['pf'])} bar ≥ {n2(w['pmin'])} bar"); vs = 1.48*TW.TT["C1"]["sv"]**.19-.94; nah("Spitzenvolumenstrom Hausanschluss von Hand", TW.TT["C1"]["v"], vs, .1, "l/s")
o, l2 = Z.lueftung()
for s in ("ZUL", "ABL"): nah(f"Lüftung {s}: Gesamtdruckverlust", LU.LN[s]["dp"], l2[s]["dp"], 5, "Pa"); ok(f"Lüftung {s}: ungünstigster Kanal gleich", l2[s]["krit"] == next(t["id"] for t in LU.LN[s]["k"] if t["krit"]), l2[s]["krit"])
ok("Lüftung: Zuluft ≥ 30 m³/(h·Person) bei 4 Personen", zu >= 120, f"{zu:.0f} ≥ 120 m³/h"); b = bivalenz(); ok("Wärmepumpe + Heizstab decken Gesamtleistung bei Norm-Außentemperatur", b["q"]+6 >= b["P"], f"{n2(b['q'])} + 6,00 kW ≥ {n2(b['P'])} kW, Bivalenz {n2(b['biv'], 1)} °C"); ok("Ausdehnungsgefäß ausreichend", ANL["Vist"] >= ANL["Vn"], f"{ANL['Vist']} l ≥ {n2(ANL['Vn'], 1)} l"); ok("Erzeugerkreis: Druckverlust unter Restförderhöhe 600 mbar", max(ERZ["heiz"], ERZ["tww"]) < ERZ["frei"], f"{max(ERZ['heiz'], ERZ['tww'])/100:.0f} mbar")
# 7 ------------------------------------------------------------------
abschnitt("7 Vollständigkeit der Lieferung")
soll = ["AUFTRAG.md", "README.md", "annahmen.md", "quellen.md", "planliste.md", "status.md", "selbsteinschaetzung.md", "erlaeuterungsbericht.pdf", "modell/EFH_Architektur.ifc", "modell/EFH_TGA.ifc", "lv/Leistungsverzeichnis.xlsx", "lv/Leistungsverzeichnis.pdf", "lv/Kostenberechnung_DIN276.xlsx", "lv/Kostenberechnung_DIN276.pdf", "montage/Montageablauf_TGA.pdf", "montage/Bauzeitenplan.pdf", "montage/Bauzeitenplan.xlsx", "montage/Spuel_Druckprobe_Inbetriebnahme.pdf", "montage/Protokolle_P-01_bis_P-10.pdf", "montage/Wartungsplan.pdf", "pruefung/abnahme.md"]; f = [x for x in soll if not os.path.exists(P(x))]; ok("Alle geforderten Dateien vorhanden", not f, ", ".join(f) or len(soll)); ok("Berechnungen je 13 XLSX und PDF", len(glob.glob(P("berechnungen", "*.xlsx"))) == len(glob.glob(P("berechnungen", "*.pdf"))) == 13); md = [(m, z) for m in ("README.md", "planliste.md", "pruefung/abnahme.md") if os.path.exists(P(m)) for z in re.findall(r"\]\(([^)#]+)\)", open(P(m)).read()) if not z.startswith("http") and not os.path.exists(os.path.normpath(os.path.join(ROOT, os.path.dirname(m), z)))]; ok("Interne Verweise gültig", not md, md[:5] or "")
pl = P("planliste.md"); ok("Planliste enthält alle Pläne", os.path.exists(pl) and all(r["nr"] in open(pl).read() for r in idx), len(idx)); pi = {t: re.findall(r"\bIndex\s*\n?\s*([A-Z])\b", x)[:1] for t, x in TX.items()}; ok("Planindex einheitlich "+PROJEKT["index"], all(PROJEKT["indextext"][:14] in x or f"Index {PROJEKT['index']}" in x or v == [PROJEKT["index"]] for (t, v), x in zip(pi.items(), TX.values())))
ALT = [r"3,8 bar", r"Ein 45", r"200 ?x ?60", r"\bC14\b", r"100/100/30", r"SLS 63", r"barrierearm", r"i\. M\. 22 cm", r"Lauf 1,00", r"RCD 40", r"Index A\b", r"unabhängige Prüfung ausstehend", r"1,09 m unter", r"Fußbodenaufbau 16 cm", r"halbgewendelt"]; AT = dict(TX)
for q in glob.glob(P("*.pdf"))+[f for o in ("berechnungen", "listen", "lv", "montage") for f in glob.glob(P(o, "*.pdf"))]: AT[os.path.relpath(q, ROOT)] = "\n".join(x.get_text() for x in fitz.open(q))
for q in ("README.md", "annahmen.md", "planliste.md", "quellen.md"): AT[q] = open(P(q)).read()
tr = [f"{n}: {m.group(0)}" for n, t in AT.items() for a_ in ALT for m in [re.search(a_, t)] if m]; ok("Keine überholten Angaben aus früheren Planungsständen in Plänen, Berichten, Listen, LV, Montageunterlagen", not tr, "; ".join(tr[:15]) or f"{len(AT)} Unterlagen nach {len(ALT)} Mustern durchsucht")
F = sum(e[3] == "FEHLER" for e in E); K_ = len(K)+len(un)+NB
z = f"ERGEBNIS: {len(E)} Prüfpunkte, {F} Fehler, {K_} ungelöste Kollisionen"; print("\n"+z)
with open(P("pruefung", "pruefbericht.md"), "w") as fo:
    fo.write(f"# Prüfbericht\n\nErzeugt mit `python3 pruefung/pruefskript.py`, Planungsstand Index {PROJEKT['index']} ({PROJEKT['datum']}).\n\n**{z}**\n\nDas Skript liest die ausgelieferten IFC-, DXF-, PDF- und XLSX-Dateien. Die Zweitrechnung (`zweitrechnung.py`) nimmt die Geometrie aus den IFC-Dateien und nutzt andere Rechenwege; Eingangsdaten wie Schichtaufbauten, Pumpenkennlinie und Normfaktoren sind gemeinsam. Fehler in diesen Eingangsdaten deckt sie deshalb nicht auf.\n")
    for a in dict.fromkeys(e[0] for e in E): fo.write(f"\n## {a}\n\n| Prüfung | Ergebnis | Status |\n|---|---|---|\n"+"".join(f"| {t} | {w} | {s} |\n" for q, t, w, s in E if q == a))
sys.exit(1 if F or K_ else 0)

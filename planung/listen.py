"""Listen (XLSX + PDF): Stücklisten, Durchbrüche, Fenster/Türen, Raumbuch, Armaturen, Leitungen, Stromkreise, Datenpunkte, Einstellwerte; LV und Kosten."""
from .mengen import *
from .rechenbuch import *
from .buch_var import rettung
from .ausstattung import achsbezug
from .fbh import KR, KK, raumbilanz
from .hydraulik import PU
from . import lueftung as LU, trinkwasser as TW_, hydraulik as HY, elektro as EL
from .koordination import DECKEN
def xl(ordner, datei, nr, titel, bl, hin=(), quer=True, neu=False):
    """bl: [(Blatt, Kopf, Zeilen, rel. Breiten, rechtsbündige Spalten)]"""
    wb = Workbook(); wb.remove(wb.active); S = [P(f"{nr}  {titel}", "h1")]+[P(h) for h in hin]
    for n, K, Z, br, re_ in bl:
        w = wb.create_sheet(n[:31]); w.cell(1, 1, f"{nr} {titel} – {n}").font = Font(bold=True, size=12); w.cell(2, 1, f"{PROJEKT['name']} · Index {PROJEKT['index']} · {PROJEKT['datum']}").font = Font(italic=True, color="666666")
        for j, k in enumerate(K): c = w.cell(4, j+1, k); c.font = Font(bold=True); c.fill = FILL_H; c.border = RD; c.alignment = Alignment(wrap_text=True, vertical="top"); w.column_dimensions[gl(j+1)].width = max(6, br[j]*1.25)
        for i, z in enumerate(Z):
            for j, v in enumerate(z):
                if hasattr(v, "dtype"): v = float(v)
                c = w.cell(5+i, j+1, v); c.border = RD; c.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(v, float): c.number_format = "0.00"
        w.freeze_panes = "A5"; w.auto_filter.ref = f"A4:{gl(len(K))}{4+len(Z)}"; w.page_setup.orientation = "landscape"; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True; w.print_title_rows = "4:4"
        S += ([P(n, "h2")] if len(bl) > 1 else [])+[tab([K]+[[zahl(v) if isinstance(v, float) else str(v) if v is not None else "" for v in z] for z in Z], br, 264 if quer else 177, re_), Spacer(1, 6)]
    wb.save(pfad(ordner, datei+".xlsx")); pdf(pfad(ordner, datei+".pdf"), nr, titel, S, quer); return pfad(ordner, datei+".xlsx")
def stuecklisten():
    for i, (t, d) in enumerate((("20", "Heizung_Kuehlung"), ("21", "Trinkwasser_Sanitaer"), ("22", "Entwaesserung"), ("23", "Lueftung"), ("24", "Elektro_PV_MSR"), ("25", "Durchbrueche_Abschottung"))):
        xl("listen", f"Stueckliste_{d}", f"ST-{t}", f"Stückliste {TITEL[t]}", [("Stückliste", ["Pos.", "Bezeichnung", "Dimension", "Menge", "Einh.", "Fabrikat / Typ (Leitfabrikat)", "Einbauort / Herkunft der Menge"], [[p.nr, p.kurz, p.dim, p.menge, p.einh, p.fab or "nach Wahl, gleichwertig", ", ".join(dict.fromkeys(a for a, _ in p.ansatz if a))[:170]] for p in POS if p.titel == t], (9, 44, 20, 10, 7, 44, 54), (3,))], ["Mengen aus dem Leitungsmodell und den Ausstattungslisten; identisch mit LV-Titel "+t+". Artikelnummern sind nur angegeben, wo sie belegt sind; Bestellung erst nach Abgleich mit den aktuellen Herstellerunterlagen."])
def listen():
    BTN = {"DK": "Decke über KG", "DA": "Dachdecke"}; Z = []
    for d in DB:
        w = d["wo"] == "W"; ax = achsbezug(d["x"], d["y"]); g = d["g"]; aw = d["bt"].startswith("KG-AW")
        if d["bt"] == "DK": ab, bs = "–", "Mineralwolle > 1000 °C, Vergussmörtel; Rauch- und Schallschutz"
        elif d["bt"] == "DA": ab, bs = "Dampfsperre und Abdichtung mit Manschette, Detail A-406", "Mineralwolle > 1000 °C"
        elif aw: ab, bs = "Ringraumdichtung W1.1-E + PMBC-Anschluss, Detail A-406", "–"
        else: ab, bs = "–", "Mineralwolle, beidseitig entkoppelt verspachteln"
        Z.append([d["nr"], BTN.get(d["bt"], d["bt"]), g, d["art"], f"Ø {d['b']*1000:.0f}" if d["art"] == "Kernbohrung" else f"{d['b']*100:.0f} x {d['h']*100:.0f} cm", d["gw"], ", ".join(d["ltg"]), "; ".join(ax), round(d["uk"]-OKFF[g], 3) if w else "–", round(d["z"]-OKFF[g], 3) if w else "–", f"{d['t']*100:.1f}".replace(".", ","), ab, bs, "ja" if d["trag"] else "nein", ""])
    xl("listen", "Durchbruchsliste", "DL-01", "Durchbruchs- und Schlitzliste", [("Durchbrüche", ["Nr.", "Bauteil", "Geschoss", "Art", "Größe", "Gewerk", "Leitungen", "Lage zu Achsen (Mitte)", "UK über OKFF [m]", "Achse über OKFF [m]", "Dicke [cm]", "Abdichtung", "Brand-/Schallschutz", "Freigabe TWP nötig", "Freigabe (Datum/Unterschrift)"], Z, (8, 14, 8, 15, 14, 9, 17, 27, 10, 10, 8, 32, 27, 10, 18), (8, 9, 10))], ["Lage siehe Pläne D-101 bis D-103. Kein Durchbruch in tragenden Bauteilen ohne Freigabe des Tragwerksplaners. Senkrechte oder waagerechte Schlitze in tragenden KS-Wänden sind nicht vorgesehen; alle Leitungen laufen in Vorwänden, Schächten, Fußbodenaufbau oder unter der Decke."])
    ue = {}
    for r, q, t in LU.UEB:
        for m in re.findall(r"T\d\d", t): ue[m] = max(ue.get(m, 0), LU.spalt(q))
    kopf = ["Nr.", "Raum/Wand", "Art", "Rohbaubreite [m]", "Rohbauhöhe [m]", "Brüstung [m]", "Fläche [m²]", "Uw/UD [W/(m²K)]", "g", "Anschlag", "Anforderung", "Sonnenschutz", "Bemerkung"]; F = [[o.id, o.wand, o.bez, o.b, o.hoehe, float(o.br), round(o.b*o.hoehe, 2), {"F": .80, "FT": .80, "HT": 1.0, "LS": .90}[o.art], .5 if o.art in ("F", "FT", "LS") else "–", {"L": "links", "R": "rechts"}.get(o.anschlag, o.anschlag or "–"), "Rw ≥ 35 dB, RC 2 N" if o.art != "LS" else "RC 2 N, Rost gesichert", "Raffstore" if o in raf else "–", "Rettungsfenster" if o.id in [x["id"] for x in rettung() if x["nr"] != "E02"] else ""] for o in OEFFNUNGEN if o.w.typ == "AW"]
    T = [[o.id, o.wand, o.bez, o.b, o.hoehe, round(o.b-.075, 3) if o.art == "IT" else "–", {"L": "links", "R": "rechts"}.get(o.anschlag, "–") if o.art == "IT" else "–", f"{math.ceil(ue[o.id])} mm" if o.id in ue else "7 mm üblich", "T30-RS (Empfehlung), Schwelle 3 cm" if o.id == "T26" else "Feuchtraum, Klimaklasse II" if o.id in ("T05", "T06", "T27", "T23") else "Klimaklasse I"] for o in OEFFNUNGEN if o.art in ("IT", "DG")]
    xl("listen", "Fenster-Tuerliste", "FT-01", "Fenster- und Türliste", [("Fenster und Haustür", kopf, F, (7, 13, 32, 10, 10, 9, 9, 10, 6, 9, 24, 12, 18), (3, 4, 5, 6, 7)), ("Innentüren", ["Nr.", "Wand", "Art", "Rohbaubreite [m]", "Rohbauhöhe [m]", "lichtes Zargenmaß ca. [m]", "Anschlag", "Bodenluft für Überströmung", "Ausführung"], T, (7, 13, 36, 12, 12, 14, 10, 18, 34), (3, 4, 5))], ["Rohbaumaße sind vor Bestellung am Bau aufzunehmen. Bodenluft gemessen ab OK fertiger Belag, Grundlage B-09."])
    hl = {x["nr"]: x for x in raumbilanz()}
    R = [[r.nr, r.name, r.nutz, r.nrf, r.lh, "–" if r.ti is None else r.ti, r.belag, ("Fliesen Nassbereich, sonst Kalkzementputz" if r.nr in ("E06", "E07", "K04") else "Gipsputz Q2, Anstrich"), "Spachtelung Q3, Anstrich" if r.nr != "K02" else "Beton glatt", ("+" if r.zul else "")+(f"{r.zul:.0f} ZUL" if r.zul else f"−{r.abl:.0f} ABL" if r.abl else "–"), max(round(hl[r.nr]["soll"]), 0) if r.nr in hl else "–", ", ".join(k["id"] for k in KR if k["r"].nr == r.nr) or "–", ", ".join(s["name"].split(",")[0] for s in SAN if s["raum"] == r.nr) or "–", ", ".join(f"{n} x {SY[k]}" for k, n in Counter(e[1] for e in EI if e[0] == r.nr).items()) or "–"] for r in RAEUME]
    xl("listen", "Raumbuch", "RB-01", "Raumbuch", [("Räume", ["Raum", "Bezeichnung", "DIN 277", "NRF [m²]", "lichte Höhe [m]", "θi [°C]", "Boden", "Wand", "Decke", "Luft [m³/h]", "Heizlast [W]", "Heizkreise", "Sanitär", "Elektro"], R, (8, 17, 8, 8, 8, 6, 19, 20, 16, 9, 10, 13, 27, 44), (3, 4, 5, 10))])
    xl("listen", "Armaturenliste", "AR-01", "Armaturen- und Geräteliste mit Positionsnummern", [("Geräte", ["Pos.", "Gerät", "Fabrikat / Typ", "Abmessung B x T x H [mm]", "OK über OKFF [m]"], [["H01", "Wärmepumpe Außeneinheit", "Vaillant aroTHERM plus VWL 35/8.1 A 230 V", "1100 x 450 x 765", "außen"]]+[[g.pos, g.name, g.typ or "–", f"{(g.box[3]-g.box[0])*1000:.0f} x {(g.box[4]-g.box[1])*1000:.0f} x {(g.box[5]-g.box[2])*1000:.0f}", round(g.box[5]-(OKFF["EG"] if g.box[2] > -.2 else OKFF["KG"]), 3)] for g in GERAETE], (8, 46, 50, 28, 14), (4,)), ("Armaturen", ["Pos.", "Armatur", "Dimension", "Leitung", "Zweck", "Lage x/y [m]", "Höhe über OKFF [m]"], [[a["pos"], a["name"], a["dn"], a["l"], a["bem"], f"{f(a['p'][0])} / {f(a['p'][1])}", round(a["p"][2]-(OKFF["EG"] if a["p"][2] > -.2 else OKFF["KG"]), 2)] for a in ARM], (8, 34, 14, 12, 50, 16, 12), (6,))], ["Positionsnummern gelten einheitlich in Anlagenschema H-201/H-301, Plan TZ-101, Stücklisten und Wartungsplan. Koordinaten beziehen sich auf die Südwestecke der Rohbau-Außenwand."])
    xl("listen", "Leitungsliste", "LL-01", "Leitungsliste mit Dimension, Länge und Höhenlage", [("Leitungen", ["Leitung", "Gewerk", "System", "von", "nach", "Dimension", "Dämmung [mm]", "Länge [m]", "Bögen 90°", "V̇", "Achse tiefster/höchster Punkt [m]", "Bemerkung"], [[l.id, l.gw, SYS[l.sys][0] if isinstance(SYS[l.sys], (tuple, list)) else l.sys, l.von, l.nach, DIM[l.dim][2], round(l.iso*1000) or "–", l.L, l.boegen, "–" if not l.v else (f"{f(l.v, 0)} m³/h" if l.gw == "L" else f"{f(l.v, 3)} l/s"), f"{kote(min(p[2] for p in l.pts))} / {kote(max(p[2] for p in l.pts))}", l.bem] for l in LEITUNGEN], (9, 7, 22, 20, 20, 16, 9, 9, 8, 12, 24, 28), (7, 8))], ["Höhen auf ±0,00 = OKFF EG bezogen, Rohrachse. Dämmdicke 0 bedeutet ohne Wärmedämmung (Schallentkopplung nach Herstellervorgabe)."])
    xl("listen", "Stromkreisliste", "SK-01", "Stromkreisliste", [("Stromkreise", ["Kreis", "Bezeichnung", "P [kW]", "Phasen", "LS", "Fehlerstromschutz", "Leitung", "Länge [m]", "I_B [A]", "ΔU [%]"], [[x["nr"], x["bez"], x["p"], x["ph"], x["ls"], x["rcd"], x["ltg"], x["l"], x["i"], x["du"]] for x in SK], (7, 52, 9, 8, 9, 34, 18, 9, 9, 9), (2, 7, 8, 9)), ("Einbauorte", ["Raum", "Art", "Kreis", "x [m]", "y [m]", "Höhe über OKFF [m]"], [[e[0], SY[e[1]], e[5], e[2], e[3], float(e[4]) if e[4] else "Decke"] for e in EI], (8, 30, 10, 10, 10, 18), (3, 4))])
    xl("listen", "Datenpunkte", "DP-01", "Datenpunktliste und Reglerwerte", [("Datenpunkte", ["Nr.", "Bezeichnung", "Art", "Geber / Ort", "Funktion / Verarbeitung"], [list(x) for x in EL.DP], (7, 40, 10, 45, 70), ()), ("Reglerwerte", ["Funktion", "Einstellwert (Anfangswert)", "Bemerkung"], [["Heizkurve HK1/HK2", "32 °C bei −9,3 °C, 24 °C bei +15 °C", "nach erster Heizperiode absenken"], ["Heizgrenze", "15 °C Außentemperatur (24-h-Mittel)", ""], ["Kühlfreigabe", "Außentemperatur > 22 °C und Raum E01 > 24,5 °C", "nur HK1"], ["Kühl-Vorlauf", "18 °C, mindestens Taupunkt + 2 K", "Taupunktwächter M08 schaltet hardwareseitig ab"], ["Trinkwasserspeicher", "Ein 45 °C, Aus 50 °C", "Sperre Heizung während Ladung"], ["Thermische Desinfektion", "wöchentlich 60 °C (Heizstab)", "Verbrühschutz an allen Entnahmestellen"], ["Zirkulation", "Taster/Zeit, höchstens 3 h/d", ""], ["Temperaturwächter FBH", "50 °C", "M09/M10 Pumpe aus"], ["Heizstab", "Freigabe unter Bivalenzpunkt −7 °C, Stufe 2 kW", "rechnerischer Bedarf 0,32 kW"], ["Leistungsbegrenzung § 14a EnWG", "≥ 4,2 kW", "Steuerbox"], ["Raffstore", "Schließen ab 150 W/m² oder 24 °C Raumtemperatur", "Windwächter öffnet"]], (34, 60, 60), ())])
    xl("listen", "Einstellwerte_Abgleich", "EW-01", "Einstellwerte hydraulischer und lufttechnischer Abgleich", [("Heizkreise", ["Kreis", "Raum", "Bezeichnung", "Länge [m]", "Sollwert [l/min]", "Skala [l/min]", "Δp Regulierventil [mbar]", "kv [m³/h]", "Stellung", "Istwert", "Datum/Kürzel"], [[k["id"], k["r"].nr, k["r"].name, k["L"], k["lmin"], round(k["lmin"]*20)/20, k["dpdros"]/100, k["kv"], "voll offen (ungünstigster Kreis)" if k["unguenst"] else "drosseln", "", ""] for k in KR], (7, 7, 18, 10, 10, 10, 13, 10, 26, 10, 14), (3, 4, 5, 6, 7)), ("Pumpen", ["Pumpe", "V̇ [m³/h]", "H [m]", "Regelart", "Ist", "Datum/Kürzel"], [["PG1 HK1 EG", PU["EG"]["V"], PU["EG"]["H"], "Δp-c", "", ""], ["PG2 HK2 KG", PU["KG"]["V"], PU["KG"]["H"], "Δp-c", "", ""], ["Zirkulation", TW_.ZIRK["V"], TW_.ZIRK["H"], "Festdrehzahl kleinste Stufe", "", ""]], (24, 12, 12, 30, 14, 20), (1, 2)), ("Lüftung", ["Leitung", "Raum", "Soll [m³/h]", "Drossel am Verteiler [Pa]", "Ist [m³/h]", "Datum/Kürzel"], [[t["id"], LTG[t["id"]].nach if t["sys"] == "ZUL" else LTG[t["id"]].von, float(t["v"]), t["drossel"], "", ""] for s in ("ZUL", "ABL") for t in LU.LN[s]["k"]], (12, 12, 14, 24, 16, 22), (2, 3))], ["Grundlage B-05, B-07 und B-09. Abweichung am Durchflussmesser höchstens ±10 % vom Sollwert, bei Kreisen unter 0,5 l/min ±0,05 l/min."])
def neuber(p):
    d = tempfile.mkdtemp(); subprocess.run(["soffice", "--headless", "--norestore", f"-env:UserInstallation=file://{d}/lo", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", d+"/o", p], check=True, capture_output=True, timeout=300); shutil.copy(os.path.join(d, "o", os.path.basename(p)), p); shutil.rmtree(d); return load_workbook(p, data_only=True)
def _me(wb):
    w = wb.create_sheet("Mengenermittlung"); w.append(["Pos.", "Ansatz / Bauteil", "Rechenansatz", "Wert", "Einheit"]); r = 2; ref = {}
    for p in POS:
        a = r
        for t, e in p.ansatz: w.cell(r, 1, p.nr); w.cell(r, 2, t or p.kurz); w.cell(r, 3, e.replace(".", ",").replace("*", " x ")); w.cell(r, 4, "="+e).number_format = "0.000"; w.cell(r, 5, p.einh); r += 1
        ref[p.nr] = f"SUM(Mengenermittlung!$D${a}:$D${r-1})"
    for c, b in zip("ABCDE", (10, 44, 60, 12, 8)): w.column_dimensions[c].width = b
    for c in w[1]: c.font = Font(bold=True); c.fill = FILL_H
    w.freeze_panes = "A2"; return ref
VB = ["Gegenstand: Neubau eines freistehenden Einfamilienhauses mit Keller, 48167 Münster (Musterprojekt, fiktives Grundstück). Grundlage sind die Pläne nach planliste.md, die Berichte B-01 bis B-13 und die Listen im Ordner listen/.",
      "Es gelten VOB/B und VOB/C (ATV DIN 18299 und die gewerkespezifischen ATV) in der bei Angebotsabgabe gültigen Fassung, soweit wirksam vereinbart. Bei Verbraucherbauverträgen sind §§ 650i ff. BGB zu beachten.",
      "Genannte Fabrikate sind Leitfabrikate zur Festlegung der Planungsqualität; gleichwertige Produkte sind zugelassen, wenn Leistungsdaten, Abmessungen und Anschlüsse nachgewiesen werden. Folgeänderungen trägt, wer abweicht.",
      "Mengen sind aus dem Modell ermittelt und im Blatt Mengenermittlung nachvollziehbar. Abgerechnet wird nach Aufmaß. Bewehrungsmengen sind Annahmen bis zur Tragwerksplanung.",
      "Der Auftragnehmer prüft Pläne und Vorleistungen vor Ausführung und meldet Bedenken schriftlich. Durchbrüche in tragenden Bauteilen nur nach Freigabe durch den Tragwerksplaner."]
def lv():
    wb = Workbook(); v = wb.active; v.title = "Vorbemerkungen"; v.column_dimensions["A"].width = 130; v["A1"] = "LV-01 Leistungsverzeichnis Neubau Einfamilienhaus mit Keller"; v["A1"].font = Font(bold=True, size=14)
    for i, t in enumerate(VB, 3): v.cell(i, 1, f"{i-2}. {t}").alignment = Alignment(wrap_text=True)
    w = wb.create_sheet("Leistungsverzeichnis"); K = ["Pos.", "Kurztext", "Langtext", "Leitfabrikat / Typ", "Dimension", "Menge", "Einheit", "EP netto [€]", "GP netto [€]", "KG DIN 276"]; w.append(K); ref = _me(wb); r = 2; Z = {}
    for t in sorted(TITEL):
        w.cell(r, 1, t).font = Font(bold=True); w.cell(r, 2, TITEL[t]).font = Font(bold=True); r += 1; a = r
        for p in POS:
            if p.titel != t: continue
            for j, x in enumerate([p.nr, p.kurz, p.lang, p.fab, p.dim, f"=ROUND({ref[p.nr]},2)", p.einh, None, f'=IF(H{r}="","",ROUND(F{r}*H{r},2))', p.kg]): c = w.cell(r, j+1, x); c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = RD
            w.cell(r, 6).number_format = w.cell(r, 9).number_format = "#,##0.00"; w.cell(r, 8).fill = FILL_E; r += 1
        w.cell(r, 2, f"Summe Titel {t}").font = Font(bold=True); w.cell(r, 9, f"=SUM(I{a}:I{r-1})").number_format = "#,##0.00"; Z[t] = r; r += 2
    z = wb.create_sheet("Zusammenstellung"); z.append(["Titel", "Bezeichnung", "Summe netto [€]"]); [z.append([t, TITEL[t], f"=Leistungsverzeichnis!I{Z[t]}"]) for t in sorted(TITEL)]; n = len(TITEL)+1; z.append(["", "Angebotssumme netto", f"=SUM(C2:C{n})"]); z.append(["", "Umsatzsteuer 19 %", f"=C{n+1}*0.19"]); z.append(["", "Angebotssumme brutto", f"=C{n+1}+C{n+2}"])
    for c, b in zip("ABCDEFGHIJ", (9, 38, 70, 34, 18, 11, 8, 12, 13, 9)): w.column_dimensions[c].width = b
    for q in (w, z):
        for c in q[1]: c.font = Font(bold=True); c.fill = FILL_H
        q.freeze_panes = "A2"
    z.column_dimensions["B"].width = 50; z.column_dimensions["C"].width = 18; p_ = pfad("lv", "Leistungsverzeichnis.xlsx"); wb.save(p_); wv = neuber(p_); m = {q[0].value: q[5].value for q in wv["Leistungsverzeichnis"].iter_rows(min_row=2) if q[0].value and "." in str(q[0].value)}; ab = [(p.nr, m[p.nr], p.menge) for p in POS if abs(m[p.nr]-round(p.menge, 2)) > .0101]; print("LV", len(POS), "Positionen, Mengenabweichung", ab)
    S = [P("LV-01  Leistungsverzeichnis", "h1"), P("Vorbemerkungen", "h2")]+[P(f"{i}. {t}") for i, t in enumerate(VB, 1)]
    for t in sorted(TITEL): S += [P(f"Titel {t}  {TITEL[t]}", "h2"), tab([["Pos.", "Leistung", "Menge", "Einh.", "EP netto €", "GP netto €"]]+[[p.nr, p.kurz+". "+p.lang+(f" Leitfabrikat: {p.fab}." if p.fab else ""), zahl(p.menge), p.einh, "........", "........"] for p in POS if p.titel == t], (9, 92, 12, 7, 13, 14), 177, (2,))]
    pdf(pfad("lv", "Leistungsverzeichnis.pdf"), "LV-01", "Leistungsverzeichnis", S)
KGT = {"300": "Bauwerk – Baukonstruktionen", "310": "Baugrube/Erdbau", "320": "Gründung, Unterbau", "330": "Außenwände/vertikale Baukonstruktionen, außen", "340": "Innenwände/vertikale Baukonstruktionen, innen", "350": "Decken/horizontale Baukonstruktionen", "360": "Dächer", "390": "Sonstige Maßnahmen für Baukonstruktionen", "400": "Bauwerk – Technische Anlagen", "410": "Abwasser-, Wasser-, Gasanlagen", "420": "Wärmeversorgungsanlagen", "430": "Raumlufttechnische Anlagen", "440": "Elektrische Anlagen", "450": "Kommunikations-, sicherheitstechnische Anlagen", "480": "Gebäude- und Anlagenautomation", "500": "Außenanlagen und Freiflächen", "530": "Oberbau, Deckschichten", "540": "Baukonstruktionen/technische Anlagen Außen", "570": "Vegetationsflächen"}
def kosten():
    wb = Workbook(); w = wb.active; w.title = "Kostenberechnung"; ref = _me(wb); p1 = wb.create_sheet("Positionen"); p1.append(["Pos.", "KG", "Kurztext", "Menge", "Einheit", "EP netto Annahme [€]", "GP netto [€]"])
    for i, p in enumerate(POS, 2):
        for j, x in enumerate([p.nr, int(p.kg), p.kurz, f"=ROUND({ref[p.nr]},2)", p.einh, p.ep, f"=D{i}*F{i}"]): c = p1.cell(i, j+1, x); c.number_format = "#,##0.00" if j in (3, 5, 6) else "General"
        p1.cell(i, 6).fill = FILL_E
    N = len(POS)+1; w.append(["KD-01 Kostenberechnung nach DIN 276:2018-12, 3. Ebene Bauwerk"]); w.append(["Preisstand 4. Quartal 2026, Einheitspreise sind Annahmen des Planers, keine Angebote. Unsicherheit ± 20 %."]); w.append([]); w.append(["KG", "Bezeichnung", "netto [€]", "brutto 19 % [€]", "€/m² BGF brutto", "unterer Wert −20 %", "oberer Wert +20 %"]); r = 5; zz = {}
    for g in ("300", "400", "500"):
        ks = [k for k in sorted(KGT) if k[0] == g[0] and k != g]; w.cell(r, 1, int(g)); w.cell(r, 2, KGT[g]); w.cell(r, 3, f"=SUM(C{r+1}:C{r+len(ks)+1})"); zz[g] = r; [setattr(w.cell(r, c), "font", Font(bold=True)) for c in range(1, 8)]; r += 1
        for k in ks: w.cell(r, 1, int(k)); w.cell(r, 2, KGT[k]); w.cell(r, 3, f"=SUMIF(Positionen!$B$2:$B${N},A{r},Positionen!$G$2:$G${N})"); r += 1
        w.cell(r, 1, g+" Z"); w.cell(r, 2, "Nicht erfasste Nebenleistungen und Kleinteile (Zuschlag 8 %)"); w.cell(r, 3, f"=0.08*SUM(C{r-len(ks)}:C{r-1})"); r += 1
    bk = f"(C{zz['300']}+C{zz['400']})"
    for g, n, fo in (("100", "Grundstück", 0), ("200", "Vorbereitende Maßnahmen: Hausanschlüsse, Baukostenzuschüsse (Annahme)", 14000), ("600", "Ausstattung (Küche, Möbel: nicht enthalten)", 0), ("700", "Baunebenkosten 18 % aus KG 300 + 400", f"=0.18*{bk}"), ("800", "Finanzierung (nicht enthalten)", 0)): w.cell(r, 1, int(g)); w.cell(r, 2, n); w.cell(r, 3, fo); zz[g] = r; [setattr(w.cell(r, c), "font", Font(bold=True)) for c in range(1, 8)]; r += 1
    w.cell(r, 2, "Bauwerkskosten KG 300 + 400"); w.cell(r, 3, "="+bk); rb = r; r += 1; w.cell(r, 2, "Gesamtkosten KG 200 bis 700 ohne Grundstück, Ausstattung, Finanzierung"); w.cell(r, 3, "="+"+".join(f"C{zz[g]}" for g in ("200", "300", "400", "500", "700"))); rg = r
    for q in range(5, r+1): w.cell(q, 4, f"=C{q}*1.19"); w.cell(q, 5, f"=D{q}/{sum(BGF.values()):.2f}"); w.cell(q, 6, f"=D{q}*0.8"); w.cell(q, 7, f"=D{q}*1.2"); [setattr(w.cell(q, c), "number_format", "#,##0") for c in range(3, 8)]
    for q in (rb, rg):
        for c in range(1, 8): w.cell(q, c).font = Font(bold=True); w.cell(q, c).fill = FILL_R
    r += 2; k = wb.create_sheet("Plausibilität"); unt, ob = BGF["EG"]*2400+BGF["KG"]*600, BGF["EG"]*3400+BGF["KG"]*950
    for z in (["Vergleich mit Kennwerten aus frei zugänglichen Sekundärquellen (keine BKI-Originalwerte)", "", "", ""], ["Ansatz", "unterer Wert", "oberer Wert", "Einheit"], ["Kennwert oberirdisch KG 300+400 brutto", 2400, 3400, "€/m² BGF"], ["Kennwert Keller brutto", 600, 950, "€/m² BGF"], ["BGF EG", BGF["EG"], BGF["EG"], "m²"], ["BGF KG", BGF["KG"], BGF["KG"], "m²"], ["Kosten aus Kennwert", "=B3*B5+B4*B6", "=C3*C5+C4*C6", "€"], ["Kostenberechnung KG 300+400 brutto", f"=Kostenberechnung!D{rb}", f"=Kostenberechnung!D{rb}", "€"]): k.append(z)
    k.column_dimensions["A"].width = 60
    for c in "BC": k.column_dimensions[c].width = 16
    for c, b in zip("ABCDEFG", (9, 66, 14, 16, 16, 18, 18)): w.column_dimensions[c].width = b
    w["A1"].font = Font(bold=True, size=13)
    for c in w[4]: c.font = Font(bold=True); c.fill = FILL_H
    for c, b in zip("ABCDEFG", (10, 7, 52, 12, 9, 16, 15)): p1.column_dimensions[c].width = b
    for c in p1[1]: c.font = Font(bold=True); c.fill = FILL_H
    p_ = pfad("lv", "Kostenberechnung_DIN276.xlsx"); wb.save(p_); wv = neuber(p_); a = wv["Kostenberechnung"]; pv = wv["Plausibilität"]
    T = [["KG", "Bezeichnung", "netto [€]", "brutto [€]", "€/m² BGF", "−20 % brutto", "+20 % brutto"]]+[[str(a.cell(q, 1).value or ""), a.cell(q, 2).value]+[zahl(a.cell(q, c).value, 0) for c in range(3, 8)] for q in range(5, rg+1)]
    br = a.cell(rb, 4).value; ges = a.cell(rg, 4).value; tk = [["Titel", "Bezeichnung", "netto [€]"]]+[[t, TITEL[t], zahl(s, 0)] for t, s in sorted(titel_summe().items())]
    S = [P("KD-01  Kostenberechnung nach DIN 276", "h1"), P(f"Preisstand 4. Quartal 2026. Einheitspreise sind Annahmen des Planers auf Basis üblicher Größenordnungen, keine Angebote und keine BKI-Werte. Unsicherheit ± 20 %."), P(f"Bauwerkskosten KG 300 + 400: {zahl(br, 0)} € brutto; Gesamtkosten KG 200 bis 700 ohne Grundstück: {zahl(ges, 0)} € brutto (Spanne {zahl(ges*.8, 0)} bis {zahl(ges*1.2, 0)} €)."), tab(T, (8, 60, 14, 14, 12, 15, 15), 177, (2, 3, 4, 5, 6)), P("Plausibilität", "h2"), P(f"Kennwerte aus frei zugänglichen Quellen (oberirdisch 2.400 bis 3.400 €/m² BGF, Keller 600 bis 950 €/m² BGF) ergeben {zahl(pv['B7'].value, 0)} bis {zahl(pv['C7'].value, 0)} €. Die Kostenberechnung liegt bei {zahl(br, 0)} €."+(" Sie liegt innerhalb der Spanne." if pv["B7"].value <= br <= pv["C7"].value else " Sie liegt außerhalb der Spanne; die Einheitspreise sind im Zuge der Ausschreibung besonders zu prüfen.")), P("Wesentliche Kostenrisiken: Baugrund und Bodenverwertung, Bewehrungsgehalt nach geprüfter Statik, Fassaden- und Fensterqualität, Bemusterung Sanitär, Preisentwicklung bis Vergabe, Versickerungsgenehmigung."), P("Aufteilung nach Titeln", "h2"), tab(tk, (10, 80, 20), 177, (2,))]
    pdf(pfad("lv", "Kostenberechnung_DIN276.pdf"), "KD-01", "Kostenberechnung", S); print("Kosten 300+400 brutto", round(br), "gesamt", round(ges), "Kennwert", round(pv["B7"].value), round(pv["C7"].value)); return br, ges
def alle(): stuecklisten(); listen(); lv(); return kosten()
if __name__ == "__main__": alle()

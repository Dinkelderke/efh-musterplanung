"""pruefung/abnahme.md: jeder Punkt der Lieferliste und des Leistungsumfangs mit Datei und Status. Die Existenz der Dateien wird geprüft."""
import glob, json, os, re
from .basis import *
from .texte import mdt, schreib
IDX = json.load(open(pfad("pruefung", "planindex.json"))); IDX = {r["nr"]: r["datei"] for r in IDX}
def link(x):
    """Plannummer, Pfad oder Muster → Liste (Text, relativer Pfad); fehlende Dateien lösen Status 'fehlt' aus"""
    if x in IDX: return [(x, f"plaene/pdf/{IDX[x]}.pdf")]
    if re.fullmatch(r"B-\d\d", x): return [(x, os.path.relpath(f, ROOT)) for f in glob.glob(pfad("berechnungen", x+"_*.pdf"))]
    if x.endswith("/"): return [(x, x)]
    return [(os.path.basename(f), os.path.relpath(f, ROOT)) for f in glob.glob(pfad(x))]
def zeile(p, dat, bem="", status="erfüllt"):
    L, fehlt = [], []
    for x in dat:
        l = link(x); (L.extend(l) if l and all(os.path.exists(os.path.join(ROOT, q)) for _, q in l) else fehlt.append(x))
    return [p, ", ".join(f"[{t}](../{q})" for t, q in L), "**fehlt: "+", ".join(fehlt)+"**" if fehlt else status, bem], not fehlt and status == "erfüllt"
LIEFER = [
 ("`plaene/` PDF im Blattformat und Maßstab", ["plaene/pdf/"], f"{len(IDX)} Pläne A1/A2, Verzeichnis in planliste.md"),
 ("`plaene/` DXF", ["plaene/dxf/"], f"{len(IDX)} Dateien, Modellbereich in mm"),
 ("Plankopf, Plannummer, Index, Legende, Maßstabsleiste, Nordpfeil", ["planliste.md"], "in jedem Plan; Maßstabsleiste und Nordpfeil entfallen nur bei Schemata, Nordpfeil auch bei Schnitten, Ansichten und Details"),
 ("`modell/` IFC Architektur", ["modell/EFH_Architektur.ifc"], ""), ("`modell/` IFC TGA", ["modell/EFH_TGA.ifc"], ""),
 ("`berechnungen/` XLSX mit Formeln", ["berechnungen/"], "13 Arbeitsmappen, mit LibreOffice neu berechnet und gegen das Modell verglichen"), ("`berechnungen/` PDF-Berichte", [f"B-{i:02d}" for i in range(1, 14)], ""),
 ("`listen/`", ["listen/"], "14 Listen als XLSX und PDF"), ("`lv/`", ["lv/Leistungsverzeichnis.pdf", "lv/Leistungsverzeichnis.xlsx", "lv/Kostenberechnung_DIN276.pdf", "lv/Kostenberechnung_DIN276.xlsx"], ""), ("`montage/`", ["montage/*.pdf"], ""),
 ("`erlaeuterungsbericht.pdf`", ["erlaeuterungsbericht.pdf"], ""), ("`annahmen.md`", ["annahmen.md"], ""), ("`quellen.md`", ["quellen.md"], "Links und Abrufdatum; Herstellerblätter nur über Suchauszüge gelesen"), ("`planliste.md`", ["planliste.md"], ""),
 ("`pruefung/` Prüfskript", ["pruefung/pruefskript.py", "pruefung/zweitrechnung.py"], ""), ("`pruefung/` Prüfbericht", ["pruefung/pruefbericht.md"], ""), ("`pruefung/abnahme.md`", ["pruefung/abnahme.md"], ""), ("`README.md`", ["README.md"], "")]
TEIL = "teilweise"
UMFANG = [
 ("Phase 1: Grundlagen", [("Standort, Klima, Grundstück, Boden, Anschlüsse", ["annahmen.md", "erlaeuterungsbericht.pdf", "A-101"]), ("Raumprogramm, Flächen DIN 277 und WoFlV", ["B-01", "listen/Raumbuch.pdf"]), ("Variantenvergleich Wärme, Kälte, Trinkwarmwasser, Lüftung", ["B-11"], "Preise und Punktwerte sind Annahmen")]),
 ("Phase 2: Architektur", [("Lageplan, Grundrisse, Bodenplatte, Dachaufsicht", ["A-101", "A-102", "A-103", "A-104", "A-105"], "Lageplan 1:125, übrige 1:50"), ("Schnitte, Ansichten", ["A-201", "A-301", "A-302"]), ("Details 1:5 und 1:10", ["A-401", "A-402", "A-403", "A-404", "A-405", "A-406", "A-407", "A-408", "A-409", "A-410", "A-411"]), ("U-Werte, Feuchte, Wärmebrücken, Sommer, Abdichtung", ["B-02"], "S2-Wert des sommerlichen Wärmeschutzes ohne belastbare Quelle; vor Verwendung am Original prüfen"), ("Fenster- und Türliste", ["listen/Fenster-Tuerliste.pdf", "A-501"]), ("Treppe, Brandschutz, Rettungswege", ["B-13"]), ("Schallschutz", ["B-02"]), ("Vorbemessung Tragwerk", ["B-12"], "ausdrücklich keine Statik"),
   ("Öffentlich-rechtlicher Energienachweis nach DIN V 18599", ["B-02"], "nicht im Auftrag verlangt; nur H'T gegen Referenzgebäude gerechnet, Primärenergie nicht nachgewiesen", TEIL)]),
 ("Phase 3: TGA-Berechnungen", [("Heizlast raumweise und Gebäude", ["B-03"]), ("Kühllast, Näherungsverfahren gekennzeichnet", ["B-04"]), ("Fußbodenheizung/-kühlung, Kreise, Taupunkt", ["B-05", "H-111", "H-112"]), ("Rohrnetz, ungünstigster Strang, Pumpen", ["B-06"]), ("Hydraulischer Abgleich, Einstellwerte", ["listen/Einstellwerte_Abgleich.pdf"], "kv-Werte und l/min je Kreis; Umdrehungen am Ventil nach Herstellerdiagramm"), ("Wärmeerzeuger, Bivalenz, Speicher, MAG, SV, VDI 2035, Schall", ["B-06"], "Leistung unter −7 °C extrapoliert"), ("Trinkwasser, Zirkulation, Hygiene", ["B-07"]), ("Entwässerung, Hebeanlage, Regenwasser, Notentwässerung", ["B-08"]), ("Lüftung", ["B-09"]), ("Elektro, MSR, Potentialausgleich, PV", ["B-10", "listen/Stromkreisliste.pdf", "listen/Datenpunkte.pdf"])]),
 ("Phase 4: TGA-Pläne", [("Heizung", ["H-101", "H-102", "H-201"]), ("Verlegepläne Fußbodenheizung", ["H-111", "H-112"]), ("Anlagen- und Regelschema, Funktionsbeschreibung", ["H-301", "H-401", "listen/Datenpunkte.pdf"]), ("Kälte", ["K-101", "K-102", "K-301"]), ("Trinkwasser", ["T-101", "T-102", "T-201"]), ("Entwässerung", ["S-101", "S-102", "S-103", "S-201"]), ("Lüftung", ["L-101", "L-102", "L-201"]), ("Elektro/MSR", ["E-101", "E-102", "E-103", "E-201", "E-301"]), ("Technikzentrale 1:20", ["TZ-101", "TZ-102"]), ("Bad- und Küchenansichten 1:20", ["B-101", "B-102", "B-103"]), ("Befestigungspläne", ["M-101", "M-102"], "Halterabstände für Verbundrohr, PP, PE und Lüftung sind Erfahrungswerte")]),
 ("Phase 5: Koordination", [("Kollisionsprüfung und Koordinationspläne", ["X-101", "X-102", "X-103", "pruefung/pruefbericht.md"]), ("Schlitz- und Durchbruchspläne", ["D-101", "D-102", "D-103"]), ("Durchbruchsliste", ["listen/Durchbruchsliste.pdf"])]),
 ("Phase 6: Montageunterlagen", [("Stücklisten je Gewerk", ["listen/Stueckliste_*.pdf"], "Artikelnummern nur, wo belegt"), ("LV mit Mengenermittlung", ["lv/Leistungsverzeichnis.xlsx"]), ("Kostenberechnung DIN 276", ["lv/Kostenberechnung_DIN276.pdf"], "Einheitspreise sind Annahmen, ± 20 %"), ("Montageablauf, Bauzeitenplan", ["montage/Montageablauf_TGA.pdf", "montage/Bauzeitenplan.pdf"]), ("Spülen, Druckprobe, Inbetriebnahme, Protokolle, Wartung", ["montage/Spuel_Druckprobe_Inbetriebnahme.pdf", "montage/Protokolle_P-01_bis_P-10.pdf", "montage/Wartungsplan.pdf"])]),
 ("Qualitätsprüfung und Abschluss", [("Prüfskript ohne Fehler", ["pruefung/pruefbericht.md"]), ("Sichtprüfung aller Pläne", ["pruefung/sichtpruefung.md"]), ("Zweitrechnung", ["pruefung/zweitrechnung.py", "pruefung/pruefbericht.md"]), ("Unabhängige Prüfung durch drei Rollen", ["pruefung/unabhaengige_pruefung.md"]), ("Selbsteinschätzung", ["selbsteinschaetzung.md"])])]
def alle():
    open(pfad("pruefung", "abnahme.md"), "a").close(); g, G = 0, 0; T = []
    def tab(R):
        nonlocal g, G; o = []
        for r in R: z, ok = zeile(*r); o.append(z); g += ok; G += 1
        return mdt(["Punkt", "Dateien", "Status", "Bemerkung"], o)
    a = tab(LIEFER); l = (g, G); T = [f"\n### {h}\n\n"+tab(R) for h, R in UMFANG]
    e = re.search(r"\*\*(ERGEBNIS.*?)\*\*", open(pfad("pruefung", "pruefbericht.md")).read()).group(1)
    schreib("pruefung/abnahme.md", f"# Abnahme\n\nStand Index {PROJEKT['index']}, {PROJEKT['datum']}. Alle Pfade werden beim Erzeugen auf Vorhandensein geprüft.\n\n- Lieferliste: {l[0]} von {l[1]} Punkten erfüllt\n- Leistungsumfang: {g-l[0]} von {G-l[1]} Punkten erfüllt\n- Prüfskript: {e.replace('ERGEBNIS: ', '')}\n\n„erfüllt“ heißt: Unterlage liegt vor und deckt den verlangten Inhalt ab. Es heißt nicht: freigegeben zur Ausführung. Grenzen stehen in der Spalte Bemerkung, im letzten Abschnitt und in [selbsteinschaetzung.md](../selbsteinschaetzung.md).\n\n## Lieferliste\n\n{a}\n## Leistungsumfang nach Phasen\n{''.join(T)}\n"+open(pfad("planung", "vorlagen", "abweichungen.md")).read()); print("Abnahme", l, (g-l[0], G-l[1]))
if __name__ == "__main__": alle()

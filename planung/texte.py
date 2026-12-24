"""Textdokumente: annahmen.md, quellen.md, planliste.md, README.md, erlaeuterungsbericht.pdf"""
import json, glob, os
from .listen import *
from .hydraulik import bivalenz, ERZ, ANL, SCH, WP, TWW, KUEHL_P
from .fbh import KB as KBEG, KK, summe
from .kuehllast import KL
from .abwasser import HEB, RW, RIG
from .bauphysik import U, BT
from .heizlast import GEB
from .quellenliste import QUELLEN, NORMEN
from .waermebruecken import WB, DU_VORH
from . import elektro as EL
ERG = {r["nr"]: r["erg"] for r in json.load(open(pfad("pruefung", "rechenabgleich.json")))}
z = zahl; BIV = bivalenz(); schreib = lambda n, t: open(pfad(n), "w").write(t.rstrip()+"\n")
wk = lambda s: "".join(f"| {' | '.join(str(c) for c in r)} |\n" for r in s)
def mdt(k, R): return wk([k, ["---"]*len(k)]+R)
def annahmen():
    A = [
     ("Standort und Grundstück", [
      ("Standort", "48167 Münster, fiktives Grundstück 27,00 x 31,70 m, Straße im Norden", "Klima-, Boden- und Trinkwasserdaten frei zugänglich; Kiessandzug erlaubt Keller über Grundwasser", "Bauherrschaft, Vermessung"),
      ("Höhen", f"±0,00 = {z(NN)} m ü. NHN, Gelände −0,30 m, Straße −0,65 m = Rückstauebene", "plausible Lage auf dem Kiessandrücken", "Vermessung"),
      ("Baugrund", "Kiessand, dränfähig, kf = 2·10⁻⁴ m/s, Sohlwiderstand 220 kN/m² (Vorbemessung B-12)", "Literatur zum Münsterländer Kiessandzug", "Baugrundgutachten"),
      ("Bemessungsgrundwasserstand", f"{kote(HGW)} m, {z(UK_AUSH-HGW)} m unter Aushubsohle und {z(UK_AUSH-GRUBE["t"]-HGW)} m unter dem Aushub der Hebeanlagengrube; Wassereinwirkung W1.1-E", "Literatur nennt 2 bis 4 m bzw. 10 bis 20 m Flurabstand je nach Lage; mittlerer Fall gewählt. Bei höherem Wasserstand gilt W2.1-E und die Kellerplanung ändert sich", "Baugrundgutachten"),
      ("Entwässerungssystem", "Trennsystem mit Schmutzwasserkanal, Sohle −2,65 m; Regenwasser wird versickert", "§ 55 WHG: ortsnahe Versickerung vorrangig", "Stadtentwässerung, Wasserbehörde"),
      ("Schnee, Wind, Erdbeben", "Schneelastzone 1 (0,65 kN/m² am Boden); Wind und Erdbeben für die Vorbemessung nicht maßgebend angesetzt", "Größenordnung für Münster; Zonenkarte nicht am Original geprüft", "Tragwerksplanung"),
      ("Norm-Außentemperatur", "−9,3 °C, Jahresmittel 11,3 °C", "Sekundärquellen K1, K2 zu DIN/TS 12831-1", "Kartenwert am Original prüfen"),
      ("Bauantrag", "01.03.2027", "damit gilt das GModG in der ab 01.01.2027 anzuwendenden Fassung (§ 111 GModG: Datum des Bauantrags)", "Bauherrschaft")]),
     ("Gebäude", [
      ("Nutzung", "4 Personen, 3 Schlafräume, Wohnen, Küche, Bad, WC im EG; Technik, Hausanschluss, Hobby, Duschbad, Waschen, Werkraum, Lager, Vorrat im KG", "typischer Bedarf; Keller nutzt die Baukörperfläche", "Bauherrschaft"),
      ("Bauweise", "Kalksandstein 17,5 cm + WDVS Mineralwolle 18 cm, Keller Stahlbeton 25 cm, Stahlbetondecken, Flachdach begrünt", "Schallschutz, Speichermasse, Mineralwolle nichtbrennbar; Flachdach gibt PV-Fläche ohne Traufhöhe", "Tragwerksplanung"),
      ("Hobbyraum K05", "kein Aufenthaltsraum im Sinne der BauO NRW", "Fensterfläche unter 1/8 der Grundfläche", "Bauvorlageberechtigte Person"),
      ("Küche", "zweiter Rettungsweg über Wohnraum E01", "Küche ist mit dem Wohnraum verbunden; das Küchenfenster erreicht die lichte Höhe von 1,20 m nicht", "Bauvorlageberechtigte Person"),
      ("Treppenauflager Lauf 2", "Auflagernase 7,5 cm und Restkonsole der Decke 10,5 cm hoch, Ausklinkung 102,5 cm lang für 97 cm Laufbreite (seitliche Fugen 3,5 und 2 cm); Einbau nach der Decke über KG in drei Teilen", "Geometrie aus Fußbodenaufbau EG 16 cm und Decke 22 cm; statisch nicht nachgewiesen. Ausweichlösung: Stahlauflagerwinkel an der Deckenstirn", "Tragwerksplanung, vor Bestellung der Fertigteiltreppe"),
      ("Aussparungen Attika AT1 bis AT6", "Planungsmaß 25/25 cm, UK +2,80 (Hauptabläufe) bzw. +2,925 (Notabläufe)", "Einbaumaße der Abläufe lagen nicht als Datenblatt vor", "Dachdecker mit Herstellermaß, vor dem Schalen der Attika"),
      ("Austrittspodest F05", "Podest 2,31 x 1,10 m, OK −0,02 m, 2 Steigungen 14 cm", "Fenstertür liegt 30 cm über Gelände; ohne Podest wäre der Austritt nicht nutzbar", "Bauherrschaft, vor Außenanlagen"),
      ("Türen T08 und T24", "Rohbaubreite 76 cm, lichte Durchgangsbreite nur rund 0,69 m (Schlafzimmer E08, Werkraum K08)", "Türnische zwischen zwei tragenden Wänden; kein barrierefreies Bauen beauftragt. Sollen breite Möbel oder Werkbänke durch, sind andere Türlagen nötig", "Bauherrschaft, vor Beginn Mauerwerk bestätigen"),
      ("Kellerhülle", "Keller vollständig in der thermischen Hülle; Technik, Lager, Vorrat, Werkraum unbeheizt, gerechnet mit 17 °C", "Gleichgewichtstemperatur der Räume liegt nach Rechnung darüber (B-03)", "–"),
      ("Luftdichtheit", "n50 = 1,0 1/h", "Zielwert mit Lüftungsanlage; Messung im LV enthalten", "Blower-Door-Messung"),
      ("Bewehrungsgehalte", "90 kg/m³ Bodenplatte, 85 kg/m³ Kellerwände, 95 kg/m³ Decken, 120 kg/m³ Attika und Stürze (nur Mengen und Kosten)", "übliche Größenordnung", "Tragwerksplanung")]),
     ("Heizung und Kühlung", [
      ("Wärmeerzeuger", f"{WP['name']}, Bivalenz {z(BIV['biv'], 1)} °C, Heizstab {z(BIV['stab'])} kW rechnerisch", "kleinste Baugröße der Reihe; Heizstab deckt nur Extremtage", "Hersteller-Auslegung"),
      ("Leistung unter −7 °C", "Abfall 0,10 kW/K", "Herstellerpunkte liegen nur bis −7 °C vor", "Planungsunterlage Hersteller"),
      ("Sperrzeit", "keine feste EVU-Sperre; 2 h/d Reserve für Dimmung und Abtauung", "Dimmung nach § 14a EnWG auf ≥ 4,2 kW schaltet die Wärmepumpe nicht ab", "Netzbetreiber"),
      ("Jahresarbeitszahlen", "4,2 Heizen, 2,5 Trinkwarmwasser", "konservativ zu den Herstellerpunkten; nur für den Variantenvergleich", "Messung im Betrieb"),
      ("Gradtagzahl, Gewinne", "2.400 Kd/a, nutzbare Gewinne 25 %", "Überschlag für Jahresenergie, kein Nachweis", "Energieberatung"),
      ("Einzelwiderstände Heizung", "Bogen 0,7; Abzweig 1,3; Kugelhahn 0,3; Rückflussverhinderer 20 mbar; Schmutzfänger 15 mbar", "Standardwerte, Herstellerblatt nicht lesbar", "Zeta-Blatt Viega"),
      ("Wärmeübertrager Speicher", "100 mbar bei 860 l/h", "Herstellerwert nicht gefunden", "Vaillant"),
      ("Kühlung", "Vorlauf 18 °C, Auslegung 32 °C außen, 26 °C innen; Stützkühlung, kein garantierter Raumzustand", "Kondensatschutz begrenzt die Leistung", "–"),
      ("Reglerwerte", "Heizkurve 32/24 °C, TWW 50/55 °C, Kühlfreigabe > 22 °C außen", "Startwerte aus Auslegung", "Inbetriebnahme, erste Heizperiode")]),
     ("Trinkwasser und Entwässerung", [
      ("Versorgungsdruck", "4,0 bar am Hausanschluss", "üblich in Verbandsnetzen", "Stadtwerke, schriftlich"),
      ("Einzelwiderstände Trinkwasser", "Bogen 1,0; Abzweig 1,5; Absperrung 0,5", "Sammelwerte für Pressfittings", "Zeta-Blatt Hersteller"),
      ("Größte Fließgeschwindigkeit", "2,0 m/s", "Planungsgrenze zum Schutz vor Geräusch und Druckstoß", "–"),
      ("Zirkulation", "Zeitprogramm mindestens alle 8 h und Taster, höchstens 3 h/d", "Kleinanlage; Inhalt bis Küche knapp unter 3 l, Zirkulation dient Hygiene und Komfort", "Bauherrschaft"),
      ("Keine Enthärtung", "13,8 °dH, Speicher 55 °C", "Bereich mittel; Nachrüstplatz in K07 vorhanden", "Bauherrschaft"),
      ("Hebeanlage", f"Schaltvolumen 30 l, Betriebspunkt {z(HEB['Q'], 1)} m³/h bei {z(HEB['H'])} m", "Tank 50 l laut Hersteller, nutzbares Volumen geschätzt", "Jung Pumpen"),
      ("Regendaten", "KOSTRA-Werte aus Sekundärquellen, Zwischenwerte interpoliert", "DWD-Rasterfeld nicht direkt abrufbar", "KOSTRA-DWD-2020 Rasterfeld"),
      ("Versickerung", f"Rigole {z(RIG['L'], 1)} x {z(RIG['b'], 1)} x {z(RIG['h'], 1)} m, T = 100 a", "schließt den Überflutungsnachweis ein", "Versickerungsversuch, Wasserbehörde")]),
     ("Lüftung", [
      ("Druckverluste Zubehör", "Dachhaube 12 Pa, Schalldämpfer 5 Pa, Verteiler 6 Pa, Ventil offen 8 Pa", "keine frei zugänglichen Herstellerwerte im Betriebspunkt", "Zehnder"),
      ("Schallleistung Gerät", "52/42 dB(A) Zuluft/Abluft, zwischen Herstellerpunkten interpoliert; Dämpfungen geschätzt", "Betriebspunkt 170 m³/h liegt zwischen den Tabellenwerten", "Zehnder"),
      ("Dunstabzug", "Umluft", "vermeidet Unterdruck und Außenwanddurchbruch", "Bauherrschaft")]),
     ("Elektro und PV", [
      ("PV", f"{EL.PV['n']} Module, {z(EL.PV['kwp'])} kWp, 850 kWh/(kWp·a)", "erfüllt mindestens 30 % der Bruttodachfläche; Ertrag Ost/West 10° geschätzt", "Netzbetreiber, PV-Planung"),
      ("Gleichzeitigkeit", "0,5 für Haushalt, Leistung gesamt "+z(EL.P_GL, 1)+" kW", "DIN 18015-1 am Original prüfen", "Elektrofachkraft"),
      ("Steuerbare Verbraucher", SOLL["p14a"], "Anmeldepflicht ab 4,2 kW", "Netzbetreiber")]),
     ("Befestigung, Kosten, Termine", [
      ("Halterabstände", "Edelstahl nach Herstellertabelle [Q-HALT]; Verbundrohr, PP, PE, Lüftung nach Erfahrungswert", "nicht für jedes System frei zugänglich", "Montageanleitungen"),
      ("Einheitspreise", "Planerannahmen, 4. Quartal 2026, ± 20 %", "BKI ist kostenpflichtig; Plausibilität über freie Kennwerte (KD-01)", "Angebote"),
      ("Bauzeit", "Beginn 05.07.2027; Feiertage und Winterpause nicht eingerechnet", "vier Monate nach Bauantrag", "Bauleitung")])]
    t = "# Annahmen\n\nAlle Festlegungen, die nicht aus dem Auftrag stammen. Spalte „Zu bestätigen durch“ nennt, wer den Wert vor der Ausführung absichern muss. Rechenannahmen stehen zusätzlich in den Berichten B-01 bis B-13.\n"; n = 0
    for h, R in A:
        t += f"\n## {h}\n\n"; RR = []
        for r in R: n += 1; RR.append([f"A{n:02d}", *r])
        t += mdt(["Nr.", "Punkt", "Annahme", "Begründung", "Zu bestätigen durch"], RR)
    schreib("annahmen.md", t); return n
def quellen():
    t = "# Quellen\n\nAbrufdatum aller Internetquellen: 24.12.2026.\n\n**Wichtig zur Belastbarkeit:** Aus der Arbeitsumgebung waren die Seiten der Hersteller, Normenverlage und Gesetzesportale nicht direkt erreichbar. Die Werte stammen aus Suchauszügen dieser Unterlagen. Die PDF-Originale wurden nicht geöffnet. Produktdaten sind vor Bestellung, Normwerte vor Verwendung in einem Nachweis am Original zu prüfen.\n"
    for g in dict.fromkeys(q[0] for q in QUELLEN):
        t += f"\n## {g}\n\n"+mdt(["Kürzel", "Inhalt, verwendete Werte", "Fundstelle"], [[k, i, "<br>".join(f"[{u.split('/')[2]}]({u})" for u in l)] for a, k, i, l in QUELLEN if a == g])
    t += "\n## Regelwerke mit Ausgabestand\n\n„belegt“: Ausgabestand über eine Fundstelle in dieser Datei bestätigt. „nicht belegt“: Stand aus Fachwissen, vor Verwendung beim Normenverlag prüfen. Kein Normtext lag im Original vor; daraus übernommene Zahlenwerte sind **am Original zu prüfen**.\n\n"+mdt(["Regelwerk", "Ausgabe", "verwendet für", "Ausgabestand"], [list(n) for n in NORMEN]); schreib("quellen.md", t)
def planliste():
    R = json.load(open(pfad("pruefung", "planindex.json"))); t = f"# Planliste\n\nStand Index {PROJEKT['index']}, {PROJEKT['datum']}. {len(R)} Pläne, je als PDF und DXF. Höhenbezug ±0,00 = OKFF EG = {z(NN)} m ü. NHN. DXF: Modellbereich in mm, Beschriftung im Planmaßstab.\n"
    for g in dict.fromkeys(r["gewerk"] for r in sorted(R, key=lambda r: r["nr"])):
        t += f"\n## {g}\n\n"+mdt(["Plan", "Titel", "Format", "Maßstab", "Index", "Dateien"], [[r["nr"], r["titel"], r["fmt"], r["massstab"], PROJEKT["index"], f"[PDF](plaene/pdf/{r['datei']}.pdf), [DXF](plaene/dxf/{r['datei']}.dxf)"] for r in sorted(R, key=lambda r: r["nr"]) if r["gewerk"] == g])
    ber = sorted(glob.glob(pfad("berechnungen", "*.pdf"))); t += "\n## Berechnungen\n\n"+mdt(["Bericht", "Dateien"], [[os.path.basename(f)[:-4].replace("_", " "), f"[PDF](berechnungen/{os.path.basename(f)}), [XLSX](berechnungen/{os.path.basename(f)[:-4]}.xlsx)"] for f in ber])
    for o, n in (("listen", "Listen"), ("lv", "Leistungsverzeichnis und Kosten"), ("montage", "Montageunterlagen")): t += f"\n## {n}\n\n"+mdt(["Unterlage", "Dateien"], [[b.replace("_", " "), ", ".join(f"[{e.upper()}]({o}/{b}.{e})" for e in ("pdf", "xlsx") if os.path.exists(pfad(o, b+"."+e)))] for b in sorted({os.path.basename(f).rsplit(".", 1)[0] for f in glob.glob(pfad(o, "*.*"))})])
    schreib("planliste.md", t)
def readme():
    pl = lambda n: next(f"plaene/pdf/{r['datei']}.pdf" for r in json.load(open(pfad("pruefung", "planindex.json"))) if r["nr"] == n)
    schreib("README.md", f"""# Einfamilienhaus mit Keller: Ausführungs- und TGA-Montageplanung

Musterplanung für ein freistehendes Einfamilienhaus (EG {z(BGF['EG'], 0)} m², KG {z(BGF['KG'], 0)} m² BGF, Wohnfläche {z(WOFL, 1)} m²) in 48167 Münster auf einem fiktiven Grundstück. Alle Pläne, Berechnungen, Listen und IFC-Modelle entstehen aus einer Datenbasis im Ordner `planung/`.

> **Keine Ausführungsfreigabe.** Die Planung hat eine KI erstellt. Vor Bauantrag und Ausführung sind bauvorlageberechtigte Entwurfsverfassende, geprüfte Statik, Baugrundgutachten, Vermessung und die Bestätigungen der Versorger nötig. Was belastbar ist und was nicht, steht in [selbsteinschaetzung.md](selbsteinschaetzung.md).

## Einstieg

| Ich suche | Unterlage |
|---|---|
| Überblick über das Projekt | [erlaeuterungsbericht.pdf](erlaeuterungsbericht.pdf) |
| alle Pläne, Berichte und Listen | [planliste.md](planliste.md) |
| Grundrisse Architektur | [KG]({pl('A-103')}), [EG]({pl('A-104')}), [Schnitte]({pl('A-201')}) |
| Koordination aller Gewerke | [KG]({pl('X-101')}), [EG]({pl('X-102')}), [Höhenschnitte]({pl('X-103')}) |
| Technikzentrale 1:20 | [Grundriss]({pl('TZ-101')}), [Ansichten]({pl('TZ-102')}) |
| Anlagen- und Regelschema | [Heizung]({pl('H-301')}), [Kühlung]({pl('K-301')}), [Regelung]({pl('H-401')}) |
| Durchbrüche | [Liste](listen/Durchbruchsliste.pdf), [KG]({pl('D-101')}), [Wände EG und Dachdecke]({pl('D-102')}), [Decke über KG]({pl('D-103')}) |
| Reihenfolge der Montage, Haltepunkte | [montage/Montageablauf_TGA.pdf](montage/Montageablauf_TGA.pdf) |
| Einstellwerte für Abgleich und Lüftung | [listen/Einstellwerte_Abgleich.pdf](listen/Einstellwerte_Abgleich.pdf) |
| Mengen, LV, Kosten | [Leistungsverzeichnis](lv/Leistungsverzeichnis.pdf), [Kostenberechnung](lv/Kostenberechnung_DIN276.pdf) |
| Annahmen und Quellen | [annahmen.md](annahmen.md), [quellen.md](quellen.md) |
| Prüfung und Abnahme | [pruefung/abnahme.md](pruefung/abnahme.md), [pruefung/pruefbericht.md](pruefung/pruefbericht.md) |
| 3D-Modell | [Architektur](modell/EFH_Architektur.ifc), [TGA](modell/EFH_TGA.ifc) |

## Neu erzeugen und prüfen

Benötigt werden Python 3 (Pakete in `requirements.txt`) und LibreOffice.

```bash
python3 -m planung.build
```

```bash
python3 pruefung/pruefskript.py
```

Maße ändert man nur in `planung/basis.py`, `planung/haus.py` und `planung/netz.py`; danach beide Befehle ausführen.

## Aufwand

Erstellt am 24.12.2026 in einer Sitzung, ohne fachliche Rückfragen und ohne menschliche Eingriffe in die Planung.

| Kennzahl | Wert |
|---|---|
| Zeitraum vom Auftrag bis zur Abnahme | knapp 8 Stunden |
| Davon Arbeitszeit der KI | knapp 4 Stunden, der Rest war Pause |
| Beteiligte KI-Agenten | 5: einer für Planung und Korrektur, drei Prüfer (Architekt, TGA-Fachplaner, Obermonteur), ein Helfer für eine Recherche ohne Ergebnis |
| Prüfdurchgänge der drei Prüfer | 14 in 5 Runden |
| Schwere / mittlere Mängel nach der ersten Prüfrunde | 19 / 70 |
| Schwere / mittlere Mängel nach der letzten Prüfrunde | 0 / 0 |
| Erzeugte Token | rund 2,05 Mio. |
| Neu eingelesene Token | rund 15,9 Mio. |
| Wiederholt gelesene Token (Cache) | rund 137,7 Mio. |
| Token gesamt | rund 156 Mio. |
| Rechnerischer Wert laut Sitzungszähler | rund 155 US-Dollar |

Die Tokenzahlen und der Betrag sind kurz nach der Abnahme abgelesen und gerundet. Der Betrag ist ein Rechenwert, keine Rechnung.

## Hinweise zur Nutzung

- **Entstehung:** Ein Technischer Systemplaner hat den Auftrag formuliert ([AUFTRAG.md](AUFTRAG.md)), um zu sehen, wie weit eine KI ohne Hilfe kommt. Pläne, Berechnungen, Texte und Programm hat die KI (Claude) erstellt. Auch die unabhängige Prüfung haben KI-Agenten gemacht, keine Fachpersonen.
- **Fiktives Projekt:** Grundstück, Bauherrschaft und Termine sind erfunden. Es gibt kein Bauvorhaben dazu.
- **Keine Gewähr:** Die Unterlagen dienen nur zur Anschauung. Für Richtigkeit, Vollständigkeit und Eignung wird keine Gewähr übernommen. Sie ersetzen keine Fachplanung und dürfen nicht als Grundlage für Bauantrag, Bestellung oder Ausführung dienen.
- **Normen und Produktdaten:** Viele Werte stammen aus Sekundärquellen und Suchauszügen, nicht aus den Originalen, siehe [quellen.md](quellen.md). Normtexte und Herstellerunterlagen sind nicht enthalten.
- **Hersteller und Marken:** Fabrikate sind Planungsbeispiele. Es besteht keine Verbindung zu den genannten Firmen, die Nennung ist keine Empfehlung. Marken gehören ihren Inhabern.
- **Nutzung:** Ansehen und Herunterladen zum eigenen Gebrauch ist erlaubt. Weitergabe, Veränderung und gewerbliche Nutzung sind nicht gestattet. Eine Open-Source-Lizenz ist bewusst nicht vergeben. Rechte aus den Nutzungsbedingungen von GitHub und aus dem Gesetz bleiben unberührt.
""")
    schreib("requirements.txt", "ifcopenshell\nezdxf\nopenpyxl\nreportlab\nmatplotlib\nshapely\nnumpy\nscipy\npymupdf\ntrimesh\nmanifold3d\nrtree\npillow\nnetworkx")
def bericht():
    kd = json.load(open(pfad("pruefung", "kosten.json"))); B = lambda p, w: (lambda im: (setattr(im, "drawHeight", im.drawHeight*w*mm/im.drawWidth), setattr(im, "drawWidth", w*mm), im)[2])(Image(p)); o = pfad("pruefung", "bilder", "3d_aussen.png")
    T = lambda R, w, r=(): tab(R, w, 177, r)
    S = [P("Erläuterungsbericht", "h1"), P(f"{PROJEKT['name']}, {PROJEKT['ort']}. Leistungsbild: Ausführungsplanung (LPH 5) Architektur und TGA mit Montageplanung. Stand Index {PROJEKT['index']}, {PROJEKT['datum']}."),
      P("Diese Musterplanung hat eine KI erstellt. Sie ersetzt keine Planung durch bauvorlageberechtigte Personen, keine geprüfte Statik und kein Baugrundgutachten. Offene Punkte stehen in selbsteinschaetzung.md."), B(o, 150),
      P("1  Kennwerte", "h2"), T([["Größe", "Wert", "Nachweis"], ["Grundfläche BGF EG / KG", f"{z(BGF['EG'])} / {z(BGF['KG'])} m²", "B-01"], ["Netto-Raumfläche EG / KG", f"{z(NRF['EG'])} / {z(NRF['KG'])} m²", "B-01"], ["Wohnfläche nach WoFlV", f"{z(WOFL)} m²", "B-01"], ["Brutto-Rauminhalt", f"{z(sum(BRI.values()), 0)} m³", "B-01"], ["Gebäudeheizlast", f"{z(GEB['phi'], 0)} W", "B-03"], ["Kühllast, gleichzeitig", f"{z(ERG['B-04']['ges'], 0)} W (Näherungsverfahren)", "B-04"], ["Transmissionswärmeverlust H'T", f"{z(ERG['B-02']['HT'], 3)} W/(m²·K), {z(ERG['B-02']['q']*100, 0)} % des Referenzgebäudes", "B-02"], ["Lüftung", f"{LU.QZ:.0f} m³/h mit Wärmerückgewinnung", "B-09"], ["PV / Speicher", f"{z(EL.PV['kwp'])} kWp / 7,68 kWh", "B-10"], ["Bauwerkskosten KG 300 + 400", f"{z(kd[0], 0)} € brutto ± 20 %", "KD-01"], ["Gesamtkosten KG 200 bis 700, ohne Grundstück", f"{z(kd[1], 0)} € brutto ± 20 %", "KD-01"]], (70, 80, 25)),
      P("2  Standort und Entwurf", "h2"), P("Das fiktive Grundstück (856 m²) liegt auf dem Kiessandzug bei Münster, die Straße im Norden. Der Baukörper misst im Rohbau 15,49 x 9,99 m und hat ein Erdgeschoss und einen vollen Keller. Wohnen, Schlafen und Kinderzimmer liegen im Süden, Eingang, Küche, WC und Bad im Norden. Bad, WC und Küche stehen über den Kellerräumen, in denen die Hauptleitungen laufen; so bleiben die Wege kurz."), P("Die Technikzentrale K02 liegt an der Nordwand neben dem Hausanschlussraum. Eingebracht wird über Haustür, Diele und Kellertreppe; größtes Teil ist der Trinkwasserspeicher (650 x 755 x 1.804 mm, Kippmaß beachten, TZ-101)."),
      P("3  Baukonstruktion und Bauphysik", "h2"), T([["Bauteil", "Aufbau (Kurzform)", "U [W/(m²·K)]"], ["Außenwand", "KS 17,5 cm + Mineralwolle-WDVS 18 cm", z(U["AW"], 3)], ["Dach", f"Stahlbeton 20 cm + PIR im Gefälle {z(DA_TIEF*100, 0)} bis {z(DA_HOCH*100, 0)} cm, extensiv begrünt", z(U["DA"], 3)], ["Kellerwand", "Stahlbeton 25 cm + XPS 12 cm", z(U["KW"], 3)], ["Bodenplatte", "Fußbodenaufbau 23 cm, Stahlbeton 25 cm, XPS 12 cm", z(U["BP"], 3)], ["Fenster / Haustür", "3-fach Verglasung", "0,80 / 1,00"]], (45, 95, 25), (2,)), P(f"Sieben Anschlüsse sind zweidimensional gerechnet: Wärmebrückenzuschlag {z(DU_VORH, 3)} W/(m²·K), angesetzt 0,05; kleinster Temperaturfaktor {z(min(w['frsi'] for w in WB))} (≥ 0,70). Den sommerlichen Wärmeschutz hält der kritische Raum E01 mit Raffstores knapp ein (0,056 ≤ 0,059); die zulässigen Werte stammen aus Sekundärquellen. Abdichtung: Keller W1.1-E, Bäder nach DIN 18534, Dach nach DIN 18531."), P("Tragwerk: Vorbemessung in B-12. Sie dient der Maßfindung und ersetzt keine Statik."),
      P("Brandschutz", "h3"), P("Gebäudeklasse 1, freistehend. Schlafräume und Wohnraum haben Rettungsfenster ≥ 0,90 x 1,20 m. Das Küchenfenster erreicht diese Höhe nicht; die Küche ist über den Wohnraum erschlossen. Der Hobbyraum im Keller ist kein Aufenthaltsraum."),
      P("4  Entscheidung zur Anlagentechnik", "h2"), P("Verglichen wurden vier Wärmeerzeuger, vier Kühlarten, drei Arten der Trinkwassererwärmung und vier Lüftungssysteme (B-11). Gewählt sind Luft/Wasser-Wärmepumpe mit R290, Fußbodenheizung mit Stützkühlung, Speicher 281 l mit bedarfsgesteuerter Zirkulation und zentrale Lüftung mit Wärmerückgewinnung. Punktbewertung und Preise im Vergleich sind Annahmen."),
      P("5  Heizung und Kühlung", "h2"), T([["Größe", "HK1 EG", "HK2 KG"], ["Heizkreise", "11", "6"], ["Volumenstrom", f"{z(PU['EG']['V']*1000, 0)} l/h", f"{z(PU['KG']['V']*1000, 0)} l/h"], ["Förderhöhe Pumpe", f"{z(PU['EG']['H'])} m", f"{z(PU['KG']['H'])} m"], ["Ungünstigster Kreis", PU["EG"]["krit"], PU["KG"]["krit"]], ["Vorlauf Auslegung", "32 °C", "32 °C"], ["Kühlbetrieb", "18 °C Vorlauf, Taupunktwächter", "gesperrt"]], (60, 50, 50)), P(f"Die Wärmepumpe liefert bei −7 °C {z(WP['a_7'])} kW. Bei −9,3 °C stehen {z(BIV['q'])} kW gegen {z(BIV['P'])} kW Bedarf einschließlich Trinkwassererwärmung und Reserve; den Rest von {z(BIV['stab'])} kW deckt der Heizstab. Bivalenzpunkt {z(BIV['biv'], 1)} °C. Der Pufferspeicher trennt Erzeuger- und Verbraucherkreis und stellt Mindestvolumenstrom und Abtauenergie sicher."), P(f"Schall: höchstens {z(max(s['lr'] for s in SCH if 'Nacht' in s['zeit']), 1)} dB(A) nachts an der Grundstücksgrenze (Richtwert 40 dB(A), allgemeines Wohngebiet)."), P(f"Die Fußbodenkühlung gibt {z(KUEHL_P, 0)} W ab. Sie dämpft Hitzetage, garantiert aber keine 26 °C: Im Wohnraum werden rechnerisch bis {z(KBEG['E01']['tmax'], 1)} °C erreicht."),
      P("6  Trinkwasser und Entwässerung", "h2"), P(f"Spitzenvolumenstrom {z(TW_.TT['C1']['v'])} l/s; ungünstigste Entnahmestelle {TW_.TN[0]['e']} mit {z(TW_.TN[0]['res'])} bar Druckreserve bei 4,0 bar Versorgungsdruck. Die Bäder sind durchgeschleift, der wenig genutzte Kellerstrang braucht einen Spülplan. Drei Probenahmeventile sind vorgesehen."), P(f"Das Erdgeschoss entwässert im Freispiegel oberhalb der Rückstauebene. Alle Kellerabläufe laufen auf eine Fäkalienhebeanlage ({z(HEB['Q'], 1)} m³/h bei {z(HEB['H'])} m), deren Druckleitung über die Rückstauebene geführt ist. Das Dach hat zwei Abläufe und vier Notabläufe; Regenwasser versickert in einer Rigole mit {z(RIG['V'], 1)} m³."),
      P("7  Lüftung", "h2"), P(f"Zuluft {LU.QZ:.0f} m³/h in Wohn- und Schlafräume, Hobby- und Werkraum; Abluft {LU.QAB:.0f} m³/h aus Küche, Bädern, WC, Waschen und Vorrat. Das sternförmige Kanalnetz hat {z(LU.LN['ZUL']['dp'], 0)} Pa auf der Zuluft- und {z(LU.LN['ABL']['dp'], 0)} Pa auf der Abluftseite. Einregulierwerte je Leitung: listen/Einstellwerte_Abgleich."),
      P("8  Elektro, PV und Regelung", "h2"), P(f"Zählerschrank im Hausanschlussraum, {len(EL.SK)} Stromkreise, {len(EL.DP)} Datenpunkte. Die PV-Anlage (13 Module West, 13 Module Ost) erfüllt die Vorgabe von 30 % der Bruttodachfläche. "+SOLL["p14a"]+" Funktionsbeschreibung: H-401."),
      P("9  Koordination", "h2"), P(f"Alle {len(LEITUNGEN)} Leitungen sind im 3D-Modell mit Dämmung geführt. Zwei getrennte Kollisionsprüfungen (Achsmodell mit 10 mm Mindestabstand, Volumenkörper aus den IFC-Dateien) zeigen keine ungelöste Kollision. {len(DB)} Durchbrüche sind nummeriert und bemaßt; {sum(1 for d in DB if d['trag'])} davon liegen in tragenden Bauteilen und brauchen die Freigabe der Tragwerksplanung."), B(pfad("pruefung", "bilder", "3d_tga.png"), 150),
      P("10  Rechtlicher Rahmen", "h2"), P("Das Gebäudemodernisierungsgesetz (GModG) hat das GEG am 29.07.2026 abgelöst. Für den angenommenen Bauantrag am 01.03.2027 gilt die ab 01.01.2027 anzuwendende Fassung. Die Planung hält H'T ≤ 1,0 x Referenzgebäude deutlich ein. Zum Primärenergiewert für Neubauten widersprechen sich die ausgewerteten Quellen; der vollständige öffentlich-rechtliche Nachweis nach DIN V 18599 ist nicht enthalten und durch eine ausstellungsberechtigte Person zu führen."), P("Annahmen: annahmen.md. Quellen und Ausgabestände: quellen.md. Prüfergebnisse: pruefung/pruefbericht.md und pruefung/abnahme.md.")]
    pdf(pfad("erlaeuterungsbericht.pdf"), "EB-01", "Erläuterungsbericht", S)
def selbst(): schreib("selbsteinschaetzung.md", open(pfad("planung", "vorlagen", "selbsteinschaetzung.md")).read().replace("{INDEX}", PROJEKT["index"]).replace("{DATUM}", PROJEKT["datum"]))
def alle(): selbst(); n = annahmen(); quellen(); planliste(); readme(); bericht(); print(n, "Annahmen,", len(QUELLEN), "Quellen,", len(NORMEN), "Regelwerke")
if __name__ == "__main__": alle()

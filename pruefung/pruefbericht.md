# Prüfbericht

Erzeugt mit `python3 pruefung/pruefskript.py`, Planungsstand Index A (24.12.2026).

**ERGEBNIS: 91 Prüfpunkte, 2 Fehler, 0 ungelöste Kollisionen**

Das Skript liest die ausgelieferten IFC-, DXF-, PDF- und XLSX-Dateien. Die Zweitrechnung (`zweitrechnung.py`) nimmt die Geometrie aus den IFC-Dateien und nutzt andere Rechenwege; Eingangsdaten wie Schichtaufbauten, Pumpenkennlinie und Normfaktoren sind gemeinsam. Fehler in diesen Eingangsdaten deckt sie deshalb nicht auf.

## 1 Flächen und Räume

| Prüfung | Ergebnis | Status |
|---|---|---|
| Raumanzahl IFC = Datenbasis | 19/19 | ok |
| Raumflächen IFC = Datenbasis je Raum |  | ok |
| Raumflächen Raumbuch = IFC je Raum |  | ok |
| EG: NRF + Konstruktionsfläche ≤ BGF, KGF-Anteil plausibel (15 bis 30 %) | NRF 135,80, BGF 165,10, KGF 29,30 m² | ok |
| KG: NRF + Konstruktionsfläche ≤ BGF, KGF-Anteil plausibel (15 bis 30 %) | NRF 132,55, BGF 161,96, KGF 29,40 m² | ok |
| Σ NRF EG aus Räumen / Datenbasis (Toleranz 0,01 %) | 135,8 / 135,8 m², Abweichung +0,00 % | ok |
| Σ NRF KG aus Räumen / Datenbasis (Toleranz 0,01 %) | 132,6 / 132,6 m², Abweichung +0,00 % | ok |
| EG: Räume überlappen nicht |  | ok |
| KG: Räume überlappen nicht |  | ok |

## 2 Luft- und Volumenstrombilanz

| Prüfung | Ergebnis | Status |
|---|---|---|
| Σ Zuluft = Σ Abluft (IFC-Räume) | 170 / 170 m³/h | ok |
| Zuluft: Leitungsvolumenströme IFC = Raumvolumenströme | Σ 170 m³/h | ok |
| Abluft: Leitungsvolumenströme IFC = Raumvolumenströme | Σ 170 m³/h | ok |
| Nennlüftung nach DIN 1946-6 gedeckt | 187 ≥ 170 m³/h | ok |
| Heizkreise EG: Σ Kreise = Verteiler = Pumpe (Toleranz 0,1 %) | 0,5653 / 0,5653 m³/h, Abweichung +0,00 % | ok |
| Heizkreise KG: Σ Kreise = Verteiler = Pumpe (Toleranz 0,1 %) | 0,2331 / 0,2331 m³/h, Abweichung +0,00 % | ok |
| Puffer-Verteiler = HK1 + HK2 (Toleranz 0,1 %) | 0,2218 / 0,2218 l/s, Abweichung +0,00 % | ok |
| Trinkwasser: Σ Berechnungsdurchfluss je Knoten = Σ Abgänge |  | ok |
| Wärmebilanz Heizkreise: Σ m·c·σ = Σ Abgabe oben + unten (Toleranz 0,5 %) | 5450 / 5450 W, Abweichung +0,00 % | ok |
| Raumheizlast je beheiztem Raum gedeckt | alle Räume | ok |

## 3 Übereinstimmung Plan, Berechnung, Stückliste, Modell

| Prüfung | Ergebnis | Status |
|---|---|---|
| 53 Pläne: PDF und DXF vorhanden, Blattformat, Plankopf, Legende, DXF-Audit | vollständig | ok |
| Pläne: keine Textüberlagerung, kein Text außerhalb des Blattes |  | ok |
| Keine veralteten Plandateien |  | ok |
| A-103: alle Raumnummern und Raumflächen im DXF | 9 Räume | ok |
| A-103: alle Fenster- und Türnummern im DXF |  | ok |
| A-104: alle Raumnummern und Raumflächen im DXF | 10 Räume | ok |
| A-104: alle Fenster- und Türnummern im DXF |  | ok |
| H-111: alle Heizkreise mit Volumenstrom wie Berechnung | 6 Kreise | ok |
| H-112: alle Heizkreise mit Volumenstrom wie Berechnung | 11 Kreise | ok |
| Durchbruchspläne: alle Nummern der Durchbruchsliste enthalten | 61 Durchbrüche | ok |
| Durchbruchsliste = Datenbasis = IFC-Öffnungen | 61 | ok |
| Jede Leitungsnummer in Gewerkeplan oder Schema | 80 Leitungen | ok |
| Alle Positionsnummern in Schemata und Zentralenplänen | 75 Positionen | ok |
| Alle Stromkreise im Übersichtsschaltplan |  | ok |
| Alle Datenpunkte im Regelschema | 25 | ok |
| Mengen Stücklisten = Leistungsverzeichnis | 178 Positionen verglichen, 254 LV-Positionen | ok |
| Rohr- und Kanallängen IFC = Stückliste (Zuschlag 5 bis 10 %) | 15 Dimensionen | ok |
| Fußbodenheizungsrohr IFC + Anschlusslängen, Zuschlag 5 % / Stückliste (Toleranz 0,1 %) | 1186 / 1186 m, Abweichung -0,00 % | ok |
| Kreislängen Berechnung / IFC (Toleranz 0,1 %) | 1130 / 1130 m, Abweichung +0,00 % | ok |
| PV-Module IFC = Stückliste | 26 | ok |
| Armaturen IFC = Armaturenliste | 52 | ok |
| Einstellwerte je Heizkreis = Berechnung B-05 | 17 | ok |
| Berechnungen B-01 bis B-13: Excel-Formeln = Python, keine Formelfehler | 2004 Formeln, 842 Vergleichswerte | ok |
| IFC: Schema fehlerfrei, keine leeren Körper | architektur 246 Elemente; tga 934 Elemente | ok |

## 4 Gefälle und Geschwindigkeiten

| Prüfung | Ergebnis | Status |
|---|---|---|
| Schmutzwasser liegend: Gefälle ≥ 1,0 % (unbelüftet und belüftet) | kleinstes G3 1,01 % | ok |
| Grundleitungen außen: Gefälle ≥ 0,9 % |  | ok |
| Schmutzwasser: Gefälle durchgehend in Fließrichtung (IFC-Höhen) |  | ok |
| Belüftete Sammelleitungen: Füllungsgrad ≤ 0,5 | max. S1 0,43 | ok |
| Unbelüftete Anschlussleitungen: Abfluss, Länge ≤ 4 m, ≤ 3 Bögen, Höhe (DIN EN 12056-2, Sekundärquelle) | 11 Leitungen, längste 3,81 m | ok |
| Hebeanlage Druckleitung 0,7 ≤ w ≤ 2,3 m/s | 1,39 m/s | ok |
| Heizung/Kälte Verteilleitungen w ≤ 0,8 m/s | max. 0,46 m/s | ok |
| Heizkreise w ≤ 0,5 m/s, Δp ≤ 250 mbar | max. 0,18 m/s, 65 mbar | ok |
| Trinkwasser w ≤ 2,0 m/s (Verteilung) | max. 2,00 m/s | ok |
| Zirkulation 0,2 ≤ w ≤ 0,5 m/s | 0,23 m/s | ok |
| Lüftung w ≤ 3,0 m/s | max. 2,39 m/s | ok |
| Trinkwasser: Reserve Fließdruck ≥ 0 | Spüle 1,43 bar | ok |
| Trinkwasser: Wasserinhalt je Stockwerks-/Einzelzuleitung PWH ≤ 3 l | 3,57 l im Zirkulationskreis | ok |
| Schall Wärmepumpe: Immissionsrichtwerte eingehalten | max. nachts 32,6 dB(A) | ok |
| Lüftungsschall ≤ Zielwerte |  | ok |
| Kühlbetrieb: Vorlauf ≥ Taupunkt 26 °C/60 % + Reserve oder Wächter | 18.0 °C ≥ 16,3 °C (26 °C, 55 %); darüber sperrt der Taupunktwächter | ok |

## 5 Durchbruch je Leitungsquerung und Kollisionen

| Prüfung | Ergebnis | Status |
|---|---|---|
| Kollisionsprüfung Achsmodell (Leitungen mit Dämmung + 10 mm, Geräte, Wände, Öffnungen, Wartungsflächen) | 21803 Prüfungen, 0 ungelöste Kollisionen | ok |
| Jede Querung liegt vollständig in einem Durchbruch | 0 ohne Durchbruch | ok |
| Volumenkörper aus IFC für zweite Kollisionsprüfung | 222 Bau-, 940 TGA-Körper; 8 Teilkörper nicht geschlossen (nur Achsmodell geprüft) | ok |
| IFC-Volumenschnitt TGA gegen Wände, Decken, Bodenplatte, Treppe, Fenster, Türen | keine Durchdringung außerhalb der Aussparungen | ok |
| IFC-Volumenschnitt TGA gegen TGA (nicht verbundene Teile) | 261 Berührungen, alle planmäßige Anschlüsse | ok |

## 6 Zweitrechnung auf unabhängigem Weg

| Prüfung | Ergebnis | Status |
|---|---|---|
| Gebäudeheizlast (Hauptrechnung / Rasterverfahren aus IFC) (Toleranz 3 %) | 3638 / 3608 W, Abweichung -0,81 % | ok |
| Σ Raumheizlasten beheizte Räume (Toleranz 3 %) | 4530 / 4557 W, Abweichung +0,60 % | ok |
| Raumheizlast je Raum, größte Abweichung ≤ 25 W | E07 491 / 503 W | ok |
| Ungünstigster Kreis EG gleich | H04 | ok |
| Druckverlust ungünstigster Strang EG (Blasius/Colebrook / Churchill) (Toleranz 6 %) | 1,215e+04 / 1,167e+04 Pa, Abweichung -3,96 % | ok |
| Pumpe EG: Drehzahlverhältnis im Betriebspunkt (Toleranz 4 %) | 0,5134 / 0,5066 , Abweichung -1,34 % | ok |
| Pumpe EG: Kennlinie bei Auslegungsvolumenstrom über Bedarf | 5,92 m > 1,20 m | ok |
| Ungünstigster Kreis KG gleich | H24 | ok |
| Druckverlust ungünstigster Strang KG (Blasius/Colebrook / Churchill) (Toleranz 6 %) | 7652 / 7641 Pa, Abweichung -0,14 % | ok |
| Pumpe KG: Drehzahlverhältnis im Betriebspunkt (Toleranz 4 %) | 0,3699 / 0,37 , Abweichung +0,04 % | ok |
| Pumpe KG: Kennlinie bei Auslegungsvolumenstrom über Bedarf | 6,90 m > 0,78 m | ok |
| Trinkwasser ungünstigste Entnahmestelle Spüle PWC: Fließdruck (Toleranz 5 %) | 2,426 / 2,397 bar, Abweichung -1,23 % | ok |
| Trinkwasser: Reserve auch in der Zweitrechnung positiv | 2,40 bar ≥ 1,00 bar | ok |
| Spitzenvolumenstrom Hausanschluss von Hand (Toleranz 0,1 %) | 0,8346 / 0,8346 l/s, Abweichung +0,00 % | ok |
| Lüftung ZUL: Gesamtdruckverlust (Toleranz 5 %) | 55,96 / 54,91 Pa, Abweichung -1,88 % | ok |
| Lüftung ZUL: ungünstigster Kanal gleich | Z4 | ok |
| Lüftung ABL: Gesamtdruckverlust (Toleranz 5 %) | 70,12 / 69,27 Pa, Abweichung -1,21 % | ok |
| Lüftung ABL: ungünstigster Kanal gleich | A1 | ok |
| Lüftung: Zuluft ≥ 30 m³/(h·Person) bei 4 Personen | 170 ≥ 120 m³/h | ok |
| Wärmepumpe + Heizstab decken Gesamtleistung bei Norm-Außentemperatur | 4,03 + 6,00 kW ≥ 4,35 kW, Bivalenz -7,9 °C | ok |
| Ausdehnungsgefäß ausreichend | 35 l ≥ 18,1 l | ok |
| Erzeugerkreis: Druckverlust unter Restförderhöhe 600 mbar | 153 mbar | ok |

## 7 Vollständigkeit der Lieferung

| Prüfung | Ergebnis | Status |
|---|---|---|
| Alle geforderten Dateien vorhanden | selbsteinschaetzung.md, erlaeuterungsbericht.pdf, pruefung/abnahme.md | FEHLER |
| Berechnungen je 13 XLSX und PDF |  | ok |
| Interne Verweise gültig | [('README.md', 'selbsteinschaetzung.md'), ('README.md', 'erlaeuterungsbericht.pdf'), ('README.md', 'pruefung/abnahme.md')] | FEHLER |
| Planliste enthält alle Pläne | 53 | ok |
| Planindex einheitlich A |  | ok |

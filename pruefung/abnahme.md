# Abnahme

Stand Index B, 24.12.2026. Alle Pfade werden beim Erzeugen auf Vorhandensein geprüft.

- Lieferliste: 18 von 18 Punkten erfüllt
- Leistungsumfang: 45 von 46 Punkten erfüllt
- Prüfskript: 94 Prüfpunkte, 0 Fehler, 0 ungelöste Kollisionen

„erfüllt“ heißt: Unterlage liegt vor und deckt den verlangten Inhalt ab. Es heißt nicht: freigegeben zur Ausführung. Grenzen stehen in der Spalte Bemerkung, im letzten Abschnitt und in [selbsteinschaetzung.md](../selbsteinschaetzung.md).

## Lieferliste

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| `plaene/` PDF im Blattformat und Maßstab | [plaene/pdf/](../plaene/pdf/) | erfüllt | 58 Pläne A1/A2, Verzeichnis in planliste.md |
| `plaene/` DXF | [plaene/dxf/](../plaene/dxf/) | erfüllt | 58 Dateien, Modellbereich in mm |
| Plankopf, Plannummer, Index, Legende, Maßstabsleiste, Nordpfeil | [planliste.md](../planliste.md) | erfüllt | in jedem Plan; Maßstabsleiste und Nordpfeil entfallen nur bei Schemata, Nordpfeil auch bei Schnitten, Ansichten und Details |
| `modell/` IFC Architektur | [EFH_Architektur.ifc](../modell/EFH_Architektur.ifc) | erfüllt |  |
| `modell/` IFC TGA | [EFH_TGA.ifc](../modell/EFH_TGA.ifc) | erfüllt |  |
| `berechnungen/` XLSX mit Formeln | [berechnungen/](../berechnungen/) | erfüllt | 13 Arbeitsmappen, mit LibreOffice neu berechnet und gegen das Modell verglichen |
| `berechnungen/` PDF-Berichte | [B-01](../berechnungen/B-01_Flaechen_Rauminhalte.pdf), [B-02](../berechnungen/B-02_Bauphysik.pdf), [B-03](../berechnungen/B-03_Heizlast.pdf), [B-04](../berechnungen/B-04_Kuehllast.pdf), [B-05](../berechnungen/B-05_Flaechenheizung_Rohrnetz_Pumpen.pdf), [B-06](../berechnungen/B-06_Waermeerzeuger.pdf), [B-07](../berechnungen/B-07_Trinkwasser.pdf), [B-08](../berechnungen/B-08_Entwaesserung.pdf), [B-09](../berechnungen/B-09_Lueftung.pdf), [B-10](../berechnungen/B-10_Elektro_PV.pdf), [B-11](../berechnungen/B-11_Variantenvergleich.pdf), [B-12](../berechnungen/B-12_Tragwerk_Vorbemessung.pdf), [B-13](../berechnungen/B-13_Brandschutz_Rettungswege.pdf) | erfüllt |  |
| `listen/` | [listen/](../listen/) | erfüllt | 14 Listen als XLSX und PDF |
| `lv/` | [Leistungsverzeichnis.pdf](../lv/Leistungsverzeichnis.pdf), [Leistungsverzeichnis.xlsx](../lv/Leistungsverzeichnis.xlsx), [Kostenberechnung_DIN276.pdf](../lv/Kostenberechnung_DIN276.pdf), [Kostenberechnung_DIN276.xlsx](../lv/Kostenberechnung_DIN276.xlsx) | erfüllt |  |
| `montage/` | [Bauzeitenplan.pdf](../montage/Bauzeitenplan.pdf), [Wartungsplan.pdf](../montage/Wartungsplan.pdf), [Spuel_Druckprobe_Inbetriebnahme.pdf](../montage/Spuel_Druckprobe_Inbetriebnahme.pdf), [Protokolle_P-01_bis_P-10.pdf](../montage/Protokolle_P-01_bis_P-10.pdf), [Montageablauf_TGA.pdf](../montage/Montageablauf_TGA.pdf) | erfüllt |  |
| `erlaeuterungsbericht.pdf` | [erlaeuterungsbericht.pdf](../erlaeuterungsbericht.pdf) | erfüllt |  |
| `annahmen.md` | [annahmen.md](../annahmen.md) | erfüllt |  |
| `quellen.md` | [quellen.md](../quellen.md) | erfüllt | Links und Abrufdatum; Herstellerblätter nur über Suchauszüge gelesen |
| `planliste.md` | [planliste.md](../planliste.md) | erfüllt |  |
| `pruefung/` Prüfskript | [pruefskript.py](../pruefung/pruefskript.py), [zweitrechnung.py](../pruefung/zweitrechnung.py) | erfüllt |  |
| `pruefung/` Prüfbericht | [pruefbericht.md](../pruefung/pruefbericht.md) | erfüllt |  |
| `pruefung/abnahme.md` | [abnahme.md](../pruefung/abnahme.md) | erfüllt |  |
| `README.md` | [README.md](../README.md) | erfüllt |  |

## Leistungsumfang nach Phasen

### Phase 1: Grundlagen

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Standort, Klima, Grundstück, Boden, Anschlüsse | [annahmen.md](../annahmen.md), [erlaeuterungsbericht.pdf](../erlaeuterungsbericht.pdf), [A-101](../plaene/pdf/A-101_Lageplan_mit_Aussenanlagen_und_Hausanschluessen.pdf) | erfüllt |  |
| Raumprogramm, Flächen DIN 277 und WoFlV | [B-01](../berechnungen/B-01_Flaechen_Rauminhalte.pdf), [Raumbuch.pdf](../listen/Raumbuch.pdf) | erfüllt |  |
| Variantenvergleich Wärme, Kälte, Trinkwarmwasser, Lüftung | [B-11](../berechnungen/B-11_Variantenvergleich.pdf) | erfüllt | Preise und Punktwerte sind Annahmen |

### Phase 2: Architektur

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Lageplan, Grundrisse, Bodenplatte, Dachaufsicht | [A-101](../plaene/pdf/A-101_Lageplan_mit_Aussenanlagen_und_Hausanschluessen.pdf), [A-102](../plaene/pdf/A-102_Fundament-_und_Bodenplattenplan.pdf), [A-103](../plaene/pdf/A-103_Grundriss_Kellergeschoss.pdf), [A-104](../plaene/pdf/A-104_Grundriss_Erdgeschoss.pdf), [A-105](../plaene/pdf/A-105_Dachaufsicht.pdf) | erfüllt | Lageplan 1:125, übrige 1:50 |
| Schnitte, Ansichten | [A-201](../plaene/pdf/A-201_Schnitte_A-A_B-B_Technikzentrale_und_Treppe_und_C-C_Treppe.pdf), [A-301](../plaene/pdf/A-301_Ansicht_Sued_und_Ansicht_Nord.pdf), [A-302](../plaene/pdf/A-302_Ansicht_Ost_und_Ansicht_West.pdf) | erfüllt |  |
| Details 1:5 und 1:10 | [A-401](../plaene/pdf/A-401_Detail_Sockel_und_Decke_ueber_KG_15.pdf), [A-402](../plaene/pdf/A-402_Detail_Kellerwand_auf_Bodenplatte_15.pdf), [A-403](../plaene/pdf/A-403_Detail_Fensteranschluss_F03-F04_15.pdf), [A-404](../plaene/pdf/A-404_Detail_Attika_Flachdach_15.pdf), [A-405](../plaene/pdf/A-405_Detail_Deckenauflager_Aussen-_und_Innenwand_15.pdf), [A-406](../plaene/pdf/A-406_Detail_Durchdringung_der_Abdichtung_KG-Wand_und_Dach_15.pdf), [A-407](../plaene/pdf/A-407_Detail_Schwelle_bodentiefe_Elemente_und_Haustuer_15.pdf), [A-408](../plaene/pdf/A-408_Detail_Grube_Hebeanlage_und_Stutzenplan_110.pdf), [A-409](../plaene/pdf/A-409_Detail_Umwehrung_Treppengelaender_und_Treppenauflager_15.pdf), [A-410](../plaene/pdf/A-410_Detail_Innenwandfuss_KG_und_Rohrverkleidungen.pdf), [A-411](../plaene/pdf/A-411_Detail_Attikaablauf_und_Notablauf_15.pdf) | erfüllt |  |
| U-Werte, Feuchte, Wärmebrücken, Sommer, Abdichtung | [B-02](../berechnungen/B-02_Bauphysik.pdf) | erfüllt | S2-Wert des sommerlichen Wärmeschutzes ohne belastbare Quelle; vor Verwendung am Original prüfen |
| Fenster- und Türliste | [Fenster-Tuerliste.pdf](../listen/Fenster-Tuerliste.pdf), [A-501](../plaene/pdf/A-501_Fenster-_und_Tueruebersicht.pdf) | erfüllt |  |
| Treppe, Brandschutz, Rettungswege | [B-13](../berechnungen/B-13_Brandschutz_Rettungswege.pdf) | erfüllt |  |
| Schallschutz | [B-02](../berechnungen/B-02_Bauphysik.pdf) | erfüllt |  |
| Vorbemessung Tragwerk | [B-12](../berechnungen/B-12_Tragwerk_Vorbemessung.pdf) | erfüllt | ausdrücklich keine Statik |
| Öffentlich-rechtlicher Energienachweis nach DIN V 18599 | [B-02](../berechnungen/B-02_Bauphysik.pdf) | teilweise | nicht im Auftrag verlangt; nur H'T gegen Referenzgebäude gerechnet, Primärenergie nicht nachgewiesen |

### Phase 3: TGA-Berechnungen

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Heizlast raumweise und Gebäude | [B-03](../berechnungen/B-03_Heizlast.pdf) | erfüllt |  |
| Kühllast, Näherungsverfahren gekennzeichnet | [B-04](../berechnungen/B-04_Kuehllast.pdf) | erfüllt |  |
| Fußbodenheizung/-kühlung, Kreise, Taupunkt | [B-05](../berechnungen/B-05_Flaechenheizung_Rohrnetz_Pumpen.pdf), [H-111](../plaene/pdf/H-111_Verlegeplan_Fussbodenheizung_Kellergeschoss.pdf), [H-112](../plaene/pdf/H-112_Verlegeplan_Fussbodenheizung--kuehlung_Erdgeschoss.pdf) | erfüllt |  |
| Rohrnetz, ungünstigster Strang, Pumpen | [B-06](../berechnungen/B-06_Waermeerzeuger.pdf) | erfüllt |  |
| Hydraulischer Abgleich, Einstellwerte | [Einstellwerte_Abgleich.pdf](../listen/Einstellwerte_Abgleich.pdf) | erfüllt | kv-Werte und l/min je Kreis; Umdrehungen am Ventil nach Herstellerdiagramm |
| Wärmeerzeuger, Bivalenz, Speicher, MAG, SV, VDI 2035, Schall | [B-06](../berechnungen/B-06_Waermeerzeuger.pdf) | erfüllt | Leistung unter −7 °C extrapoliert |
| Trinkwasser, Zirkulation, Hygiene | [B-07](../berechnungen/B-07_Trinkwasser.pdf) | erfüllt |  |
| Entwässerung, Hebeanlage, Regenwasser, Notentwässerung | [B-08](../berechnungen/B-08_Entwaesserung.pdf) | erfüllt |  |
| Lüftung | [B-09](../berechnungen/B-09_Lueftung.pdf) | erfüllt |  |
| Elektro, MSR, Potentialausgleich, PV | [B-10](../berechnungen/B-10_Elektro_PV.pdf), [Stromkreisliste.pdf](../listen/Stromkreisliste.pdf), [Datenpunkte.pdf](../listen/Datenpunkte.pdf) | erfüllt |  |

### Phase 4: TGA-Pläne

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Heizung | [H-101](../plaene/pdf/H-101_Heizung_Leitungsfuehrung_Kellergeschoss.pdf), [H-102](../plaene/pdf/H-102_Heizung_Leitungsfuehrung_Erdgeschoss.pdf), [H-201](../plaene/pdf/H-201_Strangschema_Heizung_und_Kuehlung.pdf) | erfüllt |  |
| Verlegepläne Fußbodenheizung | [H-111](../plaene/pdf/H-111_Verlegeplan_Fussbodenheizung_Kellergeschoss.pdf), [H-112](../plaene/pdf/H-112_Verlegeplan_Fussbodenheizung--kuehlung_Erdgeschoss.pdf) | erfüllt |  |
| Anlagen- und Regelschema, Funktionsbeschreibung | [H-301](../plaene/pdf/H-301_Anlagenschema_Waermeerzeugung_und_Verteilung.pdf), [H-401](../plaene/pdf/H-401_Regelschema_Funktionsbeschreibung_und_Datenpunkte.pdf), [Datenpunkte.pdf](../listen/Datenpunkte.pdf) | erfüllt |  |
| Kälte | [K-101](../plaene/pdf/K-101_Kuehlung_Kellergeschoss.pdf), [K-102](../plaene/pdf/K-102_Kuehlung_Erdgeschoss.pdf), [K-301](../plaene/pdf/K-301_Anlagenschema_Kuehlbetrieb.pdf) | erfüllt |  |
| Trinkwasser | [T-101](../plaene/pdf/T-101_Trinkwasser_Kellergeschoss.pdf), [T-102](../plaene/pdf/T-102_Trinkwasser_Erdgeschoss.pdf), [T-201](../plaene/pdf/T-201_Strangschema_Trinkwasser.pdf) | erfüllt |  |
| Entwässerung | [S-101](../plaene/pdf/S-101_Entwaesserung_Kellergeschoss.pdf), [S-102](../plaene/pdf/S-102_Entwaesserung_Erdgeschoss.pdf), [S-103](../plaene/pdf/S-103_Grundleitungen_und_Regenwasserbewirtschaftung.pdf), [S-201](../plaene/pdf/S-201_Strangschema_Entwaesserung.pdf) | erfüllt |  |
| Lüftung | [L-101](../plaene/pdf/L-101_Lueftung_Kellergeschoss.pdf), [L-102](../plaene/pdf/L-102_Lueftung_Erdgeschoss.pdf), [L-201](../plaene/pdf/L-201_Strangschema_Lueftung.pdf) | erfüllt |  |
| Elektro/MSR | [E-101](../plaene/pdf/E-101_Elektroinstallation_Kellergeschoss.pdf), [E-102](../plaene/pdf/E-102_Elektroinstallation_Erdgeschoss.pdf), [E-103](../plaene/pdf/E-103_Elektro-MSR_fuer_TGA_und_Potentialausgleich_Kellergeschoss.pdf), [E-201](../plaene/pdf/E-201_Uebersichtsschaltplan_Zaehler-_und_Verteilerschrank.pdf), [E-301](../plaene/pdf/E-301_PV-Anlage_Uebersichtsschaltplan.pdf) | erfüllt |  |
| Technikzentrale 1:20 | [TZ-101](../plaene/pdf/TZ-101_Technikzentrale_und_Hausanschlussraum_Grundriss.pdf), [TZ-102](../plaene/pdf/TZ-102_Technikzentrale_Wandansichten_und_Schnitte.pdf) | erfüllt |  |
| Bad- und Küchenansichten 1:20 | [B-101](../plaene/pdf/B-101_Bad_und_WC_Erdgeschoss_Grundriss_und_Wandansichten.pdf), [B-102](../plaene/pdf/B-102_Kueche_Erdgeschoss_Grundriss_und_Wandansichten.pdf), [B-103](../plaene/pdf/B-103_Duschbad_und_Waschraum_Kellergeschoss_Grundriss_und_Wandansichten.pdf) | erfüllt |  |
| Befestigungspläne | [M-101](../plaene/pdf/M-101_Befestigungsplan_Heizung_und_Trinkwasser_Kellergeschoss.pdf), [M-102](../plaene/pdf/M-102_Befestigungsplan_Entwaesserung_Lueftung_Elektrotrassen_Kellergeschoss.pdf) | erfüllt | Halterabstände für Verbundrohr, PP, PE und Lüftung sind Erfahrungswerte |

### Phase 5: Koordination

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Kollisionsprüfung und Koordinationspläne | [X-101](../plaene/pdf/X-101_Koordinationsplan_alle_Gewerke_Kellergeschoss.pdf), [X-102](../plaene/pdf/X-102_Koordinationsplan_alle_Gewerke_Erdgeschoss.pdf), [X-103](../plaene/pdf/X-103_Koordination_Hoehenschnitte_an_den_engsten_Stellen.pdf), [pruefbericht.md](../pruefung/pruefbericht.md) | erfüllt |  |
| Schlitz- und Durchbruchspläne | [D-101](../plaene/pdf/D-101_Schlitz-_und_Durchbruchsplan_Waende_Kellergeschoss.pdf), [D-102](../plaene/pdf/D-102_Schlitz-_und_Durchbruchsplan_Waende_Erdgeschoss_und_Dachdecke.pdf), [D-103](../plaene/pdf/D-103_Durchbruchsplan_Decke_ueber_Kellergeschoss_und_Bodenplatte.pdf) | erfüllt |  |
| Durchbruchsliste | [Durchbruchsliste.pdf](../listen/Durchbruchsliste.pdf) | erfüllt |  |

### Phase 6: Montageunterlagen

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Stücklisten je Gewerk | [Stueckliste_Entwaesserung.pdf](../listen/Stueckliste_Entwaesserung.pdf), [Stueckliste_Trinkwasser_Sanitaer.pdf](../listen/Stueckliste_Trinkwasser_Sanitaer.pdf), [Stueckliste_Elektro_PV_MSR.pdf](../listen/Stueckliste_Elektro_PV_MSR.pdf), [Stueckliste_Lueftung.pdf](../listen/Stueckliste_Lueftung.pdf), [Stueckliste_Heizung_Kuehlung.pdf](../listen/Stueckliste_Heizung_Kuehlung.pdf), [Stueckliste_Durchbrueche_Abschottung.pdf](../listen/Stueckliste_Durchbrueche_Abschottung.pdf) | erfüllt | Artikelnummern nur, wo belegt |
| LV mit Mengenermittlung | [Leistungsverzeichnis.xlsx](../lv/Leistungsverzeichnis.xlsx) | erfüllt |  |
| Kostenberechnung DIN 276 | [Kostenberechnung_DIN276.pdf](../lv/Kostenberechnung_DIN276.pdf) | erfüllt | Einheitspreise sind Annahmen, ± 20 % |
| Montageablauf, Bauzeitenplan | [Montageablauf_TGA.pdf](../montage/Montageablauf_TGA.pdf), [Bauzeitenplan.pdf](../montage/Bauzeitenplan.pdf) | erfüllt |  |
| Spülen, Druckprobe, Inbetriebnahme, Protokolle, Wartung | [Spuel_Druckprobe_Inbetriebnahme.pdf](../montage/Spuel_Druckprobe_Inbetriebnahme.pdf), [Protokolle_P-01_bis_P-10.pdf](../montage/Protokolle_P-01_bis_P-10.pdf), [Wartungsplan.pdf](../montage/Wartungsplan.pdf) | erfüllt |  |

### Qualitätsprüfung und Abschluss

| Punkt | Dateien | Status | Bemerkung |
| --- | --- | --- | --- |
| Prüfskript ohne Fehler | [pruefbericht.md](../pruefung/pruefbericht.md) | erfüllt |  |
| Sichtprüfung aller Pläne | [sichtpruefung.md](../pruefung/sichtpruefung.md) | erfüllt |  |
| Zweitrechnung | [zweitrechnung.py](../pruefung/zweitrechnung.py), [pruefbericht.md](../pruefung/pruefbericht.md) | erfüllt |  |
| Unabhängige Prüfung durch drei Rollen | [unabhaengige_pruefung.md](../pruefung/unabhaengige_pruefung.md) | erfüllt |  |
| Selbsteinschätzung | [selbsteinschaetzung.md](../selbsteinschaetzung.md) | erfüllt |  |

## Nicht oder nur teilweise erreicht

| Punkt | Stand | Grund |
| --- | --- | --- |
| Normwerte am Original | Werte aus Normen stammen aus frei zugänglichen Sekundärquellen und sind in quellen.md gekennzeichnet | Normtexte sind kostenpflichtig und hier nicht zugänglich |
| Herstellerdaten am Originalblatt | Werte stammen aus Suchauszügen und Händlerseiten | Herstellerseiten waren im Netz dieser Umgebung gesperrt |
| Artikelnummern | nur eingetragen, wo belegt; sonst leer | Vorgabe „nichts erfinden“ |
| Öffentlich-rechtlicher Energienachweis | nur H'T gegen das Referenzgebäude, Primärenergie nicht nachgewiesen | nicht im Auftrag verlangt; dafür ist ein Bilanzprogramm nach DIN V 18599 nötig |
| Hebeanlage: Austausch der Druckleitung je Pumpvorgang | rechnerisch nicht erfüllt (Schaltvolumen 30 l, Leitung 39 l), Nachlauf vorgesehen | Nennweite DN 80 ist für fäkalienhaltiges Abwasser gesetzt; Bestätigung des Herstellers nötig |
| Umdrehungen am Verteilerventil | nicht angegeben, nur Durchfluss und kv-Wert | Herstellerdiagramm nicht zugänglich |
| Fabrikat Pumpengruppe H04 | nur Leistungsanforderung, kein Fabrikat | keine belegte Quelle für ein passendes Produkt gefunden |
| Nachweis von Konsole und Nase am Treppenauflager sowie der Reststege über den Attikaaussparungen | Maße festgelegt, Tragfähigkeit nicht nachgewiesen | Aufgabe der Tragwerksplanung |
| Prüfung durch Menschen | unabhängige Prüfung durch drei getrennte KI-Agenten, nicht durch Fachpersonen | im Auftrag so vorgesehen; ersetzt keine Freigabe |

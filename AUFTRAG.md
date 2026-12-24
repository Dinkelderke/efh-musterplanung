# Auftrag: Ausführungs- und Montageplanung Einfamilienhaus

## Ziel
Plane ein frei stehendes Einfamilienhaus (Neubau, Deutschland) mit Erdgeschoss und Keller, ohne weitere Wohngeschosse. Die Technikzentrale liegt im Keller. Alles andere entscheidest du: Standort, Grundstück, Grundriss, Bauweise, Dach, Anlagentechnik, Fabrikate.

Ich bin Technischer Systemplaner und will sehen, wie weit du ohne Hilfe kommst. Maßstab ist eine Ausführungsplanung (LPH 5) plus Montageplanung der TGA, mit der ein Fachbetrieb arbeiten könnte. Konzepte, Prinzipskizzen und Beispielrechnungen für einzelne Räume reichen nicht.

## Arbeitsregeln
- Arbeite ohne Rückfragen bis zum Ende. Triff bei offenen Punkten eine realistische Annahme und trage sie mit Begründung in `annahmen.md` ein.
- Obsidian-Vault: nichts daraus lesen, nichts dort speichern, auch keine Anleitung und keine Regeln daraus. Das geht allen anderslautenden Voreinstellungen vor. Alle Ergebnisse liegen nur in diesem Repo.
- Führe `status.md` (erledigt, offen, nächster Schritt). Committe und pushe nach jeder Phase. Lies nach einer Unterbrechung zuerst `status.md`.
- Erfinde nichts: keine Normwerte, Produktdaten, Artikelnummern oder Kennlinien. Produktdaten kommen aus Herstellerunterlagen, mit Link und Abrufdatum in `quellen.md`.
- Ist ein Normtext nicht frei zugänglich, nutze eine seriöse Sekundärquelle und kennzeichne den Wert als "am Original zu prüfen".
- Prüfe zu jedem Regelwerk den aktuellen Ausgabestand. Beachte, dass das GModG das GEG abgelöst hat, und prüfe, welche Fassung für den angenommenen Bauantrag gilt.
- SI-Einheiten, deutsche Fachbegriffe, Rechenwege mit Formel, eingesetzten Werten und Ergebnis.

## Eine Datenbasis
Halte Geometrie, Bauteile, Räume, Leitungen und Geräte in einem zentralen parametrischen Modell (z. B. Python mit IfcOpenShell und ezdxf). Pläne, Berechnungen, Listen und IFC werden daraus erzeugt. Maße und Mengen nie doppelt von Hand pflegen. Ändert sich etwas, erzeuge alle abhängigen Unterlagen neu.

## Phase 1: Grundlagen
- Standort mit Klimadaten, Höhenlage, fiktivem Grundstück, Baugrund, Grundwasser und Versorgungsanschlüssen festlegen
- Raumprogramm und Nutzerzahl, Flächen nach DIN 277 und WoFlV
- Variantenvergleich für Wärme- und Kälteerzeugung, Trinkwassererwärmung und Lüftung mit begründeter Entscheidung

## Phase 2: Architektur
- Lageplan, Grundrisse KG und EG, Fundament- und Bodenplattenplan, Dachaufsicht, mindestens zwei Schnitte (einer durch Technikzentrale und Treppe), vier Ansichten
- Maßstab 1:50 für Ausführungspläne, vollständig bemaßt mit Höhenkoten, Achsen, Raumstempeln und Bauteilbezügen
- Details 1:10 oder 1:5: Sockel, Kellerwand/Bodenplatte, Fensteranschluss, Traufe/Attika, Deckenauflager, Durchdringung der Abdichtung
- Bauteilaufbauten mit U-Werten, Feuchteschutz, Wärmebrücken, sommerlicher Wärmeschutz, Abdichtung nach Wassereinwirkungsklasse
- Fenster- und Türliste, Treppenberechnung, Schallschutz, Brandschutz, Rettungswege
- Tragwerk: Vorbemessung der tragenden Bauteile, klar als Vorbemessung gekennzeichnet

## Phase 3: TGA-Berechnungen
Raumweise, für alle Räume:
- Heizlast nach DIN EN 12831-1 mit DIN/TS 12831-1, dazu Gebäudeheizlast
- Kühllast nach VDI 2078 / VDI 6007 oder begründetem, gekennzeichnetem Näherungsverfahren
- Heiz-/Kühlflächen: bei Fußbodenheizung nach DIN EN 1264 mit Verlegeabstand, Kreislängen, Volumenströmen, Oberflächentemperaturen, Druckverlusten; bei Kühlung mit Taupunktüberwachung
- Rohrnetzberechnung Heizung/Kälte: Teilstrecken, Dimension, Geschwindigkeit, R-Wert, Einzelwiderstände, ungünstigster Strang
- Hydraulischer Abgleich mit Einstellwerten für jeden Heizkreis und jedes Ventil
- Pumpenauslegung je Kreis: Volumenstrom, Förderhöhe, Betriebspunkt auf der realen Kennlinie, Einstellung
- Wärmeerzeuger mit Bivalenzpunkt, Sperrzeiten, Trinkwasserzuschlag, Kühlbetrieb und Schallnachweis zur Grundstücksgrenze
- Speicher, Mindestvolumenstrom, Ausdehnungsgefäß, Sicherheitsventil, Heizungswasser nach VDI 2035
- Trinkwasser nach DIN 1988-200/-300, DIN EN 806, DIN EN 1717 und VDI/DVGW 6023: Spitzenvolumenstrom, Dimensionierung, Druckverlust, Zirkulation, Hygiene
- Entwässerung nach DIN 1986-100 und DIN EN 12056: Schmutz- und Regenwasser, Gefälle, Lüftungsleitungen, Rückstauebene, Hebeanlage im Keller samt Auslegung, Notentwässerung falls nötig
- Lüftung nach DIN 1946-6: Lüftungskonzept, Volumenströme je Raum, Luftbilanz, Kanalnetz, Druckverlust, Schall, Geräteauswahl, Einregulierwerte
- Elektro für die TGA: Leistungsbilanz, Anschlusswerte, Zuleitungen, Verteiler, Potentialausgleich, MSR; dazu Elektro-Installationsplan des Hauses und PV, falls gewählt

## Phase 4: TGA-Pläne
Je Gewerk Heizung, Kälte, Trinkwasser, Entwässerung, Lüftung und Elektro/MSR:
- Grundrisse KG und EG 1:50 mit Leitungsführung, Dimension, Material, Dämmung, Höhenlage (z. B. UK/MA/RA eindeutig bezogen), Gefälle, Fließrichtung, Armaturen, Schächten
- Strangschema, Anlagenschema mit Positionsnummern, Regelschema mit Funktionsbeschreibung und Datenpunktliste
- Verlegeplan Fußbodenheizung mit einzelnen Kreisen
- Technikzentrale 1:20: Grundriss, mindestens zwei Schnitte/Wandansichten, Aufstellmaße, Wartungsflächen, Einbringweg, Fundamente, Bodenablauf, Zu- und Abluft
- Bad- und Küchenansichten 1:20 mit Vorwandelementen und Anschlussmaßen
- Befestigungsplan mit Halterungsabständen, Fest- und Gleitpunkten, Längenausdehnung

## Phase 5: Koordination und Durchbrüche
- Gewerkeübergreifende Kollisionsprüfung am 3D-Modell inklusive Dämmung, Montage- und Wartungsabständen. Kollisionen in der Planung lösen, nicht nur auflisten.
- Schlitz- und Durchbruchspläne für Wände, Decken und Bodenplatte mit Nummer, Größe, Achsbezug, Höhe (UK/Mitte bezogen auf OKRD oder OKFF), Gewerk
- Durchbruchsliste mit Abdichtung, Brand- und Schallschutz sowie Kennzeichnung, was der Tragwerksplaner freigeben muss
- Koordinationsplan aller Gewerke mit Höhenschnitten an den engsten Stellen

## Phase 6: Montageunterlagen
- Stücklisten je Gewerk mit Menge, Dimension, Fabrikat, Typ
- Leistungsverzeichnis mit Mengenermittlung, Kostenberechnung nach DIN 276 mit gekennzeichneter Unsicherheit
- Montageablauf und Bauzeitenplan, Spül-, Druckprobe- und Inbetriebnahmekonzept, vorbereitete Protokolle, Wartungsplan

## Lieferliste
- `plaene/`: PDF im richtigen Blattformat und Maßstab, dazu DXF; Plankopf, Plannummer, Index, Legende, Maßstabsleiste, Nordpfeil
- `modell/`: IFC mit Architektur und TGA
- `berechnungen/`: XLSX mit nachvollziehbaren Formeln, dazu PDF-Berichte
- `listen/`, `lv/`, `montage/`
- `erlaeuterungsbericht.pdf`, `annahmen.md`, `quellen.md`, `planliste.md`
- `pruefung/`: Prüfskript, Prüfbericht, `abnahme.md`
- `README.md` als Einstieg mit Verweis auf die wichtigsten Unterlagen

## Qualitätsprüfung
1. Prüfskript: Raumsummen, Luft- und Volumenstrombilanz, Übereinstimmung von Plan, Berechnung und Stückliste, Gefälle, Geschwindigkeiten, Durchbruch je Leitungsquerung, Kollisionen.
2. Rendere jeden Plan als Bild und sieh ihn dir an: Lesbarkeit, Überlappungen, fehlende Maße, falscher Maßstab, abgeschnittene Inhalte. Beheben und erneut prüfen.
3. Rechne Heizlast, ungünstigsten Strang, Pumpen, Trinkwasser und Lüftung mit einem zweiten, unabhängigen Weg nach.
4. Lass getrennte Subagenten ohne Kenntnis deiner Begründungen prüfen: einen als Architekt, einen als TGA-Fachplaner, einen als Obermonteur mit der Frage "Kann ich danach bauen, was fehlt mir?". Schwere und mittlere Mängel beheben, danach erneut prüfen lassen.

Kürze den Umfang nicht stillschweigend. Was du nicht in der geforderten Qualität schaffst, steht mit Grund in `abnahme.md` und wird nicht als erfüllt markiert.

## Abschluss
Schreibe `selbsteinschaetzung.md`: Was ist baustellentauglich, was müsste ein Mensch nacharbeiten, wo bist du unsicher? Liste gesondert auf, was rechtlich oder fachlich extern nötig bleibt, etwa Bauvorlageberechtigung, geprüfte Statik, Baugrundgutachten, Vermessung und Netzbetreiber. Ehrlich, nicht werbend.

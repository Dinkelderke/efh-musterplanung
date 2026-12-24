# Einfamilienhaus mit Keller: Ausführungs- und TGA-Montageplanung

Musterplanung für ein freistehendes Einfamilienhaus (EG 165 m², KG 162 m² BGF, Wohnfläche 128,8 m²) in 48167 Münster auf einem fiktiven Grundstück. Alle Pläne, Berechnungen, Listen und IFC-Modelle entstehen aus einer Datenbasis im Ordner `planung/`.

> **Keine Ausführungsfreigabe.** Die Planung hat eine KI erstellt. Vor Bauantrag und Ausführung sind bauvorlageberechtigte Entwurfsverfassende, geprüfte Statik, Baugrundgutachten, Vermessung und die Bestätigungen der Versorger nötig. Was belastbar ist und was nicht, steht in [selbsteinschaetzung.md](selbsteinschaetzung.md).

## Einstieg

| Ich suche | Unterlage |
|---|---|
| Überblick über das Projekt | [erlaeuterungsbericht.pdf](erlaeuterungsbericht.pdf) |
| alle Pläne, Berichte und Listen | [planliste.md](planliste.md) |
| Grundrisse Architektur | [KG](plaene/pdf/A-103_Grundriss_Kellergeschoss.pdf), [EG](plaene/pdf/A-104_Grundriss_Erdgeschoss.pdf), [Schnitte](plaene/pdf/A-201_Schnitte_A-A_B-B_Technikzentrale_und_Treppe_und_C-C_Treppe.pdf) |
| Koordination aller Gewerke | [KG](plaene/pdf/X-101_Koordinationsplan_alle_Gewerke_Kellergeschoss.pdf), [EG](plaene/pdf/X-102_Koordinationsplan_alle_Gewerke_Erdgeschoss.pdf), [Höhenschnitte](plaene/pdf/X-103_Koordination_Hoehenschnitte_an_den_engsten_Stellen.pdf) |
| Technikzentrale 1:20 | [Grundriss](plaene/pdf/TZ-101_Technikzentrale_und_Hausanschlussraum_Grundriss.pdf), [Ansichten](plaene/pdf/TZ-102_Technikzentrale_Wandansichten_und_Schnitte.pdf) |
| Anlagen- und Regelschema | [Heizung](plaene/pdf/H-301_Anlagenschema_Waermeerzeugung_und_Verteilung.pdf), [Kühlung](plaene/pdf/K-301_Anlagenschema_Kuehlbetrieb.pdf), [Regelung](plaene/pdf/H-401_Regelschema_Funktionsbeschreibung_und_Datenpunkte.pdf) |
| Durchbrüche | [Liste](listen/Durchbruchsliste.pdf), [KG](plaene/pdf/D-101_Schlitz-_und_Durchbruchsplan_Waende_Kellergeschoss.pdf), [Wände EG und Dachdecke](plaene/pdf/D-102_Schlitz-_und_Durchbruchsplan_Waende_Erdgeschoss_und_Dachdecke.pdf), [Decke über KG](plaene/pdf/D-103_Durchbruchsplan_Decke_ueber_Kellergeschoss_und_Bodenplatte.pdf) |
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

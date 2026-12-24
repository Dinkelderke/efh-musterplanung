# Selbsteinschätzung

Stand Index {INDEX}, {DATUM}. Musterplanung, erstellt von einer KI ohne Ortskenntnis, ohne Fachaufsicht und ohne Zugriff auf Normtexte.

**Kurzfassung:** Geometrie, Leitungsführung, Mengen und Berechnungen sind in sich stimmig und zweifach gerechnet. Das Paket ist eine belastbare Grundlage für eine fachliche Prüfung. Freigegeben zur Ausführung ist es nicht: Statik, Baugrund, Vermessung und mehrere Hersteller- und Normwerte fehlen oder sind nicht am Original geprüft.

## Was nach Freigabe auf der Baustelle nutzbar ist

- **Leitungsführung und Durchbrüche.** Alle Leitungen sind mit Dämmung in 3D geführt und von zwei getrennten Verfahren auf Kollisionen geprüft. Jeder Durchbruch hat Nummer, Größe, Achsmaß und Höhe.
- **Mengen.** Stücklisten, LV und Pläne kommen aus denselben Daten.
- **Auslegung.** Heizlast, Rohrnetz, Pumpen, Trinkwasser und Lüftung sind mit einem zweiten Rechenweg bestätigt (Abweichungen in pruefung/pruefbericht.md).
- **Montageablauf, Haltepunkte, Protokolle, Einstellwerte.** Damit lassen sich Abgleich und Inbetriebnahme vorbereiten.

## Was ein Mensch nacharbeiten muss

| Thema | Grund |
| --- | --- |
| Fabrikate festlegen und Datenblätter prüfen | Herstellerseiten waren nicht erreichbar. Werte stammen aus Suchauszügen. Maße und Stutzenlagen vor Bestellung abgleichen, vor allem Speicher, Hydraulikstation, Lüftungsgerät und Hebeanlage |
| Formteile je Leitung | Bögen, Übergänge und Pressfittings sind als Zuschlag und Stückzahl erfasst, nicht als gefertigte Isometrie mit Einbaumaßen (z-Maßen) |
| Einstellung am Verteilerventil | Durchfluss und kv-Wert sind berechnet; die Umdrehung liest der Monteur am Herstellerdiagramm oder am Durchflussmesser ab |
| Architekturdetails | Regeldetails 1:5 liegen vor. Fensterstatik, Raffstoreanschluss, Haustürschwelle und Lichtschachtanschluss brauchen Werkplanung der Hersteller |
| Bewehrung | nur Mengenannahme, keine Bewehrungspläne. Treppenauflager und Attikaaussparungen sind vermaßt, aber nicht nachgewiesen |
| Pumpengruppe H04 | Leistung ist beschrieben, ein Fabrikat ist nicht belegt |
| Elektro | Stromkreise und Verteiler sind ausgelegt. Selektivität, Kurzschlussströme und Schaltpläne des Verteilers fehlen |
| Einheitspreise | Planerannahmen, durch Angebote zu ersetzen |
| Energienachweis | nur Transmissionswärmeverlust gegen Referenzgebäude, kein Nachweis nach DIN V 18599 |

## Wo ich unsicher bin

- **Eigene Prüfung.** Skript, Zweitrechnung und Prüfrollen stammen alle von KI. In vier Prüfrunden kamen auch Mängel ans Licht, die von Anfang an im Plan standen und zuvor niemand gemeldet hatte, etwa ein zu kurzer Türpfeiler und ein Treppenauflager ohne Fuge. Weitere solche Stellen sind wahrscheinlich.
- **GModG.** Die ausgewerteten Quellen widersprechen sich beim zulässigen Primärenergiebedarf für Neubauten ab 2027.
- **Sommerlicher Wärmeschutz.** Der Wohnraum hält den Grenzwert nur knapp ein, und ein Tabellenwert (S2) ist nicht belegt. Schon eine kleine Korrektur kann den Nachweis kippen.
- **Wärmepumpe unter −7 °C.** Leistung extrapoliert. Der Heizstab hat ausreichend Reserve, der Stromverbrauch ändert sich aber.
- **Grundwasser.** Liegt der Bemessungswasserstand höher als angenommen, gilt drückendes Wasser. Dann ändern sich Abdichtung, Bodenplatte und Lichtschächte.
- **Regen und Versickerung.** Regendaten aus Sekundärquellen, Durchlässigkeit des Bodens angenommen.
- **Schall der Lüftung und Druckverluste der Zubehörteile.** Geschätzt, weil Herstellerwerte im Betriebspunkt fehlen.
- **Kühlung.** Näherungsverfahren statt vollständiger Rechnung nach VDI 2078. Die Fußbodenkühlung ist nur eine Stützkühlung.
- **Hebeanlage.** Das Schaltvolumen (30 l) ist kleiner als der Inhalt der Druckleitung (39 l). Der vollständige Austausch je Pumpvorgang ist nur über den eingestellten Nachlauf zu erreichen; das muss der Hersteller bestätigen.
- **Bäder.** Die Fußbodenheizung allein bringt nur etwa 21 bis 22 °C. Die 24 °C hängen am elektrischen Handtuchheizkörper.
- **Zuluft-Bodenauslässe im EG.** Die Trittfestigkeit ist nicht belegt und vor Bestellung schriftlich zu klären.
- **Schutz der Außenleitungen vor Frost.** Für die vorgesehenen Frostschutzventile habe ich keine Freigabe des Wärmepumpenherstellers gefunden.
- **Bodenpressung.** Unter der Mittelwand liegt sie über dem üblichen Dauerwert der Standarddämmung. Dort ist festeres Material vorgesehen; der Nachweis steht aus.

## Extern zwingend nötig

| Leistung | Wer |
| --- | --- |
| Entwurfsverfassung und Bauantrag | bauvorlageberechtigte Person |
| Standsicherheitsnachweis, Bewehrungspläne, Freigabe der Durchbrüche | Tragwerksplanung, je nach Landesrecht mit Prüfung |
| Baugrundgutachten mit Grundwasserstand und Durchlässigkeit | Baugrundsachverständige |
| Lageplan, Absteckung, Höhen | Vermessung |
| Wärmeschutz- und Energienachweis nach GModG, Energieausweis | ausstellungsberechtigte Person |
| Anschluss Strom, § 14a EnWG, PV-Anmeldung | Netzbetreiber, eingetragener Elektrobetrieb |
| Wasseranschluss, Druck, Zähler | Wasserversorger, eingetragener Installationsbetrieb |
| Kanalanschluss, Sohlhöhe, Versickerung | Stadtentwässerung, untere Wasserbehörde |
| Kältemittel R290: Aufstellung, Schutzbereich, Inbetriebnahme | Fachbetrieb nach Herstellervorgabe |
| Trinkwasser-, Druck-, Dichtheits- und Elektroprüfungen mit Protokoll | ausführende Fachbetriebe |

## Fazit

Für die Kalkulation, die Koordination und als Vorlage für eine Fachplanung ist das Paket weit genug. Bauen würde ich danach erst, wenn eine Fachperson je Gewerk die Unterlagen geprüft hat und die externen Nachweise vorliegen.

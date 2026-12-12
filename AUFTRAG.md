# Entwicklungsauftrag für dot

Entwickle Joni V2 als überprüfbares Forschungsprojekt. Beginne beim letzten Eintrag in FORSCHUNG.md. Erhalte Joni V1 als Vergleichsstand. Dokumentiere vor jedem Versuch Hypothese, Gegenhypothese, Kontrollgruppe, Messgröße und Abbruchkriterium. Trenne vorhandene Implementierungen, eigene Entwürfe und gemessene Resultate.

## Nächster Arbeitsschritt E02

Prüfe, wann ein umbenannter oder umformulierter Bericht fälschlich als neue Evidenz gilt. Erzeuge lokale Testfälle mit separater, für den Prüfer unsichtbarer Referenzzuordnung. Nutze Kopien mit geänderten IDs, unabhängige Messungen mit identischen Werten, fehlende Herkunft, ein Gegenbeispiel und eine fachlich geänderte Methode. Vergleiche bloßes Berichtzählen, E01 und eine Variante mit expliziten Ableitungsbeziehungen.

Berichte falsche Bestätigungen, fälschlich zusammengelegte unabhängige Messungen, ungeklärte Fälle und übersehene Gegenbeispiele getrennt. Sind zwei Fälle anhand der zugänglichen Daten ununterscheidbar, benenne die fehlende Information. Eine Variante, die alles zurückstellt, muss an Positivkontrollen scheitern. Ein erfolgreicher Versuch verlangt weniger falsche Bestätigungen ohne Verlust belegter unabhängiger Messungen und ohne übersehenes Gegenbeispiel. Fixiere die Fälle vor der Auswertung. Lege Tests, reproduzierbaren Aufruf und Ergebnis als eigenen Änderungsvorschlag vor.

## Sechs Entwicklungsschritte

1. **Bestandsaufnahme.** Prüfe zuerst [Joni V1](https://github.com/hstre/Joni/tree/main/src/joni), [Kevin](https://github.com/hstre/Kevin/tree/main/src/kevin), [Layer 9](https://github.com/hstre/Layer_9/tree/claude/layer9-code-migration-obma6d) und den [DESi-Abschlussbericht](https://github.com/hstre/Joni/blob/main/PROJEKTABSCHLUSS.md). Halte pro Baustein Fundstelle, Commit, bekannte Grenzen und Wiederverwendbarkeit fest. Vergleiche E01 mit den früheren Aktivierungsregeln.
2. **Architektur.** Ordne PES die Kontinuität von Bewertungen, Alexandria die Herkunft und MIVP die deklarierte Konfiguration zu. Unterscheide Akteur, Methode, Version, Prüfbericht und Beobachtung. Prüfe [Alexandria-MIVP](https://github.com/hstre/Alexandria-MIVP) und [PERSIST](https://github.com/hstre/PERSIST-Protocol) vor einer Neuimplementierung. Dokumentiere jede Übernahme und Verwerfung.
3. **Kern.** Ergänze ein austauschbares Modellinterface mit lokalem Testadapter, versionierten Verfahren, Quellen und nachvollziehbaren Revisionen. Teste einen Neustart und einen Adapterwechsel. Eine zurückgezogene Annahme darf dabei nicht unbemerkt zurückkehren.
4. **Transfer.** Führe E02 durch. Trenne Abstammung, verdeckte Prüferurteile und Datenquellen wie in [Embryo](https://github.com/hstre/Embryo). Protokolliere Angebot, Übernahme, eigenen Test, Ablehnung und Rückmeldung. Nutzungsrechte und Gegenleistung beim Methodenhandel sind offen. Eine empfangene Methode erteilt keine Handlungsbefugnis.
5. **Selbstentwicklung.** Vergleiche Kandidaten isoliert mit dem bisherigen Stand. Teste Geltungsgrenzen, Rücknahme und unerwünschte Nebenwirkungen. Nutze [CEM](https://ssrn.com/abstract=7390898) für die Trennung von Einfluss und Änderungsbefugnis und [DCB](https://github.com/hstre/DCB) als Prüfdesign. Änderungen an Berechtigungen und Prüfkriterien separat zur menschlichen Entscheidung vorlegen.
6. **Wirksamkeit.** Vergleiche dasselbe Modell ohne Speicher, mit einfachem Abruf und mit Joni V2 bei gleichem Budget. Variiere zusätzlich richtige, irrelevante und vertauschte Verfahrensschritte. Messe an zurückgehaltenen Aufgaben Korrektheit, wiederkehrende Fehler, Schäden durch falsche Übernahme und Kosten. Berichte auch Nullresultate. Lokale Strukturtests ersetzen diesen Vergleich nicht.

## Arbeitsweise

Pro Änderung eine überprüfbare Frage. Halte in FORSCHUNG.md fest, was widerlegt wurde und welche Entscheidung daraus folgt. Nutze für lokale Tests synthetische Daten. Veröffentliche keine privaten Gesprächsinhalte oder Zugangsdaten. Für externe Modellläufe zuerst Budget und Datenfreigabe klären. Bearbeite bis dahin die lokal prüfbaren Schritte weiter.

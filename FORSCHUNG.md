# Forschungstagebuch

## 12. Dezember 2026 · E01 · Lokaler Funktionstest

**Frage.** Genügt eine erhaltene Versuchskennung, um das mehrfache Zählen eines weitergereichten Berichts zu verhindern?

**Aufbau.** Drei unveränderte Kopien und ein Rücklauf. Die naive Kontrolle akzeptiert ab zwei Berichten. Der Prototyp verlangt zwei verschiedene deklarierte Datenquellen. Zwei Erfolge sind Testvorgaben. Der Fehlschlag wird in der Demo aus den gültigen Messwerten 0, 2 und 4 berechnet. Wer die Null verwirft, erhält 3 statt 2.

| Schritt | Berichte | Versuche | Quellen | Status |
| --- | --- | --- | --- | --- |
| Rücklauf | 4 | 1 | 1 | open |
| Zweite Quelle | 5 | 2 | 2 | candidate |
| Gegenbeispiel | 6 | 3 | 3 | review |

**Befund.** Sechs lokale Tests bestanden. Bei erhaltener Versuchskennung scheitert die naive Kontrolle am Rundlauf. Der Prototyp unterscheidet den Rundlauf von einer weiteren Quelle. Die erneute Prüfung bleibt nach Öffnen der Datenbank für A, B und C sichtbar.

**Grenze.** Kein Modelllauf, keine verblindete Studie. Neue IDs können dieselbe Quelle verschleiern. Das Verfahren kennt weder eine Korrekturfreigabe noch mehrere Eltern. Die Ergebnisse begründen keine allgemeine Aussage über die Leistung von Joni.

**Nächster Versuch.** E02 aus AUFTRAG.md. Zunächst die Referenzfälle und Kontrollen festschreiben.

## 12. Dezember 2026 · E02 · Herkunft statt Bericht-ID

Der [Versuchsplan](experiments/e02/PROTOKOLL.md), die 13 synthetischen Fälle und der getrennte Referenzschlüssel waren vor der Auswertung lokal per Git und SHA-256 fixiert. Der Prüfer sieht keine Fall-ID oder Referenzlabels. Alle Arme erhalten denselben Ausschnitt für Methodenversion v1. Der Schlüssel wird erst nach Berechnung der Prüfurteile geladen. Das ist keine unabhängige Verblindung der Entwicklung.

```sh
python3 -m unittest -v
python3 measure_e02.py
```

| Arm | Falsche Bestätigungen | Falsch vereinigte belegte Paare | Offen insgesamt | Belegte Positivkontrollen nicht bestanden | Gegenbeispiel übersehen | Berichte ohne Zuordnung |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Berichte zählen | 8 | 0 | 1 | 0 | 1 | 0 |
| E01 | 4 | 0 | 4 | 0 | 0 | 1 |
| Deklarierte Ableitungen und Ursprünge | 0 | 0 | 9 | 0 | 0 | 7 |
| Immer offen | 0 | 0 | 13 | 3 | 1 | 28 |

**Lokaler Befund.** Das vorab definierte Kriterium ist erfüllt. Der Ableitungsarm hält eine umbenannte Kopie zusammen, trennt zwei belegte Ursprünge trotz gleichem Messwert, zählt die fachlich geänderte Methode nicht als Stütze für v1 und erkennt den relevanten Fehlschlag. Die sechs E01- und drei E02-Tests bestanden. Der entartete Arm scheitert an allen drei belegten Positivkontrollen. Die Zahl falscher Vereinigungen wird nur an diesen Kontrollen gemessen, nicht als allgemeines Gütemaß.

**Negativbefund.** c07 und c08 haben identischen sichtbaren Input. Eine Kopie mit neuen IDs und eine tatsächlich unabhängige Messung ohne geeigneten Herkunftsnachweis lassen sich nicht unterscheiden. Der Kandidatenarm hält folgerichtig beide offen und lässt damit auch eine echte unabhängige Messung ungenutzt. Benötigt wird ein belastbarer Verweis auf die ursprüngliche Beobachtung bzw. die getrennte Erhebung. Verschiedene deklarierte Ursprünge sind im Versuch synthetisch vorgegeben; die Implementierung erkennt keine erfundenen Quellen und prüft keine Semantik. Kein Modell wurde getestet, kein Verfahren freigegeben.

**Nächster Schritt.** Ein zuerst fixierter Neustart-/Adapterwechsel-Test: Eine zurückgezogene Annahme bleibt im Journal sichtbar, erreicht aber nicht mehr den tatsächlichen nächsten Prüferinput. Vergleich mit Abruf ohne aktive Sicht, daneben eine unveränderte Kontrolle. Siehe [Bestandsaufnahme](BESTAND.md).

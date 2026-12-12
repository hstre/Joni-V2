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

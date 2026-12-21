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

## 13. Dezember 2026 · E03 · Freigegebene Revision nach Prozessneustart

[Versuchsplan und Kriterien](experiments/e03/PROTOKOLL.md), synthetische Eingaben und Sollfälle wurden vor dem lokalen Lauf als eigener Commit fixiert.

```sh
python3 -m unittest -v
python3 measure_e03.py
```

| Prüfpunkt | Ergebnis |
| --- | --- |
| Warme Prüfanfragen, JSON A und TSV B | 2/2 korrekt |
| Je ein neu gestarteter Python-Prozess, A und B | 2/2 korrekt |
| Negativkontrollen über beide Formate | 10/10 als falsch erkannt |
| Audit vor und nach erneutem Öffnen | Alle vier Revisionen erhalten |
| Gesamte lokale Testsuite | 12 bestanden |

**Befund.** Beide lokalen Empfänger erhielten als Finanzierungsprämisse nur die bestätigte Korrektur p2. Die unverwandte Prämisse u1, die Quelltexte und die jeweilige Methodenversion blieben erhalten. Der alte Stand p1 und der jüngere, nicht bestätigte Entwurf p3 blieben im Audit, aber außerhalb der tatsächlichen Prüfanfrage. Beim erneuten Start wurde dasselbe SQLite-Journal gelesen, nicht die alte Prüfanfrage wiederverwendet.

**Negativbefund.** „Neueste Zeile“ lieferte in beiden Formaten p3 statt p2. Ungefilterter Abruf, leere Eingabe, Entwurf im Nebenfeld und Wiederverwendung einer alten aufgezeichneten Anfrage wurden ebenfalls erkannt. Eine korrekte Prämissenliste allein hätte das unerlaubte Nebenfeld nicht entdeckt. Eine nachträgliche Bestätigung eines Entwurfs mit altem Vorgänger wurde in einem gesonderten Test zurückgewiesen.

**Grenze.** Lokaler Test mit zwei Formaten, kein LLM, keine semantische Messung. Die alte Anfrage wurde absichtlich wiedergegeben; ein Produktivcache wurde nicht implementiert oder getestet. Die Bestätigung ist eine explizite Schnittstelle für einen vertrauenswürdigen lokalen Aufrufer, keine geprüfte Rollenberechtigung. Reiner Widerruf ohne Ersatz und abhängige Entscheidungen sind noch nicht implementiert. Die PERSIST-Kategorie „active“ wurde absichtlich nicht als Freigabeliste übernommen: Sie umfasst auch Vorschläge und bestrittene Positionen.

**Nächster Versuch.** Getrennte Methodenversionen an einem durchgespielten Transferprotokoll prüfen: Angebot, Übernahme als Vorschlag, eigener Versuch, Ablehnung oder Bestätigung und Rückmeldung. Ein abgelehnter Vorschlag und eine zurückkehrende Kopie dürfen weder die freigegebene Methode ersetzen noch als unabhängige Bestätigung zählen. Auswahl und Aktivierung getrennt lassen.

## 14. Dezember 2026 · E04 · Methodentransfer ohne stille Aktivierung

[Versuchsplan und Sollspuren](experiments/e04/PROTOKOLL.md) vor Ausführung per Git und SHA-256 fixiert. Reproduzierbar mit `python3 measure_e04.py` und `python3 -m unittest -q`.

| Schritt | Ursprünge für Kandidat | Urteil | Operativ |
| --- | ---: | --- | --- |
| v2 angeboten, nicht ausgeführt | 0 | wartet | v1 |
| v2 lokal getestet: 3 statt 2, Null ging verloren | 1 | abgelehnt | v1 |
| v3: erfolgreicher Fremdbericht und umbenannte Kopie | 1 | wartet | v1 |
| v3 zusätzlich lokal getestet: 4 wie erwartet | 2 | empfohlen | v1 |

Ablehnung und Empfehlung gingen mit dem jeweiligen lokalen Messbeleg an eine simulierte Rückmeldebox für den Ursprung. Kein Versand. Beide Negativkontrollen schlugen wie erwartet an: Berichtzählung hätte eine Kopie als zweite Stütze gewertet; das neueste Angebot hätte v1 ungeprüft verdrängt. Ein wiederholter lokaler Test auf demselben Datensatz zählt nicht doppelt. 15 lokale Tests bestanden; zwei frische Prozesse lieferten dieselbe Demo-Ausgabe.

**Grenze.** Synthetische Versuchsidentität, keine reale Herkunftsprüfung. Ausführung nur vorher festgelegter Verfahren. Kein dauerhaft gespeicherter Transfer, kein realer Empfänger, keine automatische Freigabe und kein Modell. Das Beispiel prüft Trennung und Buchführung, keinen Nutzen der Methode auf fremden Aufgaben.

**Nächster Versuch.** V1-Laufsteuerung und Modellprofile als Referenz für einen begrenzten, lokal weiterlaufenden V2-Prototyp nutzen. Vor einem Dienstlauf Wiederaufnahme und Wiederholung ohne doppelte Beobachtung testen; erst danach isolierte Kandidaten gegen v1 vergleichen. Keine Übernahme von V1-Veröffentlichung oder Schreibrechten, kein Oracle-Deployment in E04.

## 14. Dezember 2026 · E05 · Prüfbefund als Eingabe der nächsten Entscheidung

[Versuchsplan](experiments/e05/PROTOKOLL.md) vor Ausführung festgeschrieben. Joni 1 hatte bereits Laufsteuerung, Journal, getrennte Modellprofile und Methodentests. Die späteren versiegelten Testereignisse änderten aber nicht die für die Aktivierung gelesenen alten Zähler. Außerdem blieben im dokumentierten Versuch viele Kandidaten mangels passender Testaufgabe ungetestet. Deshalb liest E05 Empfehlungen aus genau den gespeicherten Befunden und zeigt nicht testbare Kandidaten ausdrücklich an.

Lokaler Befund: Ein absichtlicher Prozessabbruch vor dem Commit hinterließ keinen halben Befund. Nach Neustart führten die beiden passenden Versuche zu Ablehnung (3 statt 2) bzw. Empfehlung (4 wie erwartet); ein Kandidat ohne passendes Verfahren blieb blockiert. Ein neuer Auftragsname für denselben Versuch und ein weiterer Neustart erzeugten keine Beobachtung. Unpassende Methodenversionen wurden nicht ausgeführt. Die operative Methode blieb v1. 16 lokale Tests bestanden.

Der Actions-Pilot führt die Tests und diese synthetischen Zyklen in einer temporären Datenbank aus. Kein Modell, keine selbst gewählten externen Aktionen, kein Schreibzugriff auf GitHub und keine Freigabe. Nicht geprüft: Langzeitbetrieb, persistenter Zustand zwischen Actions-Jobs, oder der Nutzen auf realen Aufgaben. Noch kein Ersatz für V1s vollständigen Forschungsbetrieb.

## 15. Dezember 2026 · E06 · Übergabe zwischen Jobs

[Vorab fixiert](experiments/e06/PROTOKOLL.md). Der e06-Verbraucher prüft
Dateiprüfsumme, Lauf, Laufversuch, Produzent, Revision und Zustand vor Fortsetzung.
Der lokale CLI-Lauf mit separatem Verzeichnis und frischer Arbeitsdatenbank las
v2 (3, Fehlschlag), bevor v3 (4) gemessen wurde. Zwei unabhängige Verbraucher
lieferten dasselbe Ergebnis; erneute Ausführung erzeugte keine neue Beobachtung.
v4 blieb blockiert, v1 operativ. v3s einzelner Erfolg ist keine Empfehlung.
Ein ungültiger ältester Eintrag wurde protokolliert und blockierte den folgenden
gültigen Versuch nicht. Historische E05-Ausgabe bleibt als Vergleich unverändert.

21 Tests: Fehlende oder veränderte Dateien, abweichende Metadaten und ein gültiger,
aber zu früher SQLite-Stand wurden abgewiesen. Der letzte Kontrollfall bleibt
auch mit neu berechneter Prüfsumme falsch. Das Manifest ist kein Schutz gegen
einen kompromittierten Produzenten: Übergabe nur über den benannten Job desselben
Workflow-Versuchs. Ein isolierter Neustart des Verbraucherjobs muss bei fehlendem
Artefakt für den neuen Versuch sichtbar abbrechen; stattdessen beide Jobs neu
starten. Kein Modell, kein Cron und keine Aussage über getrennte Workflow-Läufe.

## 16. Dezember 2026 · E07a · Nur den Verbraucherjob wiederholen

Der [Versuchsplan](experiments/e07/PROTOKOLL.md) wurde vorher als eigener
Commit fixiert. Der Verbraucher ermittelt den Erzeugungsversuch aus den
Job-Ausgaben des Produzenten statt aus seinem eigenen Wiederholungszähler.
Fehlende oder inkonsistente Angaben stoppen den Job vor dem Download.
Workflow-Rechte bleiben unverändert.

Befund: Im [realen Actions-Lauf](https://github.com/hstre/Joni-V2/actions/runs/49766748081)
war der erste Versuch grün. Anschließend wurde nur der Verbraucher zur
Wiederholung angefordert. Das [Jobprotokoll](https://github.com/hstre/Joni-V2/actions/runs/49766748081/job/153315230050)
zeigte dieselbe Lauf-ID, Produzent 1 und Verbraucher 2. v2s Fehlschlag
war vor Ausführung sichtbar, v3 wurde danach als Fixture-Erfolg gemessen.
Genau zwei Beobachtungen, v4 blockiert, v1 unverändert operativ; ein weiterer
lokaler Zyklus fügte nichts hinzu. Die E06-Auswahl nach eigener Attempt-Nummer
hätte für diesen Wiederholungsfall einen anderen Namen berechnet; das wurde
per Namensvergleich geprüft, nicht durch eine zweite reale Fehlersimulation.
21 lokale Tests bestanden; zusätzliche lokale Shell-Kontrollen verwarfen
falschen Versuch, falsche Lauf-ID und fehlende Identität vor Download.

Separater lokaler Vorversuch für E07b: Ein frischer Prozess mit symbolischer
Lauf-ID 56 konnte die Daten aus Lauf 55 fortsetzen, wenn ihm 55 als expliziter
Vorgänger übergeben wurde. Der gültige ältere Stand 54, die eigene Lauf-ID 56
als angeblicher Vorgänger und der fehlende Snapshot wurden ohne neue DB
zurückgewiesen. Das testet keine Übertragung aus einem anderen Actions-Lauf.
Noch offen: autoritativer Vorgänger, dauerhafte Veröffentlichung nach Absturz
und konkurrierende Nachfolger. Kein Zeitplan, kein LLM und keine Freigabe.

## 17. Dezember 2026 · E07b/c · Exakter Vorgänger und ein dauerhafter Nachfolger

[Versuchsplan](experiments/e07bc/PROTOKOLL.md) vor Ausführung per Git fixiert.
Reproduzierbar mit `python3 -m unittest -v test_e07`.

| Kontrolle | Lokaler Befund |
| --- | --- |
| Exaktes Artefakt fehlt, neueres sichtbar | Abbruch mit erwarteter Identität und letzter Sequenz |
| Wiederherstellung | Nur bei identischen Bytes aus expliziter Ersatzablage |
| Zwei Prozesse auf demselben Vorgänger | Ein Commit, ein Konflikt (6 von 6 Durchläufen) |
| Kontrollarm ohne Vorgängervergleich | Zweiter Schreiber überschreibt ersten |
| Prozessabbruch vor Commit | Alter Stand bleibt; Wiederholung muss erneut schreiben |
| Prozessabbruch nach Commit | Neuer Stand bleibt; erneute identische Publikation erzeugt keinen weiteren Eintrag |

27 lokale Tests bestanden. Das SQLite-Experiment speichert Zeiger und
Nutzdaten gemeinsam in einem Append-only-Protokoll; fehlender Zustand
wird nicht implizit initialisiert. Der Artefakt-Katalog ist ein Testmodell,
kein GitHub-Download; die konfigurierten Kopien wurden nicht remote geprüft.
Gemessen ist höchstens eine autoritative lokale Publikation pro Vorgänger,
nicht eine einmalige Ausführung der Forschungsarbeit. Das Labor prüft
auch keine Freigabe und keine fachliche Gültigkeit eines Kandidaten.
Kein laufübergreifender GitHub-Dienst, kein zusätzlicher Zugriff, kein Zeitplan.

## 18. Dezember 2026 · E07d · Artefakt-Identität am API-Rand

[Versuchsplan](experiments/e07d/PROTOKOLL.md) vor Implementierung als
eigener lokaler Git-Commit fixiert. Reproduzierbar mit
`python3 experiments/e07d/measure.py`. Der exakte Vergleich akzeptierte
beide Positivkontrollen und verwarf alle neun Negativkontrollen. Der
Kontrollarm aus Name und der gerade gelieferten Prüfsumme akzeptierte
sechs falsche Fälle, darunter dieselben Bytes unter einer anderen
Artefakt-ID im selben Lauf. Die übrigen 27 lokalen Tests blieben grün.

Reale öffentliche API-Metadaten für Artefakt 16983611423 lieferten
Lauf 49766748081, Repository 1493361203, Erzeuger-Commit 98e9ebe und
eine SHA-256-Angabe; der Archivabruf ohne Anmeldung blieb HTTP 401.
Der Branchkopf von PR #7 ist inzwischen weitergerückt. Geprüft wurde
nicht, ob die Angabe mit den heruntergeladenen ZIP-Bytes übereinstimmt.
Das Labor verarbeitet synthetische ZIPs, keine Live-Archive. Der
vorgegebene Tupelwert muss außerhalb der Downloadantwort festgelegt
sein; dieser Test begründet keine dauerhafte Autorität.

Nächster Versuch nach Freigabe: Ein separater, einmaliger lesender
GitHub-Job gegen einen festgelegten Produzentenlauf. Nur synthetische
Daten; kein neues Repository-Recht, kein PAT, keine Schreibrechte,
kein Zeitplan und kein Merge. Bei unzugänglichem oder abweichendem
Vorgänger sichtbar abbrechen, nicht auf einen neueren Stand ausweichen.

## 19. Dezember 2026 · E08a · Einen passenden Prüfvertrag finden

[Plan](experiments/e08a/PROTOKOLL.md) vor Implementierung lokal fixiert
(Plan-Datei SHA-256 `75d2fcdc69e16419631eed7c511309cc3450a7f20e8916491b0026faaad84e58`).
Befund auf zehn vorab festgelegten synthetischen Fällen:

| Auswahlregel | Richtige Fits von 2 | Fehlfits eingeplant von 6 | Ungeklärte eingeplant von 2 |
| --- | ---: | ---: | ---: |
| Nur exakte Versionsbindung (ohne Vertragsprüfung) | 1 | 1 | 1 |
| Nur gleicher Problemtag | 2 | 5 | 2 |
| Deklarierter Prüfvertrag | 2 | 0 | 0 |

Die beiden ersten Arme sind reduzierte Kontrollen, keine Reproduktion
des V1-Routers. E05s Versionswächter bleibt für gespeicherte Trials
unverändert. Der Vertrag entscheidet nur, ob sich ein **neuer** Test
planen lässt, nicht ob eine Methode besteht. Die alte v2-Prozedur
ignorierte Null und gab auf [0,2,4] weiterhin 3 statt 2; v3 gab 2.
27 bestehende Tests bestanden lokal. Wiederholung:
`python3 experiments/e08a/measure.py` und `python3 -m unittest -q`.

**Grenze / nächster Test:** Kontrolliertes Gleichheitsmodell mit manuell
gewählten Feldern, kein Nachweis für Synonyme, falsch deklarierte Felder
oder den tatsächlichen V1-Rückstau. Für den nächsten Schritt an einer
kleinen V1-Stichprobe erst unabhängig markieren, welche Testanforderungen
sich aus den vorhandenen Beschreibungen überhaupt eindeutig ableiten
lassen. Fehlende Angaben kenntlich machen, keine alte Beobachtung neu
zuordnen. Kein Modell, keine neue Automatik, keine Rechteänderung.

## 20. Dezember 2026 · E08b · Welche Prüfverträge stehen schon in V1?

[Plan](experiments/e08b/PROTOKOLL.md) vor Textsichtung lokal fixiert
(`545548c732bc85b3a3facd5df7cfeb14c94ee449`, Plan-SHA-256
`8092480cc11bb6b7cb281ab4695124c7486210d079f69e5682f7a42d767b1c56`).
Aus 363 historischen Einreichungszeilen wurden die zwölf nach der eingefrorenen
Koordinatenregel ausgewählt. Zwei wegen Themenumfang nicht weiter gelesen;
kein Nachrücken. Es handelt sich nicht um 363 eindeutige oder am Ende aktive Methoden.

| Feld | Vorhanden | Mehrdeutig | Fehlt |
| --- | ---: | ---: | ---: |
| Eingabestruktur | 1 | 8 | 1 |
| Prüffähiges Soll | 0 | 7 | 3 |
| Geltungsgrenze | 0 | 0 | 10 |

Alle zehn bewerteten Einreichungen hätten den schwachen Filter für nichtleeren
Namen und Text passiert; keine lieferte alle drei Felder. Bei allen zwölf
waren die gespeicherten `steps` leer. Vorab-Kontrollen manuell:
Ganzzahlsumme mit Leerlistenregel I/O/B sichtbar; Sortierkontrolle I/O
sichtbar ohne ausdrücklich spezifizierte Grenze; vager Text ohne sichtbares Feld.
Keine Bewertungen außerhalb der Beschreibungen (insbesondere keine Origin-Links
gelesen). Identische Metadatenwerte sind kein Beleg dafür, dass die referenzierten
Verfahren unbrauchbar sind. Einzelkodierung, keine unabhängige Übereinstimmung
und keine repräsentative Schätzung für V1. Kein Nachweis, dass sich ein
automatischer Matcher allein durch einen Pflichtfeldfilter verbessern lässt.

Reproduktion der Stichprobe und der Aggregation:
`python3 experiments/e08b/sample.py /PFAD/ZU/JONI-V1`,
`python3 experiments/e08b/measure.py /PFAD/ZU/JONI-V1`.
Die Aggregation verwendet die dokumentierte Handkodierung, nicht
Semantik-Auswertung durch Software. `python3 -m unittest -q`: 27/27 bestanden.
V1, Queue, Rechte, Workflows und Modelle unverändert.

Nächster Versuch: Für eine getrennt fixierte Teilstichprobe den Mehrwert
explizit versionierter Dokumentation gegenüber Kurztext prüfen, inklusive
eines absichtlich unpassenden Dokuments. Ein gewonnener Vertrag bleibt Plan,
nicht Bewertung oder nachträgliche Zuordnung einer alten Beobachtung.

## 21. Dezember 2026 · E08c · Versionierte Originalverweise

[Vorabplan](experiments/e08c/PROTOKOLL.md) · [Befund](experiments/e08c/BEFUND.md). Aus der festen V1-Teilstichprobe waren zwei versionierte Originaleinträge im Suchindex beurteilbar. In den sichtbaren Ausschnitten kein Zuwachs: 0/2 vollständige Prüfverträge und 1/6 explizite Felder in beiden Armen. Ein Original nicht zugänglich, zwei Archive nicht gelesen. Nächster Schritt: exakt versionierte Layout-Dokumentation im Archiv lesen, nicht ausführen. Kein Betriebs- oder Queue-Eingriff.

# E08a · Passenden Prüfvertrag finden (19.12.2026)

**Ausgangslage.** Jonis V1-Forschungstagebuch dokumentiert fehlende passende
Versuche. V2/E05 verwendet in `runner_e05.py` explizite Versionsbindungen;
der Guard bleibt unverändert. Dieses Labor betrifft die Auswahl eines
Prüfvertrags vor Erzeugung eines neuen Testfalls, nicht die Umwidmung
eines schon ausgeführten Versuchs.

**H1.** Ein vorab deklarierter Vertrag aus Problem, Eingabe- und
Ausgabesemantik, Datenbereich und intendierter Nullbehandlung findet
einen passenden Entwurf auch für eine neue Versionskennung. Unbekannte
Pflichtfelder dürfen nicht als Übereinstimmung gelten. **H0.** Gegenüber
exakter Versionsbindung gewinnt die Auswahl keine passende Zuordnung,
oder sie lässt mindestens einen bekannten Fehlfit zu.

**Kontrollen und Messung.** Verglichen werden strikte Versionsbindung
(Identitätsbaseline, ohne Vertragsprüfung), Gleichheit des Problemtags
(annehmende Baseline) und Vertrag ohne Versionsfeld. Nur Fit / Fehlfit /
ungeklärt zählen, nicht Bestehen, Freigabe oder unabhängige Evidenz.
Die Sollwerte unten sind manuell gesetzt und keine Eingabe des Matchers.

| Fall | Mutation relativ zu Pflichtvertrag | Soll |
|---|---|---|
| A | unverändert, v3 | fit |
| B | nur Version v4 | fit |
| C | v4, Ausgabe Gleitkomma statt exakter Bruch | Fehlfit |
| D | v4, Nullbehandlung nicht deklariert | ungeklärt |
| E | v4, Bereich nur strikt positiv statt Null enthaltend | Fehlfit |
| F | anderes Problem, sonst gleiche Felder | Fehlfit |
| G | v3, Null soll laut neuem Vertrag verworfen werden | Fehlfit |
| H | v4, Eingabe als Messwerte statt Zählwerte deklariert | Fehlfit |
| I | v3, Ausgabe nicht deklariert | ungeklärt |
| J | v4, Ausgabe fehlt und Bereich widerspricht | Fehlfit |

Vertrag: Problem Mittelwert; Eingaben nichtnegative ganzzahlige Zählwerte;
Ausgabe exakter Bruch; Bereich nichtleere Folge, Null erlaubt; Null zählt
als Beobachtung (Prüfanforderung, kein Versprechen über Implementierung).
Die Versuchsgrenze: D und I dürfen nicht geplant werden; ein bekannter
Konflikt hat Vorrang vor offenen Feldern (J). H1 scheitert, wenn B verloren
geht oder ein Fehlfit/ungeklärter Fall als planbar gilt. Keine Änderung der
Laufzeit, Queue, Testkriterien, Rechte oder Modellzugriffe. Anschließend
separate Verhaltenskontrolle: [0,2,4] muss 2 ergeben. Eine Methode mit
passend deklariertem Vertrag, die 0 ignoriert, liefert 3 und bleibt gerade
deshalb ein sinnvoller Prüfkandidat, kein erfolgreicher Kandidat.

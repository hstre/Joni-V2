# E06 · Zustand über die Jobgrenze
Hypothese: Ein frischer Verbraucher übernimmt genau das abgeschlossene
Zwischenergebnis des vorgesehenen Produzenten, bevor er den nächsten Versuch startet.
Gegenhypothese: Ohne validierte Übergabe kann Neuanlage oder ein alter Snapshot
denselben Endstand vortäuschen. Endzustand allein ist deshalb kein Erfolgsmaß.

A startet leer und misst nur v2 (3, Fehlschlag); B muss vor jeder Fortsetzung genau
diese Beobachtung, v3 wartend, v4 ohne Versuch und v1 operativ sehen. B misst v3
(4, einzelner Fixture-Erfolg, keine Empfehlung). Wiederholung in B bleibt identisch.
Separat: ungültiger ältester Eintrag darf gültige Arbeit nicht blockieren und muss
sichtbar bleiben. Historischer E05-Versuch bleibt unverändert.

Kontrollen: fehlender Snapshot, gültiger Snapshot vor dem Versuch, falscher Lauf
oder Produzent, veränderter SQLite-Inhalt; kein Fallback auf neuen Zustand.
Ein gültiger Snapshot mit passendem Manifest, aber ohne v2-Beobachtung muss
ebenfalls zurückgewiesen werden. Messgröße: Vor- und Nachzustand, Anzahl
Beobachtungen, Status des blockierten Eintrags und Ablehnungen. Abbruch:
bei falscher Vorgeschichte, zusätzlicher Beobachtung oder neuer operativer
Version. Keine externen Modelle, keine Aktivierung und keine GitHub-Schreibrechte.
Ein Lauf mit zwei Jobs belegt keine Übergabe zwischen Workflow-Läufen.

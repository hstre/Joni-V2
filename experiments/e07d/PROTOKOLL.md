# E07d: Identität und Inhalt eines GitHub-Artefakts getrennt prüfen

Hypothese: Ein vorab festgelegter Tupelwert (Repository, Lauf, Artefakt, Erzeuger-Commit, SHA-256 des ZIPs) erlaubt im öffentlichen API-Format die gezielte Übernahme genau des vorgesehenen Artefakts. Gegenhypothese: Ein Vergleich anhand von Name und aktuell vom Dienst gelieferter Prüfsumme ist gleichwertig.

Offline-Kontrollen: exakte Metadaten und echte ZIP-Bytes als Positivkontrolle; gleichnamige Kopie im selben Lauf mit anderen IDs aber identischen Bytes, anderer Lauf, fremdes Repository, anderer Erzeuger-Commit, abgelaufen, Prüfsumme im Metadatum gewechselt, ZIP verändert, ZIP fehlt. Ein weitergerückter Branchkopf bei identischem historischem Erzeuger-Commit ist kein Ablehnungsgrund. Der naive Kontrollarm vergleicht Namen und die vom Dienst gelieferte Prüfsumme derselben Antwort.

Messen: Annahmen und Ablehnungen getrennt. Abbruch bei Annahme eines falschen Artefakts oder Ablehnung des exakten. Kein Zugriff für Downloads, kein Workflow- oder Berechtigungswechsel. Die ZIP-Prüfung prüft weder die innere SQLite-Semantik noch die Quelle des vorab festgelegten Tupelwerts. Kein Produktionscode und keine neue Autorität.

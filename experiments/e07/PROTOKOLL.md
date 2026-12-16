# E07a · Teilwiederholung auf GitHub Actions

Hypothese: Ein isoliert wiederholter Verbraucher verwendet den unveränderten
Snapshot des erfolgreichen Produzenten desselben Runs und setzt v3 erst nach
Prüfung der v2-Beobachtung fort. Gegenhypothese: Die eigene Attempt-Nummer
des Verbrauchers zeigt auf ein nicht erzeugtes Artefakt.

Kontrollen: Normaler Lauf mit Producer-/Consumer-Attempt 1; danach nur den
Consumer wiederholen. Im zweiten Versuch muss der Producer weiterhin Attempt 1
sein, der Consumer Attempt 2. Die E06-Auswahl nach eigener Attempt-Nummer ist
der negative Vergleich; der v2-Befund, v3-Fixture-Pass, blockierte v4 und die
operative v1 bleiben unverändert. Kein neuer Producer, kein ersatzweises Seed.
Abbruch: andere Run-ID, fehlender Beleg für den Producer-Attempt, unerwartete
Beobachtung oder mehr als zwei Beobachtungen. Protokoll und Actions-Schritte
sind die Messdaten. Keine Schlüssel oder Schreibberechtigungen im Workflow.

Separat: Eine neue Workflow-Run-ID ist keine Teilwiederholung. In E07b muss
sie einen explizit verankerten alten Snapshot statt ihres eigenen Zustands
verwenden. Vor einer dauerhaften Zustandsablage zusätzlich Abbruch nach
lokalem Commit und zwei konkurrierende Nachfolger prüfen. E07a misst weder
laufübergreifende Fortsetzung noch doppelte Veröffentlichung.

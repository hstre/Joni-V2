# E07b/c · Exakter Vorgänger und Veröffentlichung

Hypothese: Ein exakter, extern vorgegebener Vorgänger kann aus einer
gültigen Ersatzkopie wiederhergestellt werden. Auf lokaler SQLite-Autorität
kann nur ein Nachfolger dieselbe Vorgängerversion ablösen. Ein Abbruch
vor Autoritätscommit ist von einem Abbruch nach Commit unterscheidbar.
Gegenhypothese: Auswahl des neuesten verfügbaren Standes oder bloß lokale
idempotente Messungen verhindern weder falschen Wiederanlauf noch Forks.

Kontrollen: korrekte Primärkopie; fehlender exakter Stand mit neuerem
Artefakt; falsch gehashte Ersatzkopie; identische explizite Ersatzkopie.
Zwei frische Prozesse reichen verschiedene Nachfolger von Generation 0 ein:
ein Commit, ein Konflikt. Prozessabbruch vor Autoritätscommit: Generation 0,
erneute Arbeit darf nötig sein. Abbruch nach Autoritätscommit: Generation 1,
Wiederholung derselben Publikation erzeugt keine Generation 2. Negativarm:
ohne Vergleich gewinnt auch der zweite Schreiber und verdrängt den ersten.
Abbruch bei stiller Neuinitialisierung, falschem Vorgänger, mehr als einem
dauerhaften Nachfolger oder wenn alle Kandidaten abgewiesen werden.

Nur synthetische Nutzdaten, lokale SQLite-Datei und getrennte Prozesse.
Kein echter GitHub-Handoff, keine Rechteänderung, kein Dienstbetrieb.

# E02 — festgeschrieben vor der lokalen Auswertung

H1: Explizite Kopierbezüge und deklarierte Ursprünge reduzieren falsche Bestätigungen gegenüber Berichtzählung und E01, ohne belegte unabhängige Messungen zusammenzulegen, belegte Kandidaten zurückzustellen oder einen relevanten Fehlschlag zu übersehen.
H0: Kein solcher Gewinn oder mindestens ein neuer Schaden. Die identischen sichtbaren Fälle c07/c08 dürfen nicht zu verschiedenen Entscheidungen führen; ohne Zusatzinfo ist wenigstens einer der beiden Fälle nicht klassifizierbar.

Kontrollen: Zählen ab zwei Berichten (naiv), unverändertes E01 auf der Zielversion, und immer offen (entartet). Positiv: c03, c10, c11; der synthetisch unabhängige c08 ist ausdrücklich keine belegte Positivkontrolle. c05 prüft, ob ein Fehlschlag Vorrang hat. Gleiche Messwerte in c02 und c03 dürfen nicht zur Herkunftszuordnung benutzt werden.

Metriken getrennt: falsche Bestätigungen, falsch vereinigte belegte unabhängige Paare, offene Fälle bzw. offene Positivkontrollen, übersehene relevante Fehlschläge. Fehlende Zuordnung ist keine Zusammenlegung. Kriterium: mindestens eine falsche Bestätigung weniger als in jedem der zwei Vergleichsarme, null Verluste der drei belegten Positivkontrollen, null Fehlzusammenlegungen belegter Paare, kein übersehener relevanter Fehlschlag. Abbruch bei Hashänderung, ungültigem Labelschema, fehlgeschlagener Positivkontrolle oder übersehenem Fehlschlag im Kandidatenarm; als negatives Resultat dokumentieren, nicht anhand des Schlüssels nachjustieren.

Die Prüfarme erhalten ausschließlich die sichtbaren Fälle, nicht den Zuordnungsschlüssel oder die Fall-ID. Paarlabels und wahre/erwartete Urteile sind getrennt. Das ist ein vorab fixierter, synthetischer Test des Informationsflusses, kein unabhängig verblindeter Modellbenchmark. Ursprünge sind synthetische Deklarationen, keine nachgewiesene reale Unabhängigkeit.


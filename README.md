# Joni-V2

Kann sich ein Assistenzsystem bei unveränderten Modellgewichten verbessern, wenn es frühere Verfahren, Einwände und Korrekturen bei neuen Aufgaben berücksichtigt?

[Entwicklungsauftrag für dot](AUFTRAG.md) · [Forschungstagebuch](FORSCHUNG.md)

## E01 – Wenn die eigene Methode zurückkommt

Python 3.10 oder neuer mit SQLite genügt. Die Demo verwendet eine temporäre Datenbank im Speicher. Die Tests prüfen auch eine Datei nach erneutem Öffnen.

```sh
python3 -m unittest -v
python3 joni.py
```

A meldet einen Erfolg. B übernimmt den Bericht, C gibt ihn weiter und A erhält ihn zurück. Wer Berichte zählt, sieht vier Bestätigungen. Joni verfolgt die ursprüngliche Versuchskennung und zählt einen Versuch. Eine weitere Datenquelle ändert den Status. Ein Gegenbeispiel löst eine erneute Prüfung aller unveränderten Kopien aus.

| Status | Bedeutung im Versuch |
| --- | --- |
| open | Es fehlen Quellenangaben oder zwei verschiedene deklarierte Quellen. |
| candidate | Mindestens zwei Quellenkennungen, vollständige Zuordnung und kein gemeldeter Fehlschlag. Keine automatische Freigabe. |
| review | Mindestens ein Fehlschlag liegt vor. |

Die Schwelle ist eine Versuchseinstellung. Das ursprüngliche Regelwerk zur Inzucht ist nur teilweise rekonstruiert. Verschiedene Kennungen garantieren keine unabhängige Herkunft. Die Demo prüft weder Signaturen noch das Verhalten eines Sprachmodells. Ein Elternverweis steht ausschließlich für eine unveränderte Kopie. Geänderte Verfahren und Zusammenführungen sind noch offen.

## E02 – Ist eine neue ID eine neue Beobachtung?

```sh
python3 measure_e02.py
```

Der lokale Versuch vergleicht Berichtzählung, E01, deklarierte Abstammung und einen entarteten Kontrollarm. [Versuchsplan](experiments/e02/PROTOKOLL.md) · [Ergebnis](FORSCHUNG.md) · [Vergleich mit Vorarbeiten](BESTAND.md).

## E03 – Welche Revision erreicht den nächsten Prüfer?

```sh
python3 measure_e03.py
```

Lokal und ohne Modell: bestätigte Korrektur und unabhängige Kontrolle über neuen Prozess und Adapterwechsel prüfen. Die komplette Revisionshistorie bleibt separat abrufbar. [Versuchsplan](experiments/e03/PROTOKOLL.md) · [Ergebnis](FORSCHUNG.md).

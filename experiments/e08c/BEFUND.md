# E08c · Originalverweise der drei festen V1-Fälle

Plan eingefroren in `6f3e9a3bb11d230c8903548539a94c0ad0a4c090`, vor dem Lesen der drei gespeicherten Origin-Felder. V1 gepinnt: `7b3ebdc8682006116e51f4246b63c749faf7880c`. Das ist eine manuelle Dokumentensichtung, kein Lauf der Methoden.

| Fall | Original und tatsächlich sichtbarer Teil | Kurztext I/S/G | Dokument I/S/G |
| --- | --- | --- | --- |
| Hydrologie | [Zenodo v1](https://doi.org/10.5281/zenodo.21307520), indizierter Originaleintrag, Modification Summary: Datenart und Architektur, aber kein konkretes Eingabeschema, Sollmaß oder Geltungsgrenze. | 0/0/0 | 0/0/0 |
| Unterricht | [Gespeicherter Origin](https://zenodo.org/records/20780813), direkter Webabruf nicht möglich; exakte ID/Titelsuche lieferte keinen Originaltreffer. Version und Inhalt offen. | 0/0/0 | nicht messbar |
| Layout | [Zenodo 2.6.1](https://doi.org/10.5281/zenodo.21323023), indizierter Originaleintrag: Titel legt ONNX/NCHW fest; Files und Related works fixieren die Ausgabeversion. Titel und V1-Auszug lassen offen, welches TensorFlow-Artefakt und welche Sollbeobachtung für den Vergleich erwartet werden. Keine konkrete Grenze im gelesenen Ausschnitt. | 1/0/0 | 1/0/0 |

I/S/G bezeichnet explizites Eingabeschema, prüfbares Soll und Geltungsgrenze. `0` bedeutet nur, dass das Feld im ausgewerteten Ausschnitt nicht vorlag. **0/2** vollständige Verträge sowohl davor als auch danach; genau ein Fall nicht messbar. 1/6 vorhandene Felder in den zwei vergleichbaren Fällen, ohne Zuwachs. Der Befund entscheidet nicht, was in den verlinkten Archiven steht. Direktabruf scheiterte für alle drei IDs; für zwei waren Auszüge der Originaleinträge im Suchindex zugänglich. Kein Archiv geladen, kein aktueller unversionierter Stand ersatzweise verwendet.

**Kontrollen (manuell):** Der synthetische Vertrag für Ganzzahlsummen (Liste ganzer Zahlen, Summe, leere Liste → 0) ist vollständig, aber kein Vertrag für Layout. Der synthetische Layoutvertrag (JSON mit zwei eindeutig bezeichneten Knoten A/B und Kante A→B; Soll: A liegt links von B; nur azyklische Graphen) ist vollständig für genau diese künstliche Layoutaufgabe, nicht für ONNX. Beide Kontrollen sind ausdrücklich keine Befunde zu V1. Die Feldsummen wurden mit einer kurzen JavaScript-Aggregation der Handkodierung bestätigt.

**Nächster Test:** Das im exakt versionierten Layout-Archiv enthaltene README oder eine dort versionierte Testspezifikation gezielt auf separates Zielformat, eine Sollprobe und eine konkrete Grenze lesen, ohne Code auszuführen. Ohne diese Angaben bleibt der Eintrag ein Kandidat für Nacharbeit, nicht für eine automatische Wiederholungsprüfung. Keine Änderung an V1, Methodenstatistik, Rechten, Workflow oder Modell.

## Maschinenlesbare Handkodierung
```json
[
  {
    "case": "hydrology",
    "origin": "https://doi.org/10.5281/zenodo.21307520",
    "version": "v1",
    "span": "Modification Summary im indizierten Originaleintrag; RAR nicht gelesen",
    "baseline": [
      0,
      0,
      0
    ],
    "source": [
      0,
      0,
      0
    ]
  },
  {
    "case": "teaching",
    "origin": "https://zenodo.org/records/20780813",
    "version": null,
    "span": "Direktabruf nicht verfügbar; exakte ID/Titelsuche ohne Originaltreffer",
    "baseline": [
      0,
      0,
      0
    ],
    "source": null
  },
  {
    "case": "layout",
    "origin": "https://doi.org/10.5281/zenodo.21323023",
    "version": "2.6.1",
    "span": "Titel, Files und Related works im indizierten Originaleintrag; ZIP/Release-README nicht gelesen",
    "baseline": [
      1,
      0,
      0
    ],
    "source": [
      1,
      0,
      0
    ]
  }
]
```

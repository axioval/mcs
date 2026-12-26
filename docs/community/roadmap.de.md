---
hide:
  - edit
---

# Roadmap

Axioval soll Validierungsanforderungen portabel machen, ohne Pakete ausführbar zu machen oder einen Anbieter, ein Modellformat oder Repository-Eigentümer zu bevorzugen.

Diese Roadmap beschreibt eine Absicht, keine Kompatibilitätsgarantie. Inhalte von Meilensteinen können sich verschieben, wenn Konformitätstests fehlende Grundlagen aufdecken.

## Jetzt: Ein Format, einmal festgehalten (`0.2.x`)

- [x] Das Format als Daten: ein Vertrag, aus dem alles andere entsteht.
- [x] Eine Konformitätssuite mit angenommenen und abgelehnten Paketen und Archiven.
- [x] Formatversionen, eine Normalform und Digests.
- [x] Definitionspakete, festgelegt nach Version und Inhalt.
- [x] Die Schemas als versioniertes Pkl-Paket und Archive, die kein Pkl brauchen.
- [x] Tests, die ein Paket mitliefert.
- [ ] Eine Bibliothek mit Vorlagen für jede Prüfung und Regelwerke, die sie verwenden.

## Danach: Austausch und Auffinden (`0.3.x`)

- Ein Verzeichnis veröffentlichter Pakete in `axioval/registry`, nach Id, Version und Digest.
- Ein Austauschformat für Ergebnisse und Diagnosen.
- Signierte Angaben dazu, wer ein Archiv veröffentlicht hat.
- Externe Vokabularpakete, die viele Regelsätze gemeinsam verwenden.

## Stabiler Vertrag (`1.0.0`)

Ein Release `1.0.0` erfordert:

- mehrere unabhängige Paketautoren und Verbraucher von Prüf-Engines;
- eine zweite Umsetzung, die die Konformitätssuite besteht;
- stabile Fähigkeiten- und Diagnosesemantik;
- reproduzierbare Paketvalidierung; und
- eine ausdrückliche Verfalls- und Sicherheitsreaktionspolitik.

## Offene Designfragen

- Wie sollen kanonische Konzepte auf bSDD, IDS und Nicht-IFC-Vokabulare verweisen, ohne einen Dienst verpflichtend zu machen?
- Welche Fälle doppelter Eigenschaften sind Konflikte, welche Vorrangregeln?
- Wie sollen Eigenschaftsquellen auf Typ- gegenüber Vorkommensebene dargestellt werden?
- Welche Funktionen zur Zusammensetzung von Vorlagen lassen sich sauber zu deklarativen normalisierten Daten absenken, ohne eine versteckte Programmiersprache zu werden?
- Wie sollen lokalisierte Diagnosen und Hinweise zur Abhilfe standardisiert werden?

## Nichtziele

- Von Paketen bereitgestellte ausführbare Prüfungslogik ausliefern.
- IFC-Analyse, Geometriekernels oder Laufzeit-IRs von Anwendungen besitzen.
- Ordner oder Property Sets als universelle semantische Hierarchien behandeln.
- Axioval-eigenen Repositories besonderes Registry-Vertrauen geben.
- Behaupten, dass ein Dokumentationsbeispiel eine normative DIN- oder IFC-Konformitätsregel ist.

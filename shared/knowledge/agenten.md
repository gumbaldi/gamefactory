---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: Features und Design über Sitzungen erhalten
description: Jede wichtige Vorgabe bekommt ein Beispiel und eine Prüfung.
language: de
status: draft
tags: [codex, claude, skills, regression]
sources:
  - https://developers.openai.com/codex/guides/agents-md/
  - https://code.claude.com/docs/en/memory
  - https://agentskills.io/specification
  - https://github.com/openai/skills
  - https://github.com/anthropics/skills
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:48:40Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# Features und Design über Sitzungen erhalten

[Übersicht](../index.md) · Jede wichtige Vorgabe bekommt ein Beispiel und eine Prüfung.

## Einmal im Spielrepo anlegen

| Datei | Inhalt und Zuständigkeit |
|---|---|
| GAME.md | Zielgruppe, Spielschleife, drei unverzichtbare Eigenschaften, bewusste Grenzen und offene Entscheidungen |
| STYLE.md | Eigene freigegebene Bilder aus Spielperspektive, Gegenbeispiel mit Begründung, Maßstab, Palette, Licht, Kamerawerte, Klangbeispiele und Mischprioritäten |
| features/F01.md | Verhalten, Ausnahmen, Testfälle, Szenenpfad und Abnahmestand je Funktion |
| assets/credits.csv | Datei, Quelle, Urheber, Lizenz und Version, Abrufdatum, Änderungen, Freigabe und erforderlicher Credit |
| PROGRESS.md | Aktueller spielbarer Stand, offene Fehler, nächster konkreter Test. Begründungen wichtiger Änderungen bei der jeweiligen Vorgabe behalten. |

[Codex liest AGENTS.md](https://developers.openai.com/codex/guides/agents-md/). Für [Claude Code](https://code.claude.com/docs/en/memory) in CLAUDE.md die Zeile `@AGENTS.md` einsetzen. Dadurch steht die gemeinsame Anleitung nur einmal im Repo. In einer frischen Sitzung beide Agenten die relevanten Regeln und den Testbefehl nennen lassen.

### Kopiervorlage für AGENTS.md

```md
Lies GAME.md und PROGRESS.md, dann nur die betroffene Featuredatei.
Bei sichtbaren oder hörbaren Änderungen lies STYLE.md und öffne die Referenzen.
Nenne vor dem Editieren die betroffenen IDs und was unverändert bleiben muss.
Arbeite an einer spielbaren Änderung. Erhalte bestehende lokale Arbeit.
Führe die hier hinterlegten Projektbefehle für Import, Tests und Zielbuild aus.
Vergleiche bei gleichem Seed, Eingabeverlauf, Kamerapunkt und Audiopegel.
Ändere genehmigte Sollwerte und Referenzen nur bei expliziter Designentscheidung.
Melde Abweichungen und ungetestete Plattformen. Aktualisiere PROGRESS.md.
```

Unter der Vorlage die tatsächlich erprobten Befehle aus dem Projekt ergänzen. [Godot-Startbeispiel](engines.md). Automatisierbare Bedingungen in CI prüfen, damit sie auch dann gelten, wenn ein Agent eine Anweisung übersieht.

## Beispiel F01 – verschlossene Tür

- **Regel** Ohne Schlüssel bleibt die Kollision aktiv. Pro Tastendruck ertönt ein kurzes Klacken. Mit Schlüssel öffnet die Tür einmal. Nach Laden bleibt sie offen.
- **Stil** Griff aus drei Metern im Gegenlicht erkennbar. Kein schwebender Marker. Das Klacken darf den parallel laufenden Dialog nicht verdecken.
- **Automatisch** Ohne Schlüssel drücken und halten, Anzahl der Soundereignisse und Kollision prüfen. Schlüssel aufnehmen, zweimal drücken, speichern und laden. Türzustand und Durchgang prüfen.
- **Grafisch und akustisch** Gleiche Auflösung, Kamera, Licht und Lautstärke verwenden. Vorher und nachher nebeneinander ansehen, Dialog mit und ohne Klacken hören. Ereigniszähler belegen keine Verständlichkeit.
- **Änderung** Bei neuer Farbpalette alle betroffenen Referenzen auflisten. Abweichung erklären und alte Referenz bis zur Freigabe behalten. Bei Fehler zuerst den Testfall sichern, dann reparieren.

## Wiederverwendbare Skills

Nach [Agent-Skills-Spezifikation](https://agentskills.io/specification) als Ordner mit SKILL.md anlegen. Beispiele für die Struktur liefern [OpenAI](https://github.com/openai/skills) und [Anthropic](https://github.com/anthropics/skills). Fremde Skripte und Lizenzen vor Übernahme prüfen. Folgende Namen sind eigene Vorschläge.

| Skill | Auslöser | Ergebnis |
|---|---|---|
| asset-check | GLB oder Textur geändert | [Importbericht](grafik.md), Maße, Materialprüfung, drei Kamerabilder |
| audio-check | Neue Stimme, Musik oder Effekt | [Hörtest](audio.md), Loopgrenzen, Rechte und offene Abweichungen |
| feature-check | Spielverhalten geändert | Soll-Ist-Tabelle je ID, Testausgabe und manuelle Restprüfung |

### Beispiel für feature-check/SKILL.md

```md
---
name: feature-check
description: Prüft nach Gameplay-Änderungen die betroffenen Features gegen die freigegebenen Regeln.
---
1. Ordne den Git-Diff den Feature-IDs zu. Nenne unklare Zuordnungen.
2. Lies die Sollwerte und führe die zugehörigen Projektprüfungen aus.
3. Spiele Erfolgsfall, Fehlerfall und Laden erneut durch, soweit anwendbar.
4. Berichte je ID Soll, Ist, Beleg und bestanden, fehlgeschlagen oder offen.
5. Belasse Sollwerte und Referenzdateien unverändert.
```

Bei fehlender Laufzeitsicht gezielt [MCP](analyse.md) ergänzen. Erste spielbare Szene vollständig abnehmen, bevor der Agent zehn Varianten erzeugt.

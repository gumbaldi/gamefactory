---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: MCP und Reverse Engineering
description: Das kleinste Werkzeug wählen, das die offene Frage beantwortet.
language: de
status: draft
tags: [mcp, renderdoc, debugging, reverse-engineering]
sources:
  - https://github.com/Coding-Solo/godot-mcp
  - https://github.com/slangwald/godot-mcp
  - https://github.com/ahujasid/blender-mcp
  - https://github.com/microsoft/playwright-mcp
  - https://github.com/jexerdai/RenderDoc-MCP
  - https://www.reddit.com/r/godot/comments/1q463ok/9_tools_9k_tokens_a_minimalist_observationfocused/
  - https://github.com/AssetRipper/AssetRipper
  - https://github.com/baldurk/renderdoc
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:47:22Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# MCP und Reverse Engineering

[Übersicht](../index.md) · Das kleinste Werkzeug wählen, das die offene Frage beantwortet.

## Wann lohnt ein Server?

Ein Skill beschreibt die Arbeitsschritte. Ein CLI-Befehl kann sie wiederholen. MCP gibt einem Agenten Zugriff auf Werkzeuge und laufende Anwendungen. Für reproduzierbare Exporte zuerst Skripte verwenden. Für Fragen zum aktuellen Editorzustand lohnt ein MCP-Test.

| Frage | Kandidat | Erster Nachweis |
|---|---|---|
| Startet die richtige Szene? | [Coding-Solo Godot MCP](https://github.com/Coding-Solo/godot-mcp) | Projekt starten, absichtliche Fehlermeldung im Testprojekt wiederfinden, stoppen |
| Was sieht der Spieler? | [slangwald für Godot 4.6](https://github.com/slangwald/godot-mcp) | Button betätigen, Laufzeitbaum und Screenshot vor und nach vergleichen |
| Welche Objekte liegen im Blender-Editor? | [MCP for Blender](https://github.com/ahujasid/blender-mcp) | Auswahl und Abmessungen mit dem Editor vergleichen. Serienexport anschließend als bpy-Skript sichern. |
| Funktioniert der Webexport? | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Menü bedienen, danach dieselbe Folge als festen Browser-Test speichern. Für WebGL-Canvas zusätzlich Spielzustand und Bild ausgeben. |
| Welcher Renderpass verändert die Farbe? | [RenderDoc MCP](https://github.com/jexerdai/RenderDoc-MCP) | Bekannte Aufnahme öffnen und Bindings eines Draw Calls mit der Oberfläche vergleichen. Python- und RenderDoc-Version abgleichen. |

[Godot-Anwender berichten](https://www.reddit.com/r/godot/comments/1q463ok/9_tools_9k_tokens_a_minimalist_observationfocused/) sowohl von erfolgreichem Claude-Einsatz als auch von Einrichtungsproblemen. Die Berichte beziehen sich auf das dort vorgestellte Projekt. Keine Übertragung auf die einzelnen Server in der Tabelle. Für Codex und Claude getrennt prüfen, ob Tool-Erkennung, Aufruf und Ergebnis funktionieren.

## Analyse eigener oder freigegebener Spiele

1. **Verhalten rekonstruieren.** Beispiel Sprunggefühl. Bei konstanter Bildrate Eingabeframe, Absprung, Scheitelpunkt und Landung markieren. Frames durch Bilder pro Sekunde teilen. Kurzes und langes Drücken jeweils fünfmal vergleichen. Daraus eine eigene Sollkurve ableiten. Die Messung verrät keine interne Implementierung.
2. **Asset untersuchen.** Bei verlorenem Unity-Quellprojekt [AssetRipper](https://github.com/AssetRipper/AssetRipper) an einer Kopie des eigenen Builds testen. Ein Mesh und seine Materialzuweisung gegen bekannte Originale vergleichen. Exportierte Daten können Editorinformationen verlieren. Für GLB zuerst [Format und Texturen prüfen](grafik.md).
3. **Grafikfehler eingrenzen.** Mit [RenderDoc](https://github.com/baldurk/renderdoc) einen fehlerhaften Frame einer unterstützten eigenen Anwendung aufnehmen. Den betroffenen Pixel bis zum zeichnenden Aufruf verfolgen. Eingabetextur, Shader, Tiefentest und Ausgabe mit einem guten Frame vergleichen. Ist schon die Eingabe falsch, beim Import weitersuchen. Für Laufzeitkosten anschließend ohne Capture messen.

## Betrieb

Vor Installation Quelle und Abhängigkeiten lesen, Version fixieren, isolierte Projektkopie ohne Schlüssel verwenden. Lokale Verbindung bevorzugen. Schreibzugriff, beliebige Python-Ausführung und externe Dienste gesondert beurteilen. Ein Prompt allein begrenzt keine Rechte. Bei unerwarteten Änderungen abbrechen und Diff prüfen. Keine fremden Assets übernehmen oder Schutzmechanismen umgehen.

Behalten, wenn der Server in zwei frischen Sitzungen dieselbe Diagnose schneller als das Skript liefert. Einrichtung, Kontextverbrauch, Fehlversuche und manuelle Korrekturen mitzählen. [Engine-Auswahl](engines.md)

---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: Engines für Codex und Claude
description: Entscheidend ist der Weg von einer Änderung bis zum überprüfbaren Spiel.
language: de
status: draft
tags: [godot, unity, unreal, bevy, phaser]
sources:
  - https://github.com/godotengine/godot
  - https://github.com/phaserjs/phaser
  - https://github.com/bevyengine/bevy
  - https://unity.com/products/unity-personal
  - https://github.com/CoplayDev/unity-mcp
  - https://www.unrealengine.com/en-US/license
  - https://www.reddit.com/r/Unity3D/comments/1tdex9f/has_anyone_actually_been_using_unity_ai_curious/
  - https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html
  - https://github.com/godot-gdunit-labs/gdUnit4
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:47:46Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# Engines für Codex und Claude

[Übersicht](../index.md) · Entscheidend ist der Weg von einer Änderung bis zum überprüfbaren Spiel.

## Entscheidung nach Spieltyp

| Engine | Kostenmodell | Gute Wahl für | Aufwand mit Agenten |
|---|---|---|---|
| [Godot 4](https://github.com/godotengine/godot) + GDScript | MIT | Standard für kleine Teams, 2D und 3D | Skripte und Textszenen im Diff, CLI für Import und Test. Ressourcenverweise nach Editorimport prüfen. |
| [Phaser](https://github.com/phaserjs/phaser) + TypeScript | MIT | Schnelle 2D-Browserspiele | Kleine Änderung direkt im Browser prüfen. Canvas braucht explizite Zustandsausgabe für genaue Tests. |
| [Bevy](https://github.com/bevyengine/bevy) + Rust | MIT oder Apache-2.0 | Codezentrierte Simulationen | Typprüfung und Systemtests helfen beim Umbau. Kompilierzeit und eigene Editorwerkzeuge einkalkulieren. |
| [Unity Personal](https://unity.com/products/unity-personal) + C# | Proprietär, kostenlos bei erfüllten Bedingungen | Vorhandene Unity-Inhalte, C#-Teams | [Unity MCP](https://github.com/CoplayDev/unity-mcp) für Editoraktionen testen. Prefabs und Referenzen über Editorwerkzeuge validieren. |
| [Unreal Engine](https://www.unrealengine.com/en-US/license) | Proprietär, mögliche Umsatzbeteiligung | Anspruchsvolle 3D-Produktion mit passender Hardware | Regeln in C++ und Daten halten, Blueprint- und Materialänderungen im Editor mit Bildern abnehmen. |

Die Priorität folgt aus Kosten, lesbaren Änderungen und Testbarkeit. Es gibt hier keinen kontrollierten Leistungsvergleich der Modelle. Ein [Unity-Thread vom Mai 2026](https://www.reddit.com/r/Unity3D/comments/1tdex9f/has_anyone_actually_been_using_unity_ai_curious/) beschreibt MCP zusammen mit projektspezifischen Anleitungen. Das spricht für einen Pilotversuch bei bestehendem Unity-Projekt. Vor Veröffentlichung aktuelle Lizenzbedingungen nochmals prüfen.

## Godot als Ausgangspunkt

Engine-Version festhalten. Aus dem Projektordner mit installiertem Editor starten. [CLI-Referenz](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) mit der lokalen Version abgleichen.

```sh
godot --version
godot --headless --path . --import
godot --headless --path . --quit-after 120
```

Der zweite Lauf prüft nur den Start über einige Frames. Auch Fehlerausgabe auswerten. Für echte Assertions z. B. [GdUnit4](https://github.com/godot-gdunit-labs/gdUnit4) passend zur Engine auswählen. Für Licht, Eingabe, Klang und Performance zusätzlich einen grafischen Zielbuild starten.

## Gleicher Versuch für zwei Favoriten

Eine Tür mit Schlüssel, Sound und gespeichertem Zustand bauen. Anschließend den Schlüsselort ändern und in einer frischen Sitzung eine zweite Tür hinzufügen. Gleiche Vorgaben, Hardware, Zeitgrenze und Referenzbilder verwenden. Je Agent und Engine Zeit bis zum ersten spielbaren Build, manuelle Editorgriffe, fehlerhafte Referenzen und verlorene Anforderungen zählen. Nur Kandidaten mit funktionierendem Zielbuild und bestandener [Abnahme](agenten.md) vergleichen. Bei Gleichstand die einfachere Installation wählen.

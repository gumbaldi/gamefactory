---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: 3D-Objekte und Texturen
description: Die Spielkamera entscheidet über den Detailgrad.
language: de
status: draft
tags: [blender, gltf, pbr, texturen]
sources:
  - https://github.com/blender/blender
  - https://github.com/ucupumar/ucupaint
  - https://www.materialmaker.org/
  - https://polyhaven.com/license
  - https://kenney.nl/support
  - https://www.reddit.com/r/godot/comments/1ul0a6z/what_program_do_you_use_for_texturing/
  - https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html
  - https://github.com/KhronosGroup/glTF-Validator
  - https://gltf-transform.dev/cli
  - https://github.com/microsoft/TRELLIS.2
  - https://github.com/Tencent-Hunyuan/Hunyuan3D-2
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:46:14Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# 3D-Objekte und Texturen

[Übersicht](../index.md) · Die Spielkamera entscheidet über den Detailgrad.

## Welche Methode passt?

| Aufgabe | Kostenlose erste Wahl | Wann wechseln? |
|---|---|---|
| Wiederkehrende Türen, Rohre, Möbel | [Blender](https://github.com/blender/blender) mit Python für Maße, Varianten und Export | Bleibt die Silhouette generisch, ein Leitmodell von Hand ausarbeiten. |
| Figur mit beweglichen Gelenken | Blender mit manuell kontrolliertem Mesh, UVs und Rig | Erst Schulter und Knie in Extrempositionen prüfen, dann Varianten bauen. |
| Handgemalte Schilder, Abrieb | Krita für Motive, [Ucupaint](https://github.com/ucupumar/ucupaint) für Ebenen direkt am Modell | Bei vielen gleichen Flächen eine gemeinsame Textur mit Materialstreifen nutzen. |
| Kachelbare Wand, Boden | [Material Maker](https://www.materialmaker.org/) für prozedurale Karten | Bei realistischem Ziel zuerst [Poly Haven](https://polyhaven.com/license) durchsuchen. CC0 gilt für Assets, Website und API separat betrachten. |
| Frühe spielbare Szene | [Kenney](https://kenney.nl/support) für zusammenpassende CC0-Spielassets | Bei abweichendem Stil als Platzhalter kennzeichnen und vor der visuellen Freigabe ersetzen. |

Im [Godot-Thread vom Juli 2026](https://www.reddit.com/r/godot/comments/1ul0a6z/what_program_do_you_use_for_texturing/) nennen Entwickler sowohl Ucupaint als auch Material Maker. Sie lösen verschiedene Probleme. Ein Kratzer am Türgriff braucht eine feste Position. Putz über zwanzig Meter Wand braucht nahtlose Wiederholung. Für automatisierte Exporte wiegt der [lokale Hänger bei Material Maker 1.8](../../PRAXIS.md) schwerer als die Empfehlung im Thread.

## Beispiel – ein rostiger Sicherungskasten

1. Im Spiel Breite, Greifhöhe und größte Sichtdistanz festlegen. Scharnier als Ursprung der Tür setzen. Griff und Gehäuse modellieren, kleine Schrauben zunächst nur malen.
2. UV-Inseln mit ähnlicher Pixeldichte anlegen. Kanten leicht abrunden, damit sie Licht fangen. Lack als nichtmetallische Schicht behandeln, blankes Metall über eine Maske freilegen. Rost dort malen, wo Wasser tatsächlich stehen bleibt.
3. Grundfarbe ohne fest gemalte Beleuchtung in sRGB ablegen. Rauheit, Metallanteil und Normalen als Daten behandeln. Prozedurale Shader vor dem Austausch in Texturen backen. Naht im 3×3-Raster und Relief mit seitlich wanderndem Licht prüfen.
4. Bearbeitbare Quelle behalten. [GLB für Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html) exportieren. Importiertes Modell in eine eigene Spielszene einbetten, dort Interaktion und Kollision pflegen. Tür zweimal neu exportieren und prüfen, ob sie weiter am Scharnier öffnet.
5. [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) für Formatfehler, [glTF Transform](https://gltf-transform.dev/cli) mit `gltf-transform inspect box.glb` für Geometrie und Texturen. Bei Speicherproblemen zuerst testweise Texturkanten halbieren. Mit identischer Kamera Ladezeit, Speicher und Lesbarkeit vergleichen. Kompression erst mit geprüftem Zielimport übernehmen.

## Generative Kandidaten

[TRELLIS.2](https://github.com/microsoft/TRELLIS.2) für Bild zu 3D und [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) für Form und Textur an demselben eigenen Referenzbild testen. GPU-Bedarf, Gewichte und Nutzungsbedingungen je Variante prüfen. Keine pauschale Einstufung als freie Produktionslösung. Rückseite, Löcher, UV-Nähte und Bearbeitbarkeit zählen. Zeit bis zum zweiten korrigierten Export gegen Blender messen. Bei beweglichen Figuren zusätzlich Aufwand für Topologie und Rig erfassen.

Für Agentenzugriff und Fehleranalyse siehe [MCP und Analyse](analyse.md).

## Von der Vorlage zum animierten Modell

Vorschlag für die Abnahme einzelner Produktionsschritte. Bei einem reinen Bildauftrag mit den Ansichten abschließen. Vor externen Aufträgen Umfang, Datenfreigabe und Kosten prüfen. Bei unklarem Auftragsstatus die vorhandene Auftrags-ID prüfen, um doppelte Generierungen zu vermeiden.

1. Für asymmetrische Figuren sind Vorderseite, Rücken und beide echten Profile hilfreich. Pose passend zum Rig wählen, etwa eine neutrale A-Pose. Maßstab, Licht und Gelenkhöhen konstant halten. Handflächen, Daumen, Haaransatz und Ausrüstung über alle Ansichten abgleichen. Prüfen, welche Bilder das Werkzeug tatsächlich gemeinsam verarbeitet.
2. Texturiertes Modell rundum ansehen. Auf verschmolzene Finger, verdeckte Augen, Löcher und durchdringende Kleidung achten. Bei statischen Objekten Maße, Vorderseite, Drehpunkt, Bodenauflage und Kollision prüfen. Bei Figuren vor dem Rigging Topologie und Grenzen des Zielwerkzeugs prüfen.
3. Vorhandene kompatible Animationen nutzen. Export erneut importieren und Materialien, Skelett, Gewichte sowie tatsächliche Clipnamen prüfen. Schulter, Handgelenk und Knie in mehreren Extremposen betrachten. Beim Wechsel von Stand zu Lauf auf Fußrutschen und Sprünge achten. Prüfen, ob Simulation oder Animation die Bewegung steuert und ob sie doppelt angewendet wird.
4. Im Spiel prüfen, dass das Modell statt eines Platzhalters erscheint. Lauf- und Blickrichtung, Bodenkontakt und Trefferflächen vergleichen. Bei Gruppen mit der vorgesehenen Anzahl testen und Bildzeiten mit der Ausgangsszene vergleichen.

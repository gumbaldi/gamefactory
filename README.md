# Gamefactory

[Wissensbibliothek](shared/index.md) · [Projektstart mit Codex und Claude](shared/knowledge/agenten.md)

Projektübergreifendes Handbuch für die Spieleentwicklung. Wer eine Aufgabe lösen will,
findet im [Werkzeugkatalog](WERKZEUGE.md) eine erste Wahl, Alternativen und einen
kleinen Eignungstest. Der [Praxisleitfaden](PRAXIS.md) beschreibt den Weg vom
Entwurf bis zur Prüfung im Spiel.

## Was gehört wohin?

- **Hier** sammeln wir übertragbare Verfahren, Werkzeugvergleiche, wiederholbare
  Prüfungen und bekannte Grenzen. Auch ein gescheiterter Versuch kann Zeit sparen.
- **Im Spielrepo** bleiben Stil, Figuren, Assets, Lizenzeinträge, konkrete Pfade,
  lokale Installationsstände, Aufgaben, Messdaten und Entscheidungen.
- Andere Projekte können in ihrer Arbeitsanleitung auf dieses Repo verweisen.
  Bei benachbarten Checkouts liegt der Einstieg unter `../gamefactory/README.md`.
  Die Vorgaben des jeweiligen Spiels haben Vorrang.

## Wie belastbar ist eine Empfehlung?

**Erprobt** bedeutet, dass der beschriebene Einsatz in einem Spielprojekt
funktioniert hat. Das sagt nichts über andere Plattformen oder Versionen aus.
**Vorschlag** bezeichnet eine begründete Werkzeugwahl mit offenem Praxistest.
**Kandidat** bedeutet, dass selbst die Eignung für den eigenen Betrieb offen ist.

Eine Installation allein ist kein Praxistest. Bei neuen Erkenntnissen den passenden
Eintrag aktualisieren und die [Vorlage](PRAXIS.md#erfahrungen-festhalten) verwenden.

## Spielekritik und Benchmark

[game-critic](skills/game-critic/SKILL.md) führt eine [Redaktion mit zehn Perspektiven](skills/game-critic/references/editorial.md). Grafik, Audio und Spielgefühl bekommen eigene Prüfungen. Die Rezension erklärt, was das Spiel auszeichnet, wo es seine Ziele verfehlt und welcher Versuch sich zuerst lohnt. Der [Benchmark](skills/game-critic/references/benchmark.md) vergleicht passende Rubriken unter gleichen Bedingungen. [Lektüre und Quellen](skills/game-critic/references/reading.md)

- `$game-critic Review the opening. What should we preserve and what should we change first?`
- `$game-critic Benchmark the first round and save the record to reviews/start.json in the game repository.`
- `$game-critic Repeat the benchmark from reviews/start.json. Explain gains, regressions and open questions.`

## Ein Studio zusammenstellen

[game-factory](skills/game-factory/SKILL.md) arbeitet als Game Director und leitender Game Designer. Er wählt für die Aufgabe Spezialisten aus, verteilt die Arbeit und prüft das Zusammenspiel. Er übernimmt auch das Projektmanagement. Sieben Fachrollen stehen zur Auswahl, von Game Design über Story, Grafik, UI/UX, Audio und Programmierung bis zu Test und Analyse. Die [Teambeispiele](skills/game-factory/references/examples.md) zeigen auch die Mehrfachbesetzung einer Rolle.

- `$game-factory Plan a small team for the first playable prototype. Planning only.`
- `$game-factory Build the workshop. Assign separate 3D artists to machinery and hand tools. Test both together in the game.`

Die [Zusammenarbeit](skills/game-factory/references/team.md) regelt direkte Nachrichten, fachliche Freigaben und die Übernahme von Ergebnissen. Für die Spezialisten gibt es [Werkzeuganleitungen](skills/game-factory/references/tools.md) und eine [Blender-Werkstatt](skills/game-factory/references/blender.md). Grafik und UI/UX verwenden für Gestaltungsaufträge den verfügbaren Skill game-design-visual.

### Wiederverwendbare Stimmen

Der [Stimmkatalog](skills/game-voice-production/references/voice-catalog.md) dokumentiert Modelle, Einstellungen, Regieanweisungen und Hörbewertungen getrennt von privaten Aufnahmen.

[game-voice-production](skills/game-voice-production/SKILL.md) macht die Stimmprobe zum Ausgangspunkt für neue Dialoge. Die private [Stimmbibliothek](skills/game-voice-production/references/library.md) enthält nur Profile, mit denen der Generator bereits einen neuen Satz erzeugt hat. Modellstand, Eingaben und Einstellungen reisen beim Export mit. Die [Qwen-Werkstatt](skills/game-voice-production/references/voice-design.md) erklärt, wie man Stimmklang und Spielweise getrennt prüft.

- `$game-voice-production Compare two authorized profiles on the same new line and keep the original voices unchanged.`

### Projektdokumentation und technische Prüfungen

Die Skills lesen bei Bedarf zwei optionale Seiten im jeweiligen Spielrepo. `.gamefactory/README.md` zeigt Menschen den Spielweg und das erwartete Ergebnis. `.gamefactory/agents.md` führt Agenten zu den zuständigen Modulen, lokalen Regeln und Prüfungen. Die [Dokumentationsregeln](skills/game-factory/references/documentation.md) beschreiben, wann die Seiten aktualisiert werden.

| Fragestellung | Anleitung |
|---|---|
| Wie bleibt eine Entscheidung nach dem Zusammenführen zweier Erzählwege spürbar? | [Dramaturgie, Figurenentwicklung und verzweigte Geschichten](skills/game-factory/references/story.md) |
| Was passiert bei Controller-Ausfall, Sprachwechsel oder stummem Ton? | [Bedienung, Barrierefreiheit und Lokalisierung](skills/game-factory/references/interaction.md) |
| Wie prüfen wir zufällig erzeugte Level und langfristige Belohnungen? | [Levelaufbau, Fortschritt und Spielökonomie](skills/game-factory/references/progression.md) |
| Warum stockt die Verfolgung nach einem Raumwechsel oder dem Laden eines Spielstands? | [Gegnerverhalten, Physik und Spielstände](skills/game-factory/references/agents-and-saves.md) |
| Wie finden wir Sackgassen und erkennen festgefahrene Testläufe? | [Wegprüfung, Testbots und Langzeittests](skills/game-factory/references/playtesting.md) |
| Warum reagieren Kamera und Spielfigur unterschiedlich? | [Engine-Programmierung](skills/game-factory/references/engine.md) |
| Wann sehen zwei Spieler denselben Stand? | [Netzwerk und Multiplayer](skills/game-factory/references/network.md) |
| Wo entstehen Aussetzer und wie messen wir sie? | [Performance und Messwerkzeug](skills/game-factory/references/performance.md) |
| Wie prüfen wir Figuren und Oberflächen in Bewegung? | [Figuren, Animation und Materialien](skills/game-factory/references/characters.md) |
| Wie beurteilen wir Stimmen, Musik und Mischung? | [Audioproduktion](skills/game-factory/references/audio-production.md) |
| Welche Aussage trägt welcher Test? | [Spieltests und Abnahme](skills/game-factory/references/testing.md) |

## Bestehendes Spiel verbessern

Den [Skill game-improve](skills/game-improve/SKILL.md) im Spielprojekt aufrufen.
Er nutzt [Spieltests](skills/game-improve/references/playtests.md) für Gameplay,
Bedienung, Grafik, Ton, Performance und gespeicherten Fortschritt.
Zur Gesamtprüfung gehören außerdem [Game Design](skills/game-improve/references/game-design.md),
[Story und Questlogik](skills/game-improve/references/story.md),
[Schwierigkeitsgrade](skills/game-improve/references/balance.md) sowie
[Spielwelt und Grafikfehler](skills/game-improve/references/world.md).

- `$game-improve Review the opening and prioritize the biggest issues. Report only.`
- `$game-improve Improve enemy readability in the first level. Preserve the style and difficulty. Compare before and after.`

Für Stiltreue und UI gibt es die [visuelle Prüfung](skills/game-improve/references/design.md).

## Spiel visuell gestalten

[game-design-visual](skills/game-design-visual/SKILL.md) begleitet Entwurf und Umsetzung. Die [Styleguide-Vorlage](templates/STYLEGUIDE.md) gehört ausgefüllt ins Spielrepo.

- `$game-design-visual Design two HUD alternatives for the same combat scene. Show only the preview first.`
- `$game-design-visual Implement the approved menu and test focus and disabled options.`

## Lokale Einrichtung

Alle Skills sind auf Englisch geschrieben und antworten in deiner Sprache. Für die Nutzung in anderen Repos auf demselben Rechner die gewünschten Ordner einmal vom Gamefactory-Repo aus verlinken.
Bestehende Verknüpfungen vorher prüfen.

```bash
mkdir -p ~/.codex/skills
ln -sT "$PWD/skills/game-critic" ~/.codex/skills/game-critic
ln -sT "$PWD/skills/game-factory" ~/.codex/skills/game-factory
ln -sT "$PWD/skills/game-voice-production" ~/.codex/skills/game-voice-production
ln -sT "$PWD/skills/game-improve" ~/.codex/skills/game-improve
ln -sT "$PWD/skills/game-design-visual" ~/.codex/skills/game-design-visual
```

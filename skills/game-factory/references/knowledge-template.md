# Page templates

Use these only where the project has no form of its own; [the documentation rules](documentation.md#find-what-the-task-needs) say when. Write in English ([language rule](documentation.md#language)). Delete sections that do not apply and the text in angle brackets.

## State page in the tracked project documentation

```markdown
---
type: State
title: Current state
description: Read first, to know where the project stands.
---

# <Game>: current state (<date>)

<The game in one or two sentences: genre, what the player does, target device.>

- Now: <milestone, what already runs>
- Next: <one to three steps>
- Blocked: <what, waiting for whom> (or "nothing")
- Findings: <link to the active list, last reconciled review and next check>

More: [index](<path of the index>) · [concept, roadmap, decisions, later list](<path of the concept>)
```

## Index in the same folder

```markdown
# Pages

- [Current state](<path of the state page>): read first.
- [<Concept and roadmap>](<path of the concept>): vision, milestones, decisions; read for direction and scope.
- [Quality page](<path of the quality page>): what counts as good enough; read before making or checking content.

## <Characters, places, systems, topics>

- [<Name>](<path of the page>): <what it holds>; read when <task>.
```

## Page of a thing

```markdown
---
type: Character
title: <Name>
description: <Name>: <what it is>; read for <kinds of task>.
---

# <Name>

## Purpose
<Why the game needs it.>

## Look
<Shape, size in the project's units, colors, what must be readable.>

## Movement
<Clips or motions, lengths, events.>

## Behavior
<What it does and when; values live in <data file>.>

## Sound
<Own sounds: file, length, start time and what triggers it.>

## Story
<Role, relations, voice.>

## Files
<Sources and exports, with links.>

## Affects
- [<Neighbour, section>](<path of the page and section>): <what depends on what>.

## Open
- <Question, or value not yet measured.>
```

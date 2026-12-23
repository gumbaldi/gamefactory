---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: Keep features and design across sessions
description: Every important rule gets an example and a check.
language: en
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

# Keep features and design across sessions

[Overview](../index.md) · Every important rule gets an example and a check.

## Set up once in the game repository

| File | Content and responsibility |
|---|---|
| GAME.md | Target audience, core loop, three indispensable qualities, deliberate limits and open decisions |
| STYLE.md | Approved images of your own from the game's perspective, a counterexample with its reason, scale, palette, light, camera values, sound examples and mixing priorities |
| features/F01.md | Behavior, exceptions, test cases, scene path and acceptance status per feature |
| assets/credits.csv | File, source, author, license and version, retrieval date, changes, approval and required credit |
| PROGRESS.md | Current playable state, open bugs, next concrete test. Keep the reasons for important changes next to the respective rule. |

[Codex reads AGENTS.md](https://developers.openai.com/codex/guides/agents-md/). For [Claude Code](https://code.claude.com/docs/en/memory), put the line `@AGENTS.md` into CLAUDE.md. This way the shared instructions exist only once in the repository. In a fresh session, have both agents name the relevant rules and the test command.

### Template for AGENTS.md

```md
Read GAME.md and PROGRESS.md, then only the affected feature file.
For visible or audible changes, read STYLE.md and open the references.
Before editing, name the affected IDs and what must remain unchanged.
Work on a playable change. Preserve existing local work.
Run the project commands recorded here for import, tests and the target build.
Compare with the same seed, input sequence, camera point and audio level.
Change approved target values and references only with an explicit design decision.
Report deviations and untested platforms. Update PROGRESS.md.
```

Below the template, add the commands that have actually been tested in the project. [Godot starting example](engines.md). Check automatable conditions in CI so they still apply when an agent overlooks an instruction.

## Example F01 – locked door

- **Rule** Without a key, the collision stays active. Each key press plays a short click. With the key, the door opens once. After loading, it stays open.
- **Style** The handle is recognizable from three meters away in backlight. No floating marker. The click must not cover the dialogue that runs in parallel.
- **Automatic** Without a key, press and hold, then check the number of sound events and the collision. Pick up the key, press twice, save and load. Check the door state and the passage.
- **Graphic and acoustic** Use the same resolution, camera, light and volume. View before and after side by side, and listen to the dialogue with and without the click. Event counters prove nothing about intelligibility.
- **Change** With a new color palette, list all affected references. Explain the deviation and keep the old reference until it is approved. For a bug, first secure the test case, then repair it.

## Reusable skills

Create each skill as a folder with a SKILL.md, following the [Agent Skills specification](https://agentskills.io/specification). Examples of the structure are provided by [OpenAI](https://github.com/openai/skills) and [Anthropic](https://github.com/anthropics/skills). Check foreign scripts and licenses before adopting them. The following names are our own suggestions.

| Skill | Trigger | Result |
|---|---|---|
| asset-check | GLB or texture changed | [Import report](graphics.md), dimensions, material check, three camera images |
| audio-check | New voice, music or effect | [Listening test](audio.md), loop boundaries, rights and open deviations |
| feature-check | Gameplay behavior changed | Target-versus-actual table per ID, test output and the remaining manual check |

### Example feature-check/SKILL.md

```md
---
name: feature-check
description: Checks the affected features against the approved rules after gameplay changes.
---
1. Map the Git diff to feature IDs. Name unclear assignments.
2. Read the target values and run the associated project checks.
3. Replay the success case, the failure case and loading again, where applicable.
4. Report per ID: target, actual, evidence, and passed, failed or open.
5. Leave target values and reference files unchanged.
```

Where runtime visibility is missing, add [MCP](analysis.md) selectively. Fully accept the first playable scene before the agent generates ten variants.

# Keep features and design across sessions

Every important rule of a game gets an example and a check, so that a later session or another agent does not break it. This is a research draft: our own suggestion, links read on 2026-12-21.

## What the game repository holds

Keep the pages and names the project already has. Without any, use the [documentation rules](documentation.md#find-what-the-task-needs).

| Content | Where |
|---|---|
| Audience, core loop, three qualities the game cannot do without, deliberate limits, open decisions | [Concept](concept.md) |
| Approved own pictures from the game's view, a counterexample with its reason, scale, palette, light, camera values, sound examples, mixing priorities | [Style guide](style-guide.md) |
| Behavior, exceptions, test cases, scene path and acceptance status of each feature | One page per feature or thing, with an ID such as F01 |
| Source and rights of each asset | [Asset list](production.md#asset-management-and-release) |
| What is playable now, open bugs, next concrete test | State page; the reason for an important change stands next to its rule |

## Rules for agents

Put shared rules into the game's [one entry point](documentation.md#one-entry-point-in-the-game), usually `AGENTS.md`. Some agents read their own instruction file: let that file only import or point to the shared one, so the rules exist once. How two agents read such files: [AGENTS.md guide](https://developers.openai.com/codex/guides/agents-md/), [memory files](https://code.claude.com/docs/en/memory). Template:

```md
Read the state page, then only the page of the affected feature.
For visible or audible changes, read the style guide and open the references.
Before editing, name the affected IDs and what must remain unchanged.
Work on a playable change. Preserve existing local work.
Run the project commands recorded here for import, tests and the target build.
Compare with the same seed, input sequence, camera point and audio level.
Change approved target values and references only with an explicit design decision.
Report deviations and untested platforms. Update the state page.
Write code comments, documentation and these instructions in English.
```

Below it, add only commands that really ran in this project ([Godot example](engine-choice.md#godot-as-starting-point)). In a fresh session, have each agent name the relevant rules and the test command. Put conditions a machine can check into CI (tests that run on every push), so they still apply when an agent overlooks a line.

## Example F01: a locked door

- **Rule.** Without a key the door blocks. Each key press plays a short click. With the key the door opens once. After loading it stays open.
- **Style.** The handle is recognizable from three meters away against the light. No floating marker. The click must not cover dialogue running at the same time.
- **Automatic check.** Without a key, press and hold, then check the number of sound events and the collision. Pick up the key, press twice, save and load. Check the door state and the passage.
- **Picture and sound.** Same resolution, camera, light and volume. View before and after side by side, and listen to the dialogue with and without the click. Counting events proves nothing about whether words are understood.
- **Change.** With a new color palette, list all affected references. Explain the deviation and keep the old reference until the new one is approved. For a bug, first secure the test case, then repair.

## Checks as reusable skills

A skill is a folder with a `SKILL.md`, following the [Agent Skills specification](https://agentskills.io/specification). Examples of the structure: [OpenAI](https://github.com/openai/skills), [Anthropic](https://github.com/anthropics/skills). Read foreign scripts and licenses before adopting them. The names below are suggestions.

| Skill | Runs when | Result |
|---|---|---|
| asset-check | A model or texture changed | [Import report](art.md#example-a-rusty-fuse-box): dimensions, material check, three camera pictures |
| audio-check | New voice, music or effect | [Listening test](audio-production.md), loop ends, rights and open deviations |
| feature-check | Gameplay behavior changed | Table of target and actual per ID, test output and the remaining manual check |

Example `feature-check/SKILL.md`:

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

Where you cannot see what happens at run time, add [a server or capture tool](analysis.md) for that question only. Accept the first playable scene completely before an agent produces ten variants.

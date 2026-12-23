---
name: game-improve
description: Analyze and improve existing games. Use for focused game design reviews, core loops, difficulty modes, balance, plot holes, level design, world building, graphical defects, UI design, style consistency, visual hierarchy, progression, gameplay polish, design and feature fidelity, graphics, sound, controls or performance. Prioritize player impact and compare before and after changes. Use game-critic for journalistic reviews and benchmarks by category.
---

# Improve an existing game

Reply in the user's language. Work in the specified game repository or the current game project. If several games are plausible and the context leaves the target unclear, clarify which game to use. The handbook itself contains no game project.

Read the target game’s `.gamefactory/project.md` and `.gamefactory/settings.md` (older games: `README.md` and `agents.md` there) when present. Follow local rules and verify the actual entry point, mode and current build against the project sources. Where the project has a state page and index, start there and read only the pages the task needs.

## Set the scope

- For requests such as “check this,” “what could be better?” or a review only, provide findings without changing project files. Use an isolated copy for imports, builds or saves that write files, or stick to read-only analysis.
- For requests to improve, optimize or implement a specific change, make and test the relevant changes. Respect explicit limits on areas, work packages and counts. For open-ended optimization, first resolve one well-supported bottleneck end to end.
- For a large rework, first agree on vision, concept and roadmap with `../game-factory/references/concept.md` if available.
- For focused work, examine the affected gameplay sequence directly. For a broad review, follow the loop from entry through the first important decision to success, failure and retry.

## Establish a baseline

1. Read local instructions and check version control status. Identify the engine, target platform and how to start and test the game from project files. Preserve work in progress and use test profiles in place of personal saves.
2. Identify what must remain intact from the design brief, feature tests and approved references. Where guidance is missing, state assumptions based on existing scenes. Consider deliberate stylization, difficulty and pace as possible design choices.
3. Choose a specific scene and repeatable input sequence. Record starting state, seed, camera, build, device and relevant settings. Capture the baseline before changes. If you cannot run the game, use code, tests or existing recordings and state what they can establish.

## Assess game design

For broad reviews, open-ended improvements and design questions, read [game design checks](references/game-design.md). First examine the experience the game promises and the behavior its rules actually reward. Follow the main loop beyond the first repetition. Choose further checks to suit the genre and brief. For a design problem you find, take the matching blocks from the [design library](../game-factory/references/design-library/index.md) if available. For purely technical tasks, focus on affected properties of the game.

Record what already works and why it matters. Ground design criticism in an observed situation, the player decision it affects and a testable alternative. If the only issue is a matter of taste, propose a playtest before changing a mechanic.

For a full review, cover every applicable area. For targeted requests, go directly to the relevant checks.

- [Story and quest logic](references/story.md) for contradictions, character knowledge and alternative paths. When players cannot follow the story or miss its tone, use the story check in `../game-factory/references/story-check.md` if available.
- [Difficulty modes](references/balance.md) for mode comparisons, learning curves, fairness and the costs of defeat.
- [World and graphics](references/world.md) for believable details, environmental reactions and visual troubleshooting in the running game.
- [Visual design](references/design.md) for style consistency, UI, iconography and comparison with approved concepts.

For performance problems or a costly style, compare with the budgets in `../game-factory/references/budgets.md` if available, or propose them.

## Decide and verify

Use the relevant rows in [playtests](references/playtests.md). For each one, identify what the player perceives, which action becomes harder and how to distinguish the suspected cause from an alternative.

Within the brief, prioritize blocked progress and data loss first, frequent problems with core mechanics next, and polish last. Explain the ranking in terms of reach, strength of evidence, effort and regression risk. If the cause is uncertain, run a small test that distinguishes alternatives. Avoid invented scores and defect quotas.

For each improvement you implement, follow these steps.

1. Define an observable success criterion and a property to preserve. Reproduce the issue and add a regression test when the logic can be checked reliably.
2. Make the smallest effective change at the editable source of the problem. Prefer existing or freely available tools. Keep references, expected values and test thresholds intact unless the brief explicitly changes the corresponding design.
3. Repeat the baseline scenario and check a neighboring case. Compare benefits and side effects. If the result gets worse, correct or remove only your own unsuccessful change. Review the final diff.

## Report

Lead with the most important effect on players. For each finding, give the location and trigger, evidence, reason for priority, action and acceptance criterion. Distinguish observation, suspected cause and preference. For implementation work, include changed files, before and after results, tests run and any outstanding device checks or human assessments. If no defect has solid support, say so and name the largest gap in the evidence.

Keep project evidence with the game. If the Gamefactory handbook is available, consult `FIELD_NOTES.md` or the relevant files in `shared/knowledge/{graphics,audio,analysis,agents}.md` as needed. The handbook root is two levels above the resolved skill directory.

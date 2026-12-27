# Improve an existing game

Use this to review or improve a game that already exists. Work alone for focused work; staff specialists only when the task needs them. For a mechanical correction use the [short path](../SKILL.md#start-with-the-requested-outcome). Otherwise read the affected [role sections](roles.md) and the guidance for the decision at hand.

## Set the scope

- For “check this,” “what could be better?” or a review only, leave project files unchanged. Isolate imports, builds and saves that write files. After any blind first pass, match each claim to the relevant [test and craft sections](roles.md#testing-and-analysis). Cite the decisive rule and observation together. Flag missing sources.
- For requests to improve, optimize or implement a change, respect explicit limits on areas, work packages and counts. If different player goals would change the solution, [clarify the direction](concept.md#clarify-the-direction) first. Make and test the relevant changes. For open-ended optimization within the agreed goal, first resolve one well-supported bottleneck end to end.
- For a large rework, first agree on vision, concept and roadmap with [From vision to roadmap](concept.md).
- For focused work, examine the affected gameplay sequence directly. For a broad review, start with the loop from entry through the first important decision to success, failure and retry. For a complete review or playable handoff [account for every use in scope](acceptance.md#verify-playable-coverage). Label partial reviews with the actual boundary.

## Work from a review

A review by game-critic is an opinion, not a work order. Implement only findings the user adopted. The answers are in `.gamefactory/review-decisions.md` in the game's main checkout, also when you work in another worktree; find the path with [these lines](../../game-critic/references/decisions.md#find-the-file-and-keep-git-clean). Per finding the last `Decision` line counts.

- **Adopted:** implement it from its entry with the steps below, using its check for success. An adopted strength is a property to protect; follow its suggestion. Then add a line `- **Implemented:** date, build` with the result, so that nobody does it twice. If a later review finds that the check for success fails, it is open work again.
- **Undecided,** which means `discuss`, no entry or no file: ask the user to adopt, discuss or reject it before any work. “Implement the review” does not decide single findings; naming a finding does. If you cannot ask, hand it back as undecided.
- **Rejected:** leave it alone, also as a side effect of other work.

Before storing an answer or a result, follow [Decisions about findings](../../game-critic/references/decisions.md#find-the-file-and-keep-git-clean). If that page is missing or Git tracks the file, do not write; put the lines into your report.

## Establish a baseline

1. Confirm local instructions and version status once. Identify the engine, target platform and how to start and test the game from project files. Preserve work in progress and use test profiles in place of personal saves.
2. Identify what must remain intact from the design brief, feature tests and approved references. Where guidance is missing, state assumptions based on existing scenes. Consider deliberate stylization, difficulty and pace as possible design choices.
3. Choose a specific scene and repeatable input sequence. Record starting state, seed, camera, build, device and relevant settings. Capture the baseline before changes. If you cannot run the game, use code, tests or existing recordings and state what they can establish.

## Assess game design

For broad reviews, open-ended improvements and design questions, read [game design checks](design-checks.md). First examine the experience the game promises and the behavior its rules actually reward. Follow the main loop beyond the first repetition. Choose further checks to suit the genre and brief. For a design problem you find, take the matching blocks from the [design library](design-library/index.md). For purely technical tasks, focus on affected properties of the game.

Record what already works and why it matters. Ground design criticism in an observed situation, the player decision it affects and a testable alternative. If the only issue is a matter of taste, propose a playtest before changing a mechanic.

For a full review, cover every applicable area. For targeted requests, go directly to the relevant checks.

- [Story and quest logic](story-paths.md) for contradictions, character knowledge and alternative paths. When players cannot follow the story or miss its tone, use the [story check](story-check.md).
- [Difficulty modes](balance.md) for mode comparisons, learning curves, fairness and the costs of defeat.
- [World and graphics](world.md) for believable details, environmental reactions and visual troubleshooting in the running game.
- [Visual design](visual-review.md) for style consistency, UI, iconography and comparison with approved concepts.

For performance problems or a costly style, compare with the budgets in [Performance budgets](budgets.md), or propose them.

## Decide and verify

For unexplained symptoms use the relevant rows in [playtests](symptoms.md). For each one, identify what the player perceives, which action becomes harder and how to distinguish the suspected cause from an alternative.

If you can reproduce the symptom but would otherwise be guessing which technique to try, consider searching the offline [Library of Slopandria](https://github.com/Sulphix/Library-Of-Slopandria) by symptom before changing the game. The Game Director can point the relevant specialist there. For example, if jumps fail just after leaving a ledge, hold the input timing fixed and vary only coyote time in the demo. Test that hypothesis in the game against the baseline. Check that slightly late jumps work and deliberately late ones still fail.

Within the brief, [rank by player impact](../QUEUE.md#priority-in-play). Explain the order using reach, evidence, effort and regression risk. Avoid invented scores and defect quotas. For a substantial rebuild, [recover the journey](production.md#plan-the-game-in-play-order) from current play and agreed intent before turning old tickets into assignments.

For each improvement you implement, follow these steps.

1. Define an observable success criterion and a property to preserve. Reproduce the issue. For reliably testable logic, add or extend a regression test unless one already catches it. [Verify the test](acceptance.md#close-a-package) before closing the fix.
2. New content needs the game's [quality page](independent-check.md#the-level-what-counts-as-good-enough) first; a small correction does not. If you will produce new content from a [brief](descriptions.md) or script, have [someone else check it](independent-check.md#check-a-description-before-it-is-produced) before production. Make the smallest effective change at the editable source of the problem. Prefer existing or freely available tools. Keep references, expected values and test thresholds intact unless the brief explicitly changes the corresponding design.
3. Repeat the baseline scenario and check a neighboring case. Compare benefits and side effects. If the result gets worse, correct or remove only your own unsuccessful change. Review the final diff.
4. Get the result checked. New content that players see, hear or have to understand, even a single new picture or menu that you made yourself, needs [a check by someone who did not make it](independent-check.md) (a brief or script before it, see step 2). A small correction you check yourself and note that. Severe faults and pieces [below the level](independent-check.md#below-the-level) are fixed before the user sees the result.

## Report

Lead with the most important effect on players. For each finding, give the location and trigger, evidence, reason for priority, action and acceptance criterion. Distinguish observation, suspected cause and preference. For implementation work, include changed files, before and after results, tests run and any outstanding device checks or human assessments, and the [handover note](independent-check.md#report-and-handover-note) on what was checked, what stays open and what is unchecked. If no defect has solid support, say so and name the largest gap in the evidence.

Keep project evidence with the game. As needed, read about [models and textures](art.md#from-draft-to-game-object), [audio](audio-production.md), [looking inside a running game](analysis.md), [keeping features across sessions](feature-rules.md) or [which free tool fits](free-tools.md).

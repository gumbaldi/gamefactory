# Evidence: what was compared blind

[Overview](../README.md)

The first two comparisons below concern the [design library](../skills/game-factory/references/design-library/index.md) (short pages on design problems) and the level (model and effort) of the Game Director, the agent that leads the work. Effort means how long a model thinks. "Blind" means that the judges did not know which plan was which.

A third, smaller one checks whether specialists [read their guides](#do-specialists-read-their-guides). It was not judged blind.

The first two were judged on paper on 2026-12-23. The samples are small. Nobody built or played any of the planned games, so it shows nothing about fun.

## Design library: first six pages

Two briefs, a street fight for a shooter and a detective game without fights. Each was solved twice by fresh agents with the same model, effort and prompt; one of each pair had the first six pages of the library. Briefs and criteria were fixed before the pages were written, and the author of the pages did not see them. Two judges with a stronger model saw each pair unmarked, in opposite order.

| Brief (points of 48, both judges) | With pages | Without |
|---|---|---|
| Street fight | 39 | 36 |
| Snowed-in station | 42 | 40 |

- Both judges preferred the plan with pages in both pairs, each time narrowly (55 to 65 % sure).
- The clearest gain was the use of space: areas were crossed again with a changed meaning. Orientation was equally clear in both station plans.
- The pages did not help with figures: one street plan with pages let a runner arrive within two seconds where it promised time to aim.

Limits: one run per side.

## Design library: the whole library

Two new briefs, a village that builds by day and defends by night, and a railway strategy game for two. Each was solved twice with and twice without the library. The "with" side also had its genre pages and the outside guides that were then stored with it. Same rules as above; briefs and criteria were fixed before the last pages were written. A pair on which the judges disagree counts as a tie.

| Pair (points of 48, both judges) | With library | Without | Result |
|---|---|---|---|
| Village 1 | 42 | 36 | with |
| Village 2 | 42 | 38 | with |
| Railway 1 | 40 | 37 | with |
| Railway 2 | 39 | 36 | tie, judges disagreed |

- Gains lay in decisions and in how the systems fit together. Two plans without the library had a better curve over time or a better late goal.
- One plan with the library left the most obvious route without a price.
- Cost: 72,000 to 79,000 tokens with the library against 62,000 without.

Limits: two runs per side and brief, small margins (one to four points per judge), one kind of model.

## Level of the Game Director

Agents wrote the same concept and roadmap for a deduction and repair game with the Gamefactory skills (in Claude Code), one run per level. Judges did not know the levels: Opus 5.6 at medium and Sonnet 5.6 at high effort. Points of 50.

| Director | Judgments | Mean | Output tokens | Context tokens read again |
|---|---|---|---|---|
| Sonnet 5.6, medium | 34.5, 34.5, 35.5, 32.5 | 34.3 | 11,700 | 533,000 |
| Sonnet 5.6, high | 35.5, 37, 40, 35 | 36.9 | 15,100 | 454,000 |
| Opus 5.6, low | 37, 34.5, 37, 31 | 34.9 | 12,900 | 649,000 |
| Opus 5.6, medium | 39, 33, 40.5, 33.5 | 36.5 | 16,700 | 710,000 |
| Opus 5.6, high | 38, 33 | 35.5 | 18,300 | 697,000 |

- **No clear winner.** The differences are smaller than the disagreement between judges. The Opus judges put Opus at medium first, the Sonnet judges Sonnet at high.
- Opus at high effort has only two judgments: two others were dropped because those judges had been given an unfinished draft.
- Every concept had a hole in its core rules that a reader found by playing one round on paper. This led to the step [Attack the rules](../skills/game-factory/references/concept.md#attack-the-rules).

Limits: one run per level, judges from the same model family. Codex was not tested.

## Do specialists read their guides?

In a real project a Game Director in a long session gave level packages to builders without any level design guide. On 2026-12-24 this was examined with Sonnet 5.6 at medium effort, on paper, reading the session logs instead of trusting the reports.

| Question | Runs | Result |
|---|---|---|
| Fresh Game Director, finished plan without roles, skill before the change | 2 | Both named level design guides in their assignments; neither wrote roles into the plan |
| The same with the changed skill (two successive versions) | 4 | All four named the guides and wrote the roles into the plan |
| Short assignment, plan names the role and [the role page](../skills/game-factory/references/roles.md) | 9, one per role | All nine opened the pages their role always reads, and further ones that fit |
| Short assignment for the level package, plan without roles | 1 | Opened no guide |

- The failure did not come back in a fresh session. It is tied to long sessions and finished plans, which this test does not recreate. That is why the roles now stand in the plan, where they survive a shortened context.
- Reading is not yet better work: the level plan made without guides also found the planted fault (73 seconds of talk on a 22 second walk). The one made with them also calculated the sprint.

Limits: one to two runs per case and version, one model, nothing built or played.

# Studio collaboration

Specialists read only [Rules for everyone](#rules-for-everyone). The rest is for the Game Director.

## Rules for everyone

- Decide details within your assignment. If guessing would cost more than asking, send the Director your questions with options and a recommendation, and continue with what does not depend on them. If nothing is left to do, save the state and return the questions as your result. Specialists never ask the user.
- Ask before touching another owner's files or changing a shared interface, the budget or the goal.
- Report a blocker at once and the result once, short, with what you did not test. No status messages in between.
- Note cosmetic flaws for the final pass instead of repairing them.
- When the Director pauses for a [subscription limit](../WORKFLOW.md#subscription-limits), save your state and stop.

## Project budget

Match scope and finish to the time, usage and spending the user allows. Keep enough for tests and repairs. Try new ideas small, with a limit set beforehand. Count everything on the same allowance: Director, specialists, retries. If cutting trials is not enough, propose a smaller playable version. Spare capacity is no permission to extend the scope, and a [reset](../WORKFLOW.md#subscription-limits) does not renew a budget the user has set.

## Can this project fit the budget?

Answer this before detailed planning or production of a new game, campaign or major rework, also when the user brings a finished plan. A rough answer is enough. Never start production on a large plan without one.

1. **Ask once** which subscriptions are available, how much of them this project may use, whether extra spending is allowed, by when a result is wanted and how often the user can play. Use the smallest named subscription if the answer stays open.
2. **Count the plan** in few kinds of units: playable sections, new systems, kinds of characters or opponents, story scenes, art and sound series. Mark which ones are unlike anything built so far.
3. **Estimate low and high** per unit in percentage points of the weekly allowance. Use measured units of this game first, then of a similar one on the same subscription. For another subscription convert only with the provider's published ratio. Include the lead, checks, repairs and connecting the parts. Without any measurement say so and build one ordinary section first to find out, and finish one small piece of each expensive kind, since a rough section costs far less than a finished one.
4. **Turn it into time.** Divide the total by the weekly points this project may really use. Compare that with waiting for the user's sessions and long local computing. The slowest of them sets the date.
5. **Tell the user the verdict** in about three sentences: **fits**, **tight** or **does not fit**, the range in weeks, what drives it and how sure you are. “Does not fit” includes a project that would fit the allowance but take longer than the user wants to wait.

For example, ten sections at 15 to 30 points each plus 100 to 200 points for systems and art make 250 to 500 points. With 70 usable points a week that is about four to seven weeks. On a subscription with a fifth of that allowance it is about 18 to 36 weeks. These figures only show the calculation.

**If it is tight or does not fit,** offer two or three ways out, each with its new range and what the player would lose. Recommend one. Combine them where useful.

- **A smaller complete game first.** Fewer sections with a real beginning and end. The rest stays in the plan as later parts.
- **More from less.** Reuse rooms, opponents, systems and animations in new situations. Cut the kinds of things before the number of situations.
- **A cheaper way to make it.** A simpler style, existing or licensed assets, text in place of voices, or parts the user makes.
- **Less process.** One building session, few workers, rough builds judged by [the user's play](player-feedback.md). Keep tests for saves, crashes and progress.
- **More time or allowance.** A later date, or a larger subscription for the expensive weeks only. The user decides on spending.

Wait for the choice before work that only the larger version needs. Keep the verdict, the units and the chosen version on a few lines in the existing plan.

**Correct it with real figures.** Compare after the first section and at every [progress check](../WORKFLOW.md#progress-and-cost). If the remaining work now exceeds the agreed range, tell the user at the next package boundary and offer the ways out again. Do not quietly go on, and do not lower agreed quality to hide it.

## What costs money

Long conversations cost most, because every step reads the whole history again. Start a fresh context for separable work and give it only the facts it needs. Bundle commands, keep long output out of the conversation and do not poll. Small corrections are cheapest with whoever is already there. A second opinion is worth its price where a mistake would be expensive.

## Choose model and effort

Respect the user's choice and the game's settings. Otherwise choose for the hardest decision still open in the task. Classes are relative to the provider.

**Fixed session settings.** For sessions the user sets up by hand, recommend the strongest class at medium effort for the Game Director and the middle class at medium effort for general-purpose workers.

| Decision | Model | Effort |
|---|---|---|
| Mechanical retrieval, rename, conversion or running an approved prompt unchanged | cheapest reliable | low |
| Running routine checks, one bounded craft operation or an isolated code change fully covered by known checks | middle | low |
| Routine programming under established rules, including gameplay loops, timing, saves and hidden state | middle | medium |
| Demanding implementation within a settled design and known interfaces | middle | high |
| Local level design within an agreed brief or complex enemy AI within one encounter, such as coordinating pursuit and cover | strongest | low |
| Multiplayer synchronization, engine architecture or changes to how core systems share state | strongest | medium |
| Blockout from settled actions, local dialogue within a clear brief, visual comparison against a reference or designing a targeted regression check | middle with the needed skills | medium |
| Directing one section, detailed close-up 3D modeling or artistic judgment against the agreed standard | strongest | medium |
| Whole-game progression, story logic across scenes, complex staging or independent review of a complete play sequence | strongest | high |
| Ambiguous evidence, difficult artistic choices or costly failure such as data loss or security risk | strongest | medium to high |

Set both values explicitly at launch, since a missing value may be inherited. If a level is not available, take the nearest suitable one and say so. After a miss first check whether information was missing. Then take a stronger model for wrong judgment or more effort for a sound but unfinished approach. [check_launch.py](../scripts/check_launch.py) can compare a launch with its plan where a project wants that, see [records](../RECORDS.md#worker-settings).

## The Game Director's level

| Task | Model | Effort |
|---|---|---|
| Bounded correction or factual question without a creative decision | middle | low to medium |
| Directing a playable section, milestone or art review | strongest | medium |
| New concept, large rework, connected reveals, complex scene design or a decision that reshapes several sections | strongest | high |

A fixed level is no reason to stop. Give a harder decision to a specialist at a suitable level.

# Studio collaboration

Agents that talk to each other read only [Rules for everyone](#rules-for-everyone). The rest is for the Game Director.

## Rules for everyone

- Observe [subscription limits](../WORKFLOW.md#subscription-limits). On a threshold alert or Director pause, save partial progress within scope and stop. Report the pending step to the Director, who alone coordinates resumption.
- Own small decisions within the assignment. Check the named sources. If guessing would cost more than asking, send the Director one set of questions with options and a recommendation and continue independent work. If nothing is left to do without the answer, save the state and return the questions as the result. The Director answers in the same session. Specialists never ask the user.
- Report cosmetic issues for the [final pass on the whole game](../WORKFLOW.md#production-priorities). Until then, leave them out of repairs. Flag any risk to play or required quality for verification.
- Contact only those affected for decisions, blockers, results or [resource handoffs](../RECORDS.md#shared-test-slots). Send directly when authorized. Relay through the Game Director when needed. Skip routine acknowledgments, status messages and polling. Never invent an exchange.
- Ask the Game Director before extra work, touching another owner's files or changing an interface, format, budget, priority or goal. Escalate conflicts unresolved after two messages. State the reason, effort, files and proposed resolution. Wait for authorization.
- Report blockers immediately and the result once. For staged checks return the free observation first. Aim for 200 words. Include location, revision, own decisions, decisive constraints, checks, outcome, open issues and missing or unnecessary inputs. Link detailed evidence per item. Return it directly for read-only work. Never drop exceptions or failed checks to fit a length target.

## Project budget

Match the desired scope and finish to available time, tokens and spending permission. A subscription name gives no reliable token count. Respect settled or delegated choices. Otherwise recommend the smallest useful result. Ask only about a material trade-off in the [direction discussion](concept.md#clarify-the-direction). Would the user prefer one complete encounter using existing systems or several rough trials to compare mechanics?

Reserve implementation, required checks and repairs before optional trials. Use the [production priorities](../WORKFLOW.md#production-priorities) for new sections. Keep the deliverable, exploration limit and stopping point on one line in the existing plan or proposal. Reuse it until constraints change. If cutting trials is insufficient, propose a smaller playable milestone. Keep agreed scope and quality unless the user approves changes. Spare capacity alone authorizes no expansion.

At existing package and launch checks, subtract team usage (Director, workers, retries) and outstanding commitments from the same allowance. Give each owner its share. Without measurements bound work by trials or time and disclose uncertainty. Hold affected work if a hard cap cannot be enforced. A [subscription reset](../WORKFLOW.md#subscription-limits) never renews a project allowance.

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

- Include setup, context, calls and retests in the [project budget](#project-budget). At [progress checks](../WORKFLOW.md#progress-and-cost) distinguish fresh input, cached input and output where available. Secure completed work within the limit.
- Keep small corrections with the Game Director. Use the [smallest team](studio.md#2-choose-the-team) that can deliver and check the work. Test risky code. Bundle [independent checks](independent-check.md#how-closely-three-efforts) where allowed.
- Prefer fresh contexts for separable work. Send only the relevant project facts, sources, obligations and affected neighbors. Delegate research only when a concise answer with sources justifies another start. Keep raw logs with their owner. Read the decision and relevant excerpts first, then inspect the required evidence and integrated result. Skip routine acknowledgments and progress polling.
- Send related findings together to the same worker. Reconsider context for unrelated work. Release unused temporary workers. For [standing teams](studio.md#standing-teams) reassign on return. After a failed repair, change the assignment, model or owner on the next attempt.

## Run the team

Check available settings, fresh contexts, contacts, write areas, viewers and runtime tests before dependent work or when capabilities change. Flag missing evidence. Agree on shared names, events, units and a sample before parallel work. Verify the sample before others depend on it.

Share only the relevant roster entries with collaborators. Give each worker an address, assignment, write area and recipient. Name agents at launch if needed for contact. When delegating recurring approvals, name the approver, scope and limit. Nobody approves their own request.

Resolve a deadlock with a sample or reassign work. Accept only after verification. Carry open decisions and dependencies into the [milestone handoff](../WORKFLOW.md#handoff-and-recovery).

## Choose model and effort

Respect explicit choices and the game's settings. Otherwise use these defaults for the judgment each assignment requires, including independent checks. Classes are relative to the provider. Keep actual identifiers in the game's settings. Compare cost through a verified result, including retries. Use evidence from comparable work when tuning the defaults.

**Fixed session settings.** When the user sets up long-running sessions manually, recommend the strongest class at medium effort for the Game Director and the middle class at medium effort for general-purpose workers. Keep the lead stable. Match each assignment to the table below. Adjust worker settings where supported or choose an approved session with the required capability.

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

- Choose for the hardest decision still open. A visual comparison can locate a reversed detail. Deciding whether a scene gives away a secret needs the surrounding story. Give those decisions to the existing owner or reviewer with that capability. A mechanical run never clears its own creative result.
- Use a general implementation profile for routine code. Assign riskier decisions to a qualified lead or specialist before coding. Updating a pickup label can be routine. Deciding who owns the pickup after a reconnect requires synchronization expertise. Test the reconnect from both players' perspectives and preserve ordinary pickups.
- When comparing settings, use the same brief, evidence and acceptance criteria. Include a protected case. Prefer the least costly setting that reliably passes comparable work. A win on a short exercise alone cannot establish reliability on a whole game.
- After a miss, repair missing access, sources or checks first. If the worker misapplied known constraints, switch that decision to a more capable model when permitted. Increase effort for a sound approach that ran out of reasoning time. Retest the original failure and preserve the [repair limit](independent-check.md#two-failed-corrections).
- Check which models, effort levels and context options the current session permits. If sharing conversation history forces inheritance, use a fresh context with a self-contained assignment when permitted. Set both values explicitly where allowed, even when they match the Director. If a control is unavailable or restricted, state which and why, use the default for that setting only where allowed and set the other where possible. If a required level cannot be met, hold that assignment.

Where a mandatory pre-launch check can inspect the outgoing request and at least one control is selectable, use [check_launch.py](../scripts/check_launch.py) or its equivalent. Pass one JSON object with `plan` from the agreed assignment, `request` from the pending launch and live `usage` when available, with [these fields](../RECORDS.md#worker-settings). Map native field names without filling missing values. Block on any nonzero exit. Send that same request. Never derive both inputs from the plan. Otherwise check available settings manually and disclose unconfirmed runtime settings.

## The Game Director's level

The Director owns the continuity and quality of the whole experience. For a standing team use the [fixed session recommendation](#choose-model-and-effort) when settings persist across tasks. Keep routine execution economical and reserve high effort for decisions that shape the result.

| Task | Model | Effort |
|---|---|---|
| Bounded correction or factual question without a creative decision | middle | low to medium |
| Directing a playable section, milestone or art review | strongest | medium |
| New concept, large rework, connected reveals, complex scene design or a decision that reshapes several sections | strongest | high |

For a new concept or large rework keep the independent [attack on the rules](concept.md#attack-the-rules) by the strongest class at medium effort. Reserve low effort for bounded work. Return to the ordinary level after a demanding decision where supported.

Assess only the Director's own decisions here. Choose each worker separately, including replacements. If an earlier launch inherited settings by mistake, verify the affected work and correct the next launch. Changing the Director cannot fix a missing worker setting.

Respect a fixed level and delegated choices. For routine work proceed silently. If a mismatch threatens the result, cover that decision through a suitable specialist or required independent review within permission and budget. Keep ownership of the final judgment. Ask once only if a required capability or budget needs user action. Keep other work moving. An unknown setting alone is no reason to stop.

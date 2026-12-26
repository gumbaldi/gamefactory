# Studio collaboration

Agents that talk to each other read only [Rules for everyone](#rules-for-everyone). The rest is for the Game Director.

## Rules for everyone

- Observe [subscription limits](../WORKFLOW.md#subscription-limits). On a threshold alert or Director pause, save partial progress within scope and stop. Report the pending step to the Director, who alone coordinates resumption.
- Own small decisions within the assignment. Check the named sources. If guessing would cost more than asking, send one set of questions with proposed answers and continue independent work.
- Contact only those affected. Exchange advice, results and agreed contributions directly. Use the Game Director as relay when needed. Never invent an exchange.
- Ask the Game Director before extra work, touching another owner's files or changing an interface, format, budget, priority or goal. Escalate conflicts unresolved after two messages. State the reason, effort, files and proposed resolution. Wait for authorization.
- Report blockers immediately and the result once. For staged checks return the free observation first. Aim for 200 words. Include location, revision, own decisions, decisive constraints, checks, outcome, open issues and missing or unnecessary inputs. Link detailed evidence per item. Return it directly for read-only work. Never drop exceptions or failed checks to fit a length target.

## Project budget

Match the desired scope and finish to available time, tokens and spending permission. A subscription name gives no reliable token count. Respect settled or delegated choices. Otherwise recommend the smallest useful result. Ask only about a material trade-off in the [direction discussion](concept.md#clarify-the-direction). Would the user prefer one polished encounter using existing systems or several prototypes before polishing the winner?

Reserve implementation, required checks and repairs before optional trials. Keep the deliverable, exploration limit and stopping point on one line in the existing plan or proposal. Reuse it until constraints change. If cutting trials is insufficient, propose a smaller playable milestone. Keep agreed scope and quality unless the user approves changes. Spare capacity alone authorizes no expansion.

At existing package and launch checks, subtract team usage (Director, workers, retries) and outstanding commitments from the same allowance. Give each owner its share. Without measurements bound work by trials or time and disclose uncertainty. Hold affected work if a hard cap cannot be enforced. A [subscription reset](../WORKFLOW.md#subscription-limits) never renews a project allowance.

## What costs money

- Include setup, context, calls and retests in the [project budget](#project-budget). At [progress checks](../WORKFLOW.md#progress-and-cost) distinguish fresh input, cached input and output where available. Secure completed work within the limit.
- Keep small corrections with the Game Director. Use the [smallest team](studio.md#2-choose-the-team) that can deliver and check the work. Test risky code. Bundle [independent checks](independent-check.md#how-closely-three-efforts) where allowed.
- Prefer fresh contexts for separable work. Send only the relevant project facts, sources, obligations and affected neighbors. Delegate research only when a concise answer with sources justifies another start. Keep raw logs with their owner. Read the decision and relevant excerpts first, then inspect the required evidence and integrated result. Skip routine acknowledgments and progress polling.
- Send related findings together to the same worker. Reconsider context for unrelated work. Release unused workers. After a failed repair, change the assignment, model or owner on the next attempt.

## Run the team

Check available settings, fresh contexts, contacts, write areas, viewers and runtime tests before dependent work or when capabilities change. Flag missing evidence. Agree on shared names, events, units and a sample before parallel work. Verify the sample before others depend on it.

Share only the relevant roster entries with collaborators. Give each worker an address, assignment, write area and recipient. Name agents at launch if needed for contact. When delegating recurring approvals, name the approver, scope and limit. Nobody approves their own request.

Resolve a deadlock with a sample or reassign work. Accept only after verification. Carry open decisions and dependencies into the [milestone handoff](../WORKFLOW.md#handoff-and-recovery).

## Choose model and effort

Respect explicit choices and the game's settings. Otherwise choose the least costly **reliable** model and effort available for each decision, including checks. Use local results on comparable work when available. Compare cost through a correct, verified result, including retries. Class names below are relative to the provider. Keep actual identifiers in the game's settings.

| Decision | Model | Effort |
|---|---|---|
| Exact retrieval, rename, conversion or approved prompt with a simple check | cheapest | low |
| Bounded craft work with known criteria or one observable check | middle | low |
| Interacting conditions, timing, priorities, saves, hidden state or a change crossing systems | middle | medium |
| Demanding implementation with known interfaces, such as network synchronization | middle | high |
| Detailed close-up 3D modeling | strongest | medium |
| Ambiguous evidence, hard design trade-offs or costly failure such as data loss or security risk | strongest for that decision | medium to high |

- Classify by what the worker must infer, even for one line. If a counterexample needs several facts at once, start with at least the middle class. Reserve the strongest class for a specific risk and name it.
- After a miss, repair missing access, sources or checks first. If the worker misapplied known constraints, switch that decision to a more capable model when permitted. Increase effort for a sound approach that ran out of reasoning time. Retest the original failure and preserve the [repair limit](independent-check.md#two-failed-corrections).
- Check which models, effort levels and context options the current session permits. If sharing conversation history forces inheritance, use a fresh context with a self-contained assignment when permitted. Set both values explicitly where allowed, even when they match the Director. If a control is unavailable or restricted, state which and why, use the default for that setting only where allowed and set the other where possible. If a required level cannot be met, hold that assignment.

Where a mandatory pre-launch check can inspect the outgoing request and at least one control is selectable, use [check_launch.py](../scripts/check_launch.py) or its equivalent. Pass one JSON object with `plan` from the agreed assignment, `request` from the pending launch and live `usage` when available, with [these fields](../RECORDS.md#worker-settings). Map native field names without filling missing values. Block on any nonzero exit. Send that same request. Never derive both inputs from the plan. Otherwise check available settings manually and disclose unconfirmed runtime settings.

## The Game Director's level

The Game Director runs longest and its context is processed again at every step, so its level decides much of the cost.

| Task | Model | Effort |
|---|---|---|
| Small correction, one asset, a question | middle | low to medium |
| Task or milestone with an agreed concept | middle | medium |
| New concept, large rework | middle | high, then one [attack on the rules](concept.md#attack-the-rules) by the strongest class at medium effort |

- A middle-class Game Director can assign one hard decision to a stronger worker. Supply the question, facts and options. Keep connected routine work with its owner.
- **Too high:** the strongest class for work whose concept is agreed, the strongest at high effort for a new concept, or any effort above high. **Too low:** the cheapest class for a task with several parts, or low effort for a new concept.
- **No mismatch:** the middle class with one effort step more or less, and the strongest class at low or medium effort for a new concept or a large rework.
- In a small blind comparison of concepts, the middle class at high effort and the strongest at medium came out level; more effort on the strongest did not show a gain.

Assess only the Director's own decisions here. Choose each worker separately, including replacements. If an earlier launch inherited settings by mistake, verify the affected work and correct the next launch. Changing the Director cannot fix a missing worker setting.

Respect a fixed level and delegated choices. For routine work proceed silently. If a mismatch threatens the result, assign that decision to a suitable specialist within permission and budget. Ask once only if a required capability or budget needs user action. Keep other work moving. An unknown setting alone is no reason to stop.

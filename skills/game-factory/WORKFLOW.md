# Choose the work by its effect

Use the user's requested outcome to decide when to stop. Use the existing plan or a few lines in context. The [local helper](RECORDS.md) is optional. In the existing tracker [capture only commitments at risk of being lost](QUEUE.md#what-earns-a-row). Use the [interruption rule](QUEUE.md#when-attention-shifts) even within one session.

| Route | Steps in order |
|---|---|
| plan | scope proposal |
| change | scope implement test handover |
| asset | scope quality brief brief-review produce test result-review handover |
| content | scope quality brief brief-review produce integrate test result-review handover |
| review | scope access criteria observations verdict report |
| partial | scope limitation criteria observations verdict report |
| line | scope authorization script script-review render listen handover |
| cast | scope authorization trials audition qualify handover |
| assignment | scope prepare launch verify |

**Scope.** Check the intended player outcome against the request and existing decisions. For ambiguous or substantial game work [agree on the direction](references/concept.md#clarify-the-direction) before detailed planning. Reuse decisions on resume. For a shared quality target [map every affected use to the plan](references/acceptance.md#plan-the-coverage).

**Content** includes new scenes, behavior and rules even in code. **Change** covers technical work and small corrections preserving meaning. **Asset** stops at the tested standalone piece or preview. A plan ends at the proposal. When production is authorized, use the applicable route and reuse checks only for matching input versions and scope. For a new core rule [challenge it](references/concept.md#attack-the-rules) before building.

Name owner, inputs, limits, acceptance test and protected properties. Check [worker settings](references/team.md#choose-model-and-effort) at launch and production briefs before use. For scenes and core interactions [check for blind spots](references/design-checks.md#look-for-blind-spots) before committing to a solution. Link mixed work under one owner. [Judge the combined scene in play](references/acceptance.md#judge-the-scene). Approve a sample before a series. Before any playable handover or complete verdict [reconcile expected, observed and reviewed uses](references/acceptance.md#verify-playable-coverage), including existing content. Hold incomplete builds. Leave failed or unavailable checks open.

## Subscription limits

Use the active subscription's live **percentage used** for each available window. Identify windows by duration, regardless of order. Convert remaining percentages to usage. Check at start, on resume, before each package or launch, between long steps and whenever usage updates. A subscription pause takes precedence over continuing other work.

- **Pause the team** if 5-hour usage reaches or exceeds 80% **or** 7-day usage reaches or exceeds 97%. Either window can exist alone. Stop new work and retries. Bring running work to a safe pause. Keep the hold, interrupted ID, outstanding workers and unchecked results in the [handoff](#handoff-and-recovery). Record which windows triggered and their reported reset times privately. Leave unfinished packages open.
- **Resume once.** Only the Director arranges continuation. Use a supported reset notification or one wake-up at the latest blocking reset. Avoid polling. Recheck all applicable windows with fresh data. Each triggering window must have reset and all readings must be below threshold. If still blocked, wait for the next relevant reset. A timer alone cannot clear a hold. Recover the interrupted work without repeating launches or asking for renewed approval.
- **Missing support.** Skip limits that do not apply. If usage is unavailable, disclose the monitoring gap once. Never infer usage from context size, token counts or missing data. Preserve any known hold until verified. If automatic wake-up is unavailable, report the pause and next check, then recheck on the next invocation.

## Production priorities

For new content and rebuilds, name one change a player will be able to try by the end of the window. Give its owner the first available capacity. Before assigning a package, ask which part of that result it builds, unlocks or must verify. Fix broken play and protect existing progress first. Bundle unrelated polish with the next pass on that area. Keep each finding and its owner. A dedicated repair, review or release still follows its own scope.

Use the project's agreed effort targets across the window. One example is 40% levels and mechanics, 30% art, models and animation, 10% sound, 15% fixes and QA, 5% planning and coordination. Estimate in one unit such as team hours, including the lead and retries. Count each activity once. Protect mandatory checks even if they exceed the target. Move optional work or revise the forecast. Never create work to fill a share.

If a later approval blocks integration, check whether a small [playable section](references/production.md#build-one-section) can be tried independently within permission. Preserve the baseline and all applicable approvals. If nothing useful is authorized, leave workers idle and name the decision or dependency.

## Progress and cost

For ongoing work, keep the starting weekly percentage and next checkpoint in the existing [budget](references/team.md#project-budget). At each rise of **five percentage points** from that baseline, compare the section with the previous checkpoint. Use the readings above. Carry the next mark across handoffs, rebase on a verified reset and use package boundaries when weekly usage is unavailable. A shared account reading is a signal to review spending. It cannot price a task.

At each checkpoint and handoff, compare the [promised result and effort split](#production-priorities) with what players can now do, see or hear. Distinguish an isolated sample, an integrated change, a repair and a check. Link the build or evidence. Mark estimates and unknowns. Counts of tests or closed findings alone cannot show new content.

If only detail work advanced, stop optional work and shrink the team before the next assignment. Name the smallest change that advances the section or the blocker preventing it. Record the decision in one line in the existing status and continue within authority. This internal check never lifts a pause or requests routine approval.

When comparing teams, match playable milestones, scope and acceptance checks. Use existing evidence for time to acceptance including waits, lead messages, missed defects and rework. Where measured, total fresh input, cached input and output separately per accepted package across the lead, workers, reviews, retries and retests. Report unfinished work and missing readings separately.

## Work in packages

Before changing an existing section, compare current play with the agreed design. Decide what to keep, repair, replace or build. Look back only as far as needed to make those decisions and honor open commitments.

For larger playable changes [develop one continuous section](references/production.md#build-one-section) with an entry, a player decision and an observable consequence. Fit the existing packages to it. Keep one owner responsible for the route across disciplines. Include setups needed later and carry their untested consequences into the relevant milestone.

Play from the normal entry through the transition into the next section on the baseline, if available, and on the integrated result. If the next section is unbuilt and the transition is outside scope, decide up front where the current section can demonstrate the agreed outcome on its own. Play through that point and keep the transition open for testing at integration. Use shortcuts to isolate failures. A collection of checkpoint starts cannot establish continuity.

Before work starts, fix the scope, observable outcome, protected behavior and required checks in the existing task. For improvements identify the problem and preserve a comparable baseline for [acceptance](references/acceptance.md#close-a-package). A line suffices for a small fix. Keep the agreement through retests and handoffs. Update it for authorized changes. Correct omissions against the original requirements.

Combine small changes with the same owner, compatible permissions, a shared test setup and a sensible common rollback. Implement them together, then replay each failure and protected case in the same run and test their interaction. Record a result per item. One failing item keeps the package open. Split it off only if the rest can be isolated and reverified.

Respect explicit package boundaries, prerequisite checks and sample approval before a series. Bundle [independent reviews](references/independent-check.md#how-closely-three-efforts) within each stage. Keep brief and result checks separate. [Close each package](references/acceptance.md#close-a-package) before starting dependent work.

After the planned review, [finish repairs and verification](QUEUE.md#finish-the-review). Expand checks only for a changed input, new evidence, missing coverage or an agreed change. Keep required independent checks, integration and playable coverage. For a multi-task request, [continue across packages](SKILL.md#continue-across-packages) after each handoff.

## Handoff and recovery

For a [standing team](references/studio.md#standing-teams), reconcile live assignments and resource holders before replacing workers or reusing slots.

On return, interruption or restart, [check temporary files](references/documentation.md#manage-temporary-files) against live work. Remove confirmed waste and pass the remaining paths, consumers and cleanup responsibility privately to the next owner.

Keep [current status](references/documentation.md#find-what-the-task-needs) short. At a milestone, interruption or owner change, refresh the existing task with these facts or return them directly for read-only work:

- Goal, accepted decisions, [project budget](references/team.md#project-budget) left after commitments, current build and local changes, sources and dependent packages.
- Completed work, who checked which version, how, evidence locations, coverage by use and gaps.
- [Open task, test, assignment and finding IDs](QUEUE.md#before-leaving-or-accepting), attempts made, blockers, responsible role and next permitted action. Link to the active list. Skip the archive in routine reads.

Recheck [subscription limits](#subscription-limits) before resuming. For a remote handoff [verify the exact shared revision](references/documentation.md#verify-a-shared-handoff). At a package boundary, if old material crowds out current work and automatic continuation is available, resume from this record in a fresh context. Keep working otherwise. Never require a manual restart for routine work.

On takeover or after a summary, [reconcile reviews and open work](QUEUE.md#before-choosing-work). Check the handoff and inherited plans against current instructions, decisions, permissions, branch, local changes and actual inputs. Omissions cannot lift holds or restore permissions. Distinguish an example's required result, production method and exceptions. Recheck roles and source access. Where authorized, correct stale instructions in the task and dependent plans. Reopen the earliest affected step. Retest dependents including completed consumers. Keep unrelated evidence. Resolve outstanding launches or orders before repeating them. Continue from the first eligible step.

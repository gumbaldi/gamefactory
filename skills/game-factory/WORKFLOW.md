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

Name owner, inputs, limits, acceptance test and protected properties. Check [worker settings](references/team.md#choose-model-and-effort) at launch and production briefs before use. For scenes and core interactions [check for blind spots](references/design-checks.md#look-for-blind-spots) before committing to a solution. Link mixed work under one owner. [Judge the combined scene in play](references/acceptance.md#judge-the-scene). Approve a sample before a series. Except for a [rough build](references/player-feedback.md#rough-or-final), before any playable handover or complete verdict [reconcile expected, observed and reviewed uses](references/acceptance.md#verify-playable-coverage), including existing content. Hold incomplete builds. Leave failed or unavailable checks open.

## Subscription limits

Use the active subscription's live **percentage used** for each available window. Identify windows by duration, regardless of order. Convert remaining percentages to usage. Check at start, on resume, before each package or launch, between long steps and whenever usage updates. A subscription pause takes precedence over continuing other work.

- **Pause the team** if 5-hour usage reaches or exceeds 80% **or** 7-day usage reaches or exceeds 97%. Either window can exist alone. Stop new work and retries. Bring running work to a safe pause. Keep the hold, interrupted ID, outstanding workers and unchecked results in the [handoff](#handoff-and-recovery). Record which windows triggered and their reported reset times privately. Leave unfinished packages open.
- **Resume once.** Only the Director arranges continuation. Use a supported reset notification or one wake-up at the latest blocking reset. Avoid polling. Recheck all applicable windows with fresh data. Each triggering window must have reset and all readings must be below threshold. If still blocked, wait for the next relevant reset. A timer alone cannot clear a hold. Recover the interrupted work without repeating launches or asking for renewed approval.
- **Missing support.** Skip limits that do not apply. If usage is unavailable, disclose the monitoring gap once. Never infer usage from context size, token counts or missing data. Preserve any known hold until verified. If automatic wake-up is unavailable, report the pause and next check, then recheck on the next invocation.

## Let the player steer

Work in short rounds of [build, play, talk, point](references/player-feedback.md#the-loop). One question per round. The user's confirmed points decide what comes next. Spend agents on building, on technical checks and on content that is meant to stay. Leave fun, pace and taste of rough builds to the person playing. When the user has no time to play, continue with work their next session does not depend on.

## Keep working

The user is needed for play sessions and real decisions. A finished package, a commit, a report or an open question is no reason to stop.

1. **Keep the next work ready.** Name at least three eligible packages in the plan, with what they depend on. Before the last one starts, refill the list from the goal, the player's points and open findings. Stay within the agreed scope.
2. **Close the loop on every return.** Verify, integrate, save, start the next package at once. Then look at the next return.
3. **Pass questions up.** A specialist [asks the Director](references/team.md#rules-for-everyone). The Director answers from the plan, sources and earlier decisions and notes the answer. Only direction, taste, spending, required approvals and contradicting goals go to the user. Collect these in the status with a recommended answer and [show them on one page](references/decisions.md). Go on with everything that does not depend on them. For a choice that is easy to undo, build the recommendation and mark it provisional. Never do that with spending or approvals.
4. **Lock the goal in.** This rule alone has failed in practice. If the tool can keep a session working until a condition is met, set that at the start of a longer run. If only the user can set it, give them the exact line to enter. Otherwise use a hook or a scheduled resumption. The condition must be visible in the conversation and name every rightful end:

> The packages listed in [plan] are verified and saved. Or all remaining work waits for the user, with the questions listed. Or a subscription limit requires a pause and resumption is arranged.

5. **Before ending a turn,** name which of these ends is reached. If none is, start the next step in the same turn. Waiting for running workers is fine if their return wakes the session.

A build that is ready for the player ends nothing either. Hand it over and continue with work the session cannot overturn.

## Production priorities

For campaigns and major rebuilds, extend the [shared development build](references/production.md#plan-the-game-in-play-order) through every required section before finishing individual locations. Name the next reachable destination or decision. Give its owner the first available capacity. Assign work that builds, unlocks or verifies that result. Fix broken play and protect existing progress first. A dedicated repair, review or release follows its own scope.

**Save cosmetic polish for the final pass.** Start it once all planned content and features for the game are integrated and playable end to end, before release checks. The user's [confirmed top points](references/player-feedback.md#the-loop) go first even if cosmetic. Until then, group other cosmetic findings by owner in the existing tracker. Keep them queued even when a section passes or a worker becomes available. At the final pass, revisit them in context, bundle compatible fixes and verify the result.

Set the bar for the current decision before work starts. Use existing assets while connecting the game. Add only what the player needs to act and understand the consequences. Honor approved quality targets and [required checks](QUEUE.md#decide-what-blocks-acceptance) throughout. Fix a prop that hides the only exit sign now. Its decorative trim can wait.

Use the project's agreed effort targets across the window. Estimate in one unit such as team hours, including the lead and retries. Count each activity once. Protect mandatory checks even if they exceed the target. Move optional work or revise the forecast. Never create work to fill a share.

If approval holds the default game, check whether the shared build can advance within permission through an opt-in start. Preserve the baseline, saves and all applicable approvals. Use a separate trial only to resolve a specific risk or meet an explicit requirement. Bring verified work back into the shared build when permitted. If nothing useful is authorized, leave workers idle and name the decision or dependency.

## Progress and cost

For ongoing work, keep the starting weekly percentage and next checkpoint in the existing [budget](references/team.md#project-budget). At each rise of **five percentage points** from that baseline, compare the section with the previous checkpoint. Use the readings above. Carry the next mark across handoffs, rebase on a verified reset and use package boundaries when weekly usage is unavailable. A shared account reading is a signal to review spending. It cannot price a task.

At each checkpoint and handoff, compare the [promised result and effort split](#production-priorities) with what players can now do, see or hear. Distinguish an isolated sample, an integrated change, a repair and a check. Link the build or evidence. Where tracked, report [closures from the old backlog and the net change in pending findings](QUEUE.md#finish-the-review) alongside new playable content. Mark estimates and unknowns.

For campaigns, give newly connected sections, new playable minutes and the first gap in one line. Use timings from normal play on a named route. Count each new stretch once. Exclude reused stretches, shared branches counted earlier, waits, retries and isolated starts. Label assisted runs. Leave unmeasured time unknown. Report replacements separately even if they shorten play.

At the same checkpoint [update the forecast](references/team.md#can-this-project-fit-the-budget) for the remaining work. If it leaves the agreed range, tell the user and offer ways out.

If only details advanced, or separate samples displaced a promised connection, stop optional work and shrink the team before the next assignment. Name the change that advances the goal or the blocker preventing it. Record the decision in the existing status and continue within authority. This internal check never lifts a pause or requests routine approval. A forecast outside the agreed range is the exception and goes to the user.

When comparing teams, match playable milestones, scope and acceptance checks. Use existing evidence for time to acceptance including waits, lead messages, missed defects and rework. Where measured, total fresh input, cached input and output separately per accepted package across the lead, workers, reviews, retries and retests. Report unfinished work and missing readings separately.

## Work in packages

Before changing an existing section, compare current play with the agreed design. Decide what to keep, repair, replace or build. Look back only as far as needed to make those decisions and honor open commitments.

For larger playable changes [develop one continuous section](references/production.md#build-one-section) with an entry, a player decision and an observable consequence. Fit the existing packages to it. Keep one owner responsible for the route across disciplines. Include setups needed later and carry their untested consequences into the relevant milestone.

Play from the normal entry through the transition into the next section on the baseline, if available, and on the integrated result. If the next section is unbuilt and the transition is outside scope, decide up front where the current section can demonstrate the agreed outcome on its own. Play through that point and keep the transition open for testing at integration. Use shortcuts to isolate failures. A collection of checkpoint starts cannot establish continuity.

Before work starts, fix the scope, observable outcome, protected behavior and required checks in the existing task. For improvements identify the problem and preserve a comparable baseline for [acceptance](references/acceptance.md#close-a-package). A line suffices for a small fix. Keep the agreement through retests and handoffs. Update it for authorized changes. Correct omissions against the original requirements.

Combine small changes with the same owner, compatible permissions, a shared test setup and a sensible common rollback. Implement them together, then replay each failure and protected case in the same run and test their interaction. Record a result per item. One failing item keeps the package open. Split it off only if the rest can be isolated and reverified.

Use focused tests during corrections. Run broader checks together on the integrated package. Reserve the full suite for project requirements or risks that reach across the game. Preserve required reruns on the final revision and repeat any checks invalidated by later changes.

Respect explicit package boundaries, prerequisite checks and sample approval before a series. Bundle [independent reviews](references/independent-check.md#how-closely-three-efforts) within each stage. Keep brief and result checks separate. [Close each package](references/acceptance.md#close-a-package) before starting dependent work.

After the planned review, [finish repairs and verification](QUEUE.md#finish-the-review). Expand checks only for a changed input, new evidence, missing coverage or an agreed change. Keep required independent checks, integration and playable coverage. For a multi-task request, [continue across packages](SKILL.md#continue-across-packages) after each handoff.

## Handoff and recovery

For a [standing team](references/studio.md#standing-teams), reconcile live assignments and resource holders before replacing workers or reusing slots.

On return, interruption or restart, [check temporary files](references/documentation.md#manage-temporary-files) against live work. Remove confirmed waste and pass the remaining paths, consumers and cleanup responsibility privately to the next owner.

Keep [current status](references/documentation.md#find-what-the-task-needs) short. At a milestone, interruption or owner change, refresh the existing task with these facts or return them directly for read-only work:

- Goal, accepted decisions, [project budget](references/team.md#project-budget) left after commitments, current build and local changes, sources and dependent packages.
- Completed work, who checked which version, how, evidence locations, coverage by use and gaps.
- [Open task, test, assignment and finding IDs](QUEUE.md#before-leaving-or-accepting), attempts made, blockers, responsible role and next permitted action. Link to the active list. Skip the archive in routine reads.

Recheck [subscription limits](#subscription-limits) before resuming. For a remote handoff [verify the exact shared revision](references/documentation.md#verify-a-shared-handoff). After a [session with the player](references/player-feedback.md#the-loop) always continue from this record in a fresh session, since a long one rereads its whole history with every step. At any other package boundary do so only if it can happen without the user. Keep working otherwise. Never require a manual restart for routine work.

On takeover or after a summary, [reconcile reviews and open work](QUEUE.md#before-choosing-work). Check the handoff and inherited plans against current instructions, decisions, permissions, branch, local changes and actual inputs. Omissions cannot lift holds or restore permissions. Distinguish an example's required result, production method and exceptions. Recheck roles and source access. Where authorized, correct stale instructions in the task and dependent plans. Reopen the earliest affected step. Retest dependents including completed consumers. Keep unrelated evidence. Resolve outstanding launches or orders before repeating them. Continue from the first eligible step.

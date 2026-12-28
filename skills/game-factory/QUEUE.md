# Keep track of work across sessions

Use one shared tracker, preferably the game's existing plan or board. Link commitments, work and evidence by stable ID. A short shared list suffices for a small project. The Game Director reconciles it. A task grants no permission to act. For read-only work return proposed updates directly.

## Before choosing work

- **Director.** Read current status and the active milestone. Match promised IDs, dependencies and assignments to owners and returns. Check interruptions, unverified results, changed blockers and user notes due for this step. Start with counts and relevant rows. Skip archives on routine startup.
- **Inherited plan.** For a campaign, locate the first missing connection in the [shared development build](references/production.md#plan-the-game-in-play-order). Reuse proven work from separate trials. Where authorized, move premature finishing tasks to the appropriate production pass. Preserve prerequisites, risk tests and required approvals. If a binding order causes rework, explain the cost and propose a change. Respect that order until approval.
- **Order.** Respect explicit priorities, permissions and dependencies. [Rank by impact](#priority-in-play) before resuming eligible work. Within a priority finish outstanding retests first, then resolve the risk that unlocks the route. Mark the next package in the existing plan.
- **Specialist.** Fetch only the assigned ID, decision, failure, protected neighbor and test. Return evidence against that ID. Keep findings from blind observers until their free response is saved.
- **First use or missing history.** Reconcile past reviews including minor findings, later fixes, user reports and handoffs by section. Mark where you stopped and track the remainder. A severe-only review settles only what it tested. Later process just the changes.

If the game uses [project_queue.py](scripts/project_queue.py), run it from the game root with Python 3.9 or newer. These read-only queries cover a takeover. For a custom location put `--dir PATH` before the command.

| Need | Arguments |
|---|---|
| Triage | `status board` shows counts and up to three rows. Follow `--offset N` as needed. Check the whole scope before filtering by owner. |
| Detail | `show P1` gives one active item, including its required IDs. |
| Handoff | `gate board --expect P1:T1 A1 --base REV` checks the scope, the planned link from P1 to its required test T1, separate assignment A1 and changes since the agreed checkpoint. |

Use the real scopes and derive expectations independently from the plan and reports. Plain IDs check presence and recorded dependencies. Name each required link to catch missing links. Omit `--base` if no prior queue revision exists. Exit 1 means pending work at a gate, 2 a failed check or operation. Neither clears the handoff. See [setup and updates](RECORDS.md#shared-queue-for-a-game-without-a-tracker) only when needed.

## Priority in play

Use the game's equivalent priorities where available. Rank by the consequence for players. During production [protect the next playable result](WORKFLOW.md#production-priorities). Apply retest priority within the affected scope. A pending check on an unrelated section stays due at its own gate. For uncertain impact run the smallest check that can change the ranking.

| Priority | Effect | When to act |
|---|---|---|
| P0 | A crash, lost progress or a blocked required path | Interrupt affected work and restore the path first. |
| P1 | The route works but a core action, story event or player decision breaks | Address immediately after P0. Keep blocked items with their next check and continue eligible work. |
| P2 | A substantial improvement to play, clarity or presentation | Bundle with the affected [section](WORKFLOW.md#work-in-packages) in the appropriate [production pass](references/production.md#plan-the-game-in-play-order). |
| P3 | Cosmetic polish with no effect on current requirements or play | Group by owner for the [final pass on the whole game](WORKFLOW.md#production-priorities). |

Priority schedules work. [Acceptance](#decide-what-blocks-acceptance) still depends on requirements, evidence and coverage. Keep the same ID when the impact changes. A tiny label hiding the only exit can be P0. A required finish detail can be P3 and still block final delivery. Never open a new workstream just to keep a worker busy.

## What earns a row

Track a commitment if it can outlive the task, needs a separate owner or can block acceptance. Reuse its plan line. Keep routine edits, chat and measurements out. Leave ideas unordered on the roadmap. Recheck them when their trigger occurs.

- Give the ID, scopes, owner, source, observable outcome or failure and next check. Link separately returned tests, reviews, decisions and deliveries as requirements. Identify the version each covers.
- Merge duplicate reports. Split residuals that can pass or fail separately. A minor issue still needs an owner. A slip fixed and verified immediately can stay in the task evidence.

## Decide what blocks acceptance

The Director checks each finding against the [agreed package](WORKFLOW.md#work-in-packages) and the actual player impact. Apply this to inherited findings too.

- **Required.** Hold the affected scope for [severe faults or missed quality criteria](references/independent-check.md#severe-faults), a broken promise or protected behavior, a failed or missing required check, or uncertainty about any of these. Even a small miss counts. Hold a playable build for any relevant gap in reachable content. A [rough build](references/player-feedback.md#rough-or-final) is held only for the checks named there. A blocker outside repair permission still blocks its affected delivery.
- **Follow-up.** For a minor defect that demonstrably affects none of these, record why, the affected use and when to revisit it with its ID, owner, source and next check. Keep it visible outside the required work. It may remain open at acceptance. A preference stays in the review. An idea goes on the roadmap.

If evidence changes the decision, update the same ID and reopen affected approvals. Never drop a promised ID or move work to clear a gate. Respect stricter project rules. With the optional helper use [separate scopes](RECORDS.md#shared-queue-for-a-game-without-a-tracker).

## Finish the review

After planned checks, work through required repairs, retests and missing evidence. Follow the [affected uses](references/acceptance.md#verify-playable-coverage) and a protected neighbor. [Classify incidental findings](#decide-what-blocks-acceptance). Skip another general search for improvements. [Close the package](references/acceptance.md#close-a-package) when the agreed checks pass and no blocker remains. Report follow-ups separately.

For gameplay and staging, bundle the required changes to the same playable moment. Allow at most **two correction rounds**. Each covers a repair pass and its retest. Neither new IDs nor a change of worker resets the count. Stop as soon as the original criteria pass. At the limit, keep blockers open and continue independent work. Apply the [two failed corrections rule](references/independent-check.md#two-failed-corrections) to each fault. For other outstanding blockers, decide whether to change the approach within authority or escalate before further work.

At [checkpoints](WORKFLOW.md#progress-and-cost) compare pending required IDs in the same scope. Separate closures from the old backlog, issues opened and closed during the interval and new or reopened pending work. Retests and blocked items remain pending. For a growing or stalled backlog check duplicates, shared causes and needless repeats. Group compatible fixes and finish outstanding retests. If progress still stalls, stop repeating that work and present the blocker and options for a scope or budget decision.

## When attention shifts

- **User input.** Keep the package running. Answer questions briefly without inferring a change of plan. Honor explicit stops and redirects. Otherwise interrupt only the affected steps if waiting until the next normal check risks harm, invalid work or a missed deadline. Defer the rest of the message.
- **Deferred input.** Save useful details once with their source and trigger on the relevant task or milestone. Keep unapproved ideas on the roadmap. Revisit due notes before assigning, starting or accepting the affected work. Fold authorized changes into the next applicable step or test.
- **Decision or changed permission.** Update the affected plan line immediately, before the next dependent action. Preserve the source, exact limit, exceptions and what it supersedes. Notify affected owners. Do not rely on a warning before a summary.
- **Promise or launch.** Record who owes what before dispatch or switching tasks. Keep the interrupted ID active with its current step.
- **Worker return.** Match each result to the original assignment. Verify it or keep it pending. Reassign available [standing team members](references/studio.md#standing-teams) at this point. [Classify every residual](#decide-what-blocks-acceptance), even an out-of-scope issue. Give it an ID, owner, source and next check. Propose that line in the return if writes are restricted. Recording a finding does not authorize its repair.
- **End of detour.** Check new returns and unanswered requests. Resume the interrupted ID, explicitly reassign it or record the blocker before unrelated work, even within one session.

Batch changed facts. Skip polling, duplicate diaries, commits per message and agents for bookkeeping.

## During work

Confirm one writer across checkouts and one owner per item. A local lock covers one checkout.

| State | Action |
|---|---|
| OPEN → ACTIVE | Claim one eligible [package](WORKFLOW.md#work-in-packages) at a time per owner. Retain the individual IDs in a bundle. Before retrying or replacing a worker check the original job, outstanding deliveries and partial work. |
| BLOCKED | Give the reason and observable trigger. Preserve the previous state, especially a retest. Take another eligible task. |
| VERIFY or RETEST | Verify a return and its consumer in the candidate build. For a fix replay the failure and a protected neighbor on that same build. Apply [independent review](references/independent-check.md) when required. Return failures for repair and keep the [attempt count](references/independent-check.md#two-failed-corrections). |
| DONE | The Director checks the actual evidence, reviewer, revision and both outcomes. Verify integration or delivery before archiving. For a superseded rule verify removal of the old path and operation of its replacement. Reopen the same ID for recurrence. |

## Before leaving or accepting

Before summarizing, transferring ownership or accepting, reconcile commitments and findings with verified returns in **all affected scopes**. Hold for unknown scopes, moved or missing work, incomplete backfill and missing required proof. Preserve open decisions, tests, [follow-ups and the current review stage](#finish-the-review). A filtered page cannot prove completion.

Trace changes through every affected consumer, including archived ones. When a required test reopens, recheck each acceptance that relied on it, even on the same build. Work from the changed input outward. Reuse unrelated evidence. Verify [the shared revision](references/documentation.md#verify-a-shared-handoff) before calling a handoff portable.

A clear queue still needs [playable coverage](references/acceptance.md#verify-playable-coverage). A legible countdown can still arrive too late. [Measure the window from the presented cue to the last successful input](references/interaction.md#match-the-information-and-time-to-act). Check the first late input too. Keep player reaction open until observed.

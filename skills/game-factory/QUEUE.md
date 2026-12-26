# Keep track of work across sessions

Use one shared tracker. Prefer the game's current plan, issue system or task board. The Director owns reconciliation. The plan defines the goal, the queue shows who must still act and coverage records what was checked. They can be views of the same data. Link by stable ID.

For a game without a tracker use a short shared list or the [optional queue helper](RECORDS.md#shared-queue-for-a-game-without-a-tracker). Follow stricter project rules.

## What earns a row

Track a commitment when it can outlive the current work, needs a separate owner or can block acceptance. A short task with one owner can stay on the existing plan line. Small checks belong to that line unless they need a separate return. Keep distant ideas on the roadmap. Leave measurements, chat, individual inventory entries and routine edits out of the queue.

| Risk of losing work | Smallest useful record |
|---|---|
| A promised feature or integration | Use its plan ID, affected scopes, owner and observable outcome. |
| A later test, platform check or independent review | Add a required child when its result can arrive separately. Identify the version and actual check. |
| Delegated work | Claim the task before launch. Record who owes which return. Keep it open until the Director verifies and integrates the result. Reuse the task for the assignment when they coincide. |
| A pending decision, delivery, long job or dependency | Block the affected task with a reason and trigger. Use a separate item only for an independent obligation. Verify approval or output before proceeding. Check the original job before restarting. |
| A defect, skipped check or repeated complaint | Keep the failure, source, next test and affected packages together. Merge duplicate reports. Split residuals that can pass or fail separately. |

## When attention shifts

An interruption can happen within one conversation. Use these events instead of polling.

- **Promise or launch.** Record the expected result and owner before moving on or dispatching work. Mark the current step on the existing task. Keep that task active while another issue takes attention.
- **Incoming message.** Before acting on anything else, either resolve and verify it now, attach the return to its ID for verification, or capture a short line with source and next check. Acknowledge each distinct residual even if the worker calls the assignment complete. A reply is not closure.
- **Resume.** At the end of the detour check the interrupted ID, newly arrived returns and unanswered requests. Resume, explicitly reassign or record the blocker. Verify outstanding launches before retrying. Do this before taking unrelated work, even without a session change.

Update only changed facts. Batch related observations in one write when they arrive together. Skip extra diaries, routine commits per message and separate agents for bookkeeping.

## Before choosing work

- **Director.** Read the short current state, counts by status and the first few relevant items. Compare the active milestone’s promised IDs and outstanding assignments with owners and returns. Include work awaiting verification, interrupted claims, affected dependencies and blockers whose conditions changed. Use scoped queries and page through eligible results as needed. Normal startup skips archived content. A filtered page cannot establish an empty queue.
- **Specialist.** Receive the assigned ID, relevant decision, failure, protected neighbor and test. Fetch only the needed detail. Return evidence against the ID and flag new issues promptly. Keep blind observers away from findings until their free response is saved.
- **First adoption or gaps in history.** Compare old reviews (including minor findings), later fixes, user reports and handoffs against current IDs and evidence. Work by section. Record the last reconciled section and a task for the remainder. A later severe-only review settles only what it tested. Once reconciled, process changes since that point.

## During work

Use one writer per shared queue. Assign one owner per item. Confirm ownership across checkouts before editing. A local lock cannot reserve work in another clone. Respect approvals and write limits. A queue entry grants no permission to implement it. Read-only work returns proposed entries and results directly.

| State | Action |
|---|---|
| OPEN | Give the ID, scopes, owner, source, outcome or failure and next check. Include minor issues that survive this task. A slip repaired and verified immediately can stay in its existing evidence. |
| ACTIVE | Work on one eligible item at a time per owner. Keep one writer. Before replacing an interrupted worker check outstanding deliveries and preserve partial work. |
| BLOCKED | Give the reason and observable condition to resume. Take another eligible item. Preserve a blocked retest as a retest. |
| VERIFY or RETEST | A returned task awaits verification of the result and an affected consumer. A fix awaits a retest on the candidate build. Replay the original failure in the actual state and a protected neighbor on that same build. Apply [independent review](references/independent-check.md) when required. Return failures for repair and keep the [attempt count](references/independent-check.md#two-failed-corrections). |
| DONE | The Director checks the actual evidence, reviewer, version and both outcomes. Archive on acceptance. If a changed rule supersedes a finding, verify the old path is gone and the replacement works. Reopen the same ID for recurrence. |

Example. A moving display clips a digit and its warning is late. After a layout correction test that digit during motion and a neighboring value. Keep timing open under a separate ID until players can act in time.

## Before leaving or accepting

Compare promised tasks, tests, assignments and findings against actual returns and evidence before closing a review, changing owners or summarizing. Preserve unsettled decisions and pending tests. Keep details in the original report. On affected changes, retrieve specific prior cases by ID or a targeted history search. Recheck their evidence and reopen stale results.

Check **all** relevant scopes, including shared consumers, before acceptance. Derive expected IDs from agreed commitments and reports independently of the queue. An omitted test must block its parent even if the remaining checks pass. Validate package names against the plan. Investigate unknown scopes, missing IDs, moved work, unresolved findings, incomplete backfill and missing proof. Hold the affected acceptance until accounted for. A clear queue still needs [playable coverage](references/acceptance.md#verify-playable-coverage). Verify [the shared revision](references/documentation.md#verify-a-shared-handoff) before calling a handoff portable.

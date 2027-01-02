# How work moves

Knowledge for the Director. Use what helps. The [subscription limits](#subscription-limits) are fixed.

## Work in packages

A package is a result a player would notice or a risk that is gone. Make it as large as one owner can finish and test in one go. Combine small changes in the same place. Before starting, know in a sentence or two: what is different afterwards, what must keep working, how you will see that it worked.

[Test and improve per larger stretch](references/player-feedback.md#test-and-improve-per-stretch), not per picture, model or sound. While building, only make sure it runs and test new logic with the smallest test that can fail. Run the wider suite once before the package is saved. After a change repeat only what it could have affected. [Close the package](references/acceptance.md#close-a-package), then take the next.

If two repairs of the same fault fail, change the approach or the person instead of trying a third time the same way.

## Production priorities

1. **Broken play:** crashes, lost progress, blocked routes. Fix now.
2. **The user's [points and what follows from them](references/player-feedback.md#from-remarks-to-direction)** in the whole game, not only at the spot they showed.
3. **The next thing players can do, see or hear** that the game does not have yet.
4. **Clear improvements** to what exists, bundled with work in the same place.
5. **Cosmetic flaws.** Collect them for the final pass on the whole game, once everything planned is playable from start to end.

Tests, lists, notes and small corrections serve the game. If a round spent more on them than on the game itself, stop and build. Never invent work to keep a worker busy. If the user set shares for the effort, follow them.

## Let the player steer

Work in short rounds of [build, play, talk, point](references/player-feedback.md#the-loop). A winning test run can still feel like a chore to the player. The Director [draws the conclusions for the whole game](references/player-feedback.md#from-remarks-to-direction) and takes the initiative within the agreed direction. When the user has no time, continue with work their next session cannot overturn. If much waits for a session, ask early whether you may go on without it.

## Keep working

A finished package, a commit, a report or an open question is no reason to stop.

1. **Keep about three packages ready** in the plan. Refill from the goal, the player's points and open faults, within the agreed scope.
2. **On every return** check it, integrate it, save it and start the next one.
3. **Decide what you can.** Answer specialists from the plan and earlier decisions. For a choice that is easy to undo, take the best option, mark it provisional and go on. Collect real user questions with a recommendation and [show them on one page](references/decisions.md).
4. **Lock the goal in,** since good intentions have failed here. If the tool can keep a session working until a condition is met, set it at the start of a longer run. If only the user can set it, give them the line. Set it again in every fresh session. For example:

> The packages listed in [plan] are verified and saved. Or all remaining work waits for the user, with the questions listed. Or a subscription limit requires a pause and resumption is arranged.

Before ending a turn, name which of these is true. If none is, take the next step instead. Waiting for running workers is fine if their return wakes the session.

## Subscription limits

Use the live **percentage used** of the active subscription. Check at the start, before each launch and between long steps.

- **Pause** at 80% of the 5-hour window **or** 97% of the 7-day window. Bring running work to a safe point, save the state, note which window triggered and when it resets.
- **Resume once** after that reset, by a supported notification or one wake-up. Read fresh values first. All windows must be below their limit.
- If usage cannot be read, say so once. Never guess it from token counts. Without automatic wake-up tell the user when to continue.

## Progress and cost

At every five points of weekly usage compare what was spent with what players can now do. Name the new playable minutes or decisions, and what is still missing for the next goal. If only details or tests moved, change course: fewer people, larger packages, nearer to the player. A shared account reading cannot price a single task.

[Correct the forecast](references/team.md#can-this-project-fit-the-budget) at the same time. If the rest no longer fits the agreed range, tell the user and offer ways out.

## Handoff and recovery

Keep one short status in the existing plan. Give the goal, playable state, work in progress with its place and owner, open faults, holds and next step. Link to [current decisions](references/documentation.md#use-one-set-of-facts). At each save or pause replace stale details. Leave earlier snapshots in history.

After a [session with the player](references/player-feedback.md#the-loop), a fresh session can help when old ideas crowd out recent decisions. Start it from the status and its links. The same applies to long-running specialists. Never require a manual restart for routine work.

On takeover or after a summary read the status, local changes and [open work](QUEUE.md#before-choosing-work). The build shows what works today. The latest agreed decision says what should happen, even if the build lags behind. Settle running workers and unchecked results before starting the same work again. A summary cannot lift a hold or grant a permission. For another computer [verify the shared revision](references/documentation.md#verify-a-shared-handoff).

## Routes for tracked work

Only if the [optional work record](RECORDS.md) is used. It names these routes.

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

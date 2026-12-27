# Route checks, playtest bots and long sessions

Use a small model when the question is whether a route exists. Use a bot in the build when the question is whether the controls, presentation and simulation let a player take it. Use [human sessions](production.md#games-user-research) for comprehension, difficulty and preference.

## Explore a small model

Use one state per **distinct set of future possibilities**. Two visits to one room may differ by key count, opened gates, companion, evidence or committed choice. Merge equivalent histories. Omit cosmetic differences. Restrict unbounded counters only when further values have the same effect. Keep the model and results in the game repository.

Try this synthetic example as `routes.csv`. The player can enter a tunnel before collecting the key. A successful main route masks a loop with no exit.

```csv
source,action,target
hub,take,hub_key
hub,descend,tunnel
tunnel,advance,gate
gate,retreat,tunnel
hub_key,descend,gate_key
gate_key,unlock,exit
```

From the resolved skill directory run `python3 scripts/check_routes.py routes.csv hub exit` with the actual CSV path. Expect exit code 1, traps `tunnel` and `gate`, and the shortest failing path starting with `descend`. Add `tunnel,climb,hub` to represent a return ladder. Expect exit code 0. Play both routes in the actual level to check whether the climb is physically possible and discoverable.

- Supply the start followed by all required terminal outcomes. Each must appear in an edge. A terminal ends the walk. Represent a recoverable death with a retry edge. For mutually exclusive endings run from a start where both should be possible or select goals appropriate to that start.
- [Breadth-first search](https://www.redblobgames.com/pathfinding/a-star/implementation.html) (read 2026-12-24) finds reachable states and a shortest witness by action count. A reverse search from the goals finds every state with some way out. The difference exposes closed loops as well as dead ends. If the start itself is trapped, the witness is empty.
- Code 1 flags an unreachable required goal or a reachable state with no path to any goal. Code 2 means invalid input. Code 0 establishes possible recovery in this model. It cannot establish that every strategy wins, that a random outcome is controllable, that a transition is legal in the build or that the graph includes every action.

For menus, check reachability of each required control separately from escape. Use a synthetic terminal for a probe, retaining traversable intermediate controls. Include hardware loss, modal scope and pending changes if they alter what the player can do.

## Build a bot that can fail usefully

1. Select the least expensive policy for the question. Use recorded input for a regression, a goal-directed policy for progression, or weighted legal actions for exploration. Give the player policy only observable information. Log privileged engine state separately for diagnosis. Label direct state injection as a simulation test.
2. Start from the real entry point with a disposable profile. [Verify the replay setup](testing.md#build-a-reproducible-case). Define ordered milestones with visible evidence and an independent success check. For a tutorial use **open prompt → perform requested action → objective advances → regain control → move beyond the tutorial**. A visible prompt alone does not establish completion.
3. Set per-milestone step and time budgets from successful runs with margin. Record a rolling window of input, observations, position, state changes and timestamps. Detect repeated state/action pairs without progress. Ignore irrelevant changes such as animation frames. Use an external wall-clock timeout if the engine can hang.
4. Force a missing prerequisite. Require a bounded failure at the correct milestone with the trace attached. Restore it and repeat. Keep blocked, timed out, crashed and completed runs distinct. In an exploratory run separate policy failure from a game defect by replaying the shortest observed failure with direct player input.
5. Reduce a failing trace by removing action ranges and replaying from the same initial conditions. Retain the same failure signature. For small Python simulations, [stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) can generate action sequences and reduce failures. Rerun the reduced case through the normal build.

## Stress and interpret

- Run a short sequence first. Then cycle enter, play, interrupt, save, restore, return and re-enter within agreed time and resource limits. Track stable checkpoints after warm-up, including live entities, memory, open sessions, frame times and reward totals. Compare identical phases of successive cycles. Separate a bounded cache from continuing growth by repeating with the same content.
- Record build, device, generator and policy versions, seeds, initial saves and external event stream. Pair alternatives on the same scenarios. Count failures over attempts and show each failure class, including unfinished runs. Report time to completion for successful runs alongside completion rate.
- For timing-sensitive balance, compare strategies with immediate input and with delays observed in play. Label assumed delays as simulations. Report changes in which strategy wins.
- Ten retries of one seed measure repeatability for that seed. For generalization, vary independent seeds or participants. Show paired differences and outliers. When estimating uncertainty, resample independent pairs rather than individual frames. Keep bot coverage separate from claims about player enjoyment.

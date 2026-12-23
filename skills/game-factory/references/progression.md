# Procedural levels, progression and economies

## Generate a playable route

1. Sketch the intended rhythm as a sequence of decisions. Teach a verb in safety, make the player choose when to risk it, combine it with an earlier rule, and allow recovery. Mark places where a player can turn back. Give optional branches a visible reason to explore.
2. Generate dependencies before room decoration. Place a required key in the region reachable before its lock. With consumable keys, one-way drops or switches, test each legal spending order that changes future access. A connected room graph can still strand a player.
3. Run a [state search](playtesting.md#explore-a-small-model) per seed. Include inventory, persistent doors and relevant traversal abilities. Require a path from the start to each intended outcome and check recovery from optional detours. Record generator version, seed, failed invariant and the earliest irreversible action. For retry limits, fallback and promised tasks or rewards, use [Levels, tasks and rewards from parts](design-library/assembled-content.md).
4. Validate the built level with the real movement capsule and camera. Check headroom, slope, jump envelope, landing space, navigation connectivity and visible landmarks. Run the shortest, longest and most backtracking routes after dressing the level. Compare actual travel and exposure times against the encounter budget.
5. Compare layouts by the decisions they demand. Two different meshes can still deliver the same sequence of turns, threats and rewards. Have a new player describe where they intended to go at the first uncertain junction before changing signs.

## Tune progression across sessions

Pick one source of long-term interest to test, such as mastery, discovery, expression or a new strategic option. At the end of the first, middle and late sessions record which fresh decision becomes possible, which earlier skill remains useful and what happens after a loss. For a single problem, such as a dragging middle or unspent currency, take its block from the [design library](design-library/index.md). If every upgrade merely shortens an unchanged task, prototype a sidegrade with a clear cost and compare the next decision.

Build a ledger by event and resource. Separate renewable income, one-time rewards, mandatory spending, optional sinks and exchanges. Carry ending balances and permanent upgrades into the next run. Check both starvation and accumulation.

**Worked comparison.** A repeatable side room pays 12 tokens in 40 seconds. A main route pays 45 in 180 seconds and opens a new ability. Over 360 seconds the side route pays 108 and the main route pays 90 before travel, risk and spending. If an upgrade costs 100, only the farming policy buys it within that window. Test whether the new ability changes future earnings or makes a different route attractive before cutting the side reward.

| Run with equal elapsed budgets | Inspect | Candidate change to isolate |
|---|---|---|
| Progress directly, farm, then mix both | Net resources per minute, unlock times and actual choices on the next run | Shift part of a repeat payout to first completion |
| Fail early, take a costly detour, then recover | Time to a viable action, worst balance and unavoidable debt | Offer a low-yield recovery route |
| Repeat late with upgrades and full inventory | Idle currency, bypassed encounters and repeated profitable exchanges | Add an optional use for surplus or limit a repeatable conversion |

Use matched external events when policies consume different random draws. Compare distributions and failed attempts across seeds. Vary one rate, cost or timing at a time and replay boundary cases in the game. A numerical advantage can be deliberate. Check whether it actually crowds out the intended choice. Ask returning players what they plan to try next, then observe their next action if available.

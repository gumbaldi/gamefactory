# Long trips

**Problem:** Between places the player holds one direction and nothing happens, or marked routes turn the world into a corridor.

**Use when:** Open worlds, overworlds, sea or space travel. Not for one room or arena.

**How:** Fill one row per frequent trip.

| Trip | Time at normal speed | Seen at the start | What pulls aside | Decision on the way |
|---|---|---|---|---|

- Let things of different visibility pull in different directions.
- Let hills or walls hide the next thing until the player is part way.
- After a trip was walked once, consider a faster way.
- For gaps between decisions use [Level design](../design.md#level-design).

**Check in play:** Record testers' positions and draw their paths. Fail if nearly all take one line where you meant a choice, or a frequent trip has no decision.

**Fails when:** So much pulls at once that no goal holds, or a quiet journey is the point.

**Source:** [Nintendo's CEDEC 2017 field design talk, translated notes](https://gist.github.com/idbrii/e39fe96279aa1670319bfa521d907399) (towers joined by events felt guided and linear; things of varying visibility fixed it; hills hide and reveal; path maps), read 2026-12-23. Table: own reasoning, untested.

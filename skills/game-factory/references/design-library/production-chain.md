# Production chains and bottlenecks

**Problem:** Building more of the same answers everything, or something stalls and nobody knows why.

**Use when:** Goods pass through steps: factory, city, colony, strategy economy.

**How:** One row per step at a planned size.

| Step | Needs per minute | One building makes | Buildings | Transport limit | Spare |
|---|---|---|---|---|---|

- The chain delivers what its weakest step or link allows; recalculate after every upgrade.
- Let the bottleneck move, and let the next one want another answer: room, power, distance, workers, a second input.
- End each chain in something the player wants.
- Show a shortage at the starving step, as in [Systems the player can trace](traceable-systems.md).

*Example:* mines give 30 ore a minute and a smelter takes 45: it runs at two thirds, and a second smelter adds nothing.

**Check in play:** Calculate early, middle and late. Fail if one step is always the limit or "copy that building" always solves it.

**Fails when:** Calm building is the point; then keep shortfalls mild.

**Source:** [Factorio Friday Facts 426](https://factorio.com/blog/post/fff-426) (ratios were long left to players; a throughput tooltip came when bonuses made them too hard to work out), read 2026-12-23. The rest: own reasoning, untested.

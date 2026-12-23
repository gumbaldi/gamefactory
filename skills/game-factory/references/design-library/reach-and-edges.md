# Reach, timing and edges

**Problem:** One attack answers everything, or a wall or ledge decides the fight with no way back.

**Use when:** Close combat decided by distance and timing. Not where stats decide hits.

**How:** Fill one row per attack, measured in the build.

| Attack | Reach | Start-up | Recovery after a miss | What beats it | At a wall or ledge |
|---|---|---|---|---|---|

- Long reach should cost: a slower start or a long recovery.
- A miss is punishable only if recovery is at least the other side's time to get in range plus the start-up of its attack.
- Give a cornered fighter a way out that costs or risks something.

**Check in play:** Calculate the punish line for each long attack. Let a bot or tester repeat the strongest one from its best distance: fail if nothing beats it. Fail if from the corner or ledge every option loses.

**Fails when:** Animations and the moments that count as hits differ.

**Source:** [GameDesign.gg, Fighting Game Design](https://gamedesign.gg/articles/fighting-game-design/) (long pokes, punishing a miss, value of pushing toward the wall or off the stage; no date), read 2026-12-23. Table and calculation: own reasoning, untested.

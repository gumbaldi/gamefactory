# Spawn fairness

**Problem:** Players die right after appearing, or a team learns where others appear and waits there.

**Use when:** Respawns in multiplayer, or arrivals next to players. Not for one life from a fixed start.

**How:** Fill one row per spawn point.

| Spawn | Seen from | Fastest enemy arrival | First thing reachable | Ways out |
|---|---|---|---|---|

- At runtime, drop points an enemy sees or can reach before the player can act. Vary the pick among the rest.
- Decide what happens when all are bad: take the least bad one, perhaps with short protection that ends when the player attacks.
- Holding ground steers where others appear. Check that this does not lock in the leader.

**Check in play:** Put bots or testers on the strongest positions and spawn many times. Fail if a spawned player is hit before being able to act, or if one position covers most points.

**Fails when:** The map is too small for the player count.

**Source:** [The Level Design Book, Chill Out](https://book.leveldesignbook.com/studies/mp/chill-out) (holding rooms blocks spawns there and pushes enemies to weaker ones; CC BY-NC-SA 4.0), read 2026-12-23. Table and rules: own reasoning, untested.

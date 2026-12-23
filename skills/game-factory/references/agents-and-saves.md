# Enemy behavior, physics and saved worlds

## Explain a pursuit

Separate sensing, choosing a goal, planning a path, avoiding neighbors and moving the collision body. Log the first layer where intent and result diverge. For a reproducible pursuit record the physics tick, perceived stimulus, last known position and age, chosen action, target, map revision, next waypoint, desired velocity and actual displacement.

| Symptom | Isolate | Decision and check |
|---|---|---|
| Enemy tracks a hidden player | Freeze the last visible observation and move the player silently | Investigate the remembered point, search for a bounded time, then return. Permit new evidence to interrupt. |
| Enemy alternates between chase and cover | Plot both scores with the active state | Prefer a small switching margin or minimum commitment when the scores hover together. Let urgent hazards override it. |
| Enemy oscillates at a door | Freeze the target and count path requests. Compare travel per tick with waypoint tolerance. | Replan on meaningful target movement, invalidated route or sustained lack of progress. Check overshoot and clearance before increasing tolerance. |
| A crowd jams while a single agent passes | Compare one agent, two opposing agents and a group with avoidance disabled in a test scene | Separate global reachability from local avoidance. Try a queue, approach slots or a yielding rule. Check that the last agent eventually moves. |

Use explicit states when the sequence matters, such as telegraph, strike and recovery. Use scores for competing opportunities. Normalize unlike inputs before weighting them, reject impossible actions first and record why the winner changed. To check whether the player can see the commitment and still evade it, use [Readable intention](design-library/readable-intention.md). Verify interruption before and after the authoritative hit tick.

For [Godot NavigationAgent](https://docs.godotengine.org/en/4.5/tutorials/navigation/navigation_using_navigationagents.html), wait for a synchronized map before querying. Set a target on intent changes. During an active path call `get_next_path_position()` once per physics tick and stop advancing after navigation finishes. Distinguish reaching the last accessible waypoint from reaching the actual target. When a room unloads, invalidate stale paths and callbacks. Hold at a safe point or select a reachable alternative. After reload, revalidate the target and request a fresh route. Test the same doorway before, during and after unloading.

## Isolate contact and movement faults

Use a [fixed physics step](https://docs.godotengine.org/en/4.5/tutorials/physics/physics_introduction.html) and vary rendering rate first. Mark input, pre-step velocity, displacement, contact normal, supporting body and resulting velocity. If travel per step approaches the thickness of an obstacle, compare a swept query or supported continuous collision mode with a smaller test step. Confirm the collision mask and actual shape before changing solver settings.

For a moving platform, compare the rider's position relative to the platform while idle, walking and jumping off. Specify how much platform velocity carries into the jump. Check a reversal, a wall beside the platform and a low ceiling. Look for transport applied twice by parenting and movement code. Keep visual smoothing separate from collision state.

## Restore a consistent world

- Save stable IDs, durable facts, resource balances, outstanding decisions and the random state needed for replay. Recreate transient references, navigation paths and presentation after the world is ready. Choose a safe boundary for an action in progress.
- Migrate an isolated copy one version at a time. For example, when splitting a legacy completion flag into completion and reward collection, consult the old grant rule or ledger. If the old record cannot distinguish the cases, surface the ambiguity and preserve the original. Reject unsupported future versions without rewriting them.
- Validate references, ranges and invariants before activation. Use the platform's supported transactional storage or staged replacement with a last-known-good copy. Exercise interrupted writes before and during replacement in disposable storage. Check that a valid prior or new snapshot remains recoverable.
- Stop old subscriptions and timers. Rebuild entities, resolve references, restore state, then resume processing. Use a load generation to reject late callbacks and stable grant IDs for one-time effects. Loading a snapshot twice should produce the same world, with one active listener per event and unchanged reward totals.
- Replay a pursuit saved just before a door closes. Restore with the next room unavailable, then available. Compare the first decision after synchronization, the number of active enemies, the first legal attack, inventory and the next save. A successful parse proves little about these behaviors.

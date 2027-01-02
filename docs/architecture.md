# Continue work across sessions and teams

[Overview](../README.md)

The [Game Director](../skills/game-factory/SKILL.md) owns the playable result, shared files and integration. You can give a new session the goal and the location of the current plan. The Director uses the game files, build and decisions to recover the next step.

## Resume an existing project

> Continue from the current plan. Try the first puzzle from a new save. Keep the approved controls. Stop when the exit opens reliably and report what you tested.

The [handoff](../skills/game-factory/WORKFLOW.md#handoff-and-recovery) lives in the project's existing plan. It identifies the playable build, current task and owner, known faults, decisions waiting for you and next step. For a read-only request you receive the handoff directly.

On return the Director checks local changes and [open work](../skills/game-factory/QUEUE.md#before-choosing-work). A running build shows what works today. Your latest decision sets the goal. If another worker has a result pending, the Director checks it before assigning the work again. To switch computers, use a [verified shared revision](../skills/game-factory/references/documentation.md#verify-a-shared-handoff).

## Give a specialist enough context

For a small fix the Director can do the work alone. For independent tasks it can [assign specialists](../skills/game-factory/references/studio.md#4-assign-specialists) if the agent supports them. Describe the player outcome, constraints and any shared resources. The Director selects the [roles and guides](../skills/game-factory/references/roles.md) and names the relevant sections in each assignment.

For example, shortening a walk can cut off dialogue. The level designer needs the shortest travel time. The audio specialist needs the clip length. The writer knows which words set up a later decision. The Director brings the results together and tries the fast route, an alternative route and a return from a save. [More examples](../skills/game-factory/references/examples.md)

For a [standing team](../skills/game-factory/references/studio.md#standing-teams), give the Director the available workers, their responsibilities and the number of shared test slots. It can start a fresh session per package and keep responsibility for the same area with the same worker.

## Interpret the result

- **An independent review** starts with what a player sees or hears. The checker then gets the plan and compares the result with it. [When and how to get a second opinion](../skills/game-factory/references/independent-check.md#order)
- **A completed package** describes the change, how to try it, what passed and what remains rough or untested. If the walk changes again, the Director retests any scenes that depend on its timing. [Acceptance in play](../skills/game-factory/references/acceptance.md)
- **A local record** can compare submitted steps, reviewer IDs and settings. The Director checks the result in play. A launcher can enforce a [settings check](../skills/game-factory/RECORDS.md#worker-settings) if the project uses one. [Optional records and checks](../skills/game-factory/RECORDS.md)

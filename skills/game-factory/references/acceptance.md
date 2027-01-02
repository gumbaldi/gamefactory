# Integrate and decide

The Director decides whether something is good enough, by playing it.

## Judge the scene

Play at normal speed from an ordinary start, with sound, before reading reports. Then ask:

- Do I know what I want here and what I can do? Does something happen because of what I did?
- What would I trust the first cue to mean? Act on it at once. Does the game [honor that expectation](ui-design.md#design-hud-and-menus) even halfway through a change?
- Does it feel right and look like one place? Turn around, go close, wait a moment.
- What would annoy me? What would I show a friend?
- At a payoff: what could a player know by now who skipped everything optional?

Fix the cause of what bothers you if it is a fault. Leave taste to the user's [play session](player-feedback.md). Do not excuse a missing cue or a broken action with “provisional”.

## Close a package

- The player can do or notice what was promised, reached from the normal start or the nearest checkpoint.
- The tests for the change pass. For a logic fix there is a test that failed before, where that can be automated.
- What must keep working still works, especially saves and the way into the next place.
- Open points are [noted with their effect](../QUEUE.md#decide-what-blocks-acceptance).

Then [save it](documentation.md#save-a-recovery-point), stop looking for more and [start the next package](../WORKFLOW.md#keep-working). [Finish a review](../QUEUE.md#finish-the-review) the same way.

## Integrate and report

Integrate one return at a time. Compare its base with the current version, run the tests it affects, start the game and try the new action and its neighbor. For a [rough preview](player-feedback.md#rough-or-final) use the play session checks. Run the full suite before sharing a finished version or saving it as good. For new content look at the [heaviest scene](budgets.md#carry-the-budget-into-the-work). A server release needs the [operations review](operations.md#review-before-release).

Tell the user in a few sentences what is new in play, how to try it, what is rough and what was not tested. Update instructions that have become wrong.

## Plan the coverage

When a reference or requirement applies across a set, translate it into observable criteria on the [quality page](quality-page.md). Name every affected category before dividing the work. For a game-wide visual standard include cast, equipment, scenery, props, effects, illustrations and interface wherever present. Derive comparable craftsmanship and readability for each from the example, preserving its own design. A change of standard reopens affected earlier approvals. Reconcile conflicting exceptions in the old plan.

- Enumerate the set from current game sources and runtime uses. Include background and inherited pieces, variants, procedural alternatives and fallbacks. Decide for each group whether it stays, is repaired or is replaced. Retention needs evidence against the current standard. Give temporary pieces a replacement task and deadline. Space or cost constraints call for a solution or explicit scope decision.
- Track each required property separately. If all characters need new models **and** textures, check both changes for each character and variant, then movement and integration. A common shader or a good prototype cannot close the set. Reuse shared work only where the actual binding and result match.
- Compare that list with the packages before production. Resolve missing owners, optional work that is required and unsupported exclusions. For a plan alone return the assignments and open checks. Try one piece of a series in the game before making the rest.

## Verify playable coverage

For a **release or a complete review**, not for every build. A [rough build](player-feedback.md#rough-or-final) needs only the checks named there.

1. List what should be reachable, from the current game data: places, characters, items, lines, sounds, endings, also inherited pieces.
2. Walk the finished build from its normal entry through the alternatives, failure, retry and a reload. Compare both ways: what is missing, what is there unexpectedly?
3. Look at each kind of thing in use, with the table below. One walk can cover many of them.
4. After a change repeat only what it can have affected.

Say what was not reached. Generated worlds are sampled by rules, limits and seeds and are never called complete. For large sets a [script can compare the lists](../RECORDS.md#playable-coverage).

### Inspect each use

What to look for in a release, by kind of thing. Knowledge for the walk through the game, not a list to fill in.

| Subject | Evidence to collect after the free response |
|---|---|
| Objects and scenery | Approach from ordinary and closest reachable views. Check scale, joints, supports, surfaces, contact, shadows, clipping, collision and purpose. Follow moving parts through use, damage and removal where applicable. |
| Text in the world or interface | Read **each line** against its surface at player scale. Check edges, spacing, contrast, angle, occlusion and time to read during approach and use. Compare meaning, names, prices, units and instructions with nearby text, story and actual rules. A fitting line can still be wrong. |
| Equipment and actions | Exercise **every** selectable item and mode at normal speed. Follow equip, grip, aim, use, hit and miss, depletion, reload, interruption, recovery and switch where applicable. Inspect hand anatomy, wrist and arm motion, support, scale, contact and HUD clearance. Can the player identify the object, its purpose and the effect? Match visible and audible feedback to the actual target, timing and resource change. Stills and screen coverage cannot establish this. |
| Sound and voices | Trace each cue and speaker to the approved source across recorded, generated, cached and fallback paths. Compare old and new lines in sequence. Check warm playback and a clean restart after a change. [Listen in the actual mix](independent-check.md#order) for identity, timing and clarity. A file match alone leaves listening open. |

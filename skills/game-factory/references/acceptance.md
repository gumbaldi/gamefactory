# Integrate and decide

The Director decides whether something is good enough, by playing it.

## Judge the scene

Play at normal speed from an ordinary start, with sound, before reading reports. Then ask:

- Do I know what I want here and what I can do? Does something happen because of what I did?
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

Integrate one return at a time. Compare its base with the current version, run the tests it affects, start the game and try the new action and its neighbor. Run the full suite before a version goes to the user or is saved as good. For new content look at the [heaviest scene](budgets.md#carry-the-budget-into-the-work). A server release needs the [operations review](operations.md#review-before-release).

Tell the user in a few sentences what is new in play, how to try it, what is rough and what was not tested. Update instructions that have become wrong.

## Plan the coverage

When a reference or requirement applies across a set, translate it into observable criteria on the [quality page](quality-page.md). Name every affected category before dividing the work. For a game-wide visual standard include cast, equipment, scenery, props, effects, illustrations and interface wherever present. Derive comparable craftsmanship and readability for each from the example, preserving its own design. A change of standard reopens affected earlier approvals. Reconcile conflicting exceptions in the old plan.

- Enumerate the set from current game sources and runtime uses. Include background and inherited pieces, variants, procedural alternatives and fallbacks. For each, record the owner, required work, test and decision to retain, repair or replace. Retention needs evidence against the current standard. Give temporary pieces a replacement task and deadline. Space or cost constraints call for a solution or explicit scope decision.
- Track each required property separately. If all characters need new models **and** textures, check both changes for each character and variant, then movement and integration. A common shader or a good prototype cannot close the set. Reuse shared work only where the actual binding and result match.
- Compare that list with the packages before production. Resolve missing owners, optional work that is required and unsupported exclusions. For a plan alone return the assignments and open checks. Follow [sample approval](independent-check.md#how-closely-three-efforts) before producing a series.

## Verify playable coverage

For a **release or a complete review**, not for every build. A [rough build](player-feedback.md#rough-or-final) needs only the checks named there.

1. **Find what should be there.** Start from the agreed scope, previous list, active data, code and export. Trace builders, merged meshes, instance batches and atlases down to identifiable parts. Include interiors, small decoration, text lines, sounds and triggered behavior. Give each element a stable source ID and each use a location, variant, route, mode and state as applicable. Define the checks and method each needs before looking at verdicts. For actions specify separate technical, outcome and perception checks.
2. **Find what is there.** Independently walk the running build from normal entry through alternate paths, selections, triggers, transitions, failure and recovery. Confirm test fixtures permit real actions and have not hidden content or frozen reactions. Compare actual instances and events with the expected uses in both directions. Check later spawns and hidden states beyond the starting frame. Check each promised target, including baked exports. Investigate missing, extra or substituted parts even when counts agree. Verify removals. For unbounded variation identify generators, rules, boundary cases and seeds tested. Keep unobserved cases explicit and never claim exhaustive coverage from a sample.
3. **Assign and inspect.** Give reviewers neutral access to the actual material. After [free observation](independent-check.md#order), give them the exact uses and criteria. Require an observation for each check, including “no finding”, with ID, build, reviewer, method, evidence location and verdict. Flag unlisted discoveries. One recording can cover several named uses. Shared asset evidence never clears placement or action. Inspect the combined scene too. The Director checks it directly in play and remains responsible for the comparison even if others prepare it.
4. **Compare before sharing.** Match expected uses, actual uses, assignments and returned evidence by ID and check. Open the evidence and verify that it shows the claimed result at the right moment. Investigate conflicts in play. For each missing, stale, unassigned, failed or unjudgeable check, record the gap, responsible owner and next step. Repeat affected checks and this comparison after changes. Use [the optional comparison script](../RECORDS.md#playable-coverage) or an equivalent check for large sets.

If something stays open, name it in the handover, or limit the build to what was checked. Generated worlds are never called complete.

After a change, trace the inputs of each affected property through shared resources and consumers. A new build identifier triggers comparison. Reuse an earlier result only with evidence that the relevant inputs, use, method and criterion still match. Link the original result and the comparison in the current record. Never just replace the build label. Repeat changed or uncertain checks. Widen the retest where dependencies are unknown.

For example, after a menu edit compare the exported geometry of a prop with the measured version. Identical geometry can preserve its dimension check. A shared font change needs fresh checks on signs that use it. Still verify the current runtime inventory, placements and combined scene. Lighting or camera changes can affect readability even when the mesh is identical.

### Inspect each use

| Subject | Evidence to collect after the free response |
|---|---|
| Objects and scenery | Approach from ordinary and closest reachable views. Check scale, joints, supports, surfaces, contact, shadows, clipping, collision and purpose. Follow moving parts through use, damage and removal where applicable. |
| Text in the world or interface | Read **each line** against its surface at player scale. Check edges, spacing, contrast, angle, occlusion and time to read during approach and use. Compare meaning, names, prices, units and instructions with nearby text, story and actual rules. A fitting line can still be wrong. |
| Equipment and actions | Exercise **every** selectable item and mode at normal speed. Follow equip, grip, aim, use, hit and miss, depletion, reload, interruption, recovery and switch where applicable. Inspect hand anatomy, wrist and arm motion, support, scale, contact and HUD clearance. Can the player identify the object, its purpose and the effect? Match visible and audible feedback to the actual target, timing and resource change. Stills and screen coverage cannot establish this. |
| Sound and voices | Trace each cue and speaker to the approved source across recorded, generated, cached and fallback paths. Compare old and new lines in sequence. Check warm playback and a clean restart after a change. [Listen in the actual mix](independent-check.md#order) for identity, timing and clarity. A file match alone leaves listening open. |

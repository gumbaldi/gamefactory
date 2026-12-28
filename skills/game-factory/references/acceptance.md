# Integrate and decide

The Game Director owns the decision, including omissions from a worker's assignment. For a focused repair, test the affected uses and a neighbor. For a standalone asset test the export and document the integration limit. If handing over a playable build, also verify its coverage below.

Check the [findings for the affected scopes](../QUEUE.md#before-leaving-or-accepting) and [the actual player outcome](testing.md#verify-an-action). Include issues inherited from earlier reviews even if the package is marked complete.

## Plan the coverage

When a reference or requirement applies across a set, translate it into observable criteria on the [quality page](quality-page.md). Name every affected category before dividing the work. For a game-wide visual standard include cast, equipment, scenery, props, effects, illustrations and interface wherever present. Derive comparable craftsmanship and readability for each from the example, preserving its own design. A change of standard reopens affected earlier approvals. Reconcile conflicting exceptions in the old plan.

- Enumerate the set from current game sources and runtime uses. Include background and inherited pieces, variants, procedural alternatives and fallbacks. For each, record the owner, required work, test and decision to retain, repair or replace. Retention needs evidence against the current standard. Give temporary pieces a replacement task and deadline. Space or cost constraints call for a solution or explicit scope decision.
- Track each required property separately. If all characters need new models **and** textures, check both changes for each character and variant, then movement and integration. A common shader or a good prototype cannot close the set. Reuse shared work only where the actual binding and result match.
- Compare that list with the packages before production. Resolve missing owners, optional work that is required and unsupported exclusions. For a plan alone return the assignments and open checks. Follow [sample approval](independent-check.md#how-closely-three-efforts) before producing a series.

## Verify playable coverage

A [rough build for the player's next session](player-feedback.md#rough-or-final) needs only the checks named there and a plain note that the rest is unchecked. Before **every other playable handoff**, including samples, and for a complete review, use the existing project tracker or return the comparison directly. Bind observations to the actual artifact (for example by export digest), settings, source revision and local changes. A shared branch name cannot link an earlier capture to a later build. Keep two boundaries clear. The roadmap covers the whole agreed goal. A playable preview covers everything accessible in that preview, including its enabled test shortcuts.

1. **Find what should be there.** Start from the agreed scope, previous list, active data, code and export. Trace builders, merged meshes, instance batches and atlases down to identifiable parts. Include interiors, small decoration, text lines, sounds and triggered behavior. Give each element a stable source ID and each use a location, variant, route, mode and state as applicable. Define the checks and method each needs before looking at verdicts. For actions specify separate technical, outcome and perception checks.
2. **Find what is there.** Independently walk the running build from normal entry through alternate paths, selections, triggers, transitions, failure and recovery. Confirm test fixtures permit real actions and have not hidden content or frozen reactions. Compare actual instances and events with the expected uses in both directions. Check later spawns and hidden states beyond the starting frame. Check each promised target, including baked exports. Investigate missing, extra or substituted parts even when counts agree. Verify removals. For unbounded variation identify generators, rules, boundary cases and seeds tested. Keep unobserved cases explicit and never claim exhaustive coverage from a sample.
3. **Assign and inspect.** Give reviewers neutral access to the actual material. After [free observation](independent-check.md#order), give them the exact uses and criteria. Require an observation for each check, including “no finding”, with ID, build, reviewer, method, evidence location and verdict. Flag unlisted discoveries. One recording can cover several named uses. Shared asset evidence never clears placement or action. Inspect the combined scene too. The Director checks it directly in play and remains responsible for the comparison even if others prepare it.
4. **Compare before sharing.** Match expected uses, actual uses, assignments and returned evidence by ID and check. Open the evidence and verify that it shows the claimed result at the right moment. Investigate conflicts in play. For each missing, stale, unassigned, failed or unjudgeable check, record the gap, responsible owner and next step. Repeat affected checks and this comparison after changes. Use [the optional comparison script](../RECORDS.md#playable-coverage) or an equivalent check for large sets.

Hold a build with unresolved coverage or blockers. Continue repairs and checks within scope. If a smaller preview is permitted, physically limit it to checked content and verify the new boundary, or offer a checked standalone excerpt. Identify agreed provisional properties beside the question. An agreed preview placeholder still needs inspection for its actual use and cannot pass final acceptance. For read-only or blocked work return the gaps without claiming readiness.

After a change, trace the inputs of each affected property through shared resources and consumers. A new build identifier triggers comparison. Reuse an earlier result only with evidence that the relevant inputs, use, method and criterion still match. Link the original result and the comparison in the current record. Never just replace the build label. Repeat changed or uncertain checks. Widen the retest where dependencies are unknown.

For example, after a menu edit compare the exported geometry of a prop with the measured version. Identical geometry can preserve its dimension check. A shared font change needs fresh checks on signs that use it. Still verify the current runtime inventory, placements and combined scene. Lighting or camera changes can affect readability even when the mesh is identical.

### Inspect each use

| Subject | Evidence to collect after the free response |
|---|---|
| Objects and scenery | Approach from ordinary and closest reachable views. Check scale, joints, supports, surfaces, contact, shadows, clipping, collision and purpose. Follow moving parts through use, damage and removal where applicable. |
| Text in the world or interface | Read **each line** against its surface at player scale. Check edges, spacing, contrast, angle, occlusion and time to read during approach and use. Compare meaning, names, prices, units and instructions with nearby text, story and actual rules. A fitting line can still be wrong. |
| Equipment and actions | Exercise **every** selectable item and mode at normal speed. Follow equip, grip, aim, use, hit and miss, depletion, reload, interruption, recovery and switch where applicable. Inspect hand anatomy, wrist and arm motion, support, scale, contact and HUD clearance. Can the player identify the object, its purpose and the effect? Match visible and audible feedback to the actual target, timing and resource change. Stills and screen coverage cannot establish this. |
| Sound and voices | Trace each cue and speaker to the approved source across recorded, generated, cached and fallback paths. Compare old and new lines in sequence. Check warm playback and a clean restart after a change. [Listen in the actual mix](independent-check.md#order) for identity, timing and clarity. A file match alone leaves listening open. |

## Judge the scene

The Director uses the existing playthrough or standalone export. Start with the experience before consulting scores or explanations. Keep the independent observer's first response blind.

- Play at normal speed with the [controls and cues available to the player](testing.md#verify-an-action). Follow the action through its consequence. In a sequence of images, watch the actual reveals with text and sound where available. Would the order, movement and motives still make sense to someone without the script?
- At a payoff, replay from the earlier setup. What could a player know at each point, even when skipping optional material? Test the fastest supported approach when timing matters.
- Compare the player's view with the approved sample at matching scale. Look beyond the focal point. Can you tell what this place is used for, who belongs here and what they are doing? Turn away, approach and linger. Check contact, repeated behavior, lighting and how detail holds up in motion. Protect deliberate simplicity and stillness.
- Make a decision from what you observed. Describe the specific moment that works or breaks the intended effect and why. If a weakness appears across pieces, correct the shared cause before producing more. Recheck the affected moment and a neighbor. Keep evidence in the existing review.

Show only choices that meet the agreed bar for the question. A later art pass can own an explicitly provisional finish. It cannot excuse broken interaction, a misleading reveal or a missing cue today. If scope prevents repair, hold the affected result and explain the decision needed. Preserve required human playtests and approvals.

## Close a package

For improvements replay the same situation on the baseline and candidate. Show the player benefit and check what already worked. If the change adds no demonstrated benefit or causes a regression, withhold acceptance. Revise within the agreed limits or discard only your own isolated candidate. Preserve other work. Keep inconclusive results open.

On the [continuous route](../WORKFLOW.md#work-in-packages), compare what the player can perceive and do with the [intent behind the design](design-checks.md#look-for-blind-spots). Verify each new connection from the normal entry through the first decision on the other side or the ending. Check that the right state survives, including inventory, objectives and companions where relevant. An isolated start proves only local behavior. If the next section is unbuilt and the transition is outside scope, verify the agreed endpoint and leave that connection open.

Compare the **original request and latest decisions** with the actual change and evidence. Check each constraint, exception, protected behavior, required test and independent review, including items a worker omitted. Inspect the result for each ID in a bundle. Resolve omissions within scope or keep the affected work open. [Account for residuals](../QUEUE.md#when-attention-shifts). [Finish the review](../QUEUE.md#finish-the-review) with every blocker resolved and remaining follow-ups disclosed.

For each reliably testable logic fix, locate the regression test in the change or existing suite. Verify that it detects the original failure and passes on the repaired version. If automation is unsuitable, give the reason and repeatable manual check. Missing access leaves the check open. Complete integration below, then [save the verified package](documentation.md#save-a-recovery-point). A saved revision alone clears no review or playable handoff.

For a multi-task request, report a verified package as progress and [start the next eligible step](../SKILL.md#continue-across-packages) in the same session.

## Integrate and report

Before changing shared inputs, identify affected runners and pending workers. Compare the tested revision and relevant local file contents at start, finish and integration. On drift notify owners and repeat affected checks from a stable input. Include standalone consumers of shared fixtures. Exercise both normal initialization and any supported direct load. Keep unrelated evidence.

Compare each contribution with its approved input and identify the revision tested. For integrated work start with a clean import and the normal entry point. Exercise the player action, a likely failure and an affected neighbor. Verify the protected property from the package. For new content compare the [heaviest scene and first appearance](budgets.md#carry-the-budget-into-the-work). Arrange independent verification for sensitive changes when possible. A server release needs the [operations review](operations.md#review-before-release).

Use the [independent check](independent-check.md) on the tested version, including the [whole stage](independent-check.md#the-look-at-the-whole-stage). A prior asset check leaves the integrated interaction open. Return severe faults and missed quality entries for correction and retest. Escalate after two failed repairs of the same fault. Preserve open findings and unjudged properties beside the piece in the [handover](independent-check.md#report-and-handover-note). Small corrections can be self-checked and labeled.

At milestones and owner changes leave a [resumable handoff](../WORKFLOW.md#handoff-and-recovery). Record unresolved decisions even if the batch finished.

For changes affecting supported behavior or workflows, update the relevant player instructions and reproducible technical notes within the authorized scope. Check the links and label unrun examples. For read-only tasks return the notes directly. Report the effect in play, team contributions, decisions, tests, limitations, and next acceptance check. Distinguish concept, produced asset, integration, and confirmation in the target build. Publish or engage external contributors only when authorized.

For pictures, models, sound, speech and tests see [Free tools](free-tools.md). Keep project artifacts with the game.

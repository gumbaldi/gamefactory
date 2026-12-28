# Automated playtests and specialist acceptance

Choose the smallest test layer that can observe the claim, then verify the affected player action in its actual environment. Follow project rules about builds, profiles, checkouts, ports and service usage. Keep historical benchmarks separate from new results.

## Verify an action

Test the important player action through three separate questions. Record one short observation or gap per question on the same case. An unanswered question stays open. For comparisons [preserve the setup and inputs](#build-a-reproducible-case).

| Question | Test |
|---|---|
| Did the system run? | Trace input, eligibility, timing, event and resource change. |
| Did the player achieve the goal? | Check the actual target state, time, cost and next available action in the real encounter. Contrast a controlled success with a near miss, a moving or competing target and a boundary where applicable. |
| Could the player tell in time? | Preserve the free observation before showing traces. Compare what the player or independent observer perceived and did next with the actual outcome. Verify cues under ordinary movement, competing sound and interface load. Distinguish observer evidence from human playtests. |

For a limited reach action, check just inside, at and beyond the limit. Separate activation, falling short, contact without effect, effective contact and completion. Check feedback against the authoritative result. A visible effect may overlap a distant target in the camera without reaching it. A fast success on a stationary fixture cannot settle a real moving encounter.

If a metric passes, construct one plausible bad result that would also pass it. Look at what the test does for the player. A script that waits for readiness, scans for a valid angle or calls a conversation directly can verify the outcome while hiding an unresponsive control. Use the visible cue and normal controls. Send real input to the finished build: press, hold, **let go**, then the opposite direction. A test that sets the game's own variables passes even if a key never releases and the game cannot be steered. Try the action when it first looks possible and from a plausible imperfect approach. Check contact, feedback and recovery if early, obstructed or interrupted. Preserve intentional uncertainty. Keep the claim narrow until the player-facing check passes.

## Build a reproducible case

For route coverage, unattended play and repeated sessions, choose a [model or bot](playtesting.md) and check a known failure before scaling up. Reserve [mutation testing](#mutation-testing) for test audits.

Write the starting scene, mode, fixture or seed, inputs, time basis, expected state, player-visible outcome and negative case. Use disposable profiles. For a known defect, show that the test detects the old failure or an isolated counterexample. Keep the approved baseline unchanged during diagnosis. Never change a timeout or golden image merely to obtain a pass.

For repeated runs save the working invocation, effective settings, runtime and build, loaded content set and timed inputs with the evidence. Before a long replay compare an early state such as the active scene and ammunition after the first shot. On mismatch, preserve the first difference and verify setup before attributing a defect. If the setup matches, investigate the divergence itself. Keep an invalid comparison out of acceptance.

| Layer | What to exercise | What it can establish |
|---|---|---|
| Pure simulation | Replay input edges, fixed steps, collisions and resource consumption | Rule invariants and repeatability on the tested runtime |
| Protocol and room | Round-trip a fixture, reconnect, repeat an action, reject conflicting requests | State agreement, ownership and recovery |
| Engine integration | Load through the real importer, start, switch scenes, reload and quit | Resource and lifecycle behavior on that build |
| Presented game | Navigate from the normal entry and trigger the action through player controls | Actual rendered states and behavior of covered inputs |
| Human session | Give a neutral task and observe a fresh participant before prompting | Evidence about comprehension, enjoyment or perceived fairness for that sample |

## Godot

- Use the repository runner. Confirm the engine version and whether project import is needed in a disposable copy. The [command line](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) supports a headless script with arguments after the separator. Example with project-provided placeholders, `godot --headless --path GAME_ROOT -s TEST_RUNNER -- CASE_FILTER`.
- Check exit status, discovered cases, failures, skipped cases and engine errors. A zero exit with no selected tests is inconclusive. Record the tick of the first divergent state in a deterministic replay. After focused tests run the relevant broader suite on the [integrated package](../WORKFLOW.md#work-in-packages).
- For visual acceptance, use the actual renderer, camera and exported target. Capture a quiet view, movement and the busiest relevant state. Compare an ordinary start with any direct scene launch. Headless checks cannot certify lighting, visual stutter or audible mix.

## TypeScript, Node and browsers

- Use the pinned runtime and project loader for typechecking and the [Node test runner](https://nodejs.org/download/release/latest-v24.x/docs/api/test.html). Verify fixture selection, actual case count and cleanup of open timers and servers. Use an explicit simulation clock for deterministic logic and actual time for performance.
- Use [Playwright browser contexts](https://playwright.dev/docs/browser-contexts) for separate client identities. Follow the real lobby and readiness path. Record which participant creates the room and which hosts simulation. Wait for state transitions with [retrying assertions](https://playwright.dev/docs/test-assertions), then check both outcomes. A fixed sleep hides races. Bound waits and collect the last observed state on failure.
- For a canvas UI, assert meaningful state and inspect the presented canvas. Check input focus, pixel ratio and actual renderer backend. Metadata can claim an action is available even when it is occluded. Capture console errors, a screenshot and a scoped local trace on failure. See [tool practice](tools.md#testing-and-analysis).
- Close only the resources started for this test. Test a second visit to expose persistent state. For multiplayer run the [fault matrix](network.md) within scope. For performance use the [measurement guide](performance.md) separately from heavily instrumented runs.

## Mutation testing

Only for an authorized audit of test effectiveness. Start with a passing baseline. Predict the player-visible failure, then seed one plausible rule error per disposable copy, such as paying twice on reload. Keep the working game, saves and tests untouched. Never ship seeded faults.

Confirm each fault changes behavior. Run the unchanged tests under matching conditions. Count detection only for the expected reason. Separate missed faults from equivalent changes, unrelated failures and unverified cases. For a miss, show the smallest regression check that fails on the faulty copy and passes on the original. Limit conclusions to the faults tried.

## Evidence required before claiming specialist proficiency

Use existing project tasks or small isolated exercises. Scope the conclusion to the observed tool, task and environment. Record a failure as well as a success when available. Do not assign a skill level based on reading a manual.

| Specialty | Minimum useful demonstration |
|---|---|
| Engine | One input replay at two rendering rates plus a transition proving one authoritative outcome |
| Network | Two independent clients, an acknowledged action and a recovery case under controlled delay |
| Performance | A reproducible bottleneck, matched before/after samples and preserved behavior and quality |
| Art | A rigged or mechanical asset with close and distant views, a motion test, reimport and target scene |
| Audio | A short directed sequence with an interruption and an in-game listening check |
| Game Design | Compare two strategies with matched resources and playtime. Replay an unintended advantage or a difficult recovery in the game. |
| Level Design | Walk the shortest and the longest route at a walk and at a sprint. Compare measured times with the lines, threats and decisions on them. Without places to walk through, play the course and note when each new choice appears. |
| Story | Play an early and a late reveal through a shared scene. Skip and restore at the decision. Verify the later consequence of each choice exactly once. |
| UI/UX | Complete a task with one input device, interrupt it and recover focus. Check the hardest supported locale and repeat a timed cue with one channel removed. |
| Testing and Analysis | Demonstrate a known failure and a passing control, preserve the shortest reproducible trace and state what the test cannot establish. |

Store actual results with the project. State which cases were planned, executed, blocked or left for human acceptance. For review-only tasks deliver evidence in the response.

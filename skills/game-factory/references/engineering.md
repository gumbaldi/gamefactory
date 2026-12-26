# Programming

Use the project's language, engine, test framework, and platform. Each agent delivers changes to editable source, a reproducible check, and details of affected interfaces. For a shared data format, first agree on one small valid example and one invalid example.

## Keep code maintainable

Before the shared test run for a substantial feature or recurring fault, the programmer reviews the changed paths. At a milestone, check interactions across changed systems since the last review. Combine overlapping checks. Use the existing owner and budget.

Trace one real action. Look for duplicated rules, obsolete branches, needless wrappers and dependencies the engine or standard library can replace. Verify consumers including scene bindings, signals, configuration and older saves before removing code. Prefer a clearer change with fewer places to maintain a rule. Stop if there is no concrete benefit.

Within an implementation assignment, bundle small behavior-preserving cleanups with the work. Compare the same action and a protected neighbor before and after. Preserve timing, compatibility, safeguards and test coverage. Keep all required reviews. Propose risky or wider changes separately with location, benefit and test. In a review-only assignment, report findings only.

## Core systems and simulation

Define state ownership, time base, event ordering, and sources of randomness. Use a debugger, unit tests, and input replays. Deliver the smallest stable simulation step with explicit inputs and outputs. Compare identical inputs at different rendering rates and check pause, resume, and scene transitions.

## Gameplay programming

Translate action rules into inputs, state transitions, and events for visuals and sound. Use the engine debugger and scene tests. Deliver a playable action with a reason when the game rejects it. Test holding, releasing, simultaneous actions, and cancellation without duplicate costs or feedback.

## Physics and movement

Align collision shapes, layers, time step, acceleration, and contact response with movement metrics. Use collision overlays and a small test scene. Deliver reproducible movement cases. Check edges, tight passages, fast-moving bodies, moving platforms, and low frame rates.

## Game AI and navigation

Separate perception, decision-making, and movement. Design states or scoring functions using only the knowledge available to the character. Use navigation overlays, decision logs, and fixed seeds. Deliver behavior that can be explained, including a fallback. Check loss of sight, blocked targets, crowd congestion, and unfair knowledge of hidden players. For more on structure and code there are the [outside guides](tools.md#outside-guides) `game-ai` and `ai-behavior-trees-utility-ai`; what makes the behavior good to play in the [design library](design-library/index.md#characters-the-game-controls).

## Graphics programming

Inspect shaders, data layout, draw calls, memory, and variants with the engine profiler or a frame debugger such as RenderDoc where the graphics API permits. Deliver an isolated change with a comparison image and CPU and GPU timings. Test cold start, a populated scene, transparency, and target hardware. Preserve supported rendering paths.

## UI and input programming

Bind actions, focus, and dynamic prompts to the same configuration. Use engine tests or Playwright for browser interfaces. Deliver persistent bindings with conflict handling. Check remapping in menus, gameplay, and help, cancellation during input capture, and restart. Inspect what is visible on screen as well as test metadata.

## Network programming

Define authority for each action, ordering, version compatibility, and reconciliation of predicted and confirmed state on screen. Use local clients, timestamps, and controlled delay in the test environment. Deliver an event diagram with sample messages. Test delayed, duplicate, and missing messages, rejoining, and both participants' perspectives.

## Servers and sessions

Model the room lifecycle, membership, ownership transfer, and atomic state updates. Use integration tests, local load simulation, and metrics. Specify responses for success, conflicts, and timeouts. Test simultaneous claims, disconnection during an action, room changes, and resource cleanup after the match.

## Saves and persistence

Define the schema, version, migration path, and behavior when a write is interrupted. Use isolated test profiles and copies of older formats. Deliver save and load paths with understandable error handling. Check round trips, obsolete and corrupt data, and resuming without duplicate rewards. Leave personal saves untouched.

## Tools and build engineering

Automate validation, import, packaging, and repeatable test launches with the project's CLI and existing CI. Deliver a scriptable command, documented inputs, and clear diagnostics. Check clean and incremental builds, an invalid asset path, and startup of the exported package without the editor.

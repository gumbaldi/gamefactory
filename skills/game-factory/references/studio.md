# Studio assignments

## 1. Identify the playable moment

A new project, a large rework or a large addition starts with [From vision to roadmap](concept.md): tell the situation apart, then agree on vision, checked concept and roadmap. A small task does not. At each milestone and before expensive series production, let the user try the game in a short [course check](concept.md#course-check-with-the-user).

Use the game's [current sources and settings](documentation.md#use-one-set-of-facts) and normal project process. Verify branch, runtime, mode and tests against the intended game. Clarify ambiguous targets. Keep durable references usable from a fresh clone. Missing profiles need not block work.

Name the player, intended experience, action and scene. Set scope, quality to preserve, device, budget and an observable success criterion. Set [performance budgets](budgets.md) before committing to a style. Test the riskiest design assumption with the cheapest playable experiment that can resolve it.

## 2. Choose the team

As Game Director, own priorities and integration. [Choose a team](#coordinate) before assigning work. Use [production and testing](production.md) for milestones and releases. Choose disciplines by player impact. Consult relevant [role entries](roles.md) and leave detailed craft reading to the worker unless a decision depends on it.

| Specialist role | When does a separate agent help? |
|---|---|
| [Game Design](roles.md#game-design) | A rule, weapon, economy or difficulty needs a testable alternative. |
| [Level Design](roles.md#level-design) | A unit of play is planned, built or changed: a place, scene, region, round, chapter, era or puzzle, with its layout, placement, triggers, pacing and order of choices. Also when the work is done in data files or scripts. |
| [Story](roles.md#story) | Characters, story paths or scenes need a dedicated draft. |
| [Art](roles.md#art) | A visual concept, asset or technical import can be evaluated independently. |
| [UI/UX](roles.md#uiux) | An interaction needs to work from the first cue through the final action. |
| [Audio](roles.md#audio) | A sequence of sounds, score, voice sample or mix has a specific listening goal. |
| [Programming](roles.md#programming) | A technical change has a clear interface and can be tested in isolation. |
| [IT operations](roles.md#it-operations) | The game offers something over a network: at the concept and before each release. A small project does it as a step, not as an extra agent. |
| [Testing and Analysis](roles.md#testing-and-analysis) | An independent check, measurement or player study could change the acceptance decision. |

For a unit of play include Level Design for placement, pacing and triggers even in scripts. Programming owns implementation, interfaces and saves. Use [role boundaries](roles.md#role-boundaries) for mixed work. Give each decision one owner. A fixed input needs a reference and check, not another worker.

[Bundle related edits and tests](../WORKFLOW.md#work-in-packages) with one owner. Split only for independently verifiable work or a needed second opinion. A worker can cover several roles. Several workers can cover one role with separate outputs. Skip delegation for minor corrections and role lists. Justify costly duplication. See [staffing examples](examples.md).

## 3. Prepare the specialists and their collaboration

- Before the first launch use [team guidance](team.md) to check capabilities, budget and communication. For each assignment choose [model and effort](team.md#choose-model-and-effort) by decision complexity. Observe slot limits. Give interdependent workers the shared interface, contacts and [communication rules](team.md#rules-for-everyone).
- Plan separate brief and result checkers for new content. Flag untested capabilities and outstanding human tests or approvals.
- Use project methods first. Select [tools by role](tools.md) only as needed. For 3D work choose the [reference path](reference-art.md#choose-the-path) and use the [Blender workshop](blender.md) where applicable. Supply the [chosen storage location](documentation.md#manage-temporary-files) for all temporary files and [measure one sample](production.md#long-computations) before slow series work.
- Point visual specialists to [visual design](visual.md) and targeted fixes to [improvement](improve.md). For independent criticism use game-critic. Resolve paths from available installations or adjacent skills. If optional help is missing, use the relevant role guidance and name the gap. A skill grants no extra permissions.

### Select a technical guide by risk

Use the relevant row when the [role guide](roles.md) needs a more specific method. Outside guides are optional. Check [availability and consent](tools.md#outside-guides) before offering or installing one.

| Need | Read |
|---|---|
| New game, prototype, takeover, port, rework or release: vision, concept checklist, risks, roadmap | [From vision to roadmap](concept.md) |
| Mix, buses, ducking, loudness, adaptive music | [Godot for the mix](tools.md#godot-for-the-mix) and [Audio production](audio-production.md); deeper: `audio-design` [outside guide](tools.md#outside-guides) |
| Making effects, ambience or music | [Check subscription access and choose the audio source](audio-production.md#music-and-effects) |
| Hit feedback: shake, hit-stop, flash, knockback | [Visual effects](art.md#visual-effects) (Art) or [Godot simulation, animation and rendering](tools.md#godot-simulation-animation-and-rendering) (Programming); deeper: `game-feel` [outside guide](tools.md#outside-guides) |
| Shooter weapon: shot model, time to kill, recoil, spread | [Game mechanics](design.md#game-mechanics) and [Encounter design](design.md#encounter-design); deeper: `fps-shooter` [outside guide](tools.md#outside-guides) |
| Level layout, pacing, gating, empty areas; structure of a space, track, fight area or exploration | [Level design](design.md#level-design); more than a small fix: also the blocks that fit, from the [design library index](design-library/index.md); deeper: `level-design` [outside guide](tools.md#outside-guides) |
| A design problem, a whole genre or a mix of genres: dragging middle, unlocks, power growth, unspent currency, first minutes, failure, replay; strategy, tower defense or building games: map, hidden information, runaway lead, production, crises, too many decisions; players stuck on puzzles or clues; a past or secret told in a level; rhythm timing and note charts; multiplayer; runs that differ, a reacting story or world, adapting difficulty or offers | [Design library](design-library/index.md): the group that names the problem; for progress over hours also [progression](progression.md), for a genre also the [genre guides](tools.md#game-design) |
| Enemies, companions, inhabitants or a computer opponent that feel stupid, unfair or annoying | [Explain a pursuit](agents-and-saves.md#explain-a-pursuit); what plays well: the [design library](design-library/index.md#characters-the-game-controls); deeper: `game-ai` [outside guide](tools.md#outside-guides) |
| Frame time, memory, loading and download budgets; limits per asset; a style that fits them | [Performance budgets and style](budgets.md) |
| New 3D object, or a change to one: designs, model sheet, fact sheet, modeler, reviewer | [Reference pictures and handover for 3D objects](reference-art.md) |
| Flat-looking Godot 3D scene | [Light a flat-looking Godot scene](art.md#light-a-flat-looking-godot-scene) |
| Engine choice and architecture, GDScript, TypeScript, Godot web exports, Three.js and WebGPU | [Choose an engine](engine-choice.md), [Engine programming](engine.md) |
| Server or web deployment, containers, hardening, security patches, backup and rollback | [Deployment, maintenance and security](operations.md) |
| Prediction, authoritative state, WebSocket, WebRTC, recovery | [Network and multiplayer](network.md) |
| Frame pacing, server ticks, shader warm-up, GPU and browser profiling | [Performance and timing analysis](performance.md); deeper on profilers and fixes in Godot, Unity or Unreal: `performance-optimization` [outside guide](tools.md#outside-guides) |
| Character sculpting, generated models, retargeting, facial rigs, VFX, PBR and shaders | [Characters and surfaces](characters.md) |
| Voice performance, Qwen3-TTS, adaptive music, spatial mixing, effects and Web Audio | [Audio production](audio-production.md). For casting and reusable voice profiles, have Audio use game-voice-production when available. |
| Godot, Node and browser tests, evidence of proficiency | [Testing and acceptance](testing.md), [Examine a running game](analysis.md) |

## 4. Assign specialists

Before a batch and on takeover or resume, check inherited roles, settings and evidence against the game. Ensure each package names its [roles](roles.md) in the current plan before launch. Fill only gaps within permission. Keep private settings and temporary addresses out of the plan. Use project-relative paths. Only supply an absolute path after verifying it in the worker's environment.

### Prepare the work package

The Director [selects the inputs](documentation.md#hand-knowledge-to-a-specialist). Trace the change through the player action to the later consequence. What could break even if the local test passes? Check that source. Give the worker its location and revision, the decisive fact and any exception. Identify writable inputs separately from consumers to verify.

Use the existing task. Supply only what a fresh worker lacks. For each risk name the required project and craft sections by path and heading, including for informed reviewers. Keep dependencies, interfaces, protected behavior, limits and a discriminating case. A small task can fit in a sentence and a test.

Before dividing design work, [challenge the intended effect](design-checks.md#look-for-blind-spots). Give affected makers the same decision and the reason it matters. For a [playable section](production.md#build-one-section), give Level Design the actions and story beats to stage. Give final art the tested layout and timing to preserve. Keep findings and references out of a blind first impression.

For a plan that will drive production, the [brief checker](independent-check.md#check-a-description-before-it-is-produced) also challenges missing roles, inputs and downstream effects. Use that review for the whole plan. Avoid a separate reviewer for routine assignments.

### Launch

For a blind check use the [staged messages](independent-check.md#assignment-for-the-checker) alone. Check [context inheritance](independent-check.md#order) first. Hold the background and craft questions for the second message.

For makers and planners adapt the package into a direct message. Omit supplied details.

> You own [decision]. Use [role introduction, relevant sections and current sources]. Follow [permissions, limits, dependencies]. Check [failure and protected case] through [consumer]. Return [result, revision, own decisions, evidence by source, gaps, unnecessary inputs and documentation changes] to [owner]. Wait for independent brief clearance before production. Do not recruit.

For runnable corrections include the [exact-change test](../SKILL.md#before-handover) in the message itself. For implemented logic fixes request the [regression test and both outcomes](acceptance.md#close-a-package). A later owner check does not replace them.

Before launch, check [subscription limits](../WORKFLOW.md#subscription-limits) and [track the expected return](../QUEUE.md#when-attention-shifts) on the existing work item. Match each consequential decision to its source, exception and observed result. Inspect the actual sources and consumers, including the required production method. For a gap, reopen only the affected check and its dependents. Where trusted tool output is available, [check section delivery](../RECORDS.md#section-delivery) for disputed or repeatedly missed inputs.

Before **every launch**, including a replacement, compare the actual message with the package for its phase. Can a fresh worker locate the inputs and know which decisions it owns? Check the pending [model and effort](team.md#choose-model-and-effort) separately. After launch compare any reported settings with the request and resolve mismatches before relying on the result. Keep this check in the assignment itself unless a [separate record](../RECORDS.md) helps.

Delegate selected independent tasks when permitted and available. Planning-only assignments are read-only. When working solo, perform the roles sequentially and disclose the limits. Without another checker report “not checked by anyone else” and leave new content unfinished.

### Coordinate

Choose the smallest team that can advance the [current priority](../QUEUE.md#priority-in-play) within permission and budget. Count delegated work too. Keep required independent checkers separate from production in every mode.

- **Solo.** The Director performs the production roles.
- **Studio (default).** The Director starts fresh specialists for separable results, usually two or three at a time. Verify each return in context, end that worker and [start the next package](../WORKFLOW.md#keep-working). [Scale](#scale-the-team) with the kind of work.
- **Large Studio.** One lead and a [standing team](#standing-teams) of the size explicitly approved for this project. Reuse the appointed roles. Prefer Studio when the [budget is tight](team.md#can-this-project-fit-the-budget). A mode grants no permission to recruit.

In all modes follow these rules. Put no layer of leads between Director and specialists unless several large areas exceed what one Director can oversee.

- Give each worker a separate scratch directory. Require cleanup on return or failure. Take ownership of retained handoffs and abandoned attempts, then verify cleanup after the last consumer finishes.
- Agree on units, axes, filenames, events, ownership, and a small sample handoff before parallel production. Follow stricter project rules for branches, separate checkouts, ports, assets, and approvals. Work sequentially when adequate isolation is unavailable. Preserve others' work.
- Give each shared file, scene, export, registry or protocol one writer. Test a handoff before dependent work. Reassess [cost and role](team.md#choose-model-and-effort) when duties change. Schedule [shared test slots](../RECORDS.md#shared-test-slots) separately from staff. If an input changes, notify consumers, pause affected work and repeat dependent checks.
- Verify tools, permissions, versions, and the import path before use. Tools in the role guides are options. Prefer working project workflows. If a capability is missing, deliver a verifiable intermediate result and name the gap. Never invent renders, recordings, or tests. For a new visual direction, evaluate one sample in context and follow project approval rules before producing a series.

### Scale the team

More workers help only while independent packages are ready and returns can be checked. Choose the width by the kind of work:

| Work | Side by side | What sets the limit |
|---|---|---|
| Changes in the game | 2 to 3, each in its own area and working copy | shared files, integration |
| Research, reviews, reading | as many as there are separate questions | what the Director can use |
| Series of independent files such as pictures, voices, texts | start with 4, then double | errors, waiting time, checking |
| Local rendering, exports, long tests | measure one first | memory and processors |

For a wide series:

- Get the [sample approved](concept.md#one-part-in-final-quality) first. Write one numbered list of jobs with prompt, target file and state, so an interrupted run continues without repeating finished ones.
- Give each worker one job and its own folder. Choose the cheapest class that can operate the tool. Nobody in the series edits the game. One owner looks at every piece, sorts out failures and imports the rest.
- Double the width only after a round without errors, rejected requests or a growing pile of unchecked results. Halve it when one appears.

**Before a reset.** If the user wants the remaining allowance used, take work that is already planned and prepared, wide series first. Measure the use of one round. Start only as many rounds as fit below the [pause limits](../WORKFLOW.md#subscription-limits) and finish before the reset. Integration and judgment can follow afterwards. An approaching reset alone extends neither scope nor budget.

**Starting workers from a program.** Such a worker often cannot ask anyone for permission. Set its write area and rights before launch and try them on the first package. Its questions on content come back as its result. Answer in the same session, so it continues with what it knows. Prefer to let workers finish. After stopping one, look for commands it left running and end only those.

### Standing teams

The lead owns priorities, shared changes, decisions across assignments, integration, acceptance and version control. Preserve user approvals. An optional observer can flag gaps and advise the lead in the existing channel. Keep that role read-only and out of dispatch. Anyone exposed to the brief is ineligible for a blind reading.

For a campaign, give each worker the entry point and revision of the [shared development build](production.md#plan-the-game-in-play-order). Assign a connected stretch of play with its incoming and outgoing state. Workers can test in isolation. Return changes and build inputs that reproduce the result without private copies. Verify the joins before extending the route.

**Keep the roles, renew the context.** A standing worker is a fixed responsibility, not one endless conversation. A session that lives through many packages pays for its whole history again with every step. Start each package in a fresh context with the assignment and the linked project facts. Continue an existing context only for a correction to the same package. If the tool cannot renew a worker without the user, do it together with the Director after the next [session with the player](player-feedback.md#the-loop).

Apply the current active worker limit within the approved roster. If no limit is set, [scale by the kind of work](#scale-the-team). Check [fixed session settings and task requirements](team.md#choose-model-and-effort) before assigning work. Reassign only active workers to packages that serve the [next production outcome](../WORKFLOW.md#production-priorities) or another explicit goal. On a reduction, collect outgoing work and release resources safely. Keep reserves idle across restarts until eligible again.

1. Assign an outcome such as restoring a route from entry through the first decision after loading. Within the approved area one worker traces the cause, compares options, implements [compatible fixes together](../WORKFLOW.md#work-in-packages), adds regressions and [retests](testing.md#build-a-reproducible-case) the failures, interactions and protected neighbors. Use [one return](team.md#rules-for-everyone) with evidence per ID.
2. On each return or blocker, match it to the task. Keep unverified results pending with the lead and preserve the original inputs and evidence. **Immediately assign the next eligible independent package** to the available worker in a fresh context, even before a long integration. Check permissions, budget, dependencies, suitability and write conflicts first. Keep blocked work owned. Never build on an unchecked return. If nothing qualifies, leave the worker available until a dependency, decision or new finding changes that.
3. While waiting for a slot, prepare independent checks within the assignment. Hand the slot directly to the next eligible owner. Let the lead [verify the integrated result](acceptance.md#integrate-and-report) and handle conflicts. If the lead falls behind, prioritize clearing pending results over starting more work.
4. On takeover, use [active task queries](../QUEUE.md#before-choosing-work), outstanding messages and [slot status](../RECORDS.md#shared-test-slots) to reconstruct assignments. Match each ID to the live owner, tested inputs, partial work, pending return and next permitted action. Reconcile conflicting claims with the lead before restarting affected work. Follow [recovery](../WORKFLOW.md#handoff-and-recovery) for holds and changed inputs.

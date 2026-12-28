# Studio

How the Director gets the right people for a job. Alone, use the same roles one after another.

## 1. Identify the playable moment

Name who plays, what they do there and what should be different afterwards. For a new game start with the [vision](concept.md). Check branch, build and mode against the intended game. Test the riskiest assumption first with the cheapest thing that can be played. Set a [performance budget](budgets.md) before settling on a style.

## 2. Choose the team

Pick the few disciplines that decide this result. One person can cover several. Start someone separately when the knowledge or the amount of work is worth a fresh context.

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

Fixed inputs need no specialist. Give each decision one owner. [Staffing examples](examples.md).

### Select a technical guide by risk

Use the relevant row when the [role guide](roles.md) needs a more specific method. [Fetch the outside guide](tools.md#outside-guides) named there when the task goes beyond our section.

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

## 3. Prepare the specialists and their collaboration

- Choose [model and effort](team.md#choose-model-and-effort) by the hardest decision in the task and set both explicitly at launch.
- Agree on names, units, formats and one small sample before people build on each other's work.
- Separate their areas: each file, scene or shared setting has one writer.
- Use tools that work here. For 3D objects see the [reference path](reference-art.md#choose-the-path) and [Blender](blender.md), for pictures [visual design](visual.md), for everything else [tools by role](tools.md).
- Give everyone the place for [temporary files](documentation.md#manage-temporary-files).

## 4. Assign specialists

A good assignment fits in a short message. Say what the player should experience, leave the way to the specialist, and name only what they cannot know.

> You own [result for the player]. Read your role [entry] and [sections]. Facts and decisions that bind you: [few lines with sources]. Keep working: [neighbor that must not break]. Your area: [files]. Decide details yourself. Ask me if a decision changes the game beyond this. Try it in the running game before you return. Return what you made, where it is, what you decided, what you tested and what is still open, in under 200 words.

Include [Level Design](roles.md#level-design) when places, triggers or pacing change, also in scripts and data. For someone who should judge without knowing the plan use the [messages for a checker](independent-check.md#assignment-for-the-checker) instead.

Check [subscription limits](../WORKFLOW.md#subscription-limits) before a launch. On return look at the result in the game, not only at the report. Then [integrate it](acceptance.md#integrate-and-report) and start the next [package](../WORKFLOW.md#work-in-packages).

### Coordinate

The Director starts fresh specialists, answers their questions, integrates and ends them after their package. A correction to the same package goes back to the same person. Put no layer of leads in between unless several large areas exceed what one Director can oversee.

Each specialist works in an own folder or working copy. Preserve other people's work. Test a handoff before others build on it. If returns pile up, integrate first and start nothing new.

### Scale the team

More workers help only while independent packages are ready and returns can be checked. Choose the width by the kind of work:

| Work | Side by side | What sets the limit |
|---|---|---|
| Changes in the game | 2 to 3, each in its own area and working copy | shared files, integration |
| Research, reviews, reading | as many as there are separate questions | what the Director can use |
| Series of independent files such as pictures, voices, texts | start with 4, then double | errors, waiting time, checking |
| Local rendering, exports, long tests | measure one first | memory and processors |

For a wide series:

- Settle the direction with one [sample](concept.md#one-part-in-final-quality) first. Then the series runs without further approval. Write one numbered list of jobs with prompt, target file and state, so an interrupted run continues without repeating finished ones.
- Give each worker one job and its own folder. Choose the cheapest class that can operate the tool. Nobody in the series edits the game. One owner looks over the whole batch side by side, removes clear failures and imports the rest. Judge it in the game, not piece by piece.
- Double the width only after a round without errors, rejected requests or a growing pile of unchecked results. Halve it when one appears.

**Before a reset.** If the user wants the remaining allowance used, take work that is already planned and prepared, wide series first. Measure the use of one round. Start only as many rounds as fit below the [pause limits](../WORKFLOW.md#subscription-limits) and finish before the reset. Integration and judgment can follow afterwards. An approaching reset alone extends neither scope nor budget.

**Starting workers from a program.** Such a worker often cannot ask anyone for permission. Set its write area and rights before launch and try them on the first package. Its questions on content come back as its result. Answer in the same session, so it continues with what it knows. Prefer to let workers finish. After stopping one, look for commands it left running and end only those.

### Standing teams

If the user has set up long-running workers, treat them as fixed responsibilities, not endless conversations. A session that lives through many packages pays for its whole history again with every step. Start each package in a fresh context. The Director keeps integration, shared files and version control. [Shared test slots](../RECORDS.md#shared-test-slots) help when a test machine is scarce.

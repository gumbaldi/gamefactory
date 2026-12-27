# Production and testing

## Plan the game in play order

For a game, campaign or substantial rework, start with the [vision](concept.md#vision). Describe what players do, what draws them onward and what they are working toward. Sketch the whole journey in a few lines in the existing plan. For each major turn, name what changes in the player's goals, knowledge, abilities or relationships and why the next action follows. For an open game, use dependencies and possible orders. A repeatable game can progress through mastery or changing choices without a plot.

Work backward from important outcomes. Where must players first encounter a rule, person, object or question for the later moment to work? Put the setup in the earlier section and link its consequence. Check what players can infer there and what should only make sense later. Essential information must survive skipping optional material. If a later decision changes the premise, revisit just the affected earlier moments.

Identify the shared technical needs across that journey. Reuse an existing foundation. Prove the risky assumptions early, even with a throwaway test of a later mechanic. Get the basic loop running end to end with simple assets. Exercise cross-cutting needs such as saving, multiplayer or accessibility early where they shape the design. Expand systems as playable sections need them. A list of future features is no reason to build every subsystem up front.

Build in player order by default. Keep distant work rough. For a risky project, choose a representative [first sample](concept.md#one-part-in-final-quality) early and verify its eventual entry and exit. On an existing game start at the affected section. Preserve working play and authorized scope.

## Build one section

Before committing to layout or final assets, settle the first three decisions together in the current brief. A few sentences can cover them. Get [independent clearance](independent-check.md#who-and-when) for new content before building from it.

1. **Entry and exit.** What just happened? What does the player want now? What do they actually do, what resists them, and what changes by the end? Give them a reason to continue.
2. **Life and events.** For a story-led section, work out motives, reveals, required setups and local activity now. A side character can have a small problem, two lines and a reaction. Let some details exist just for humor or atmosphere. [Check the story](story-check.md) in play order before production. For other games specify the decisions, pressure and feedback that carry this part.
3. **Space and timing.** Derive places, sightlines, paths, encounters and quiet moments from those actions. For play without a map derive the order of options and feedback. If existing geometry gets in the way, compare moving the event with reshaping the space. Surface scope conflicts before forcing a scene to fit.
4. **Rough play, then finish.** Try the sequence with simple geometry, temporary cues and the real controls. Revise action, staging and layout together while changes are cheap. Once it works, integrate the required art, performance, sound and interaction to the agreed standard. [Judge the section in play](acceptance.md#judge-the-scene) from entry through its consequence. Keep required independent checks and [acceptance](acceptance.md#close-a-package) before dependent work.

Use the existing milestone and handoff. Reuse sound decisions for a focused change. Keep future payoffs due at integration. Do not start a parallel checklist or require a whole campaign rewrite for a local repair.

## Producer and project management

Coordinate schedules, effort, and dependencies. Creative decisions stay with the Game Director. Break the playable section into verifiable handoffs. Use the existing board or a simple dependency table. [Track outstanding commitments](../QUEUE.md#what-earns-a-row) through acceptance. Identify the critical path, owners, cost drivers, and one stage that could be cut. For a new project or a large rework, first derive the milestones from [vision and concept](concept.md). Before starting parallel work, confirm that each task has the inputs it needs.

Keep distant stages provisional with their outcome and the condition for detailed planning. At a milestone with code changes, include the [programmer's maintenance review](engineering.md#keep-code-maintainable) before integration tests.

## Long computations

Renders, generated sound or pictures, baking and similar runs should not hold up the project unnoticed. What is too long depends on the computer and on the user: some accept minutes, others let a machine compute for weeks.

- Before a series make one piece, measure it on this machine and multiply. If the sum is out of proportion to the benefit, take a faster tool, lower the settings or make fewer pieces.
- Tell the user the estimate and the load on the machine before a run of more than a few minutes. The limit in the project settings applies. If none is set and the run would take long, ask once what is acceptable and record the answer there.
- Run it in the background and go on with work that does not need its result or the same processor and memory. Never run two heavy computations against each other.
- Set an end time or a number of attempts that fits this limit beforehand. When it is reached, stop your run and deliver with what is there.

## Games user research

Separate questions about behavior, motivation, and preference. Design a neutral task that avoids giving away the solution, an observation sheet, and open-ended follow-up questions. Log when help was given and which decisions it affected. Report assisted progress separately from independent discovery. Use only approved data and recordings. Report observations, alternative explanations, and sample limitations. Without real participants, deliver a study plan. Never invent participants or recruit without authorization.

## Quality assurance

Derive the normal case, boundary values, interruption, and recovery from the player action. Use project tests, replays, and manual exploration as needed. Provide a minimal reproduction with build, expected behavior, actual behavior, scope of impact, and evidence. After a fix, retest the same case and a possible side effect on the integrated build.

## Performance and platforms

Agree on budgets with the Game Director before content production, using [Performance budgets](budgets.md): who owns them, when to measure, who may exceed one. Measure the same route repeatedly with an engine profiler, browser performance panel, or platform tool. Separate cold starts from warm runs. Report the distribution, spikes linked to specific scenes, hardware, and measurement uncertainty. Check whether optimization degrades visual quality or input behavior.

## Asset management and release

Record provenance, permitted uses, required credits, and export version in the existing manifest or CSV. Without one, start `assets/credits.csv` with file, source, author, license and version, retrieval date, changes, approval and required credit. Reconcile package contents with sources. Report pending approvals, build ID, installation check, and rollback path. Check for missing files, case errors, leftover debug content, and compatibility with older saves. Flag unresolved rights. Publish only on explicit instruction. For a game that runs on a server, follow [Deployment, maintenance and security](operations.md).

## Live operations and community

For live games, distinguish reproducible issues, preferences, and frequency in existing anonymized feedback. Use approved reports and aggregated operational data. Deliver a prioritized hypothesis, a metric to detect side effects, and a reversible test plan. Check selection bias and effects on uncommon play styles. Do not independently post, change live operations, or collect data. Patching and running the server is covered in [operations](operations.md).

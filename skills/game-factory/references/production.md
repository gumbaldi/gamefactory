# Production and testing

## Plan the game in play order

Start from the [vision](concept.md#vision): what players do, what draws them on, what changes. Then build in the order that answers the biggest open question of this game first.

| Kind of game | Build first | Then |
|---|---|---|
| Lives from repeating: puzzle, racing, sport, card, arcade, roguelike, builder, strategy | one round, track or match in simple form, until the user wants to play it again | variety, growth, then content and look |
| Lives from a journey: campaign, adventure, story, role play | the core action in one place, briefly. Then the whole way from start to end, simple but connected | story beats and events, then final places and assets |
| Lives from people: co-op, versus, online | two real players in one simple round over a real connection | rules, maps, then comfort and server care |
| Lives from words or choices | one chapter with real choices as plain text | the other branches, then pictures and sound |

Mixed games start with the part that is new or uncertain. A rebuild whose core already works goes straight to the connected way.

For every kind:

- **One shared development build** that always starts. Reuse existing assets and systems. Connect the [voice and pointing recorder](player-feedback.md#choose-how-to-connect-the-game) as soon as it can be played.
- **Try saves, network, input and the target device early** where the design depends on them.
- **Plan backwards from the great moments.** What must players have met or learned before, so that they work? It must also hold for those who skip optional parts.
- **Final assets come after the rough version has been played.** Get one [sample](concept.md#one-part-in-final-quality) approved before a series, then work through the [inventory](acceptance.md#plan-the-coverage). If the user cannot play for a while, ask early whether you may go on without it.
- **Balance and polish** come last on the complete game, followed by the release checks.

## Build one section

Before building, answer in a few sentences: What do players want here, what do they do, what resists, what is different at the end? For a story who wants what, and what is revealed? Derive the space and timing from that, not the other way round.

Build it rough with real controls and cues, play it into the next section, and change action, space and timing together. [Judge it](acceptance.md#judge-the-scene) and give it to the user. Keep what later scenes need from it on the list. A local repair needs none of this.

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

For quick rounds with the user or one tester follow [play, talk, point](player-feedback.md). For a study with several people:

Separate questions about behavior, motivation, and preference. Design a neutral task that avoids giving away the solution, an observation sheet, and open-ended follow-up questions. Log when help was given and which decisions it affected. Report assisted progress separately from independent discovery. Use only approved data and recordings. Report observations, alternative explanations, and sample limitations. Without real participants, deliver a study plan. Never invent participants or recruit without authorization.

## Quality assurance

Derive the normal case, boundary values, interruption, and recovery from the player action. Use project tests, replays, and manual exploration as needed. Provide a minimal reproduction with build, expected behavior, actual behavior, scope of impact, and evidence. After a fix, retest the same case and a possible side effect on the integrated build.

## Performance and platforms

Agree on budgets with the Game Director before content production, using [Performance budgets](budgets.md): who owns them, when to measure, who may exceed one. Measure the same route repeatedly with an engine profiler, browser performance panel, or platform tool. Separate cold starts from warm runs. Report the distribution, spikes linked to specific scenes, hardware, and measurement uncertainty. Check whether optimization degrades visual quality or input behavior.

## Asset management and release

Record provenance, permitted uses, required credits, and export version in the existing manifest or CSV. Without one, start `assets/credits.csv` with file, source, author, license and version, retrieval date, changes, approval and required credit. Reconcile package contents with sources. Report pending approvals, build ID, installation check, and rollback path. Check for missing files, case errors, leftover debug content, and compatibility with older saves. Flag unresolved rights. Publish only on explicit instruction. For a game that runs on a server, follow [Deployment, maintenance and security](operations.md).

## Live operations and community

For live games, distinguish reproducible issues, preferences, and frequency in existing anonymized feedback. Use approved reports and aggregated operational data. Deliver a prioritized hypothesis, a metric to detect side effects, and a reversible test plan. Check selection bias and effects on uncommon play styles. Do not independently post, change live operations, or collect data. Patching and running the server is covered in [operations](operations.md).

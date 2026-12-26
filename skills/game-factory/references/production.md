# Production and testing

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

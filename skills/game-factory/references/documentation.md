# Documentation for a game team

Keep skill files and their examples in English. Use the project's documentation language for project files and the user's language in conversation. Respect the request's scope. A read-only review delivers notes in the response. A planning request does not authorize implementation. During implementation update affected instructions, examples and tests within the assigned area.

## Use one set of facts

1. Read the game's local instructions and existing documentation index. Open `.gamefactory/project.md` and `.gamefactory/settings.md` when present (older games: `README.md` and `agents.md` in the same folder). Follow the relevant links to current plans, contracts, style guides and source. If an old profile conflicts with the active code, report the discrepancy. Confirm intended behavior from accepted requirements before changing anything.
2. Keep both files short. `project.md` is the technical map: responsible modules, sources and checks. `settings.md` holds choices for the skills only, such as the image source or where pictures are stored. The user's words and the game's own instructions outrank it. Write no credentials or personal paths into it. For a new project with an authorized documentation task, create missing profiles only when they help. Where a maintained page already answers a question, link to it. Do not copy issue queues, architecture decisions, test histories or installation catalogs into profiles. [Vision, concept and roadmap](concept.md) belong where the game keeps its plans; the profile only links to them.
3. Choose one writer for each shared page. The agent making a change supplies its evidence and suggested documentation. A relevant specialist checks technical claims, the Game Director checks the player-facing explanation and closes any unresolved decisions. Use [the team rules](team.md) for additional work. Keep ordinary coordination messages ephemeral.
4. Trigger an update when a supported workflow, control, requirement, build command, interface, data format, performance target, dependency or decision changes. Correct the canonical page first. Update the profile only if its guidance or links changed. For a local refactor with no change in behavior, a test and concise completion note often suffice.

## One entry point in the game

The game's `AGENTS.md` (or the instruction file it already uses) stays the only entry point. People may work on the game without these skills, so never make them a requirement there and keep every rule that all contributors need in that file. Add one short hint, in the project's language:

> Only if a Gamefactory skill (`game-*`) is active: project details and settings for it are in `.gamefactory/`. Otherwise do not read that folder.

## Keep project profiles portable

- Write all `.gamefactory/` pages for someone with a fresh clone of the game. Use repository-relative links to versioned files, directories and skills in that same repository. Follow the planning, implementation and acceptance process that the repository documents.
- Omit personal paths, sibling checkouts, user-installed skills, local-only phase plans, ignored files and private orchestration instructions. This applies to prose, examples and prerequisites as well as links. A local helper may assist the current session without becoming a project dependency. Describe the reproducible action using the project's own instructions.
- Check every destination against the intended Git tree, including exact casing and any symlink chain. For a committed target, run `git ls-tree HEAD -- path/from/repository/root` from the game root. Inspect newly added files in the staged tree before committing. A file existing on disk alone proves nothing about availability to other contributors.
- If the required information exists only outside the repository, point to the closest tracked source and state the unresolved decision. When authorized, document the necessary project-specific facts in the canonical project document. Never copy private paths or require another contributor to install a personal workflow.

## For human readers

Lead with what someone can now do, why it matters, and who is affected. Prefer the actual menu labels. Give prerequisites, start location, a short action sequence, the expected result and a recovery path. Separate a known limitation from a proposed change. Name the build or mode tested when relevant. Show comparable images for visual changes, short labeled clips for sound, or a small before/after table for measurements. Describe the key difference in words as well. Keep spoilers separate. Avoid internal file names in player instructions.

Example for a fictional puzzle game

> You can undo the last placement until you start the next turn. Open Practice, place a tile and press Undo. Your tile should return to the tray and your score should return to its previous value. After Next turn, Undo is disabled. Start a new practice round to try again.

## For agents and maintainers

Make the next action reproducible without the conversation. Record only the fields that matter.

| Question | Useful evidence |
|---|---|
| What is binding? | Link to the accepted requirement, responsible role, invariant, scope and explicit exclusions. Label observed, proposed, approved and superseded claims. |
| Where does the action run? | Entry point, relevant symbol, state owner, interface, units, timing, transport, compatibility and failure behavior. Prefer stable relative links and symbols to line numbers. |
| Who can do what? | For active work, identify the single writer and the authority for pending changes. Retain the decision, scope, revision and reason if it affects future work. Never rely on transient agent addresses in permanent instructions. |
| How can it be checked? | Working directory, tool version, command or steps, fixture, seed, expected result, failure case, target device and actual result. State if an example is illustrative or unrun. |
| How strong is the result? | Revision or build plus relevant local differences, sample count, actual target, limitations and a link to the raw evidence when available. Distinguish an automated assertion, a play session and a human judgment. |
| What remains? | Unresolved decision, concrete next check and responsible role. Link to the existing plan or tracker. Create a separate handoff only if important resumption information would otherwise be lost. |

For the undo example, record which transition commits the turn, where the previous tray and score are restored, and which test asserts undo after commit leaves both unchanged. If shared play is possible, state who authorizes undo and what another player sees.

## Acceptance

Read the human steps from a fresh starting point. Check links, spelling of commands, paths and labels against the actual checkout. Run appropriate examples when safe. Mark unexecuted commands explicitly. Keep credentials, identifying player data, private recordings, local cache paths and raw chat transcripts out of shared docs. Distinguish measurements from goals and hypotheses. Each changed claim should have a source, a check or an explicit uncertainty.

# Documentation for a game team

Keep skill files and their examples in English; the [language rule](#language) covers the game project and the conversation. Respect the request's scope. A read-only review delivers notes in the response. A planning request does not authorize implementation. During implementation update affected instructions, examples and tests within the assigned area.

## Language

Talk with the user in their language. Write what a game gets for its makers in English, whatever language the user talks in: code comments, project documentation, agent instructions (such as `AGENTS.md`) and every file in `.gamefactory/`. Then agents, tools and later contributors can all read it. Text that the player reads or hears is in the language the user asked for; quote it unchanged.

- **The project's own instructions name another language,** for example "Write documentation in French": they win. Tell the user once that the default would be English.
- **The user asks for another language:** follow that.
- **A page that already exists in another language** is not translated unasked. Add to it in its language; new pages are in English.
- **The user has to confirm an English document:** summarize it and ask the questions in their language.

## Keep Gamefactory files in one folder

Keep skill-specific profiles, local notes and optional work records in the game’s `.gamefactory/`. Keep [shared work needed for a fresh checkout](#verify-a-shared-handoff) in the game’s maintained, versioned locations. Use versioned pages under `.gamefactory/` only where the project uses them for shared work.

So what the project needs without them stays outside, in its usual place: code, assets and their sources, asset rights and credits, player instructions, the operations page and the rules for all contributors. If the project already keeps a document, such as a concept or a documentation index, link it and keep using it; do not move or copy it.

## Use one set of facts

When a decision changes, replace the rule where the team already looks it up. Keep the reason and any exceptions that still hold. Link there from the plan or handoff instead of carrying several versions forward. A suggestion, a passing test or a value in the build alone cannot change an agreement.

For example, “A disguise fools guards until you speak, except guards who know you” can survive several versions of a game. The prototype might still fool everyone. The distance at which a guard recognizes you might still be open for tuning. Someone returning to the work needs to know which part to preserve and which part they can invent.

1. Read the game's local instructions and existing documentation index. Open `.gamefactory/project.md` and `.gamefactory/settings.md` when present (older games: `README.md` and `agents.md` in the same folder). Then read the [state page and index](#find-what-the-task-needs), and follow only the links the task needs. If an old profile conflicts with the active code, report the discrepancy. Confirm intended behavior from accepted requirements before changing anything.
2. Keep both files short. `project.md` is the technical map: responsible modules, sources and checks. `settings.md` holds choices for the skills only, such as the languages of the game's text, the image source, where pictures are stored, or [which model and effort](team.md#choose-model-and-effort) each kind of task gets. The user's words and the game's own instructions outrank it. Write no credentials or personal paths into it. For a new project with an authorized documentation task, create missing profiles only when they help. Where a maintained page already answers a question, link to it. Do not copy issue queues, decisions, test histories or installation catalogs into profiles. [Vision, concept and roadmap](concept.md), with the decisions and the later list, stay where the game keeps its plans, otherwise in a tracked project plan. Profile and index link to them.
3. Choose one writer for each shared page. The agent making a change supplies its evidence and suggested documentation. A relevant specialist checks technical claims, the Game Director checks the player-facing explanation and closes any unresolved decisions. Use [the team rules](team.md) for additional work. Keep ordinary coordination messages ephemeral.

### Check specialist knowledge

Start with the decision. What would change in the rules, scene, feasibility or acceptance test if a subject fact were wrong? Use reliable project evidence first. Skip research when the answer would change nothing. Preserve intentional fiction and leave creative choices with their owner.

For a material gap, look up the specific question yourself or [delegate focused research](team.md#what-costs-money) if worthwhile. Inspect the relevant passage in a primary source, official documentation or specialist literature. Check that the place, period, version and conditions match. Verify a delegated claim at its source. Cross-check consequential doubts with independent evidence or a small test. Stop once the decision is supported.

If evidence conflicts or is unavailable, state what remains uncertain and how to resolve it. Keep only the dependent choice provisional. Offer a labeled interpretation if appropriate. Bring the user only trade-offs that need their judgment.

## Put large files in the storage place

Use the chosen storage for large files outside version control, including recordings, masters, video, render series, model and texture sources, downloads, weights, builds and [temporary copies](#manage-temporary-files). Keep finished assets, build inputs, scripts and settings in the game repository under its rules. Verify a fresh clone can build without temporary storage. Agree with the user on storage and backup for oversized sources.

## Manage temporary files

Use assigned storage for working material of every size, including builds, logs, test copies, reports, comparisons and worker output. Keep only the project's small local records and pointers in its private notes. Choose the project override (`--storage ROOT` or `GAMEFACTORY_STORAGE`), then the general storage shown by `python3 tools/setup.py path` in Gamefactory. Check access, space and privacy. Keep tool installations separate.

From the skill folder, [scratch.py](../scripts/scratch.py) gives each job a fresh directory under `work/GAME/`. Use short identifiers for the project and task. Run from the desired working directory with the path to the script adjusted as needed.

```sh
python3 -B scripts/scratch.py GAME test -- COMMAND ARG...
python3 -B scripts/scratch.py --keep --until "review is complete" GAME comparison -- COMMAND ARG...
work=$(python3 -B scripts/scratch.py --keep --until "the player chooses" GAME options)
```

- A foreground command gets `GAMEFACTORY_SCRATCH`, `TMPDIR`, `TMP`, `TEMP` and disposable caches for common Python and Node tools. Scratch disappears on exit, including failure and ordinary cancellation. The working directory stays the same. Point outputs, browser profiles and tools with their own cache settings there explicitly. Check for hardcoded paths.
- With `--keep`, save the material needed later in `GAMEFACTORY_WORK`. Only its temporary subdirectory disappears. The first output line names the retained directory. Without a command this allocates a place for a service or several steps. The job marker records purpose, state and optional release condition. No command line is saved. Keep active services, pending handoffs and deliverables out of disposable directories.
- For sensitive material choose trusted private storage. `--private` also checks owner-only access on POSIX. Direct helpers use the enclosing job or configured storage for temporary files. For private audio on an open mount they try an owner-only RAM directory on Linux. Keep original recordings and approved profiles under the project's retention rules.
- If the drive is unavailable or incompatible with native permissions or sockets, prefer a suitable project override. For short disposable jobs only, `--local` uses the system temporary location. Set `TMPDIR` to a suitable private or RAM-backed location first where available. Before writing more than about 1 GB locally, tell the user the size and ask where to put it.

- Remove your own disposable files after their last use, including failed attempts. Check again on return, cancellation, handoff and recovery. Verify removal. Report failed cleanup or retained working files privately with path, size, purpose, owner and release condition. The Director takes over abandoned jobs and removes leftovers after the last consumer finishes.
- For inherited files, verify authority, exact paths, task ownership, live processes and outstanding references first. Delete only confirmed disposable material. Never sweep a shared folder by name or age, follow links into other work or remove uncertain files. Protect running services, required evidence, original inputs, unmerged changes and recovery copies.

## Clean up the workspace

Drafts, builds, working copies and worker folders pile up. Clean them when the user asks. Offer it in one line after an accepted section or when space runs short. Never start it unasked.

1. **List.** From the skill directory run [cleanup.py](../scripts/cleanup.py) as `python3 -B scripts/cleanup.py list REPO --game GAME`. This prints sizes, dates and reasons without writing a plan. It covers untracked and ignored files, extra working copies and `work/GAME`. Use the same storage override. Add another work root with `--folder` or measure a private or legacy directory with `--inventory FOLDER` (always kept). To act on the list add `--plan PLAN.json` in private storage outside the folders under review.
2. **Read the three groups.** `clear` is a cache or the same content as in Git. `ask` exists only here or cannot be judged. `keep` is in use, or the project names it although Git does not have it. Retained or interrupted work needs an explicit choice, even after a failure. Check the release condition and surviving workers. Resolve any references first.
3. **Judge the open cases.** Match them to accepted and rejected work, handoffs, reports and running workers. Save what is still needed in its proper place. What the user has rejected or replaced can go. Files of unknown origin stay a question.
4. **Delete.** The request to tidy up covers `clear`: `cleanup.py delete PLAN.json clear`. For everything that exists only here, name what would be lost and [let the user choose](decisions.md). `--page FILE.json` prepares that page. Shorten it to real questions and translate it. Then delete exactly the chosen ids.
5. **Report** the freed space, what stayed and why. Deletion checks the current candidates, file metadata, references and visible processes again. A process check cannot see every service or other computer. Use a fresh local plan you created yourself. List again if a change is refused.

Recordings of the user, source files of assets, recovery copies and private notes are never leftovers. Name them separately if they take much space.

## Find what the task needs

Knowledge lives in plain Markdown pages in the game repository. Keep the folders, names and documents the project has: link them, do not rewrite them. Without a form of its own, use a tracked documentation folder and the [page templates](knowledge-template.md). There are three layers:

1. **State page** (`state.md`): what the game is, the active stage and work, next steps, blockers and pending decisions. Link the current plan and task list where they live. At most about 300 words. Replace old text. Never append.
2. **Index** (`index.md`): one line per page with what it holds and when to read it. An index or README that already does this stays the index.
3. **Detail pages:** one per thing of the game (character, place, weapon, system) or topic (style, sound, controls).

Each fact is in one place; other pages link to it. What is true for one thing only is on the page of that thing. A topic page holds what applies to all of them; give it headings too, so that a brief can name one part.

### The page of a thing

Use short sections with the same names on every such page: Purpose, Look, Movement, Behavior, Sound, Story, Files, Affects, Open. Keep only those that apply. A specialist reads the sections the brief names, not the whole page.

**Affects** lists the neighbours in both directions: what this thing changes and what changes it. Each line links a section and says why. Add the line on both pages. Example on a character page: a link to its own Sound section with "the shout in the fall; its length sets how long the mouth stays open". The animator now finds the voice clip, its length and its timing without reading the sound pages. Put the numbers in that section, not in the Affects line.

A header of three lines helps to pick pages: `type` (what the page is about), `title`, and `description` (one line that says when to read it). Nothing more is required. The index has none. A project with its own form keeps it.

### Hand knowledge to a specialist

For [each assignment](studio.md#4-assign-specialists), start with the decision the specialist must make. Find the affected entry in the project index. Follow the relevant Affects links in both directions. Where these are missing, trace the real producer and consumer in the scene, code, assets or tests. Check accepted decisions, what must survive, topic rules and [quality entries](quality-page.md) including “Fits together”. A local page alone may omit all of these.

Name exact sections and why they matter. Give one short binding constraint with its source where a wrong guess would be costly. Distinguish an approved decision from a proposal, a current observation and an obsolete example. If an approved target differs from the build, record both and resolve intent before changing it. Preserve the source of truth. Give a generator the facts it cannot look up itself.

For a [researched fact](#check-specialist-knowledge), give each affected maker the finding, its limits, a precise source location and a check in play or at export. Keep reusable findings with their sources on the game's existing topic page when authorized.

Check that the worker can reach the sources from its checkout. For a blind review hold this material until the second phase. Use reports of missing or unnecessary inputs to correct the page, Affects links or next assignment within permission. Fix broken links and missing dependencies at their source. Add a new page only when [reuse warrants it](#grow-only-when-needed).

### After a task

A change is not complete while it makes a page wrong. That includes a changed workflow, control, requirement, build command, interface, data format, performance target, dependency or decision.

- Correct the one page that holds the fact. Keep task status current in the shared plan or tracker. Update the state page when the state changed, and the index when a page appeared, moved or changed its purpose.
- At package close [verify cleanup](#manage-temporary-files) in every location, including obsolete copies in `.gamefactory/`. Preserve feedback and open work.
- An answer that took real effort to find and will be needed again goes into its page.
- History stays in version control; decisions with their reason stay in one list. No session diaries or test protocols in state page or index.

For a local refactor with no change in behavior, a test and a short completion note often suffice.

### Grow only when needed

Create a page when a second task needs the knowledge, not in advance. A tiny project keeps state, index and details as headings in one file. Split it above about 800 words: first the state page, then each thing that specialists are sent to. Split the index into one per folder when it passes 800 words.

### Check the health

At a milestone or after a wrong page in a brief, run the checker from the game root. Pass the actual project index, replacing the example path below. Use `--state` for a separate state page with a different name or location.

```sh
python3 path/to/game-factory/scripts/check_docs.py docs/index.md
```

It lists dead links and anchors, pages that no chain of links from the index reaches, an overlong state page or index, and missing descriptions. Exit code 0 means nothing found, 6 findings, 2 nothing could be checked. `--help` shows the limits and the options. It only reads. It cannot tell whether a page is true: compare the pages a task touched with the game, and look for two pages that say different things.

### Where the ideas come from

Index first, one maintained page per thing and a regular health check follow Andrej Karpathy's [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). Plain Markdown, `type` and `description` in the header and an `index.md` follow the [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format). Left out, because they cost work that a game team does not get back: a separate layer of raw sources and a `log.md` (files and version control already do this), the fields for trust and attestation (git shows who changed what, and tests show what works), search tools (an index is enough at this size) and a separate documentation agent (the one who changes a fact knows it best).

## One entry point in the game

The game's `AGENTS.md` (or the instruction file it already uses) stays the only entry point. People may work on the game without these skills, so never make them a requirement there and keep every rule that all contributors need in that file. Add one short hint, in [the language of the other instructions](#language):

> Only if a Gamefactory skill (`game-*`) is active: project details and settings for it are in `.gamefactory/`. Otherwise do not read that folder.

For a template of the rules in that file, a worked feature example and checks as small skills, see [Keep features and design across sessions](feature-rules.md).

## Save a recovery point

The project's own rules and the user's permissions come first. Where a project has no rules for version control, these work well for a game:

- **`dev` is for work, `main` for versions.** Build on `dev`. `main` only ever holds states that run and that the user agreed to call a version. A separate branch pays off for a risky rework or when several agents change the same files, and goes away after its merge. Before such a rework make sure the last good state can be restored.
- **Ask once.** At the start or on takeover ask whether you may commit after each finished package and push to `dev` without asking again. Write the answer into the project's agent rules. Without an answer, commit locally on `dev` unless the project forbids it.
- **Say what is unsaved.** If a rule holds commits back while finished work piles up, tell the user what would be lost and ask for a standing permission. In one project more than two days of work existed only as changed files on one computer.

After each [verified package](acceptance.md#close-a-package), [update status and clear obsolete scratch files](#after-a-task), then save it. A rough build the player wants to keep is already worth recovering. Could another session restore it if the next experiment fails? One commit holds one package with its tests, shared records and every new file it depends on. Its message says what changed for the player or the project. Stage the files by name, read the staged change and commit what you tested, not what changed since. Leave out secrets, private notes and local artifacts. If something only exists in the working tree, say so in the handoff.

One person, usually the Game Director, writes the shared commits. Fetch before you start and before you push. Preserve unrelated work. If the outgoing history includes private commits, keep the package local and flag the push as pending. Do not fork or rewrite the branch to bypass that hold. After a push confirm the exact commit on the actual remote. Never force a push or publish other people's pending commits. If the destination changed or the push failed, preserve the local commit, report what remains local and resolve the discrepancy before claiming delivery. Continue independent work. A push grants no release permission.

## Make a version

A version is a state worth going back to and showing to others. When a milestone runs, suggest one to the user in a sentence: what is new in play and what is still rough. After their yes:

1. Start from a clean `dev`. The full test suite passes and the game [works from a normal start](../SKILL.md#before-handover).
2. Merge `dev` into `main` with a merge commit and mark it with an annotated tag such as `v0.3.0`. The tag's text says what is new to play and which faults are known. Together the tags are the game's history of versions, so no separate list is needed.
3. Push `main` and the tag if pushing is allowed, and go on in `dev`.

Before the first release count up the middle number for each milestone and the last one for a repair. Anything given to players is built from a tag, so a fault report can be matched to its state. An urgent repair starts from `main`, becomes a version of its own and is merged back into `dev`. A version is no permission to publish the game.

## Verify a shared handoff

For a project continued across checkouts, keep the current plan, decisions, tasks, [pending commitments and closure records](../QUEUE.md), and reproducible acceptance evidence in the game's versioned project locations. Use its existing structure. A short tracked status points to the current milestone, next eligible task, dependencies, blockers and last reconciled review. Replace outdated entries. Move finished plans and tasks to the project's history at acceptance, keeping stable references. Avoid copying details into the overview.

Keep machine settings, private review decisions, personal notes, transient worker addresses, caches and temporary recordings out of shared records. Carry the approved consequence of a private decision into the canonical requirement when authorized. Never rely on ignored files for resumption.

1. Compare the active plan, queue and source changes with the actual branch. Account for files that are modified, untracked, ignored or only present in another checkout. Resolve conflicting instructions against the latest authorized decision.
2. Include related sources and records together when permitted. Commit and push only under the project's and user's authority. Verify the intended remote branch and commit before reporting availability elsewhere. If unpublished or inaccessible, name what remains local.
3. Check required paths in that commit, including the decisive plan sections, pending IDs, new closures, tests and referenced evidence. [check_handoff.py](../scripts/check_handoff.py) compares selected regular files with a local Git revision, for example `python3 path/to/check_handoff.py HEAD docs/state.md docs/plan.md`. It cannot find omitted paths, check the remote or judge meaning. Inspect linked inputs separately.
4. At a handoff to another checkout, verify from the delivered revision without chat, private notes or generated caches. Can the next owner identify the goal, constraints, next permitted action and open checks? Run the scoped query and a representative test there when feasible. Report any remaining gap.

## Keep project profiles portable

- Write all `.gamefactory/` pages for someone with a fresh clone of the game. The exceptions are files Git ignores, which no page may link to: `review-decisions.md`, the user's private [answers to a review](improve.md#work-from-a-review), and notes that are private or hold only for one computer, in `.gamefactory/local/`. Use repository-relative links to versioned files, directories and skills in that same repository. Follow the planning, implementation and acceptance process that the repository documents.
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

## Record experience

Write down a trial, also a failed one, when somebody will need it again. Keep it in the game's `.gamefactory/`, such as `experience.md`; tested commands of one computer go into `.gamefactory/local/`, after you made sure Git ignores it. A result that helps every game belongs in the Gamefactory skill.

- **Task and comparison:** what should get better, and which alternative existed?
- **Environment:** date, versions, platform, renderer and relevant hardware.
- **Repetition:** input, steps, settings and expected result.
- **Finding:** what worked, what failed, how much rework remained?
- **Recommendation:** for which use is it worthwhile, and where does the statement end?

One incident is not yet a rule: note what was observed apart from what you assume, and turn it into a rule for every game only after it has shown up again or was checked on purpose.

For example: "Recommendation: export materials by script only into an empty folder; tried twice on one Linux computer, not on Windows."

### Skill feedback

Only report an observed problem you can trace to a Gamefactory instruction, omission or tool. Skip ordinary game bugs, preferences and guesses. Report it even if fixed.

Workers send the evidence to the task owner. The owner appends one JSON object per incident to `.gamefactory/skill-feedback.jsonl` in the game repository. Use one line with `date` (YYYY-MM-DD), `skill`, `source` (section or tool), `effect` and `evidence` (how the cause was identified). Add `revision` and `workaround` when known. Omit private data. If writing is outside scope, return the note directly. Keep reports in the game until the user requests analysis.

## Acceptance

Read the human steps from a fresh starting point. Check links, spelling of commands, paths and labels against the actual checkout. Run appropriate examples when safe. Mark unexecuted commands explicitly. Keep credentials, identifying player data, private recordings, local cache paths and raw chat transcripts out of shared docs. Distinguish measurements from goals and hypotheses. Each changed claim should have a source, a check or an explicit uncertainty.

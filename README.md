# Gamefactory

Three skills that let an AI (artificial intelligence) coding agent make, improve and review games. A skill is a folder of instructions the agent reads when needed.

**The problem:** an agent can write code that runs, while the game still plays, looks or sounds wrong.

- **Checked in the game.** The Director [judges the scene in play](skills/game-factory/references/acceptance.md#judge-the-scene), including what happens when someone acts on the first visible cue.
- **Playable previews.** Before sharing a build the Game Director [compares planned content, actual uses and individual reviews](skills/game-factory/references/acceptance.md#verify-playable-coverage), including reused elements. The [optional checker](skills/game-factory/RECORDS.md#playable-coverage) flags gaps in supplied records.
- **Independent review.** The handover says who inspected each new piece and how. The lead can check small corrections and labels them accordingly. Missing checks stay visible and hold the affected result.
- **Described before made.** Before a picture, sound or voice is generated or ordered, the agent [writes down what it must be](skills/game-factory/references/descriptions.md), and someone else checks that text for sense.
- **Good enough for this game.** Before new content the agent writes a short page that says what counts as good enough, and you confirm it once. A piece below that level goes back to be corrected before you see it. After two failed corrections the agent asks you. What stays open is named at the piece.
- **You decide.** A review lists findings. You adopt, discuss or reject each one.
- **Knowledge at hand.** Guides and check scripts, read only when a task needs them.
- **Model choice.** [The strongest class handles direction and creative judgment](skills/game-factory/references/team.md#choose-model-and-effort). Routine programming and mechanical work use less expensive settings. Your explicit choices take priority.

```mermaid
flowchart TD
    wish["Your wish"] --> critic["game-critic: reviews the game"]
    wish --> factory["game-factory: plans, builds, fixes"]
    wish --> voice["game-voice-production: voices"]
    critic -->|"findings you adopt"| factory
    factory -->|"lines to speak"| voice
    voice -->|"audio"| factory
    factory --> game["Tested game"]
```

[game-critic](skills/game-critic/SKILL.md) only judges. [game-factory](skills/game-factory/SKILL.md) leads the work as "Game Director". [game-voice-production](skills/game-voice-production/SKILL.md) designs voices and speaks new lines.

## Keeping track of work

Keep the three folders together. The [Game Director](skills/game-factory/SKILL.md) selects the roles, sources, protected decisions and tests for each [work package](skills/game-factory/references/studio.md#prepare-the-work-package). One worker can cover several disciplines. A new scene written in code needs the same review as other new scenes. A typo needs a correction and a test.

[Plan the whole journey](skills/game-factory/references/production.md#plan-the-game-in-play-order). Connect the [playable sections](skills/game-factory/references/production.md#build-one-section) in one shared development build with simple layouts and existing assets. [Prioritize by player impact](skills/game-factory/QUEUE.md#priority-in-play), group related changes and replay the route against the baseline. Produce final assets once the routes work. Save balance and cosmetic polish for the [final pass](skills/game-factory/WORKFLOW.md#production-priorities). The Director [reviews progress](skills/game-factory/WORKFLOW.md#progress-and-cost) every five percentage points of weekly usage, including newly connected sections and measured playable minutes.

**You steer by playing.** [Play a build, press one key, talk and point with the mouse](skills/game-factory/references/player-feedback.md). The game stops meanwhile. The agent gets your words with the exact picture, place and object, and fixes the points you confirm. For choices it [shows you pictures, sounds and texts on a local page](skills/game-factory/references/decisions.md). You click, comment and paste the copied answer into the terminal. Say “tidy up” to [clean leftover files](skills/game-factory/references/documentation.md#clean-up-the-workspace).

[Choose a team](skills/game-factory/references/studio.md#coordinate) for the work. The Director can produce alone, start fresh specialists for each package (the default, wider for independent series) or lead an approved [standing team](skills/game-factory/references/studio.md#standing-teams). Keep independent reviews separate. Set the number of [shared test slots](skills/game-factory/RECORDS.md#shared-test-slots) independently.

With the game's permission [save each verified package](skills/game-factory/references/documentation.md#save-a-recovery-point) in version control and confirm any authorized push on the remote.

Keep decisions, [tasks, outstanding checks and findings](skills/game-factory/QUEUE.md) in the game’s existing versioned records. A short scoped query keeps archived details out of routine work. If the game has no tracker, the optional queue helper supports assignments, retests and automatic archiving after acceptance. [Check the shared revision](skills/game-factory/references/documentation.md#verify-a-shared-handoff) before another checkout takes over.

Set acceptance criteria before work starts. Once the planned review is complete, [finish repairs and retests](skills/game-factory/QUEUE.md#finish-the-review). A small defect can remain visible as a follow-up when it affects no requirement. A missed quality criterion or missing required check still blocks acceptance.

For a new core interaction [test what could slip through](skills/game-factory/references/design-checks.md#look-for-blind-spots). Compare a real outcome and a near miss. Use genre examples only where they help identify missing player needs. Preserve original choices that work.

At a milestone use the [handoff](skills/game-factory/WORKFLOW.md#handoff-and-recovery) in the game's existing task plan. For read-only work return it directly. The optional [local recorder](skills/game-factory/RECORDS.md) uses Python 3 to compare submitted steps, reviewer IDs and version labels. It cannot verify the evidence or intercept actions. A launcher with a mandatory check can [reject a settings mismatch](skills/game-factory/references/team.md#choose-model-and-effort) before sending a request.

See [how the handoffs work and how to compare revisions](docs/architecture.md) for the risks and test protocol.

## I want to ...

Calls for Claude Code. In Codex, write `$` instead of `/`.

| I want to ... | Call |
|---|---|
| plan a new game | `/game-factory Plan vision, concept and roadmap for a small puzzle game. Planning only.` |
| build a playable part | `/game-factory Build the workshop. Test machines and hand tools together in the game.` |
| coordinate existing workers | `/game-factory Use Large Studio with the four appointed workers and two shared test slots. Continue the approved milestone.` |
| fix a weak spot | `/game-factory Improve enemy readability in the first level. Keep style and difficulty. Compare before and after.` |
| see a design first | `/game-factory Design two HUD (on-screen display) alternatives for one combat scene. Preview only.` |
| get a second opinion | `/game-critic Review the opening. What should we preserve and what should we change first?` |
| measure progress | `/game-critic Benchmark the first round and save the record to .gamefactory/reviews/start.json.` |
| compare a later build | `/game-critic Repeat the benchmark from .gamefactory/reviews/start.json. Explain gains and regressions.` |
| give a character a voice | `/game-voice-production Design and compare original voices for this scene.` |

Voices need a local speech model you set up yourself: [voice library](skills/game-voice-production/references/library.md).

## View project status offline

Copy [report.py](skills/game-factory/assets/report.py) into the game's private `.gamefactory/` folder once. From the game root, run `python3 .gamefactory/report.py` (Windows: `py .gamefactory/report.py`). Python 3.9+ is all you need.

Each run reads the current Markdown and writes `.gamefactory/report-current.html`. Open it in a browser to view the report offline. Run the script again after edits and reload the page. **Open folder** and **Select files** let you inspect other sources in the browser without changing the saved report.

To generate the same report directly from this repository, run `python3 skills/game-factory/assets/report.py --project <game-root>`. Keep the script copy and the generated report private, out of Git and out of published builds. Preserve tracked records in the same folder.

- Start with the project's state page (`state.md`, `STAND.md`, `status.md` or `type: State`). It can link to the current roadmap, package index, tasks and findings. Keep these links in the existing documentation. No extra report record is needed.
- The overview shows the documented focus, work in progress, next steps and decisions. Expand a stage for outstanding tasks, prerequisites, associated findings and completed tasks. A linked package index takes precedence over old milestone lists. Stages without task evidence remain unscored.
- For a step-based plan, the viewer reads `Step | Start when | Deliver and demonstrate` and `Step | Depends on | Player outcome`. It expands linked Markdown sections, highlights the step linked by `**Active**` on the state page and keeps findings separate from the schedule. Refresh an older local script by copying the current version again.
- An outlined stage can show a planned step count and a `Batch | Package order` sequence from the roadmap. A preceding sentence beginning with “Provisional” can explain when detailed planning starts. Only actual task records enter the totals.
- The viewer recognizes Markdown checkboxes, labeled work IDs and status tables. It can connect a `Batch | Outcome | Gate` roadmap to a `File | Batch | State` index and `Package | Status | Prerequisite` tables. Counts apply to listed tasks only. Activity outside those sources, external boards, the optional JSON queue and build quality are unknown.

## Install

You need Git, Python 3, Claude Code or Codex, and Linux (also WSL, Windows Subsystem for Linux). Other systems are not tried.

**Image generation is optional.** New pictures, such as concept art or model templates, come from an image tool of your agent, from another program you agree to use, or from you. No particular subscription is required. Without any picture source the agent says what is missing and asks you for pictures or for your go to work without them; results are then usually weaker in look and proportions.

```bash
git clone https://github.com/gumbaldi/gamefactory.git
cd gamefactory
```

For **Claude Code**:

```bash
mkdir -p ~/.claude/skills
ls -l ~/.claude/skills
ln -s "$PWD"/skills/* ~/.claude/skills/
```

For **Codex**:

```bash
mkdir -p ~/.codex/skills
ls -l ~/.codex/skills
ln -s "$PWD"/skills/* ~/.codex/skills/
```

`ls -l` shows what is already there: a link looks like `game-factory -> /some/folder`, a real folder has no arrow. For both, `ln` says `File exists` and keeps them; the other skills are still linked. To switch an old link to this clone, remove it (`rm ~/.claude/skills/game-factory`, for Codex under `~/.codex`) and run `ln` again. Move a real folder away first.

Then start a new session in your game's folder and type a call from the table. The skills reply in your language. Code comments, project documentation, agent instructions and `.gamefactory/` files are written in English, unless your project's own instructions [name another language](skills/game-factory/references/documentation.md#language). Game text is in the language you ask for. `git pull` in the clone updates them.

## What belongs where

This repository owns reusable skills, methods, checks and known limits. Your game repository owns style, assets, licenses, tasks, measurements and decisions. What the skills write for themselves goes into its `.gamefactory/` folder; without the skills you can ignore it. Gamefactory does not own outside tools, AI models or agent programs. A game's own rules come first. Its working instructions never require Gamefactory and never point to a neighboring folder, because that folder is missing on other computers. They may hold [one short hint](skills/game-factory/references/documentation.md#one-entry-point-in-the-game):

> Only if a Gamefactory skill (`game-*`) is active: project details and settings for it are in `.gamefactory/`. Otherwise do not read that folder.

## How sure is this?

The design library and the Game Director's model level were [compared only on paper, in small samples](docs/evidence.md). Nobody built or played the planned games. Agents do not replace human players.

## More

- [Which model should run the Game Director?](docs/models.md)
- [Large outside tools](docs/outside-tools.md), for example for sound
- [Outside sources and updates](docs/sources.md)

License: [MIT](LICENSE). Outside projects keep their own licenses, listed in [sources.json](sources.json).

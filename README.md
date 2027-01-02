# Gamefactory

Three skills that let an AI (artificial intelligence) coding agent make, improve and review games. A skill is a folder of instructions the agent reads when needed.

**The problem:** an agent can write code that runs, while the game still plays, looks or sounds wrong.

- **Checked in the game.** The Director [judges the scene in play](skills/game-factory/references/acceptance.md#judge-the-scene), including what happens when someone acts on the first visible cue.
- **Playable previews.** A [rough build](skills/game-factory/references/player-feedback.md#rough-or-final) starts, lets you finish the route without crashing and keeps progress safe. For a release or complete review the Director [compares planned content with actual play](skills/game-factory/references/acceptance.md#verify-playable-coverage). The [optional checker](skills/game-factory/RECORDS.md#playable-coverage) flags gaps in supplied records.
- **Independent review.** The Director checks small changes in play. [Someone else looks](skills/game-factory/references/independent-check.md#who-and-when) where a mistake would be expensive. You hear what remains unchecked.
- **Described before made.** Before generating or ordering a picture, sound or voice, the agent [writes down what it must be](skills/game-factory/references/descriptions.md). A second reader checks the description before costly production or a long series.
- **Good enough for this game.** Before final assets you confirm a short [quality page](skills/game-factory/references/quality-page.md) once. The Director uses it to decide what needs fixing before a section counts as finished.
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

## Working files

Choose a storage folder once with `python3 tools/setup.py path FOLDER`. [Run disposable jobs or keep material for review](skills/game-factory/references/documentation.md#manage-temporary-files) under `work/GAME/`. See what takes space and why it stays with `python3 -B skills/game-factory/scripts/cleanup.py list REPO --game GAME`. Listing deletes nothing.

## Keeping track of work

Keep the three folders together. The [Game Director](skills/game-factory/SKILL.md) decides how to work, brings in the [specialist knowledge](skills/game-factory/references/roles.md) this game needs and starts [fresh specialists](skills/game-factory/references/studio.md#coordinate) for separable tasks, more of them for independent series. The guides are knowledge to draw on. Few limits are fixed, such as usage, spending, licenses, technical tests and your data.

**You steer by playing.** [Play a build, press one key, talk and point with the mouse](skills/game-factory/references/player-feedback.md). The game stops meanwhile. The agent gets your words with the exact picture, place and object, and fixes the points you confirm. For choices it [shows you pictures, sounds and texts on a local page](skills/game-factory/references/decisions.md). You click, comment and paste the copied answer into the terminal. Say “tidy up” to [clean leftover files](skills/game-factory/references/documentation.md#clean-up-the-workspace).

What is built first [depends on the game](skills/game-factory/references/production.md#plan-the-game-in-play-order): one round worth repeating for a puzzle or racing game, the connected way from start to end for a campaign. [Cosmetic flaws wait](skills/game-factory/WORKFLOW.md#production-priorities) until the whole game is playable.

The Director [keeps working](skills/game-factory/WORKFLOW.md#keep-working) between your sessions and asks only about direction, taste, spending and approvals. Open work stands in [one short list](skills/game-factory/QUEUE.md) in the game. With the game's permission each package is [saved](skills/game-factory/references/documentation.md#save-a-recovery-point) in version control.

Some topics have deeper [outside guides](skills/game-factory/references/tools.md#outside-guides). The skill fetches these small texts to your computer when a task needs them. Larger tools are installed only with your consent.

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

**[Browse the voice catalog](skills/game-voice-production/references/voice-catalog.md)** by sound, age and language. The [JSON catalog](skills/game-voice-production/references/voice-catalog.json) includes the known model versions and settings for each profile.

Set up the speech models locally. Qwen3-TTS VoiceDesign creates new voices. Qwen3-TTS Base or VoxCPM2 speaks the dialogue. For an important role, [compare both on three lines](skills/game-voice-production/references/casting.md#choose-a-dialogue-model-for-an-important-role). Keep recordings, exported profiles and listening pages in the [private voice library](skills/game-voice-production/references/library.md) outside Git.

## View project status offline

Copy [report.py](skills/game-factory/assets/report.py) into the game's private `.gamefactory/` folder once. From the game root, run `python3 .gamefactory/report.py` (Windows: `py .gamefactory/report.py`). Python 3.9+ is all you need.

Each run reads the current Markdown and writes `.gamefactory/report-current.html`. Open it in a browser to view the report offline. Run the script again after edits and reload the page. **Open folder** and **Select files** let you inspect other sources in the browser without changing the saved report.

To generate the same report directly from this repository, run `python3 skills/game-factory/assets/report.py --project <game-root>`. Keep the script copy and the generated report private, out of Git and out of published builds. Preserve tracked records in the same folder.

- Use `state.md` for a new state page. The viewer also recognizes existing pages such as `status.md`, `resume.md` or any Markdown page with `type: State` in its header. Link to the current roadmap, package index, tasks and findings from the state page. No extra report record is needed.
- The overview shows the documented focus, work in progress, next steps and decisions. Expand a stage for outstanding tasks, prerequisites, associated findings and completed tasks. A linked package index takes precedence over old milestone lists. Stages without task evidence remain unscored.
- For a step-based plan, the viewer reads `Step | Start when | Deliver and demonstrate` and `Step | Depends on | Player outcome`. It expands linked Markdown sections, highlights the step linked by `**Active**` on the state page and keeps findings separate from the schedule. Refresh an older local script by copying the current version again.
- An outlined stage can show a planned step count and a `Batch | Package order` sequence from the roadmap. A preceding sentence beginning with “Provisional” can explain when detailed planning starts. Only actual task records enter the totals.
- The viewer recognizes Markdown checkboxes, labeled work IDs and status tables. It can connect a `Batch | Outcome | Gate` roadmap to a `File | Batch | State` index and `Package | Status | Prerequisite` tables. Counts apply to listed tasks only. Activity outside those sources, external boards, the optional JSON queue and build quality are unknown.

## Install

You need Git, Python 3, Claude Code or Codex, and Linux (also WSL, Windows Subsystem for Linux). Other systems are not tried.

For 3D work, use **Blender 5.2 LTS**. The [Blender workshop](skills/game-factory/references/blender.md) explains how to select a version when several are installed.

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

- [Which model should run the Game Director?](docs/models.md) · [Local usage report](docs/models.md#local-usage-report)
- [Large outside tools](docs/outside-tools.md), for example for sound
- [Outside sources and updates](docs/sources.md)

License: [MIT](LICENSE). Outside projects keep their own licenses, listed in [sources.json](sources.json).

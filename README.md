# Gamefactory

Use these three skills with a coding agent in your game folder. A skill gives the agent instructions, specialist guides and scripts it can use for the task.

| Skill | When to use it | What you get |
|---|---|---|
| [game-factory](skills/game-factory/SKILL.md) | Plan a game, build a playable section or fix a problem | A plan or a changed build, instructions for trying it and a list of untested areas |
| [game-critic](skills/game-critic/SKILL.md) | Get an independent critique or compare builds | A review with observations, priorities and limits. You decide which findings to act on. |
| [game-voice-production](skills/game-voice-production/SKILL.md) | Cast an original voice or generate new dialogue | Voice candidates or new lines from a private profile, with pronunciation and timing checks |

[Install the skills](#install) · [Choose a task](#choose-a-task) · [Give feedback](#steer-by-playing) · [View project status](#view-project-status-offline)

## Choose a task

Start in the game folder. Use `/game-factory` in Claude Code or `$game-factory` in Codex. The same prefix applies to the other two skills. Give the agent the goal, an example of success, what to preserve and where to stop. For an existing game, include the build or launch instructions if the project leaves them open.

| Example request | Expected result |
|---|---|
| `/game-factory Plan a puzzle game for five-minute breaks. One hand, no timer. Planning only.` | A concept, the main risk and a roadmap. Production waits for your go-ahead. |
| `/game-factory Build a tiny playable prototype. Let me rotate tiles to connect two pipes. Stop after one working puzzle.` | A rough game you can try, with a check of the core rule and technical tests. |
| `/game-factory Build the workshop from the agreed plan. Test machines and hand tools together.` | A playable section and a description of the route the agent checked. |
| `/game-factory Make enemies easier to spot in the first room. Keep the difficulty and art style. Compare before and after.` | A focused change and a comparison in the same scene. |
| `/game-factory Show two HUD layouts for the same fight. Preview only.` | Two options to compare before implementation. |
| `/game-factory Continue the approved milestone with our four existing workers and two shared test slots.` | Work divided among the available [standing team](skills/game-factory/references/studio.md#standing-teams) with shared test capacity. |
| `/game-critic Review the opening. What should we keep and what should we change first?` | Findings and reasons. The critic leaves game code and assets alone. If play is blocked, you get a [partial review](skills/game-critic/references/report.md#partial-test). |
| `/game-voice-production Compare original voices for this scene. The speaker has three seconds to sound calm under pressure.` | Candidate readings and a recommendation, including what still needs a listener. |
| `/game-voice-production Use the approved private profile for this role. Record the revised line in German and check that it fits the pause.` | A new audio file and timing results when the profile and runtime are available. |

**Review a change across builds.** Give the critic the same starting point and test conditions each time. Ask it to save the first record explicitly. For example, `/game-critic Benchmark the first round and save the record to .gamefactory/reviews/start.json.` For the next build use `/game-critic Repeat the benchmark from .gamefactory/reviews/start.json. Explain gains and regressions.` You can pass the findings you accept to `game-factory` for repair. [How comparisons work](skills/game-critic/references/benchmark.md#records-and-comparison)

## Work with the Game Director

For a small fix, describe how to reproduce it and which behavior must survive. For a prototype, name the one interaction you want to try. For a larger project, give the Director your target players, platform, available time and spending limit. The Director estimates [what fits the budget](skills/game-factory/references/team.md#can-this-project-fit-the-budget) and shows the direction for your approval.

- **Plan a playable route.** For a puzzle, try one round worth repeating. For a campaign, connect the path from beginning to end. The Director [chooses a build order](skills/game-factory/references/production.md#plan-the-game-in-play-order), [tries the rules on paper](skills/game-factory/references/concept.md#attack-the-rules) and checks a new interaction for [blind spots](skills/game-factory/references/design-checks.md#look-for-blind-spots).
- **Set the quality target.** Confirm a short [quality page](skills/game-factory/references/quality-page.md) with the look and sound of a playable sample. The Director [describes assets](skills/game-factory/references/descriptions.md) before production and arranges an [independent check](skills/game-factory/references/independent-check.md#who-and-when) for costly decisions and finished sections.
- **Try the build.** A [rough preview](skills/game-factory/references/player-feedback.md#rough-or-final) can use temporary art and sound. The Director checks the route, crashes and saved progress, tells you what remains rough or untested and [leaves cosmetic fixes for the final pass](skills/game-factory/WORKFLOW.md#production-priorities).
- **Continue the project.** The Director [works within the agreed scope](skills/game-factory/WORKFLOW.md#keep-working) while the session is active, keeps [open work](skills/game-factory/QUEUE.md) in the game and [saves completed packages](skills/game-factory/references/documentation.md#save-a-recovery-point) where permitted. To resume, ask it to continue from the [current handoff](docs/architecture.md).

## Steer by playing

> Record the first five minutes. I want to see whether I can find the exit without hints. Keep the notes private and let me review them before you change the level.

Ask for a [recorded playtest](skills/game-factory/references/player-feedback.md). Play for 10 to 15 minutes. Press the feedback key, point at the picture and speak or type. Review the remarks, correct the transcript and mark what matters most. Tell the Director what you liked as well as what got in the way.

The recorder keeps the picture and where you pointed. A [browser adapter](skills/game-factory/references/player-feedback.md#adapter) can pause the game and identify the object. In **Picture only** mode you get a still image with the marked position. For a live session, the game can keep running. When sharing a game window, pause it manually if needed. [Choose a recording mode](skills/game-factory/references/player-feedback.md#choose-how-to-connect-the-game) Recordings stay in the session folder. Material the agent reads goes to its service. [Recording privacy](skills/game-factory/references/player-feedback.md#privacy)

The Director looks for the cause across the game and proposes a direction when a change would affect the design. For a [choice between alternatives](skills/game-factory/references/decisions.md), open the local page, click, comment and paste the copied answer into the terminal.

For a release or complete review the Director [compares planned content with actual play](skills/game-factory/references/acceptance.md#verify-playable-coverage). The [optional checker](skills/game-factory/RECORDS.md#playable-coverage) flags gaps in the supplied records. Human play tells you whether a decision feels fair, a route makes sense or another round is worth playing.

## Prepare a voice

Give the agent the approved text, language, who speaks to whom, the word that matters and how many seconds are available. For example, a guard has two seconds to warn a friend without alerting anyone else. Include the preceding line if it changes the delivery.

**[Browse the voice catalog](skills/game-voice-production/references/voice-catalog.md)** by sound, age and language. The [JSON catalog](skills/game-voice-production/references/voice-catalog.json) includes the known model versions and settings for each profile.

The public catalog contains descriptions and settings. To reuse an exact voice, you need its authorized private profile or exported bundle and the matching local runtime. See [how to choose a profile](skills/game-voice-production/references/library.md#choose-a-profile). Set up the [speech runtime](skills/game-voice-production/references/library.md#generate-new-words) locally. Qwen3-TTS VoiceDesign creates new voices. Qwen3-TTS Base or VoxCPM2 speaks the dialogue. For an important role, [compare both on three lines](skills/game-voice-production/references/casting.md#choose-a-dialogue-model-for-an-important-role). Keep recordings, exported profiles and listening pages in the [private voice library](skills/game-voice-production/references/library.md) outside Git.

## Install

Use Git and a coding agent that can load skills. Python 3.9+ runs the project report and setup. Choose Python 3.10+ for the full set of helpers. The examples below use a Linux shell, including WSL (Windows Subsystem for Linux). Keep all three skill folders together so they can share guides and scripts.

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

Start a new session in your game folder and [try a request](#choose-a-task). The skills reply in your language. Code comments, project documentation, agent instructions and `.gamefactory/` files are written in English, unless your project's own instructions [name another language](skills/game-factory/references/documentation.md#language). Game text is in the language you ask for. `git pull` in the clone updates them.

## Optional tools

For 3D work, use **Blender 5.2 LTS**. The [Blender workshop](skills/game-factory/references/blender.md) explains how to select a version when several are installed.

For visual work, supply references or tell the agent which image tools it may use. If no image source is available, the Director can explain what is missing and ask whether to proceed with a simpler preview.

Some tasks use [outside guides](skills/game-factory/references/tools.md#outside-guides). The agent fetches small text guides on demand. [Large tools](docs/outside-tools.md) require your consent.

## Working files

Run these commands from the root of the clone. Replace `FOLDER` with a storage location outside Git, `REPO` with the game repository path and `GAME` with its short identifier. Choose a storage folder once with `python3 tools/setup.py path FOLDER`. [Run disposable jobs or keep material for review](skills/game-factory/references/documentation.md#manage-temporary-files) under `work/GAME/`. See what takes space and why it stays with `python3 -B skills/game-factory/scripts/cleanup.py list REPO --game GAME`. Listing deletes nothing.

## View project status offline

Ask the Director to generate a report from the game plan, or run the viewer yourself. It shows the documented focus and open decisions.

Copy [report.py](skills/game-factory/assets/report.py) into the game's private `.gamefactory/` folder once. From the game root, run `python3 .gamefactory/report.py` (Windows: `py .gamefactory/report.py`). Python 3.9+ is all you need.

Each run reads the current Markdown and writes `.gamefactory/report-current.html`. Open it in a browser to view the report offline. Run the script again after edits and reload the page. **Open folder** and **Select files** let you inspect other sources in the browser without changing the saved report.

To generate the same report directly from this repository, run `python3 skills/game-factory/assets/report.py --project "/path/to/game"`. Keep the script copy and the generated report private, out of Git and out of published builds. Preserve tracked records in the same folder.

- Use `state.md` for a new state page. The viewer also recognizes existing pages such as `status.md`, `resume.md` or any Markdown page with `type: State` in its header. Link to the current roadmap, package index, tasks and findings from the state page. No extra report record is needed.
- The overview shows the documented focus, work in progress, next steps and decisions. Expand a stage for outstanding tasks, prerequisites, associated findings and completed tasks. A linked package index takes precedence over old milestone lists. Stages without task evidence remain unscored.
- For a step-based plan, the viewer reads `Step | Start when | Deliver and demonstrate` and `Step | Depends on | Player outcome`. It expands linked Markdown sections, highlights the step linked by `**Active**` on the state page and keeps findings separate from the schedule. Refresh an older local script by copying the current version again.
- An outlined stage can show a planned step count and a `Batch | Package order` sequence from the roadmap. A preceding sentence beginning with “Provisional” can explain when detailed planning starts. Only actual task records enter the totals.
- The viewer recognizes Markdown checkboxes, labeled work IDs and status tables. It can connect a `Batch | Outcome | Gate` roadmap to a `File | Batch | State` index and `Package | Status | Prerequisite` tables. Counts apply to listed tasks only. Activity outside those sources, external boards, the optional JSON queue and build quality are unknown.

## What belongs where

This repository owns reusable skills, methods, checks and known limits. Your game repository owns style, assets, licenses, tasks, measurements and decisions. What the skills write for themselves goes into its `.gamefactory/` folder; without the skills you can ignore it. Gamefactory does not own outside tools, AI models or agent programs. A game's own rules come first. Its working instructions never require Gamefactory and never point to a neighboring folder, because that folder is missing on other computers. They may hold [one short hint](skills/game-factory/references/documentation.md#one-entry-point-in-the-game):

> Only if a Gamefactory skill (`game-*`) is active: project details and settings for it are in `.gamefactory/`. Otherwise do not read that folder.

## Further reading

- [Which model should run the Game Director?](docs/models.md) · [Local usage report](docs/models.md#local-usage-report)
- [Large outside tools](docs/outside-tools.md), for example for sound
- [Outside sources and updates for maintainers](docs/sources.md)

License: [MIT](LICENSE). Outside projects keep their own licenses, listed in [sources.json](sources.json).

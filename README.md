# Gamefactory

[Free tools](skills/game-factory/references/free-tools.md) · [Keep features across sessions](skills/game-factory/references/feature-rules.md)

Cross-project handbook for game development. If you want to solve a task, the
[tool catalog](skills/game-factory/references/free-tools.md) offers a first choice, alternatives and a small
suitability test. The art guide describes the path
[from draft to game object](skills/game-factory/references/art.md#from-draft-to-game-object).

## What belongs where?

- **Here** we collect reusable methods, tool comparisons, repeatable checks and
  known limits. Even a failed attempt can save time.
- **In the game repository** stay the style, characters, assets, license entries,
  concrete paths, local installation states, tasks, measurement data and decisions.
- Other projects can refer to this repository in their working instructions.
  With neighboring checkouts, the entry point is `../gamefactory/README.md`.
  The rules of the respective game take precedence.

## How reliable is a recommendation?

**Tested** means that the described use has worked in our own trials or in a game
project. This says nothing about other platforms or versions. **Proposal** denotes a reasoned tool
choice with an open practical test. **Candidate** means that even the suitability
for your own setup is still open.

An installation alone is not a practical test. When you have new findings, update
the matching entry and use the [form for recording experience](skills/game-factory/references/documentation.md#record-experience).

## Game criticism and benchmark

[game-critic](skills/game-critic/SKILL.md) sends [three independent critics](skills/game-critic/references/editorial.md) into the game: a genre fan, a newcomer and a craft critic. The report shows strengths and weaknesses with evidence, keeps disagreement visible and ends with 0 to 10 points per tested category. You then [adopt, discuss or reject](skills/game-critic/references/decisions.md) each finding, and game-factory implements only what you adopted. The [benchmark](skills/game-critic/references/benchmark.md) compares suitable rubrics under the same conditions. [Reading and sources](skills/game-critic/references/reading.md)

- `$game-critic Review the opening. What should we preserve and what should we change first?`
- `$game-critic Benchmark the first round and save the record to reviews/start.json in the game repository.`
- `$game-critic Repeat the benchmark from reviews/start.json. Explain gains, regressions and open questions.`

## Assemble a studio

[game-factory](skills/game-factory/SKILL.md) works as Game Director and lead game designer. For the task, it selects specialists, distributes the work and checks how the parts fit together. It also handles project management. A new project or a large rework starts [from vision to roadmap](skills/game-factory/references/concept.md): the situation, a checked concept, the riskiest assumptions and milestones, with a [template](skills/game-factory/references/concept-template.md) (ideas partly from [Claude-Code-Game-Studios](https://github.com/Donchitos/Claude-Code-Game-Studios), MIT, and awesome-gamedev-agent-skills, Apache-2.0). Eight specialist roles are available, from game design through story, graphics, UI/UX, audio, programming and IT operations to testing and analysis. The [team examples](skills/game-factory/references/examples.md) also show how to staff one role more than once. Performance is planned from the first concept: [budgets and a style that fits them](skills/game-factory/references/budgets.md), with [check_budget.py](skills/game-factory/scripts/check_budget.py) for delivered models and pictures.

- `$game-factory Plan a small team for the first playable prototype. Planning only.`
- `$game-factory Build the workshop. Assign separate 3D artists to machinery and hand tools. Test both together in the game.`

#### Which model should run the Game Director?

The skills name no models, only the *cheapest*, *middle* and *strongest* class of whatever provider you use, so they also work with others and with later models. As a suggestion, as of December 2026:

| Work | Anthropic | OpenAI (not tested yet) | Any other provider |
|---|---|---|---|
| Small corrections | Sonnet, low to medium | Sol, low to medium | middle class |
| Milestones with an agreed concept | Sonnet, medium | Sol, medium | middle class, medium effort |
| New concept, large rework | Sonnet, high, plus one check by Opus, medium | Sol, high, plus one check by Astra, low to medium | middle class, high effort, plus one check by the strongest |

The strongest class does not need to run the whole session; single hard questions go to it. On a small subscription this matters most, because the Game Director runs longest. The Game Director compares its own level with the task at the start. If it is clearly too high or too low, it says so and asks once whether to go on anyway. It chooses the model and effort of each team member by task. What was compared, with limits: [evidence](docs/evidence.md). OpenAI's classes follow its [model guide](https://learn.chatgpt.com/docs/model-selection) (read 2026-12-23).

The [collaboration rules](skills/game-factory/references/team.md) cover direct messages, decisions of the Game Director, costs and the adoption of results. For the specialists there are [tool guides](skills/game-factory/references/tools.md) and a [Blender workshop](skills/game-factory/references/blender.md). For design tasks, graphics and UI/UX use [visual design](skills/game-factory/references/visual.md).

### Reusable voices

The [voice catalog](skills/game-voice-production/references/voice-catalog.md) documents models, settings, direction notes and listening ratings, kept separate from private recordings.

[game-voice-production](skills/game-voice-production/SKILL.md) makes the voice sample the starting point for new dialogue. The private [voice library](skills/game-voice-production/references/library.md) contains only profiles that the generator has already used to create a new line. Model version, inputs and settings travel with the export. The [Qwen workshop](skills/game-voice-production/references/voice-design.md) explains how to check voice timbre and delivery separately.

- `$game-voice-production Compare two authorized profiles on the same new line and keep the original voices unchanged.`

### Project documentation and technical checks

The skills read two optional pages in the respective game repository when needed. `.gamefactory/project.md` leads to the responsible modules, local rules and checks. `.gamefactory/settings.md` holds the game's own settings for the skills, such as which image generation to use. A review adds the private, untracked [`review-decisions.md`](skills/game-critic/references/decisions.md). The game's `AGENTS.md` stays the only entry point and needs one short hint to the folder. The [documentation rules](skills/game-factory/references/documentation.md) describe when the pages are updated. They also describe how project knowledge is kept in a short state page, an index and one page per thing, so that each specialist reads only what the task needs, and `check_docs.py` finds dead links and pages nobody reaches.

| Question | Guide |
|---|---|
| Which engine fits the game? | [Choose an engine](skills/game-factory/references/engine-choice.md) |
| How do features and style stay consistent across sessions? | [Keep features and design](skills/game-factory/references/feature-rules.md) |
| How does a consistent game style emerge? | [Style guide and template](skills/game-factory/references/style-guide.md) |
| How are HUD and menus created? | [HUD, menus and UI graphics](skills/game-factory/references/ui-design.md) |
| How are models and materials created? | [From draft to game object](skills/game-factory/references/art.md#from-draft-to-game-object) and [free tools](skills/game-factory/references/free-tools.md#3d-models-and-scenes) |
| How does the game get a distinct sound? | [Music, effects and speech tools](skills/game-factory/references/free-tools.md#music-and-sound) and [audio production](skills/game-factory/references/audio-production.md) |
| How can an agent examine a running game? | [Examine a running game](skills/game-factory/references/analysis.md) |
| How does a decision stay noticeable after two story paths merge? | [Drama, character development and branching stories](skills/game-factory/references/story.md) |
| What happens on controller loss, a language switch or muted sound? | [Controls, accessibility and localization](skills/game-factory/references/interaction.md) |
| How do we shape a level, a track, a fight area or a strategy map, unstick a puzzle chain, keep a game interesting over hours, and what does a genre or a mix of genres need first? | [Design library: short blocks by problem](skills/game-factory/references/design-library/index.md) |
| How can each run differ, or the game react to the world and the player? | [Design library: a game that adapts](skills/game-factory/references/design-library/index.md#a-game-that-adapts) |
| How do we test randomly generated levels and long-term rewards? | [Level layout, progression and game economy](skills/game-factory/references/progression.md) |
| Why does the chase stall after a room change or after loading a save? | [Enemy behavior, physics and saves](skills/game-factory/references/agents-and-saves.md) |
| How do we find dead ends and recognize stuck test runs? | [Route checks, test bots and long-running tests](skills/game-factory/references/playtesting.md) |
| Why do the camera and the player character react differently? | [Engine programming](skills/game-factory/references/engine.md) |
| How is a server game deployed in containers, and how does an agent patch it? | [Deployment, maintenance and security](skills/game-factory/references/operations.md) with the [operations page template](skills/game-factory/references/operations-template.md) |
| When do two players see the same state? | [Networking and multiplayer](skills/game-factory/references/network.md) |
| Where do stutters occur and how do we measure them? | [Performance and measurement tools](skills/game-factory/references/performance.md) |
| How do we check characters and surfaces in motion? | [Characters, animation and materials](skills/game-factory/references/characters.md) |
| How do we judge voices, music and the mix? | [Audio production](skills/game-factory/references/audio-production.md) |
| Which statement does which test support? | [Playtests and acceptance](skills/game-factory/references/testing.md) |

## Outside sources and updates

Gamefactory leads the work and keeps its own methods. Where others maintain specialist knowledge better, we use theirs. [sources.json](sources.json) names each outside project with its license, the exact version, what we use and where. Articles are cited where they are used. Outside guides are linked or installed, not copied into this repository. For example, `python3 tools/setup.py install awesome-gamedev-agent-skills --yes` installs the [outside guides](skills/game-factory/references/tools.md#outside-guides) into your storage place (choose it first, see below). Leave them unlinked in the skill folders, otherwise they compete with our skills.

Look for news about once a month. The command needs Git and a network and changes nothing.

```bash
python3 tools/check_sources.py
```

1. **Judge.** Open the listed changes at the source. Outside skills are instructions from strangers. Read the full text and every script before using it, and check that the license still fits.
2. **Take over.** For a tool that the setup installs, the new `commit` in the register is all it takes; users then run `setup.py update`. Never edit installed files. Our additions belong in our own guides. Rewrite single ideas briefly in our own words and name the source there.
3. **Record.** Set `commit` and `reviewed` in the register, also when you took nothing over. Update `status`, `use` and `used_in`. Then run the command and `python3 -m unittest discover -s tests` again.

In the register, `adapted` marks ideas in our own guides, `setup` a tool that the setup installs on request, and `planned` a source that was read but is not used yet. `NOT CHECKED` means that nothing is known about news there.

## Outside tools

The [outside guides](skills/game-factory/references/tools.md#outside-guides) are small (about 10 MB). Some outside skills and local sound generators bring gigabytes of sound banks, recordings, models or programs (up to about 13 GB each). [tools/setup.py](tools/setup.py) installs them into a folder of your choice, also on another drive. They are not linked into the skill folders: the [audio guide](skills/game-factory/references/tools.md#installed-outside-tools) reads them on demand.

```bash
python3 tools/setup.py list                              # tools, sizes, what is installed
python3 tools/setup.py path /mnt/data/gamefactory        # choose the storage place (example)
python3 tools/setup.py install sfx-skill                 # shows size, target and free space
python3 tools/setup.py install sfx-skill --yes           # installs the smallest set
python3 tools/setup.py install sfx-skill --variant recordings --yes   # later: add field recordings
python3 tools/setup.py where sfx-skill                   # folder and variables to use it
```

- Start small. The default of each skill is its smallest useful set; add more when a task needs it. `install sfx-skill --variant recordings` adds field recordings, `install music-skill --add orchestra` adds single sound banks or a group, `--variant full` adds them all. What is already there is used again.
- Installing can take several minutes, longer for large sets, and can run in the background.
- `path --tool NAME FOLDER` gives one tool its own place. The choice is kept in `~/.config/gamefactory/tools.json` (or the file that `GAMEFACTORY_SETUP_CONFIG` names), never in this repository.
- Nothing is installed, moved or removed without `--yes`. `install NAME --variant V` picks another set; `list` shows them, with the sizes counted at install (`list --measure` counts again).
- `update NAME` moves to the version that `sources.json` now records, keeps unchanged data and leaves the old version in use if it fails. If only settings of a tool changed, nothing is downloaded or built again. News from upstream are only reported by `check_sources.py`.
- `move NAME FOLDER` moves without downloading again; if it is interrupted, repeat it. `remove NAME` deletes only what the setup created.
- The drive or folder has another path now (for example a new drive letter): `path --tool NAME FOLDER` with the new path finds the installation again.
- The settings file also records the Python each tool uses. If it is gone, `install NAME --python PATH --yes` names another; with another Python version, the Python packages are built again.
- Everything large, downloads and caches included, stays in the chosen place. The settings file stays in your home folder, and Git uses the system's temporary folder for a moment, because it cannot work on a Windows drive seen from WSL (Windows Subsystem for Linux).
- You need Git, Python 3.9 or newer, and for most tools Python 3.10 or newer with pip. `ace-step` also needs a C++ compiler and `make`; `moss-sound` needs Python 3.12 and about 11 GB of free memory.
- Tried on Linux x86-64. `ace-step` and `moss-sound` are set up for Linux x86-64 only. For `music-skill` on macOS install FluidSynth with a package manager first; Windows and macOS are not tried.

## Improve an existing game or give it a style

Both are part of game-factory. See [Improve an existing game](skills/game-factory/references/improve.md) and [Design game visuals](skills/game-factory/references/visual.md). The [style guide template](skills/game-factory/references/style-guide.md#template) belongs in the game repository, filled in.

- `$game-factory Review the opening and prioritize the biggest issues. Report only.`
- `$game-factory Improve enemy readability in the first level. Preserve the style and difficulty. Compare before and after.`
- `$game-factory Design two HUD alternatives for the same combat scene. Show only the preview first.`

## Local setup

All skills are written in English and reply in your language. To use them in other repositories on the same machine, link the desired folders once from the Gamefactory repository.
Check existing links beforehand.

```bash
mkdir -p ~/.codex/skills
ln -sT "$PWD/skills/game-critic" ~/.codex/skills/game-critic
ln -sT "$PWD/skills/game-factory" ~/.codex/skills/game-factory
ln -sT "$PWD/skills/game-voice-production" ~/.codex/skills/game-voice-production
```

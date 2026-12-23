# Tool practice by role

Use the section for the assigned work. Match the project's toolchain, versions and target platform. Check that the chosen tool can actually run and that its output can be opened or heard. A linked manual is a reference, never evidence of a local installation. Use a disposable sample first. Preserve sources, import settings and the command or editor steps that reproduced the result. Name the limitation when a step needs a human or an unavailable tool.

## Stored outside guides

The Gamefactory repository keeps unchanged copies of seventeen guides from another project. Their paths start at the repository root. The root is two levels above the resolved skill directory (the real folder behind the installed link). If `third_party/` is missing there, use our sections and report the gap.

Read the outside guide together with the section of ours named beside it in your role below.

- The game project's own rules come first, before our guides and the outside ones.
- A loudness target applies to the whole mix, for example a few minutes of play. Do not set each sound file to that number.
- Hit-stop is a short freeze when a hit lands. If a server or a fixed rate drives the simulation, freeze only what is displayed. Do not change the game's time scale.
- The outside guides name more skills, for example `godot-audio`, `game-ui-ux`, `godot-2d-movement`, `camera-systems` or `unity-navmesh`. Apart from `audio-design`, `game-feel`, `level-design`, `performance-optimization`, `physics-tuning`, `fps-shooter`, `platformer`, `rpg`, `roguelike`, `survival-crafting`, `card-game`, `tower-defense`, `puzzle`, `visual-novel`, `game-ai`, `ai-behavior-trees-utility-ai` and `procedural-gen`, they are **not included**. Do not search for them.
- The two AI guides (`game-ai`, `ai-behavior-trees-utility-ai`) give structure and code, not behavior that plays well: their example attack hits without warning. Use the [blocks](design-library/index.md#characters-the-game-controls) for that. Before copying code: take random numbers from the game's seeded generator, move characters every physics tick even if they decide less often, do not repeat their softmax choice every tick (it keeps no commitment), and add the hearing sensor to the group that sounds are sent to.
- The guides `rpg`, `roguelike`, `survival-crafting` and `card-game` give data shapes, code and tests. Their pacing, price and probability numbers are starting guesses. Two traps: read the role-playing reference's push and pop of modifiers as add and remove by source, not as a stack; the survival reference's example hunger rate empties in about 100 seconds, so size rates from the game's day length instead.
- The tower defense guide brings a wave checker. It models one tower type and no range, slow or splash. Read its whole table, not the first error: its example "growth 1.25 walls by wave 2" misses there by only one percent, because only whole towers can be bought; with 400 starting gold instead of 300 the first wall comes at wave 8 (calculated 2026-12-23).
- The generation guide (`procedural-gen`) covers maps, terrain and drop tables, not tasks or rewards. It seeds a system or chunk from the next draw of a shared stream, so a new system or another visiting order changes the rest: make each seed from run seed and name. Its sweep tests only repeatability and connected floor, and its step for rejecting and regenerating names no retry limit or fallback: keep the promises and fallback of [Levels, tasks and rewards from parts](design-library/assembled-content.md).
- The `puzzle` guide covers board rules, undo and solvers, not puzzle chains or falling blocks. Treat undo as a design choice. A solver's effort is not how hard people find a level, and its dead squares miss boxes that block each other.
- The `visual-novel` guide covers routes, saves and reading comforts, not writing: for that use [playable drama](story.md). How often a choice should come and where routes lock are guesses. Its typewriter example shows nothing at speed 0 until a press; treat 0 as instant.
- The asset and time limits in the performance guide are its authors' guesses. Set the game's own limits with [Performance budgets](budgets.md).
- If `ffmpeg` or another tool that a guide uses is missing, name the gap. Do not report a measurement that you did not take.

## Installed outside tools

Some outside skills need gigabytes of programs and recordings, so they are not stored in the repository. `tools/setup.py` in the Gamefactory repository installs them into a storage place that the user chose, and shows their sizes first. Run it from the repository root.

| Tool | Use | Strong at | Weak at | Load |
|---|---|---|---|---|
| `sfx-skill` | Sound effects, ambience loops, interface sounds, wordless character voices | Exact control, matching variants, repeatable results | Sounds for which neither a recording nor a recipe fits | Light |
| `music-skill` | Title theme, game loops, calm and combat layers | Editable notes, loops, layers of one theme | Needs composing work; no singing from a text | Light; large sound banks |
| `moss-sound` | A sound effect from a text description | Unusual sounds, raw material for layers | Small targeted changes, matching variants | Heavy: much memory, made for a fast graphics card |
| `ace-step` | A whole track or song from a text description | Mood drafts, radio songs with singing | Changing single notes; not made to loop | Medium to heavy, faster with a graphics card |

How long a generator takes depends on processor, memory, graphics card and settings: a sound that takes many minutes on one computer can be done far sooner on another. This setup installs both generators for the processor only; the projects themselves also support graphics cards, which would need an installation of its own. So choose by three things: what the assignment needs, one measured piece on this computer, and what the user accepts (see [long computations](production.md#long-computations)). Where a generator is slow, keep it for special sounds that the script tools cannot make; where it is fast, it may be a normal tool.

1. Run `python3 tools/setup.py where <tool>`. It prints the folder of the skill, the Python to use and the environment variables to set. Then read the `SKILL.md` there and follow it for this assignment.
2. Not installed: say what the tool would add and how large it is (`python3 tools/setup.py list`), and offer it. Say that installing can take several minutes, longer for large sets, and can run in the background. Never install, update, move or remove it without the user's consent. Without it, go on with the means at hand and name the gap.
3. Start with what is installed. The default is the smallest set: `sfx-skill` without recordings (`synth`), `music-skill` with one General MIDI bank and the Surge XT synthesizer (`small`). Offer a larger part only when you tried the small one and can say what it lacks for this task, and name what the larger one adds. Recordings: `install sfx-skill --variant recordings`. Single sound banks or a group (`world`, `orchestra`, `band`): `install music-skill --add orchestra`. All banks: `--variant full`. What is already there is used again. Where the tool itself names a command of its own to install a bank, use the setup instead, so that it lands in the storage place.
4. The game project's rules come first, then our guides, then the tool's. Finished sounds, their sources (project files, scripts, recorded takes) and your notes belong in the game repository; working renders go to `work/<game>/<task>/` in the [storage place](documentation.md#put-large-files-in-the-storage-place). Never write into the tool folder.
5. The scripts measure level, peaks and silence. Only a person can judge how it sounds: hand over a sample to listen to and leave that open. For generated sound, also keep the description, the seed and the model version with the asset, and listen for passages that resemble a known work.

The setup says that a storage place is not there, because the drive or folder has another path now: `python3 tools/setup.py path --tool <tool> FOLDER` with the new path. A tool's Python is gone: `python3 tools/setup.py install <tool> --python PATH --yes`, with the user's consent.

The two generators have no skill of their own. Run them with the variables that `where` prints, in a folder of your work (not in the tool folder).

A track with `ace-step`: a first program plans it, a second one renders it.

```bash
cat > request.json <<'END'
{"lm_model": "acestep-5Hz-lm-1.7B-Q8_0.gguf", "synth_model": "acestep-v15-turbo-Q8_0.gguf",
 "caption": "tense combat music, driving bass, punchy drums, instrumental", "lyrics": "[Instrumental]",
 "duration": 20, "seed": 7, "inference_steps": 8, "guidance_scale": 1.0, "shift": 3.0, "output_format": "wav16"}
END
"$ACESTEP_BIN/ace-lm" --models "$ACESTEP_MODELS" --request request.json      # writes request0.json
"$ACESTEP_BIN/ace-synth" --models "$ACESTEP_MODELS" --request request0.json  # writes request00.wav
```

The result is raised to full scale: lower it in the game or before mixing.

A sound with `moss-sound`, where `python3.12` stands for the Python that `where` prints:

```bash
python3.12 "$MOSS_RUNNER" "a heavy iron gate slams shut in a stone courtyard" gate.wav --seconds 3 --steps 30
```

For a `surge` layer or a sampled instrument in `sfx-skill`, install `music-skill` too. Then run the sound-effects scripts with the Python of `music-skill` (not that of `sfx-skill`: compiled packages of two Python versions do not mix), set all variables that `where music-skill` prints, add only `SFX_SKILL_LIBRARY` and `SFX_SKILL_FFMPEG` from `where sfx-skill`, and pass the skill folder of `music-skill` with `--music-skill`. A `surge` layer is recorded once, with `--record-takes`:

```bash
python3.12 "$SFX/scripts/sfx.py" render sounds.json --output out --music-skill "$MUSIC" --record-takes
```

Here `python3.12` stands for that Python, and `$SFX` and `$MUSIC` for the two skill folders that `where` prints.

## Game Design

- Level: `third_party/awesome-gamedev-agent-skills/skills/disciplines/level-design/SKILL.md` with [Level design](design.md#level-design).
- Shooter weapon or fight: `third_party/awesome-gamedev-agent-skills/skills/genres/fps-shooter/SKILL.md` with [Game mechanics](design.md#game-mechanics) and [Encounter design](design.md#encounter-design).
- Generated map, terrain or drop table: `third_party/awesome-gamedev-agent-skills/skills/disciplines/procedural-gen/SKILL.md` with [Procedural levels](progression.md) and [Levels, tasks and rewards from parts](design-library/assembled-content.md).
- Platformer jump and movement feel: `third_party/awesome-gamedev-agent-skills/skills/genres/platformer/SKILL.md` with [Game mechanics](design.md#game-mechanics).
- Character growth, stats and quests: `third_party/awesome-gamedev-agent-skills/skills/genres/rpg/SKILL.md`; runs and seeds: `third_party/awesome-gamedev-agent-skills/skills/genres/roguelike/SKILL.md`; needs and crafting: `third_party/awesome-gamedev-agent-skills/skills/genres/survival-crafting/SKILL.md`; cards: `third_party/awesome-gamedev-agent-skills/skills/genres/card-game/SKILL.md`; tower defense paths, waves, targeting and gold: `third_party/awesome-gamedev-agent-skills/skills/genres/tower-defense/SKILL.md`; board puzzles: `third_party/awesome-gamedev-agent-skills/skills/genres/puzzle/SKILL.md`; visual novels: `third_party/awesome-gamedev-agent-skills/skills/genres/visual-novel/SKILL.md`. With [progression](progression.md) and the [design blocks](design-library/index.md#progress-over-hours).

### Godot CSG for layout and encounter timing

- Start from the controller's actual capsule, acceleration, jump, turning radius and camera. Set a reference door, step, cover height and sightline. Build a route from additive boxes with subtractive openings in a small [CSG scene](https://docs.godotengine.org/en/stable/tutorials/3d/csg_tools.html). Check the order of boolean operations and enable collision where the controller needs it.
- Run the same route at walking speed, in a sprint and while retreating. Mark the first frame where a threat is legible, the last frame to react and the time it takes to reach safety. Move one wall or cue, then repeat. Separate movement difficulty from failure to see the route.
- Preserve the editable blockout. Recheck collision, navigation, cover height and lines of fire after the art pass.

### Python for balance

Build a small table of state, possible actions, costs, rewards and observed outcomes. Compare the same set of scenarios for each strategy. In Python, isolate [random generators](https://docs.python.org/3/library/random.html) per subsystem and record the runtime and seeds. If strategies consume different numbers of draws, replay the same external events by turn instead of assuming equal seeds imply equal conditions. Include guaranteed bad openings. Report failures, recovery time and extreme cases alongside medians. Replay a surprising case in the actual game before tuning it.

## Story

### ink and Inky for branching dialogue

Use [ink's writing guide](https://github.com/inkle/ink/blob/master/Documentation/WritingWithInk.md). Model a scene as named knots, choices and diverts. Record knowledge separately from quest completion. A choice can reveal a clue without completing a task. Keep permanent state in declared variables and distinguish one-time choices from repeatable questions. Example for an isolated story test.

```ink
VAR knows_tide = false
-> dock

=== dock ===
* {not knows_tide} [Read the tide chart.]
    ~ knows_tide = true
    High water at dawn.
    -> dock
+ [Ask for a crossing.]
    {knows_tide:Come back at dawn.|Check the board first.}
    -> END
```

Preview the short route and the informed route separately. Then test leaving, returning, saving, restoring and skipping in the host game. Trace the exact point where the game and dialogue exchange state. Give Audio stable line IDs, pronunciation, intent and permitted interruptions. Keep IDs outside the translated line text.

### Krita for storyboards

Use a [file layer](https://docs.krita.org/en/reference_manual/layers_and_masks/file_layers.html) for a shared background and separate character, action and framing layers. On the [animation timeline](https://docs.krita.org/en/reference_manual/dockers/animation_timeline.html), block key poses, hold frames for reading and time the cut back to control. Step through with sound off. Check whether eye direction and screen position carry across cuts. Preview the actual subtitle area with the longest line.

## Art

- Hit feedback: `third_party/awesome-gamedev-agent-skills/skills/disciplines/game-feel/SKILL.md` with [Visual effects](art.md#visual-effects).
- Flat-looking Godot scene: [lighting order](art.md#light-a-flat-looking-godot-scene).

For modeling, materials, animation and glTF handoff, use the [Blender workshop](blender.md). For designs, model sheets and the handover to the modeler, use [Reference pictures and handover](reference-art.md). For concept work and UI, apply game-design-visual when available.

### Krita for textures and sprites

- Keep silhouette, flat color, surface detail, wear and lighting studies separate. Author albedo without directional shadows when the engine will light it. Use a grayscale check for value separation and the intended palette for the final assessment.
- For a tile, offset or wrap the canvas and repair boundaries in both directions. Use the [clone brush](https://docs.krita.org/en/reference_manual/brushes/brush_engines/clone_engine.html) with several source patches. Test a 3×3 repetition at near and far scale. A seamless edge can still reveal a strong repeated stain.
- For sprites, hold the contact point constant and use onion skinning around planted feet. Inspect the atlas at native size, on light and dark backgrounds, then at the smallest supported scale with the game's filtering. Check for color bleeding from transparent edges and neighboring atlas cells.

### ImageMagick 7 for consistent inspection

Run on scratch copies with fresh output paths. The first example makes a comparison sheet. The second counts changed pixels between equal-sized images and writes a difference image. A comparison exit code of 1 indicates a difference. Investigate execution errors separately.

```sh
magick montage before.png after.png -tile 2x1 -geometry '480x360+6+6' sheet.png
magick compare -metric AE before.png after.png difference.png
```

Inspect the images. Camera drift, font rasterization, film grain and random particles can dominate the count. Freeze these for a controlled comparison, then inspect movement again in normal play.

## UI/UX

### Inkscape and in-engine layout

Draw the icon in the smallest target grid. Align straight strokes to the final pixel grid and balance optical weight by eye. Use a common page box for state variants. [Page and selection exports](https://inkscape-manuals.readthedocs.io/en/latest/export-png.html) can produce different padding. Verify that focus and disabled variants keep the same apparent center. Preserve SVG sources and test the actual rasterized result.

In Godot use [anchors and offsets](https://docs.godotengine.org/en/stable/tutorials/ui/size_and_anchors.html) for placement relative to the parent. Let containers manage their children. Trace [focus neighbors](https://docs.godotengine.org/en/stable/tutorials/ui/gui_navigation.html) through the first action, last item, disabled control, modal and return. Supply initial focus when opening a screen. Change bindings and verify that prompts, help and actions use the same live value. For browser games, use the Playwright workflow below including a screenshot of the rendered UI.

## Audio

- Mix, ducking, loudness or adaptive music: `third_party/awesome-gamedev-agent-skills/skills/disciplines/audio-design/SKILL.md` with [Godot for the mix](#godot-for-the-mix) below and [Audio production](audio-production.md).

### LMMS for music that reacts to play

Write a short original motif in the [Piano Roll](https://docs.lmms.io/user-manual/3-navigating-lmms/piano-roll). Vary note length, accents and instrumentation before adding more layers. Build calm and urgent arrangements on the same downbeat and harmonic grid for vertical mixing. Use [automation](https://docs.lmms.io/user-manual/3-navigating-lmms/automation) for transitions. Check the first and last values of looping envelopes.

Export synchronized stems with the same start, length and sample rate. For a steady tempo, compute loop length in seconds as beats × 60 / BPM in matching beat units. Inspect the actual sample boundaries. Preserve reverb tails on a separate layer or wrap them deliberately. Listen across repeated seams and trigger transitions near both sides of the beat. Check that restarting a cue cannot stack duplicate voices.

### Audacity for dialogue and effects

1. Preserve raw takes. Add [region labels](https://manual.audacityteam.org/man/creating_and_selecting_labels.html) with line ID and take. Compare alternatives at matched loudness with the surrounding line. For effects, separate transient, body and tail so repeated impacts vary without losing identity.
2. Switch between waveform and [spectrogram](https://manual.audacityteam.org/man/spectrogram_view.html). Short analysis windows reveal brief clicks. Longer windows resolve closely spaced tones. For steady noise, capture an isolated noise profile and listen to the [residue](https://manual.audacityteam.org/man/noise_reduction.html) before committing processing. Back off if consonants or breath disappear.
3. Trim at safe boundaries with short fades where needed. Keep edit masters lossless. Verify exported duration, clip start, peak headroom and consistent naming. Listen on speakers and headphones when available. Without audio access deliver technical findings and leave performance judgments open.

### Godot for the mix

Trace each sound through its [bus](https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html) to Master and meter the loudest overlap. Give ducking a defined recovery path. Trigger interruption, pause, reload and rapid repeat. Verify that gain returns correctly, critical cues stay audible and the player's volume choices persist. Check [stream and playback behavior](https://docs.godotengine.org/en/stable/tutorials/audio/audio_streams.html) after actual import.

## Programming

- Hit feedback: `third_party/awesome-gamedev-agent-skills/skills/disciplines/game-feel/SKILL.md` with [Godot simulation, animation and rendering](#godot-simulation-animation-and-rendering).
- Shooter weapon: `third_party/awesome-gamedev-agent-skills/skills/genres/fps-shooter/SKILL.md` with [Godot simulation, animation and rendering](#godot-simulation-animation-and-rendering) and, for several players, [Network and multiplayer](network.md).
- Enemies and other characters: `third_party/awesome-gamedev-agent-skills/skills/disciplines/game-ai/SKILL.md` and `third_party/awesome-gamedev-agent-skills/skills/disciplines/ai-behavior-trees-utility-ai/SKILL.md` with [Enemy behavior, physics and saved worlds](agents-and-saves.md) and the [design blocks](design-library/index.md#characters-the-game-controls).

- Frame rate, stutter or profiling: `third_party/awesome-gamedev-agent-skills/skills/disciplines/performance-optimization/SKILL.md` with [Performance budgets](budgets.md) and [Performance investigation](performance.md).
- Jitter, tunnelling or frame-rate dependent physics: `third_party/awesome-gamedev-agent-skills/skills/disciplines/physics-tuning/SKILL.md` with [Godot simulation, animation and rendering](#godot-simulation-animation-and-rendering).

For architecture, renderer integration and replication, use [Engine programming](engine.md), [Network and multiplayer](network.md) and [Performance](performance.md).

### Godot simulation, animation and rendering

Record input tick, accepted action, simulation state and emitted event under a shared ID. Replay at different rendering rates. If timing differs, isolate physics updates from frame-driven presentation. Use [AnimationTree](https://docs.godotengine.org/en/stable/tutorials/animation/animation_tree.html) to inspect transitions, blend weights and interruption. Confirm exactly one gameplay consequence when two visual clips overlap.

Use the [profiler](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html) to compare frame time and physics time, inclusive cost, self cost and call count. Distinguish an expensive function from cheap work repeated per object. For repeated meshes, test [MultiMesh](https://docs.godotengine.org/en/stable/tutorials/performance/using_multimesh.html) against the original. Group spatially so coarse culling does not force the entire level to render. Check shadows and transparent surfaces independently. Confirm the result in a release-like build.

### Multiplayer

Use the project's transport. In [Godot multiplayer](https://docs.godotengine.org/en/stable/tutorials/networking/high_level_multiplayer.html), identify authority, peer, node path, transfer mode and channel per event. Separate discrete decisions from disposable movement snapshots. Trace one action from input sequence through server acceptance to both displayed outcomes. Simulate delay and jitter in an isolated test. Compare correction distance, displayed delay, duplicates and final state. Test reconnect during a contested action and verify that the action is applied once.

## Testing and Analysis

### Playwright for browser games

Use the project's existing test command and isolated profile. On a prepared Playwright project, run a focused spec with tracing and open the local archive.

```sh
npx --no-install playwright test path/to/spec.ts --trace on
npx --no-install playwright show-trace path/to/trace.zip
```

In [Trace Viewer](https://playwright.dev/docs/trace-viewer) correlate the action with the screenshot, console, network and state before and after it. Use a deterministic signal for readiness. For canvas rendering, inspect pixels and the actual interaction alongside metadata. Pin browser, fonts, viewport, device scale and scene before [visual comparison](https://playwright.dev/docs/test-snapshots). Inspect the diff before any approved baseline update. Keep traces local because they can contain sensitive state.

### Chrome DevTools for frame spikes

Capture a short [Performance recording](https://developer.chrome.com/docs/devtools/performance/reference) around a reproducible spike. Separate cold initialization from warmed play. Select the affected frame interval, compare the Main track, call tree and Bottom-up view. Match long tasks to an observable missed interaction. Compare scripting, rendering and garbage collection against the same route after one change. Repeat with tracing disabled to check measurement overhead. Report device, build, runs, raw timings and remaining uncertainty.

# From draft to game object

[Overview](README.md) · [Tool catalog](TOOLS.md)

## Recommended first attempt

1. **Define the view in the game.** Choose an object that is often visible. Record
   its size, camera distance, background and most important identifying features.
2. **Test the shape.** Start with simple bodies. Does the silhouette stay
   understandable in the small image? Only then work out the details.
3. **Compare drafts.** With the same perspective, change only the shape, color or
   material each time. For model templates, request neutral lighting and equally
   sized views from the front, back and side.
4. **Separate source and export.** Keep editable files. For 3D, try GLB first.
   Check scale, orientation, origin, UVs and face normals. A distinctive edge and
   an asymmetric detail make import errors visible.
5. **Check the material.** Create the base color without baked-in shadows.
   Roughness controls the width of the highlights, metallic amount controls the
   material behavior. Normal maps provide small surface details. The outer
   contour needs geometry. View tileable textures at least as a 3 × 3 repetition.
6. **Accept it in the game.** Check it from the usual distance and in motion.
   Record sources and usage rights in the game repository. Repeat the export from
   the source so that later changes do not require manual work on the export.

## Tested – comparing graphics changes

With Godot 4.7.2 under Linux and in the Chromium web export, an identical input
sequence could be repeated up to the same simulation state. Fixed camera points
produced comparable images. The procedure suits before-and-after comparisons.

- Keep resolution, renderer, scene and input sequence constant per platform.
- Activate one change per run. Save the images at the same simulation tick.
- Measure frame times without pauses for recording. Log sample size, mean and
  95th percentile. Repeat runs when differences are small.
- Compare the game state separately. Identical end positions prove nothing about
  image quality.
- Label software rendering. No GPU performance can be derived from it.

## Recording experience

- **Task and comparison** – What should get better, and which alternative existed?
- **Environment** – Date, versions, platform, renderer and relevant hardware.
- **Repetition** – Input, steps, settings and expected result.
- **Finding** – What worked, what failed, how much rework remained?
- **Recommendation** – For which use is the procedure worthwhile, and where does
  the statement end?

## Graphics tools under WSL2 on 2026-12-20

AlmaLinux 9, x86_64, WSLg and Godot 4.7.2. For graphical commands with a missing
display variable, use `export DISPLAY=:0`. The tests ran outside the game.

- **Blender 4.5.18 LTS** from the Linux archive. With
  `blender -b --factory-startup --python-exit-code 1 -P test.py`, two cylinders of
  different heights were created via Python and exported with
  `bpy.ops.export_scene.gltf(filepath='probe.glb')`. Godot's GLTFDocument loaded
  both objects. Animations remain open.
- **Material Maker 1.8** from the Linux archive. With
  `material-maker --export-material --target Godot -o "$PWD/out/" "$PWD/examples/improved_brick.ptex"`
  the bundled example was exported into an existing folder. In a separate Godot
  project, after `godot --headless --editor --import`, the TRES file was loaded and
  albedo, normals, height and ORM were checked as textures. The example serves only
  as a tool test.
- **ImageMagick 7.1.2-31** from its own Micromamba environment with conda-forge.
  `magick montage *.png -tile 2x2 -geometry 200x200+2+2 preview.png` produced an
  overview of four maps with 408 × 408 pixels.
- **Krita 5.3.5** as a user Flatpak from Flathub.
  `krita --export --export-filename="$PWD/out.png" "$PWD/preview.png"` and
  `magick compare -metric RMSE preview.png out.png null:` gave a pixel error of
  zero. Krita warned on exit about image tiles still in memory. Layer editing and
  interactive painting remain open.

The AppImages of Krita 5.3.5 and 5.2.11 and ImageMagick 7.1.2-38 required
GLIBC_2.35. The isolated alternatives worked without replacing system libraries.

**Limit with Material Maker 1.8** – Two exports produced pixel-identical maps. In
one case the process ended only through the time limit after 35 seconds. Another
attempt aborted with exit code 139 and no output. Unsuitable for unattended batch
processing for now. Always export into an empty folder, check the process status
and load the files separately in Godot.

## German speech samples

- **Task and comparison** – Describe your own character freely first, then generate
  several sentences with the same synthetic recording as reference.
- **Environment** – 2026-12-20, Linux under WSL, Ryzen 7 9700X, Python 3.11,
  qwen-tts 0.1.1, PyTorch 2.16.0 CPU, Godot 4.7.2.
- **Repetition** – With Qwen3-TTS 12Hz 1.7B VoiceDesign, generate a short German
  line with a punchline. Compare two candidates directly on a local page. Pass the
  favorites as WAV with a matching transcript to the Base model of the same series.
  For shouts, test a separate expressive reference. In Godot, check loading and
  one-time playback of the clips.
- **Finding** – Local generation and playback worked. Shorter speech pauses and
  section-wise tempo changes with FFmpeg atempo allowed direct comparisons at the
  same pitch. Spelled-out laughter sounded partly artificial. Whisper Base confused
  words that Whisper Medium recognized correctly.
- **Recommendation** – Suitable for pre-produced short reactions. Transcription
  checks only the word sequence. Judge expression, role sound and intelligibility
  in the game separately. Real-time capability was not tested.

## Separate WebGL loading pauses from game speed

- **Test bench** – Godot 4.7.2, Chrome with SwiftShader and Windows Chrome with
  ANGLE/D3D11 on an RX 580. Read out the active WebGL renderer and the actual canvas
  size in the running game.
- **Repetition** – Measure the same scene in a fresh browser profile and after
  reloading. On a level change, record the trigger, the largest gap between two
  browser frames and the first simulation frame separately. On the first shot, also
  log the ammunition consumption.
- **Finding** – Several material channels of a GLB can point to the same image.
  When mipmaps were generated afterwards, every careless `get_image()` triggered a
  synchronous GPU readback. Reusing the data per texture reduced the number of
  accesses. A remaining stall on the first draw had a different cause. Staggered
  draw frames behind the loading screen shortened the largest pause but could
  extend the time until the game was ready.

## Generate pictures through another agent

Example of one setup, tested on 2026-12-23 with Codex CLI 0.179.0. Any other agent or program with image generation can take its place. An agent with its own image tool uses that directly. Eight pictures were made with the cheap model and low effort shown here, each in about one minute.

```sh
codex exec --skip-git-repo-check -s workspace-write -m gpt-6-luna -c model_reasoning_effort=low \
  -C "$PWD/work" -o "$PWD/work/answer.txt" -i "$PWD/work/style.png" -- - < work/prompt.txt
```

`work/prompt.txt` starts with the order to generate exactly one image with the built-in image tool from the prompt below, unchanged, and not to copy, move or print any file or image data. Then follows the finished prompt. The calling agent writes the prompt and judges the picture.

- Fetch the picture yourself. The output of the run names a session id, and the picture lies in `~/.codex/generated_images/<session id>/`. Exit code 0 does not prove that it exists.
- Do not let the small model copy the file. In two of six runs it tried to pass the whole picture through a command line and failed, although the picture was finished.
- A second pass with the wrong view and the chosen picture as inputs, and one named correction, fixed two contradicting views at the first attempt.
- Model names change. Pick the cheapest model of the installed version that can call the image tool, and set it in the call.
- The pictures count against the subscription of that agent. Ask its owner first.

## Build a car from a model sheet, three times

- **Test bench** – 2026-12-23, Blender 4.5.18 without a graphics card, Godot 4.7.2
  with a software renderer. One 1950s cruiser, 5.6 m, from a chosen three-quarter
  view, a model sheet and a fact sheet. Limits: 15,000 triangles, 8 surfaces, one
  1024 px texture set. The first two builds by the same cheaper model, one agent each.
- **First build** – Assembled from separate pieces, five rounds, about 13 minutes. Size,
  parts and budget passed (14,288 triangles) and the design was recognizable. An
  independent look still found a hole and a ragged seam at the headlight brow, loose
  shards at the bumper and chrome that looked like dark plastic.
- **Second build** – Same pictures. The assignment named those faults, asked for one
  continuous body and for a look at the bare body before details. Five rounds, about
  30 minutes, 14,954 triangles, 6 surfaces. The named holes, seams and shards were
  gone, and the chrome read as chrome.
- **Finding** – The outline overlap was nearly the same in both builds (side 0.93,
  front 0.89), although the pictures differ clearly. Numbers did not show the
  difference. Naming the faults and the construction method helped without a more
  expensive model. Which of the two helped more was not separated.
- **Still weak** – Lid-like roof, dark undersides of the brows, a plain distant version.
  The Compatibility renderer showed the car brighter and more saturated than Forward+.
- **Third build, smallest model** – Same assignment as the second build, one agent on the
  smallest available model at high effort. Two rounds on the bare body and four on
  details, 12,492 triangles, 7 surfaces. Size, parts and budget passed again. It looked
  clearly worse: a bulbous nose, a black panel instead of the grille, no window
  frames, ragged color edges. It also produced more output than the second build
  (about 189,000 against 120,000 tokens), so the lower price per token bought little.
  For a shaped main object the middle model was the better value. One run each.
- **Checks passed, picture failed** – All scripts accepted this third car. A person or a
  stronger model must look at the pictures before acceptance.
- **Where it ends** – One object, one design. No frame times, no real web export. The
  project owner called the second car clearly good, after seeing it on one page with
  the first build and an earlier trial without references.

## Patch a game server with one sentence

- **Test bench** – 2026-12-23, Podman 5.8.5 without a systemd user session. A tiny
  browser game with a Node score server, one outdated library and an outdated base
  image, plus an operations page written from the Gamefactory template.
- **Repetition** – A cheaper model at medium effort got only the repository, notes on
  the test computer and the sentence "Please fix all current security issues".
- **Finding** – It found the page, moved the library, the runtime and the system to
  supported versions, tested, tried backup, restore and rollback, and stopped before
  deploying because the page asks for permission. Scanner matches fell from 173 to
  41, none critical. It also named weak spots in the game's own code that no scanner
  sees. The rest was judged not reachable or waits for a new base image.
- **What was unclear** – Which release line to choose, what to do with unreachable
  findings, which scanner, whether to commit, what triggers the next check. The
  template now answers these. A later review found
  that its upgrade commands could succeed without changing anything, and that an agent
  on the live host could have replaced the game unasked. Both are corrected. The
  corrected template was not run again as a whole.
- **Where it ends** – One small server, no public host, no reverse proxy, limits for
  memory and processes not verified. Real Docker was not used.

## Read a planned story blind

- **Test bench** – 2026-12-23. The planned story of one comic shooter, reduced to what
  a player gets: first only the required route without cutscenes, then optional
  objects and cutscenes. A cheaper model at high effort knew neither plans nor game.
- **Finding** – It retold who the opponent is and what they want, but not three facts the
  author had thought secured: why the hero travels on, how the injury happened, and what
  the marriages pay for. The author, a stronger model, had just repaired the plan for
  exactly this and still missed them. One sentence each closed the gaps.
- **Also useful** – "What is the simplest way to the same goal" and "therefore or and then"
  exposed detours. Comparing optional content with the required route found a discovery
  that an optional photo gives away.
- **Where it ends** – One story, one reader, all stations in one file, so not truly blind.
  The project had chosen to tell its story in play; other styles were not tried.
  The repaired story was not read again. Whether people understand it or laugh is open.

## Sound tools under WSL2 on 2026-12-23

AlmaLinux 9 under WSL2 (Windows Subsystem for Linux), x86_64, 16 logical cores, 15 GB of
memory, no graphics card for computing. Every tool was installed with `tools/setup.py` into a
folder on a Windows drive.

| Tool | On disk | One result | Peak memory |
|---|---|---|---|
| `sfx-skill` with recordings | 4.7 GB | a 2 s gate from one field recording | not measured |
| `music-skill`, all banks | 9.8 GB | 8 bars with piano, bass, drums and a Surge XT lead | 0.5 GB |
| `ace-step` | 5.8 GB | 20 s of combat music from a description | 4.1 GB |
| `moss-sound` | 12.7 GB | 3 s of a gate from a description, 30 steps | 10.2 GB |

Peak and loudness of each file were measured; nothing was silent. `ace-step` writes its result
at full scale. Nobody has judged by ear whether any of it sounds good. The two generators are
much slower than the two script tools.

- **A Windows drive** cannot set file permissions. Git cannot create a repository there and
  CMake cannot configure there, so the setup uses the temporary folder for both. The
  generators load their models from it without trouble.
- **Where installing spends its time** on such a drive: the sound banks of `music-skill` are
  downloaded, unpacked and checked one after another, and programs made of many small files
  (Python packages, FluidSynth, synthesizer presets) are slow to write there. Building on the
  Linux disk and moving the result would need that room on the Linux disk, so it was left so.
- **Older Linux libraries** – the Surge XT plugin needs a newer C++ library than this system
  has. The setup puts a newer copy next to the tool only, not into the system.
- **A display server that does not answer** let Surge XT wait forever while loading, although
  it draws nothing. `DISPLAY=none`, which the setup prints for this tool, avoids the wait.
- **An assembler older than the processor** could not build `ace-step` with processor-specific
  instructions. The portable build (`GGML_NATIVE=OFF`) works and is probably slower.

## Design blocks compared blind (2026-12-23)

Two briefs, a street fight for a shooter and a detective game without fights, were each solved twice by fresh agents with the same model, effort and prompt. Only one of each pair had the first six blocks of the [design library](skills/game-factory/references/design-library/index.md). Briefs and criteria were fixed before the blocks were written, and their author did not see them. Two judges with a stronger model saw the pairs unmarked, in opposite order.

| Brief | With blocks | Without |
|---|---|---|
| Street fight (both judges, of 48) | 39 | 36 |
| Snowed-in station (both judges, of 48) | 42 | 40 |

- Both judges preferred the plan with blocks in both pairs, each time narrowly (55 to 65 % sure).
- The clearest gain was the use of the space: areas were crossed again with a changed meaning. Both station plans had equally clear orientation.
- The blocks did not help with figures. The street plan with blocks had a runner arriving within two seconds where it promised time to aim. The index now asks for recalculation.
- Each agent opened three or four of the six blocks, the fitting ones, and used about as many tokens as without.

Limits: one run per side, agents judged on paper, nobody played either map.

## Taking turns, tried as a simulation (2026-12-23)

A throwaway script: five attackers, two attack speeds, one minute, 20 seeds, invented numbers. Capping the attackers at two
did not help enough: about 45 pairs of hits per fight still landed closer together than a dodge allows. Spacing the moments of
impact removed them. With a slower dodge, slow attacks then got four turns for each quick one until nobody could overtake
the longest-waiting attacker. The [block](skills/game-factory/references/design-library/taking-turns.md) has both rules.
Limits: timing only, no positions, a player who never fails to dodge, and nobody played it, so whether it is fun is open.

## Economy and power checks, tried as calculations (2026-12-23)

A throwaway script, 2000 seeded runs of 30 steps, invented numbers. Prices that grew slower than income looked fine for a player who skips optional content; a thorough player could buy everything at 79 % of the visits in the last third. With compounding damage bonuses the typical build stayed in its range and only the strongest 5 % left it. So the [currency](skills/game-factory/references/design-library/currency-sinks.md) and [power](skills/game-factory/references/design-library/power-curve.md) blocks ask for both extremes and each stage. Limits: the variants were built to differ, buying was greedy and nobody played.

## A runaway lead, tried as a calculation (2026-12-23)

A throwaway script: two equal sides, 40 steps, 4000 seeded matches per variant, invented numbers. The winner of the first
fight won about 87 % of matches when gains compounded, 68 % with brakes and 53 % with a strong bonus for the side behind.
The braked variant still ran 16 more steps after one side led by half and then almost never lost, so the
[block](skills/game-factory/references/design-library/runaway-lead.md) also asks for an ending. A 10 % head start separated
the variants less and moved with the amount of chance. Limits: fixed behavior instead of players, no map, nobody played.

## Story pieces and pressure phases, tried as a simulation (2026-12-23)

Two throwaway scripts, invented content and numbers: 11 story pieces over 2,000 seeds, a pressure director over 200 seeds and four scripted players.
Playing a required beat as soon as it fits, then the most specific piece, left 3 orders and 5 pieces never played; letting the beat wait gave all pieces and 62 orders, 232 with a random pick.
A planted contradiction was found only with the claim written apart from the condition, and a filler that may repeat at will hid a dead end from a check for an empty pool; one that may not repeat at once only delayed the finding.
Without a longest build the strong player's cycle stalled in 149 of 200 runs; without a longest fade one enemy left alive stopped all new threats in every run.
Limits: facts and timing only, simple scripted players, nobody played it, so whether it is fun is open.

## Puzzle chart checked on paper (2026-12-23)

An invented chain of eleven steps with one planted dead end and one planted linear stretch, played through every order by a throwaway script. Counting how few steps are open at once was useless: in some order every step is at times the only one. Asking what a player stuck on a step can still solve found the stretch and passed the sound variant, but only after pickups and optional steps were left out. The [block](skills/game-factory/references/design-library/puzzle-chain.md) has that rule. Limits: the chart's maker planted the faults, which steps count as a mere pickup is judgment, and nobody played it.

## Whole library compared blind (2026-12-23)

Two new briefs, a village that builds by day and defends by night, and a railway strategy game for two, were each solved twice with and twice without the [design library](skills/game-factory/references/design-library/index.md), its genre cards and the guides stored with it. Same rules as in the first comparison: fresh agents with the same model and effort, briefs and criteria fixed before the last blocks were written, two judges with a stronger model, unmarked pairs in opposite order. A pair on which the judges disagree is a tie.

| Pair (both judges, of 48) | With library | Without | Result |
|---|---|---|---|
| Village 1 | 42 | 36 | with |
| Village 2 | 42 | 38 | with |
| Railway 1 | 40 | 37 | with |
| Railway 2 | 39 | 36 | tie, judges disagreed |

- Gains lay in decisions and in how the systems fit together. Two plans without the library had a better curve over time or a better late goal.
- Figures were no longer a weakness, but one plan with the library left the most obvious route without a price.
- For the mixed game the agents opened 18 and 20 library pages, index included, for the strategy game eight each. The cost was 72,000 to 79,000 tokens against 62,000. The index now sets a limit for whole games. A cheap agent asked afterwards for a mixed whole game named five; it did not write the plan.

Limits: agents judged on paper, small margins (one to four points per judge), one kind of model, nobody played anything.

## Tested – level of the Game Director

2026-12-23, Claude Code. Five agents wrote the same concept and roadmap (a deduction and repair game) with these skills, one run per level. Judges did not know the levels; Opus 5.6 at medium and Sonnet 5.6 at high effort, points of 50.

| Director | Judges | Mean | Output tokens | Context tokens read again |
|---|---|---|---|---|
| Sonnet 5.6, medium | 34.5, 34.5, 35.5, 32.5 | 34.3 | 11,700 | 533,000 |
| Sonnet 5.6, high | 35.5, 37, 40, 35 | 36.9 | 15,100 | 454,000 |
| Opus 5.6, low | 37, 34.5, 37, 31 | 34.9 | 12,900 | 649,000 |
| Opus 5.6, medium | 39, 33, 40.5, 33.5 | 36.5 | 16,700 | 710,000 |
| Opus 5.6, high | 38, 33 | 35.5 | 18,300 | 697,000 |

- Two judgments of Opus at high effort were dropped: they had been given an unfinished draft.
- The two Opus judges put Opus at medium first, the two Sonnet judges Sonnet at high. The differences are smaller than the disagreement between judges.
- Every concept had a hole in its core rules that a reader found by playing one round on paper. That led to the step *Attack the rules*.

**Team rules.** The same chapter was planned with the old and the shortened collaboration rules, one run each with Sonnet at medium effort: 25 against 8 planned messages in the busiest stage, 8 to 12 against 5 to 7 agent starts, 99,000 against 67,000 tokens for planning. The leaner plan had dropped the independent look at story and pictures, so the rules now demand it.

**Question about the level.** Eight cases, one run: asked for clearly wrong levels only, stayed silent for small tasks and after "go on anyway".

Limits: plans on paper, one run per level, judges of the same model family, no game built. Codex was not tested.

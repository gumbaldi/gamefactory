# Free tools: which one for which task

Pick the section for your task. The first choice depends on the result the game needs; the tables are not a shared list of things to install. How to work with a tool: [Tools by role](tools.md).

The selection is for small projects with the lowest possible running costs. Prefer local open-source tools by default. For [music and sound](#music-and-sound), check what the subscription includes first. Count the cost of hardware, models and agent access separately. Free to use, open source and the right to publish what you made are three separate questions. Free source code does not guarantee a free ready-made download, so with a budget of zero check the download source first. Before installing, check version, maintenance and license again.

The research dates from 2026-12-21 and uses project pages, repositories, model descriptions and forum threads. A thread shows one way of working, not how common it is. A project page only shows which functions are offered.

| Mark | Meaning |
|---|---|
| Tested | This use worked in our own trials on one Linux computer, partly under Windows Subsystem for Linux (WSL), in December 2026. It says nothing about other systems or versions. |
| Proposal | A reasoned choice that still needs a practical test. |
| Candidate | Even whether it suits your own setup is still open. |

An installation alone is not a practical test. When you have new findings in the Gamefactory repository, update the matching row and follow [Record experience](documentation.md#record-experience).

## 3D models and scenes

| Task | First choice | Status and check |
|---|---|---|
| Playable scene, light, shaders, import | Godot 4 ([engine choice](engine-choice.md)) | Tested for 3D scenes under Linux and in the browser. Test your specific import. |
| Simple placeholder shapes, many simple variants | Godot script with built-in primitives or `SurfaceTool` | Tested. Check dimensions and outline at playing distance. For elaborate shapes switch to Blender. |
| Detailed single model | [Blender](https://github.com/blender/blender) ([workshop](blender.md)) | Tested for a static object built by script and exported as GLB (3D model in one file). Skeleton and animation: proposal; check size, pivot, materials and animation in the engine. |
| Recurring doors, pipes, furniture | Blender with Python | GLB export tested. Make two variants by script, export again and compare. If the outline stays generic, model one lead piece by hand. |
| Figure with moving joints | Blender: hand-controlled mesh, UVs (the surface unfolded for textures) and rig (skeleton) | Proposal. Check shoulder and knee in extreme poses before building variants. |
| Early playable scene | [Kenney](https://kenney.nl/support) CC0 (free for any use) game assets | Proposal. If the style differs, mark them as placeholders and replace them before visual approval. |

## Textures and images

| Task | First choice | Status and check |
|---|---|---|
| Painting, concept art, texture details, hand-painted signs and wear | Krita; [Ucupaint](https://github.com/ucupumar/ucupaint) for paint layers directly on a Blender model | Krita PNG export tested. Keep layers, judge the export at game size. With many equal surfaces use one shared texture with material strips. |
| Tileable wall or floor, procedural PBR (physically based) materials | [Material Maker](https://www.materialmaker.org/); for a realistic look search [Poly Haven](https://polyhaven.com/license) first | Unstable: version 1.8 hung once and crashed once when exporting. Check color, normal and roughness maps on a large surface under moving light. Poly Haven assets are CC0; website and programming interface have their own terms. |
| Logos, icons, signs, HUD (on-screen display) | Inkscape | Proposal. Keep the SVG source and check the smallest display size. |
| Masks, cutouts, corrections of pixel images | GIMP | Proposal. Check transparent edges on light and dark. Add it only if the editor you have is not enough. |
| Scale or convert many images, comparison sheets | ImageMagick | Comparison sheet tested. Write to a separate folder and spot-check size, transparency and color. |

In a [Godot thread from July 2026](https://www.reddit.com/r/godot/comments/1ul0a6z/what_program_do_you_use_for_texturing/) developers name both Ucupaint and Material Maker. They solve different problems: a scratch on a door handle needs a fixed place, plaster on twenty meters of wall needs seamless repetition. For automatic exports, the hang and crash we saw outweigh the recommendation.

## Generative tools

| Task | Tool | Status and check |
|---|---|---|
| Style directions, color variants, model templates | An image generator that is available ([how to get pictures](reference-art.md#get-the-pictures)) | Tested for design pictures and model sheets; they are not to scale. Ask for the same composition, compare variants, correct contradictions between views. |
| Local image variants with repeatable steps | ComfyUI | Candidate. Check hardware and model rights, then save and rerun workflow, model version and seed. |
| Rough 3D shape from one picture | TripoSR | Candidate. Check the back side and the time until the model is cleaned up. |
| 3D drafts from reference pictures | [TRELLIS.2](https://github.com/microsoft/TRELLIS.2), [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | Candidates. Use the same own reference picture and compare geometry, surfaces, memory need and rework per model version. |

Before choosing a local model, check operating system, graphics card, graphics memory and the terms for software, model weights and outputs separately. None of them is simply "free for production". Count back side, holes, UV seams and whether you can edit the result. Compare the time until a usable game object, with corrections, UVs, material and export; for a movable figure also topology (how the mesh is built) and rig. Measure the time to a second corrected export, and for simple shapes compare with modeling by hand.

## Music and sound

For new effects, ambience and original instrumental music, [check for generation included in the subscription](audio-production.md#music-and-effects) first. Use the local options below when access is missing or uncertain, or the project calls for them.

| Task | First choice | Status and check |
|---|---|---|
| Beats, notes on a piano roll, arrangement | [LMMS](https://github.com/LMMS/lmms) | Proposal. Practice: [LMMS](tools.md#lmms-for-music-that-reacts-to-play). |
| Notation and scores with several parts | [MuseScore Studio](https://github.com/musescore/MuseScore) | Proposal. |
| Your own synthesizer sounds | [Surge XT](https://github.com/surge-synthesizer/surge) | Proposal. Check that the plugin format fits your program. |
| Many recorded tracks, complex routing | [Ardour](https://github.com/Ardour/ardour) | Proposal. |
| Record, cut and clean effects and speech | [Audacity](https://www.audacityteam.org/) | Proposal. Practice: [Audacity](tools.md#audacity-for-dialogue-and-effects). |
| Simple retro interface sounds | [jsfxr](https://sfxr.me/) | Proposal. |
| Effects and music made by scripts or from a text | [Installed outside tools](tools.md#installed-outside-tools) | Sizes, strengths and limits are listed there. For [ACE-Step 1.5](https://github.com/ACE-Step/ACE-Step-1.5) record computing time and rights per model file. |

[MusicGen Small](https://huggingface.co/facebook/musicgen-small) has model weights under CC BY-NC 4.0 (no commercial use), so it is ruled out as a standard tool for a game you may sell. Even with a free music program, check samples and sound banks separately. A [GameDev thread from January 2026](https://www.reddit.com/r/gamedev/comments/1qrynn4/game_sounds_and_music/) has LMMS experience next to worries about rights when players stream; a forum report does not prove a real rights conflict.

## Speech

| Need | Route | Status and check |
|---|---|---|
| Acting and timing | Own or approved recording, Audacity | Proposal. Constant microphone distance, a bit of room tone, two takes per line. |
| Many placeholder lines | [Piper](https://github.com/OHF-Voice/piper1-gpl) (text-to-speech) on your computer, with a voice for the language | Proposal. Read the license of the specific voice in its description; check numbers and names. |
| Designed character voice | [Qwen3-TTS VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign) for an original reference. Compare Qwen3-TTS Base and VoxCPM2 for dialogue with that voice. | Tested on short German lines rendered in advance on CPU. Listen for phrasing, emotional range and voice continuity. Long dialogue remains untested. |

For casting and dialogue use [Voice direction](audio-production.md#voice-direction-and-qwen3-tts).

## Text and language

See [writing guides](story.md#write-the-words) and the [required language edit](story.md#edit-player-text).

## Tests and delivery

| Task | Tool | Status and check |
|---|---|---|
| Check game logic repeatably | Godot without a window (headless) | Tested for automated tests. For picture quality also start the game with graphics. |
| Serve a web export on your computer | Python 3 with `http.server` | Tested for simple static tests, reachable only from the same computer. For special headers or HTTPS rebuild the target setup. |
| Control a browser, record pictures and measurements | Node.js with Playwright and Chromium | Tested for fixed camera points and input sequences. Log the browser and the renderer really used. |
| Local delivery with HTTPS and defined headers | nginx | Tested for web tests. Check the responses and the start in a fresh browser profile. |

To look inside a running game or editor see [Examine a running game](analysis.md).

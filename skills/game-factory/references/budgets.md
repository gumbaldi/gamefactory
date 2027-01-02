# Performance budgets and a style that fits them

Plan performance with the first concept. A budget is a limit that a scene, a file or a feature must stay under. It is chosen together with the look, so that the game can be attractive and run smoothly. To find the cause of an existing slowdown, use [Performance investigation](performance.md).

## From devices and player goal to a budget

Write down first: the weakest target device, the other targets, the screen resolution, how the game arrives (download, store, web page), and what the player must be able to do without disturbance. Then set the limits.

| Budget | Start from | Example of the reasoning |
|---|---|---|
| Frame time | Frames per second the player goal needs: 1000 / rate in ms | 60 gives 16.7 ms, 30 gives 33.3 ms. A quiet turn-based game may accept 30 and care more about battery and heat |
| Memory | What the weakest device leaves to the game, pictures and audio included | Another program or the operating system also needs memory |
| Loading time | How long the player accepts to wait at start and between scenes | Short sessions allow short waits |
| Download size | Store or host limits, the players' connection and patience | A web page game is downloaded before it is played |
| Bandwidth (online only) | Bytes per update × updates per second, per player | A server sends this once per connected player |

Keep a reserve in each budget, for example a quarter, until measurements justify less. Devices that get hot slow down, so measure after a long session too.

**Mark every number as measured or guessed.** Replace guesses early: build a stress scene with placeholder content at the planned amount (boxes and flat pictures with the planned triangles, files, texture sizes, effects and sounds). Run it in a release build on the weakest target device before content production starts. If it misses, change the plan or the style, not the number.

The other direction counts too. If the stress scene leaves much room, the look may be plainer than it has to be. Spend the room where players look most, before the series is produced.

## Shares per role and asset class

Split each budget: per role (rendering, game logic, physics and AI, interface, audio) and per asset class (for example: player figure, moving figure, prop, building piece, background picture, icon). Memory and download also need a share per class. A share not listed belongs to no one.

**Limit for one copy of a class**, for triangles:

`limit = (scene budget - reserve - shares of other classes) / (copies visible at once × passes)`

Passes are how often one copy is drawn: the main pass, one per shadow-casting pass, plus outlines, reflections or depth passes. Check the engine's real count.

Example with invented numbers: scene 600,000 triangles (guess), reserve a quarter leaves 450,000. Other classes take 300,000. That leaves 150,000 for moving figures. 20 are visible at once and each is drawn twice (main and one shadow). Limit: 150,000 / (20 × 2) = 3,750 triangles.

Do drawn surfaces the same way. Triangle counts alone do not predict frame time, and surface counts only approximate draw calls. Confirm with the stress scene.

For texture memory, divide the share among distinct textures resident at the same time. For downloads, allocate the share across the entire package, including levels played separately. Count shared data once per transfer. Measure the actual exported download against its limit, with separate totals for initial and on-demand downloads where applicable.

## Budget file and check

Write the class limits into one file in the game repository and check each delivery with [check_budget.py](../scripts/check_budget.py). Its help text lists the limit keys and exit codes. The values below are an **invented example**, not advice.

```json
{"note": "EXAMPLE values only, replace with measured ones",
 "classes": {
   "figure": {"files": ["figures/*.glb"],
              "limits": {"triangles": 3750, "surfaces": 2, "materials": 2, "joints": 40,
                         "texture_side": 1024, "texture_memory_bytes": 6000000}},
   "picture": {"files": ["pictures/*.png", "pictures/*.webp"],
               "limits": {"texture_side": 2048, "file_bytes": 500000}}}}
```

```sh
python3 <skill folder>/scripts/check_budget.py --budget budget.json assets/
```

Every file in a folder needs a class. The script checks individual files. It cannot measure the package download, visible copies, overdraw, shaders or effects. It estimates uncompressed texture memory. For GLB files with WebP alternatives it reports the larger of the WebP and fallback memory totals and checks dimensions across both.

## What each role decides

| Role | Decisions that cost | What it can do |
|---|---|---|
| Game design | Number of simultaneous enemies, pieces or effects; sight lines; open or gated spaces; level size; speed of travel | Cap counts in data; use waves; block long views; split areas with doors and bends |
| Story | Scenes with many characters or places; long cutscenes; unique one-time assets; weather and time of day | Stage crowds off screen or as sound; reuse places; mark expensive scenes early |
| Art | Triangles, materials, texture sizes, transparency, lights, shadows, particles, bones | Choose the style below; stay inside the class limits; make distance versions |
| UI/UX | Full redraws, blur, large transparent layers, many fonts and sizes, animated backgrounds | Redraw changed parts only; bake a blurred picture; keep layers small; atlas icons |
| Audio | Simultaneous voices, decoded size, long uncompressed files, effects per voice | Cap voices with priorities; stream long music; keep short effects decoded; limit reverbs |
| Programming | Work per frame and per object, allocation, loading on the main thread, message rate | Partition space; update less often; pool; load in the background; send changes only |
| Production | When to measure, who may exceed a budget, what gets cut | Schedule the stress scene before content; name one owner of the budgets; an exception takes its amount from another share and is recorded |

## A style is a budget decision

Choose the style with the budget, then test it: one representative scene, in the target build, on the weakest device, before a series is produced. "Looks good" and "runs well" are both checked there.

### 3D

| Way to look good | Saves | Costs | Fails when |
|---|---|---|---|
| Strong silhouette, polygons spent on the outline | Triangles | Careful modeling | Objects are seen very close or from all sides in detail |
| Large calm areas, few materials | Draw calls, texture memory | Less small variety | It looks empty; needs good color and light |
| Painted or textured detail instead of geometry | Triangles | Texture memory, painting time | Grazing views and hard light show the flat surface |
| Shared palettes, trim sheets, atlases | Materials, memory, download | Planning, UV work | Unique surfaces are needed or repetition shows |
| Modular pieces and instancing | Memory, draw calls, work | Design of a grid and joints | Repetition is obvious; one large instance group cannot be culled |
| Distance versions (levels of detail) | Triangles far away | Production, memory, visible switching | Most copies are near; very small assets |
| Fog, darkness, framing, level layout that limit view | Everything behind the limit | Freedom of view | The game needs long views; hidden objects are still updated or not culled |
| Baked instead of live light | Frame time | Bake time, texture memory | Lights, doors or objects move |
| Animation at a lower rate for distant or stylized things | CPU time | Smoothness | Near figures or fast actions look choppy |

### 2D

| Way to look good | Saves | Costs | Fails when |
|---|---|---|---|
| Atlases for pictures drawn together | Draw calls | Packing, unused space in memory | One huge atlas is loaded for a few pictures |
| Few and small transparent layers | Overdraw (the same pixel drawn repeatedly) | Less depth and glow | Fog, light or parallax effects are the look |
| Sources at the size shown on screen | Memory, download | Less zoom reserve | Sharp devices or zoom make it blurry |
| Small, short-lived, capped particles | Overdraw, CPU time | Less spectacle | Feedback becomes hard to see |
| Tiles and reused parts, palette swaps | Memory, download | Repetition | Each place must look unique |
| Animated parts instead of many full frames | Memory, download | Rigging time, stiff motion | The style needs hand-drawn frames |

## Carry the budget into the work

- Every assignment that produces content states its limits: per class numbers, copies visible at once, and whether they are measured or guessed.
- The modeler's [fact sheet](reference-art.md#fact-sheet-template) holds them for an object.
- Acceptance runs check_budget.py where it applies, then compares the heaviest scene before and after the change, on the target device. Measure the first appearance (loading, shader compilation, upload) apart from steady load.

For a graphics change, replay the same camera movement at the same resolution and settings on the target GPU. Check the [picture in motion](visual-review.md) there too. A material that works in software can turn grey on the card. For [timing](performance.md#define-the-experiment), alternate warmed runs without recording, for example A/B/B/A. Compare median and slow frames (95th percentile) without a frame cap where possible, then try the normal cap for smoothness. If another program took a large share of the GPU during one run, repeat under comparable load before attributing the difference to the change.

## Godot

Use the same camera path on the target device for each renderer you ship. The examples below apply to Godot 4.7.2. Measure draw calls and frame time separately. Some techniques come from [GodotPrompter](https://github.com/jame581/GodotPrompter) (MIT license).

- **Imported meshes.** Check the levels of detail (LODs) in the imported scene, especially when the root of a GLB is itself a mesh. Inspect each distance even with “Generate LODs” enabled.
- **Runtime loading.** When loading a GLB through `GLTFDocument`, check whether the mesh has LODs. For missing levels try `ImporterMesh.generate_lods` and confirm the result in the exported game.
- **Repeated meshes.** Compare a row of identical objects sharing a mesh and material with a `MultiMesh`. Automatic batching depends on the renderer. A single group can draw every instance even when half are off screen. Split large groups by visible area and compare Forward+, Mobile and Compatibility where relevant.
- **Sprites.** Compare a row that shares one texture with a row alternating between two. A texture change can break a batch. Keep the required draw order when packing sprites together.
- **Distance and visibility.** Tune `lod_bias` and `rendering/mesh_lod/lod_change/threshold_pixels` against visible changes in silhouette. Use `visibility_range_begin` and `visibility_range_end` for custom distance versions. Occlusion culling needs both the project setting and an `OccluderInstance3D`. Check the cost on the target device.

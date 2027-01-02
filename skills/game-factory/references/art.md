# Art

All agents use the same revision of the style reference and the same comparison scene. Deliver editable source, export, provenance, dimensions, and a preview at gameplay scale. Route changes to shared materials, rigs, or imports to their respective owners.

## From draft to game object

For a first attempt at a new asset:

1. **View in the game.** Start with an object that is seen often. Record its size, camera distance, background and most important identifying features.
2. **Shape.** Start with simple bodies. Work out details only when the silhouette reads in the small image.
3. **Drafts.** Keep the perspective and change only shape, color or material each time. For model templates ask for neutral light and equally sized front, back and side views ([reference pictures](reference-art.md)).
4. **Source and export.** Keep editable files. For 3D try GLB (binary glTF) first. Check scale, orientation, origin, UVs (texture coordinates) and face normals; a distinctive edge and an asymmetric detail make import errors visible.
5. **Material.** Keep baked-in shadows out of the base color. Roughness sets the width of highlights, the metallic value the kind of material. Normal maps add small relief; the outer contour needs geometry. View a tile at least 3 x 3 times.
6. **Accept it in the game,** from the usual distance and in motion. Record sources and usage rights in the game repository. Export again from the source, so that a later change needs no manual work on the export.

Which tool for which object: [free tools](free-tools.md#3d-models-and-scenes).

### Example: a rusty fuse box

A proposal that shows the steps on one object.

1. In the game, set width, grip height and largest viewing distance. Make the hinge the origin of the door. Model handle and housing; only paint the small screws.
2. Lay out the UV islands (surface pieces for painting) with similar pixel density. Round the edges slightly so they catch light. Paint is not metal; show bare metal through a mask. Put rust only where water would stay.
3. Keep painted light out of the base color and bake procedural shaders into textures before export ([UVs, baking and materials](blender.md#uvs-baking-and-materials)). Check the seam in a 3 x 3 grid and the relief under a light that moves sideways.
4. Keep the editable source and export [GLB for Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html). Put the imported model into a separate game scene and keep interaction and collision there. Export twice more and check that the door still turns at the hinge.
5. Check the file with the [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) (format errors) and [glTF Transform](https://gltf-transform.dev/cli) (geometry and textures), for example `gltf-transform inspect box.glb`. For memory problems, first try textures with half the edge length. With the same camera, compare load time, memory and readability. Use compression only after the target imported it correctly.

Links read 2026-12-21.

## Art direction

Translate readability and the intended emotion into rules for shape language, contrast, color, scale, and movement. Compare two approaches in Krita or the engine viewport using an identical camera. Method and template: [style guide](style-guide.md). A style is also a [budget decision](budgets.md#a-style-is-a-budget-decision): test one scene in the target build before a series. Deliver a reference image, an explained counterexample, and testable limits for the series. Check the ensemble in motion and against a busy background.

## Concept art

Explore silhouette, proportion, function, and material transitions in small monochrome sketches. Develop the chosen direction from several views in Krita or Blender. Before an important object is modeled, follow [Reference pictures and handover for 3D objects](reference-art.md): designs, a choice, model sheet and fact sheet.

## 2D art and sprites

Define outlines, palette, pixel grid, animation phases, and layers in Krita or LibreSprite. Deliver layered source, sprite sheet, origin, timing, and frame padding. Check for flickering edges, drifting anchor points, and pixels bleeding from adjacent frames at the actual display scale.

## 3D modeling

Give each agent a specialty such as characters, vehicles, or props. For a new object or a change, first [choose the path](reference-art.md#choose-the-path). Block out volumes in Blender, refine the silhouette, then develop topology, UVs, and appropriate levels of detail. Coordinate deformation zones with the rigger for characters and grip points and collision for props. Deliver an editable scene and the project format, such as GLB. Verify axes, scale, pivot, rear view, and silhouette after reimport.

## Textures and materials

Differentiate surfaces through texture, sheen, and wear at plausible contact points. Use Blender, Krita, or Material Maker for samples. Before you generate or order one, [describe it](descriptions.md#texture). Specify tiling, texel density, color spaces, and channel assignments for base color, normals, and roughness. Check seams, visible repetition, distant views, and grazing light with the actual shader. Test the export before producing a batch. An unattended export tool can hang, crash or end without output: export into an empty folder, set a time limit, check the exit status and load the files in the engine. To make wear and dirt on a 3D object believable and to bake them see [Believable surfaces](surfaces.md).

## Environment art

Turn a tested space into a believable place with modular pieces, vegetation, or details that tell a story. Use the engine editor and Blender. Deliver separate scenes with grid settings, connection points, and instances. Compare player collision, clear lines of fire, landmarks, and visibility of interactive elements against the blockout.

## Rigging and animation

Define skeleton, skin weights, contact points, and how root motion interacts with game logic. Create clips with transitions and event markers in Blender and the engine's animation system. Supply a clip list with permitted interruptions. Check foot sliding, extreme poses, contact at the instant a hit registers, loops, and changes of direction.

## Lighting and camera

Use lights, exposure, field of view, and camera movement to convey depth, direct attention, and manage visual adaptation. Use the engine viewport and fixed capture points. Deliver lighting or camera variants with their frame time costs. Test approaches from bright and dark areas, occlusion near walls, rapid turns, and reduced motion.

### Light a flat-looking Godot scene

Use this before you replace models or textures. The order of steps is adapted from [godot-skill-quality](https://github.com/laurentvv/godot-skill-quality) (MIT license).

**Style first.** The project's style rules win over every value here. A stylized or ink-outlined look may want flat colours or hard shading. Then skip each step that fights the look. Tone mapping and colour adjustment change palette colours.

**Renderer.** Godot has several renderers. A web export uses Compatibility, a desktop game often uses Forward+. Tune in the renderer that ships. Match camera position and exposure when comparing renderers. Compatibility can look brighter with the same settings.

1. Fix two or three camera views: a corner with two walls, a close view of objects on the ground, a long view. Save a picture of each.
2. Do one step, take the same pictures, compare. Keep the step only if it solves a problem you can name.

| Step | Problem it solves | Start with | Renderer |
|---|---|---|---|
| 1. Sun | All faces look equally bright | `DirectionalLight3D` low (about 30 degrees) and from the side, warm `light_color`, `shadow_enabled` | both |
| 2. Sky | Shadows are black | `ProceduralSkyMaterial`; on `Environment`: `background_mode = BG_SKY`, `ambient_light_source = AMBIENT_SOURCE_SKY` | both |
| 3. Tone mapping | Bright faces turn into flat white | `tonemap_mode = TONE_MAPPER_AGX`; then small changes to `tonemap_exposure` and `adjustment_*` | both |
| 4. Ambient occlusion (SSAO) | Objects seem to float | `ssao_enabled`; set `ssao_radius` to the scene's scale | Forward+ |
| 5. Indirect light from the screen (SSIL) | Dark contacts have no bounced light | `ssil_enabled`. Compare the light beside a colored object | Forward+ only |
| 6. Global illumination (SDFGI), **optional** | Light does not bounce from surface to surface | `sdfgi_enabled` | Forward+ only |
| 7. Fog | The background is as strong as the foreground | `fog_enabled`, `fog_mode = FOG_MODE_DEPTH`, `fog_depth_begin` behind the play area, `fog_depth_end` | both |

Compare the scene with SDFGI on and off at the same exposure. Look for light reflected onto nearby walls and detail in the shadows. Leave SDFGI off if it darkens the shadows without a visible benefit. Keep paths and targets readable through fog.

With these Godot 4.7.2 settings, compare [frame time](budgets.md#godot) on the target device at the intended resolution.

## Visual effects

Shape anticipation, impact, and decay with particles, shaders, and engine animation curves. Deliver a triggerable event with duration, a cap on simultaneous effects, and a reduced variant. Check overlapping hits, target visibility, distracting flashes, and cost at peak density.

For moving or growing hazards, compare the visible boundary with the live damage area throughout the active frames. Test the edge just as damage begins and ends.

## Technical art

Bridge art production and rendering. Automate import, material assignment, LODs, and budget checks with Blender Python, engine importers, or existing validators. [check_budget.py](../scripts/check_budget.py) checks delivered GLB and picture files against [class limits](budgets.md#budget-file-and-check). Deliver a reproducible sample export and diagnostics for one failing case. Check repeated imports for duplicates, compare visual differences, and measure resource use in the target build.

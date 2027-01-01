# Blender workshop for the 3D specialist

Use **Blender 5.2 LTS** by default. The model checks and surface helpers also work with 5.3 and 4.5 LTS. Keep the project's chosen version when it has one.

`render_views.py`, `check_parts.py` and `check_scene.py` look for `blender-5.2` first and then `blender` on PATH. Pass `--blender /path/to/blender` to select a specific executable. For scripts you run directly, replace `blender-5.2` in the examples with the name or path of your installation.

If a silent background job hangs with a PulseAudio error, set `ALSOFT_DRIVERS=null` for that process. The two checks above already do this when no driver is set.

Choose the sections that match the asset and its destination. For a character, test deformation early. For a machine, establish its moving parts before detailing the shell. For a repeated prop, budget the cost of the whole visible set. Use the project's visual skill and approved references for style. Record the Blender version and target importer.

## Make the shape work at playing distance

1. Set a physical scale and collect the reference camera, field of view, background, typical distance and closest view. Locate the pivot, contact patches and interaction point before modeling. For a hero prop, sketch a side profile and a cross section to explain how its major forms fit together.
2. Block out the dominant mass, secondary structure and one identifying feature. Use a solid silhouette and a neutral clay pass. Reduce the image to its expected screen size. If the interactable part disappears, change its shape, spacing or resting angle before adding color. Check the reverse view for floating pieces and impossible construction.
3. Pick one visual priority. Let edge highlights explain the load-bearing shape. Concentrate fine contrast near the operating point. Repeat the main shape language in smaller parts and leave quiet surfaces. For stylized art, test deliberate exaggeration against an ordinary-sized control.
4. Save the first useful view. Identify a visible weakness, make one targeted correction, then render the same view again with the same lens, exposure, light, pose and scale unless that parameter is under test. Inspect both images. Explain what improved, what remains weak and what you chose to leave out.

## Compare the model with its model sheet

Two scripts measure how close the model's outline is to a drawn model sheet (one picture with side, front, back and top view). Use them after the blockout and after each correction. Run the commands in the game repository, so that job files, models and pictures stay there, and write `path/to/game-factory` as the resolved folder of this skill. `compare_views.py` needs Pillow (the Python picture library, `python3 -m pip install pillow`).

1. Write a job file, here `car.json`. Take the dimensions from the fact sheet. Never read them off the drawing: the drawing gives the shape, the fact sheet gives the size.

```json
{
  "name": "car",
  "dimensions_m": {"length": 5.6, "width": 2.0, "height": 1.4},
  "forward": "+X",
  "sheet": "sheet.png",
  "views": {
    "side": {"box": [6, 6, 965, 438], "direction": "left", "ground_row": 385},
    "top": {"box": [891, 448, 1767, 881], "direction": "top"}
  }
}
```

Paths are relative to the job file. `box` is `[left, top, right, bottom]` in sheet pixels, inside the frame lines. `direction` is the side of the object the view shows. `forward` is the Blender axis the front points to. A model that faces glTF `+Z` (the front of an imported model in Godot) faces Blender `-Y`. All fields are described at the top of [render_views.py](../scripts/render_views.py); unknown keys are ignored.

2. Cut the views and look at every `mask_*.png`. White must be the object and nothing else.

```sh
python3 path/to/game-factory/scripts/compare_views.py car.json --out compare
```

A drawn ground line or shadow touches the tyres or feet, and the script cannot tell them apart. Set `ground_row` to the first sheet row of that line: this row and all rows below count as background. Without it the outline gets wider and every number is wrong, without a warning. If the background is not plain, paint a mask by hand (white object on black) and name it in `mask`.

3. Render the model and compare.

```sh
python3 path/to/game-factory/scripts/render_views.py car.glb --job car.json --out renders
python3 path/to/game-factory/scripts/compare_views.py car.json --renders renders --out compare
```

The renders are orthographic (no perspective) with a transparent background. Front points left in the left and top view and right in the right view. If the sheet draws it the other way, set `front_points` for that view.

`compare/compare.json` and the `compare_*.png` pictures show:

- `size`: the model's bounding box in metres against the fact sheet. Fix these deviations first.
- `overlap`: shared area divided by combined area of the two outlines, 0 to 1. Both are drawn at the same scale and stand on the same ground line.
- `stretch`: the drawing is rarely in true proportion, so it is stretched to the real dimensions before measuring. 1.0 means no change. Values far from 1 mean that the shape reference itself is weak.

Exit codes: `0` measured, also with a poor overlap; `2` bad input; `3` Blender or Pillow missing; `4` Blender failed; `5` a mask is nearly empty or touches the edge of its box, so that view gets no score.

Limits: an outline says nothing about the surfaces inside it, and holes are filled before measuring. A boxy shape already scores high in the top view. The overlap depends on the quality of the drawing, so compare it only between runs with the same job file. It helps to find the next correction. It does not approve the model.

## Judge the bare surface

Do this before adding details, and again after them. No script here measures it.

1. Render the body alone from the side, the front and the rear three-quarter view with a glossy striped reflection. Without a graphics card, Workbench with the matcap `reflection_check_horizontal.exr` works, or Cycles with light strips.
2. Follow the stripes. They should run smoothly over broad faces and break only at intended edges. Wobbles are dents, and a jump at a joint shows two pieces that do not belong together.
3. Enlarge the joints: brows, arches, bumper ends, roof pillars. Look for dark gaps, stair-stepped seams and strips that end in the air.

To match a perspective reference, place a camera by a few landmarks that both pictures show (wheel centres, roof corners, bumper tips) and keep it for all rounds. A drawing is rarely true perspective, so accept a remaining offset. `render_views.py` makes only orthographic views.

For pictures in the engine, set the window size explicitly, light the side the camera sees and give metal a sky or surroundings to reflect. Under a plain sky, chrome can look like dark plastic. Test it with the game's own light and renderer.

## Check that all parts hold together

Run this after each build and before the handoff. A part is one connected piece of mesh, so a single object can hold many parts. Run it in the game repository as well; Blender must be on PATH or be given with `--blender`.

```sh
python3 path/to/game-factory/scripts/check_parts.py car.glb --job car.json
```

It lists every part or group of parts that does not reach the main body, with the distance to the nearest other part and the centre of each part in metres (Blender axes). Surfaces that intersect or are at most 1 mm apart touch (`--gap 0.001`, in metres). A part inside a closed part is connected to it. The main body is the connected group with the largest bounding box diagonal. With `--job` it also compares the model's size with `dimensions_m` and allows 2 percent (`--tolerance`, in percent). Without `--job` the output says that the size was not checked.

If only some dimensions are known, keep the forward axis and supply just those targets, for example `"dimensions_m": {"width": 1.0}`. Add `--partial-size` to the parts check above. It still checks every part and reports each missing target as **NOT CHECKED**. Record those gaps in the handover. The full model sheet comparison still needs all three dimensions.

Some parts stand apart on purpose, such as a hovering light or a separate projectile. Name them in the job file:

```json
"separate_parts": ["halo", "Body#3"]
```

`halo` means all pieces of that object. `Body#3` means one piece, as the output prints it. Numbers follow the position and can change after an edit, so prefer a separate object with its own name. A name that matches nothing is an error, so a typo cannot hide a part.

Exit codes: `0` passed; `2` bad input or unknown name; `3` Blender missing; `4` Blender failed or the model has no mesh; `6` floating parts or wrong size.

Fix a finding in the build script and run it again: edit the build script, never regenerate it from scratch, because that loses earlier corrections. Limits: an open shell does not count as closed, so a part inside it is reported. Touching says nothing about whether the joint looks right or [would work](world.md#would-it-work-if-it-were-real). Every rendered mesh counts for the size, also separate parts.

## Build editable geometry

- **Machinery and architecture.** Start from real sections. Extrude a profile for cast brackets, spin a radial section for turned parts, use curves for routed cables, arrays for pitch, and linked data for repeated hardware. Maintain wall thickness, fastener clearance, believable joints and support against gravity. Hide construction cutters from export. Convert evaluated curves on an export copy if the importer drops them.
- **Hard edges.** On new rigid parts, establish physical dimensions and apply object scale before tuning bevel width. Use angle limits or edge weights to separate manufactured edges from intentional seams. Test mirror and booleans before bevels, then tune the shading on broad faces. Watch for slivers and clamped bevels at tight intersections. Inspect reflected light under a moving strip light. Increase segments only where the profile changes in the target image. Correct warped surfaces at the mesh before relying on custom normals.
- **Smooth shells such as car bodies.** Describe the body as cross sections along its length. Every section has the same named points (sill, belt line, shoulder, deck), and each point is a smooth function of the length. The detailed source and the game mesh sample the same functions, so the outline is hit directly. Let fins, brows and arches grow out of these points instead of adding pieces or cutting with booleans. Build one half and mirror it. In one trial this gave clean highlights at the first try, where a body assembled from pieces kept its seams for five rounds. If a normal bake leaves dark shards at creases, compare one render with and without the map, and keep plain vertex normals there.
- **Organic forms.** Block gesture and weight distribution from several angles. Check the skull, rib cage, pelvis, joint placement and ground contact under the costume. Sculpt primary planes before folds. Retopologize around mouth, eyelids, shoulders, elbows and knees. Test a half bend and an extreme bend before surface work. Place poles away from creases under tension. Inspect volume loss and intersections with clothing.
- **Efficiency.** Compare silhouette, shadow and highlights after reducing radial segments, curve resolution or tiny bevels. Move detail that never changes the outline to a normal map or painted surface. Group compatible static parts by visibility and material on the export copy. Preserve pivots, independent culling, reusable instances and interactive nodes. Measure triangles, material surfaces, memory and frame times separately.

## Check motion where the geometry actually is

For a rigid joint, place an empty or bone at the mechanical axis. Parent rotating parts while preserving their world pose. A mesh built from absolute vertex positions can have its origin far from its visible center. Inspect transformed vertices. In a trusted Blender Python session for ordinary mesh objects, use the evaluated dependency graph after changing a pose.

```python
import bpy
from mathutils import Vector

def world_bounds(obj):
    bpy.context.view_layer.update()
    current = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    corners = [current.matrix_world @ Vector(p) for p in current.bound_box]
    return tuple((min(p[i] for p in corners), max(p[i] for p in corners))
                 for i in range(3))
```

These are conservative world bounds of the local box. Use evaluated mesh vertices for tighter limits. For a crank, check that the shaft stays fixed, the grip stays at a constant radius and the base remains still. Test the complete sweep, including the lowest point. A swept cylinder against stationary boxes can rule out interference when separated. If the bounds overlap, inspect the actual surfaces. Sampled poses alone can miss contact. Verify linked motion and timing separately.

For a skinned character, inspect weight isolation and normalize deform groups. Test twisting as well as bending, foot planting, hand contacts and clip transitions. Compare root displacement to gameplay travel. Scrub the exported clip through the loop seam. Check the first and last frame, clip names, rest pose and skeleton scale after import. A posed still cannot prove animation quality.

## UVs, baking and materials

1. Mark seams along hidden edges and changes of construction. Unwrap and inspect a numbered checker for stretch, orientation and density. Reserve extra resolution for focal areas only when justified. Pack with a margin that survives target mip levels. Overlapping mirrored UVs require a deliberate plan for asymmetric wear and baking.
2. Keep the high-detail source and an independent export mesh. Agree on triangulation and normals before baking. In Cycles, make the low-detail target active, select the high-detail sources and make the correct image texture node active in each receiving material. Use Selected to Active for projection. Start with a cage that encloses the source. Split nearby parts into bake groups if rays pick up neighboring surfaces. Check thin edges, seams and the smallest mip in engine.
3. Use a Principled BSDF for portable glTF materials. Keep color textures in their intended color space. Load roughness, metallic and tangent normal data as Non-Color. Feed the normal texture through a Normal Map node. For standard packed glTF data, roughness is green and metallic is blue. Verify the destination's normal convention with a raised detail lit from opposite sides. Bake unsupported procedural layers.
4. Distinguish coated paint from exposed metal through roughness and material response. Ground wear in contact, moisture, impacts and maintenance. Compare a broad soft light and a grazing highlight. Check the material in the game's lighting and color management before accepting a studio render.

For marks with a cause, comparison with photos, baking faults and an optional script see [Believable surfaces](surfaces.md).

## Reproducible handoff

For scripted work prefer explicit data ownership, named collections and a separate export selection. Avoid relying on the active editor, selection or mode. Update the view layer before reading transforms. Run trusted scripts in an isolated output directory. Example invocation for a project-provided script that reads arguments after the separator.

```sh
blender-5.2 --background --factory-startup --python-exit-code 1 --python build_prop.py -- ./output
```

Keep a layered .blend source with modifiers intact. Export only the intended mesh, armature, animations and necessary parents. Reopen the GLB in a clean scene and then use the target engine. Check orientation and dimensions in the destination axes, material slots, missing textures, negative scale, names, pivot behavior, animation events, collision and repeated reimport. Compare reference views from the game. A Blender render alone leaves engine acceptance open.

For a trusted local GLB and Godot 4, run the [diagnostic script](../scripts/glb_probe.gd) from the skill folder. Supply absolute asset path and optional expected node names as Godot will see them.

```sh
godot --headless --script "$PWD/scripts/glb_probe.gd" -- /absolute/path/asset.glb Rotor Handle
```

It returns a nonzero exit code for load failure, no mesh instances or absent required names. It reports per-instance triangle list totals, surfaces, missing UV0, animation count and approximate bounds in the imported pose. A solid color surface may intentionally have no UVs. Surface counts do not measure actual draw calls. Check node hierarchy and movement separately. This runtime diagnostic bypasses project editor import presets. Keep the final project import test.

## Further references

Use the manual corresponding to the installed release. The following chapters illustrate techniques across versions.

- [Bevel controls](https://docs.blender.org/manual/en/4.5/modeling/modifiers/generate/bevel.html) and [UV mapping](https://docs.blender.org/manual/en/5.0/modeling/meshes/editing/uv.html) for edge profiles and unwrap options.
- [Cycles baking](https://docs.blender.org/manual/en/5.0/render/cycles/baking.html) and [weight painting](https://docs.blender.org/manual/en/4.5/sculpt_paint/weight_paint/tool_settings/options.html) for projection and deformation.
- [Blender glTF export](https://docs.blender.org/manual/en/5.2/addons/scene_gltf2.html), [Godot GLTFDocument](https://docs.godotengine.org/en/stable/classes/class_gltfdocument.html) and [ImporterMesh](https://docs.godotengine.org/en/stable/classes/class_importermesh.html) for transfer checks.

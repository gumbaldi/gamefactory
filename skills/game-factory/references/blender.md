# Blender workshop for the 3D specialist

Choose the sections that match the asset and its destination. For a character, test deformation early. For a machine, establish its moving parts before detailing the shell. For a repeated prop, budget the cost of the whole visible set. Use the project's visual skill and approved references for style. Record the Blender version and target importer.

## Make the shape work at playing distance

1. Set a physical scale and collect the reference camera, field of view, background, typical distance and closest view. Locate the pivot, contact patches and interaction point before modeling. For a hero prop, sketch a side profile and a cross section to explain how its major forms fit together.
2. Block out the dominant mass, secondary structure and one identifying feature. Use a solid silhouette and a neutral clay pass. Reduce the image to its expected screen size. If the interactable part disappears, change its shape, spacing or resting angle before adding color. Check the reverse view for floating pieces and impossible construction.
3. Pick one visual priority. Let edge highlights explain the load-bearing shape. Concentrate fine contrast near the operating point. Repeat the main shape language in smaller parts and leave quiet surfaces. For stylized art, test deliberate exaggeration against an ordinary-sized control.
4. Save the first useful view. Identify a visible weakness, make one targeted correction, then render the same view again with the same lens, exposure, light, pose and scale unless that parameter is under test. Inspect both images. Explain what improved, what remains weak and what you chose to leave out.

## Build editable geometry

- **Machinery and architecture.** Start from real sections. Extrude a profile for cast brackets, spin a radial section for turned parts, use curves for routed cables, arrays for pitch, and linked data for repeated hardware. Maintain wall thickness, fastener clearance, believable joints and support against gravity. Hide construction cutters from export. Convert evaluated curves on an export copy if the importer drops them.
- **Hard edges.** On new rigid parts, establish physical dimensions and apply object scale before tuning bevel width. Use angle limits or edge weights to separate manufactured edges from intentional seams. Test mirror and booleans before bevels, then tune the shading on broad faces. Watch for slivers and clamped bevels at tight intersections. Inspect reflected light under a moving strip light. Increase segments only where the profile changes in the target image. Correct warped surfaces at the mesh before relying on custom normals.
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

## Reproducible handoff

For scripted work prefer explicit data ownership, named collections and a separate export selection. Avoid relying on the active editor, selection or mode. Update the view layer before reading transforms. Run trusted scripts in an isolated output directory. Example invocation for a project-provided script that reads arguments after the separator.

```sh
blender --background --factory-startup --python-exit-code 1 --python build_prop.py -- ./output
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

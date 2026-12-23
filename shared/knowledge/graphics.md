---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: 3D objects and textures
description: The game camera decides the level of detail.
language: en
status: draft
tags: [blender, gltf, pbr, texturen]
sources:
  - https://github.com/blender/blender
  - https://github.com/ucupumar/ucupaint
  - https://www.materialmaker.org/
  - https://polyhaven.com/license
  - https://kenney.nl/support
  - https://www.reddit.com/r/godot/comments/1ul0a6z/what_program_do_you_use_for_texturing/
  - https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html
  - https://github.com/KhronosGroup/glTF-Validator
  - https://gltf-transform.dev/cli
  - https://github.com/microsoft/TRELLIS.2
  - https://github.com/Tencent-Hunyuan/Hunyuan3D-2
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:46:14Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# 3D objects and textures

[Overview](../index.md) · The game camera decides the level of detail.

## Which method fits?

| Task | Free first choice | When to switch? |
|---|---|---|
| Recurring doors, pipes, furniture | [Blender](https://github.com/blender/blender) with Python for dimensions, variants and export | If the silhouette stays generic, model a lead model by hand. |
| Figure with movable joints | Blender with a manually controlled mesh, UVs and rig | First check shoulder and knee in extreme poses, then build variants. |
| Hand-painted signs, wear | Krita for motifs, [Ucupaint](https://github.com/ucupumar/ucupaint) for layers directly on the model | With many identical surfaces, use a shared texture with material strips. |
| Tileable wall, floor | [Material Maker](https://www.materialmaker.org/) for procedural maps | For a realistic target, first search [Poly Haven](https://polyhaven.com/license). CC0 applies to the assets; check the website and API separately. |
| Early playable scene | [Kenney](https://kenney.nl/support) for matching CC0 game assets | With a deviating style, mark them as placeholders and replace them before visual approval. |

In the [Godot thread from July 2026](https://www.reddit.com/r/godot/comments/1ul0a6z/what_program_do_you_use_for_texturing/), developers name both Ucupaint and Material Maker. They solve different problems. A scratch on a door handle needs a fixed position. Plaster across twenty meters of wall needs seamless repetition. For automated exports, a hang and a crash that we saw in exports with Material Maker 1.8 outweigh the recommendation in the thread.

## Example – a rusty fuse box

1. In the game, define the width, grip height and largest viewing distance. Set the hinge as the origin of the door. Model the handle and housing; paint the small screws only for now.
2. Create UV islands with similar pixel density. Round the edges slightly so they catch light. Treat paint as a non-metallic layer and expose bare metal through a mask. Paint rust only where water actually stays.
3. Store the base color in sRGB without fixed painted lighting. Treat roughness, metallic amount and normals as data. Bake procedural shaders into textures before exchange. Check the seam in a 3×3 grid and the relief under laterally moving light.
4. Keep the editable source. Export [GLB for Godot](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html). Embed the imported model in a separate game scene, and maintain interaction and collision there. Re-export the door twice and check that it still opens at the hinge.
5. Use the [glTF Validator](https://github.com/KhronosGroup/glTF-Validator) for format errors and [glTF Transform](https://gltf-transform.dev/cli), e.g. `gltf-transform inspect box.glb`, for geometry and textures. For memory problems, first test halving the texture edges. With an identical camera, compare load time, memory and legibility. Adopt compression only after a verified target import.

## Generative candidates

Test [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) for image-to-3D and [Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) for shape and texture, using the same own reference image. Check GPU requirements, weights and terms of use for each variant. There is no blanket classification as a free production solution. Back side, holes, UV seams and editability count. Measure the time to a second corrected export and compare it with Blender. For movable figures, also record the effort for topology and rig.

For agent access and error analysis, see [MCP and analysis](analysis.md).

## From template to animated model

Proposal for accepting individual production steps. For a pure image order, finish with the views. Before external orders, check scope, data release and costs. If the order status is unclear, check the existing order ID to avoid duplicate generations.

1. For asymmetric figures, front, back and both true profiles help. Choose a pose that matches the rig, e.g. a neutral A-pose. Keep scale, light and joint heights constant. Match palms, thumbs, hairline and equipment across all views. Check which images the tool actually processes together.
2. View the textured model from all sides. Watch for fused fingers, hidden eyes, holes and clothing that clips through the body. For static objects, check dimensions, front, pivot, ground contact and collision. For figures, check topology and the limits of the target tool before rigging.
3. Use existing compatible animations. Re-import the export and check materials, skeleton, weights and the actual clip names. View shoulder, wrist and knee in several extreme poses. When switching from standing to running, watch for foot sliding and jumps. Check whether simulation or animation controls the motion and whether it is applied twice.
4. In the game, check that the model appears instead of a placeholder. Compare running and look direction, ground contact and hit areas. For groups, test with the intended count and compare frame times with the starting scene.

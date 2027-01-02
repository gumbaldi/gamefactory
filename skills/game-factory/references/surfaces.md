# Believable surfaces

How to judge and design the surface of a 3D object: color, shine, wear, dirt. Everything here is an offer, and an agent may work entirely differently where that serves the object better. For UVs (the flat layout of the surface for textures), baking and where wear happens see the [Blender workshop](blender.md#uvs-baking-and-materials).

## Every mark has a cause

Dirt, rust, moss or a polished spot looks believable when something explains it. Soft noise spread evenly over an object looks artificial, because hardly anything in the world acts evenly everywhere. The same dirt, placed by cause, looked right in a trial. Questions that help for each mark:

- **Where does it come from?** Spray off a wheel, rain, hands, boots, a leaking joint, a rusting nail.
- **Which way does it act?** Upward from the ground, downward with water, outward from a turning part, from the weather side.
- **Where does it collect?** Corners, joints, flat tops, under an edge where water drips off.
- **Where is it wiped or washed off?** Grips, edges, steps, faces the rain reaches.
- **What does a single mark look like up close?** A drop, a streak, a crust with a ragged border, a chip with a light rim.

A clean or new surface is a valid answer too.

## Compare with real things

One or two photos of real things show what memory gets wrong, such as the color of old wood or the shape of lichen. Free archives such as [Wikimedia Commons](https://commons.wikimedia.org/) have many. The photos are only to look at: they go neither into the game nor into a repository. For a drawn or simplified style, the game's style pictures take the place of photos.

What helped most in the trials: put a close-up preview next to the photo, name the largest differences and correct them. Do this once per object, before baking, not once per detail.

## Look before you bake

Node materials can be rendered directly in Cycles (Blender's physically based renderer), without any baking: add a camera and a light, hide the game mesh and render the detailed copy. Look close up and from the playing distance, where small marks may vanish and large areas may turn flat. In one trial a round took about a minute on 16 processor threads. In a preview every visible object casts shade; the script's bake counts only the detailed copies.

## Large surfaces from tiles

A house front or a street is too large for its own detailed picture. This way gave marks with a cause from ordinary tiled textures in a real-time scene:

- **One small place map for the whole front or street** says where something happens: streaks below sills, damp at the foot of the wall, lost plaster, water, moss. It is painted or computed from the actual windows, pipes and low spots. A few centimetres per pixel are enough.
- **The height of the tiled texture draws the border.** Compare the two in the shader: water fills the joints before it covers the stones, and moss starts in the gaps. The border is then as sharp as the tile.
- **Wet and porous gets darker and shinier.** Lower both color and roughness, and let one flat water level decide which stones stick out (after [S. Lagarde, Water drop 3b](https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/), read 2027-01-01).
- **One random number per piece** shifts the tone of every stone, board and leaf a little.
- **Relief from the same height.** Where the player comes close, moving the mesh by the tile's own height keeps shape and picture together.

Browsers often allow only 16 textures per material, and the engine takes some of them. In one trial a material above the limit turned plain grey on a real graphics card, while software rendering showed it correctly. Pack masks into unused color channels, and look at web materials on a real card.

## Baking faults and how they look

| What you see | Cause and cure |
|---|---|
| Black or very dark patches where the surface is open | The game mesh lies on the detailed copy and shades it. Hide it from the render; the script does that. |
| Speckles in the color | Too few samples (rays per pixel) for a mask that uses occlusion (the shade in gaps). With the script, 3 samples per pixel were clean in a trial, 1 was not. |
| Metal is black in the color picture | A diffuse color pass has no color for metal. Send color, roughness and metallic through an emission (light emitting) shader, as the script does. |
| Blurry texture at the planned size | The UV layout leaves much of the picture empty. In one trial repacking raised the used share from 36 to 60 percent. |
| Holes or flat spots where detail should be | The detail stands farther off the game mesh than the rays reach (`reach`, 2 cm by default). |
| The texture sits wrong on the model | The game mesh has two UV maps: the bake writes into the active one, the model shows the one set for rendering. Make one map both. The script stops and says so. |
| Relief looks wrong in the engine | Faces with more than four corners make the glTF export drop tangents (directions the normal map needs). Triangulate them on the game mesh before baking. |

Try a small size first. In one trial, baking a mesh of about 10,000 triangles at 4096 pixels took about seven minutes on a processor.

## The script

[surface_kit.py](../scripts/surface_kit.py) is a set of helpers to use in a Blender script. Use parts of it, change a copy in the game repository, or skip it. It holds:

- `Surface(name)`: a new material. Plain Blender nodes can be added to its tree (`material.node_tree`).
- Masks by cause, each from 0 to 1: `rubbed` (edges), `corners`, `rained_on` (open to the sky), `lies_on` (flat tops), `facing` (a direction), `from_ground`, `near` (a point), `runs_down` (streaks, also under given points), `drops` (single splashes; around a wheel pass `on=s.around(center, "X")`), `broken` (a ragged border).
- Patterns: `noise`, and `photo` for a picture file. A `photo` picture goes into the game, so it needs a license that allows this.
- `bake(...)` writes color, normals, and one picture with occlusion, roughness and metallic in red, green and blue. It bakes nothing else, such as glow or transparency. `put_on(...)` replaces the materials of the game mesh with one that shows the three.

Positions are world positions in metres, the Z axis pointing up. `bake` needs a UV map on the game mesh and kit materials on all detailed copies, and names what is wrong before it changes anything. After the bake the scene is as before.

Two optional mesh attributes let a pattern follow each piece. `part` is the position of a point on its own piece and `seed` is one random number per piece. Write them before the pieces are joined. Then grain runs along every beam and every stone gets its own tone.

Run the example with [Blender 5.2 LTS](blender.md) using `blender-5.2 --background --factory-startup --python-exit-code 1 --python example.py`. Substitute your Blender executable if it has another name.

```python
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, "path/to/game-factory/scripts")  # the resolved folder of this skill
import surface_kit

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.5))
low = bpy.context.object  # the game mesh; a new cube has a UV map
high = low.copy()         # the detailed copy
high.data = low.data.copy()
bpy.context.scene.collection.objects.link(high)

number = random.random()  # one per piece
high.data.attributes.new("part", "FLOAT_VECTOR", "POINT")
high.data.attributes.new("seed", "FLOAT", "POINT")
for vertex in high.data.vertices:
    # The shift keeps two equal pieces from showing the same grain.
    shift = Vector((7, 13, 5)) * number
    high.data.attributes["part"].data[vertex.index].vector = vertex.co + shift
    high.data.attributes["seed"].data[vertex.index].value = number

wood = surface_kit.Surface("wood")
grain = wood.noise(48, stretch=(1, 1, 0.05), on=wood.part)  # runs along the piece's Z axis
color = wood.mix(wood.ramp(grain, 0.35, 0.65), (0.10, 0.06, 0.03), (0.22, 0.14, 0.08))
color = wood.mix(wood.mul(wood.seed, 0.4), color, (0.30, 0.25, 0.18))  # tone of this piece
damp = wood.from_ground(0.0, 0.4)  # rising from the ground, gone 40 cm up
color = wood.mix(wood.mul(damp, 0.7), color, (0.05, 0.045, 0.03))
high.data.materials.append(wood.finish(color, 0.8, height=grain))

paths = surface_kit.bake(low, [high], "post", "textures", 256)  # small first
surface_kit.put_on(low, paths)
bpy.data.objects.remove(high)
bpy.ops.export_scene.gltf(filepath="post.glb", export_format="GLB", export_tangents=True)
```

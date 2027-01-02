"""Optional helpers for believable surfaces in Blender: masks by cause, baking, game material.

Import it in a Blender script (sys.path.insert(0, this folder); import surface_kit). Use any
part of it, next to plain Blender nodes, or none. The page references/surfaces.md explains it.

Surface(name)  a material. Its methods return node sockets; masks are numbers from 0 to 1.
bake(...)      bakes such materials from detailed copies onto the UV map of a game mesh.
put_on(...)    puts the three baked pictures on the game mesh, ready for glTF export.

Positions are world positions and lengths are metres. The bake writes base color, roughness,
metallic, normals and occlusion (the shade in gaps), nothing else. Target: Blender 5.2 LTS.
"""
import os
import sys

import bpy
import numpy as np

KIT = "surface_kit"  # custom property that marks the shader node of a kit material
CORNER_SAMPLES = 12  # rays of one occlusion mask per pixel sample
OCCLUSION_SAMPLES = 16
GLTF_GROUP = "glTF Material Output"  # the glTF exporter reads occlusion from a group of this name
RAY_KINDS = ("diffuse", "glossy", "transmission", "volume_scatter", "shadow")


def load_picture(path, colorspace):
    """The image of a picture file, read as colorspace. An image already there is not changed."""
    wanted = os.path.realpath(bpy.path.abspath(path))
    for image in bpy.data.images:
        if image.source == "FILE" and image.colorspace_settings.name == colorspace:
            found = bpy.path.abspath(image.filepath, library=image.library)
            if os.path.realpath(found) == wanted:
                return image
    image = bpy.data.images.load(path)
    image.colorspace_settings.name = colorspace
    return image


class Surface:
    """A new material built from masks. Every method returns a node socket to plug in further."""

    def __init__(self, name):
        self.material = bpy.data.materials.new(name)
        self.material.use_nodes = True
        self.tree = self.material.node_tree
        self.tree.nodes.clear()
        self.geometry = self.node("ShaderNodeNewGeometry")
        self.pos = self.geometry.outputs["Position"]
        self.X, self.Y, self.Z = self.split(self.pos)
        self.NX, self.NY, self.NZ = self.split(self.geometry.outputs["Normal"])
        # Optional mesh attributes: position on the single piece, and one random number per piece.
        self.part = self.attribute("part", "Vector")
        self.seed = self.attribute("seed", "Fac")

    # Nodes and numbers. A value is a number, a color (r, g, b) or a socket.

    def node(self, kind):
        return self.tree.nodes.new(kind)

    def link(self, out, into):
        self.tree.links.new(out, into)

    def put(self, value, into):
        """Set a node input to a value, or connect it."""
        if isinstance(value, (int, float)):
            into.default_value = value if into.type == "VALUE" else (value, value, value, 1)
        elif isinstance(value, tuple):
            into.default_value = (*value, 1) if into.type == "RGBA" and len(value) == 3 else value
        else:
            self.link(value, into)

    def attribute(self, name, output):
        node = self.node("ShaderNodeAttribute")
        node.attribute_name = name
        return node.outputs[output]

    def split(self, vector):
        node = self.node("ShaderNodeSeparateXYZ")
        self.link(vector, node.inputs[0])
        return node.outputs

    def combine(self, x=0.0, y=0.0, z=0.0):
        node = self.node("ShaderNodeCombineXYZ")
        for value, into in zip((x, y, z), node.inputs):
            self.put(value, into)
        return node.outputs[0]

    def math(self, operation, a, b=0.0):
        node = self.node("ShaderNodeMath")
        node.operation = operation
        self.put(a, node.inputs[0])
        self.put(b, node.inputs[1])
        return node.outputs[0]

    def fold(self, operation, values):
        result = values[0]
        for value in values[1:]:
            result = self.math(operation, result, value)
        return result

    def mul(self, *values):
        return self.fold("MULTIPLY", values)

    def add(self, *values):
        return self.fold("ADD", values)

    def largest(self, *values):
        return self.fold("MAXIMUM", values)

    def clamp(self, value):
        return self.math("MINIMUM", self.math("MAXIMUM", value, 0.0), 1.0)

    def invert(self, value):
        return self.math("SUBTRACT", 1.0, value)

    def ramp(self, value, start, end, low=0.0, high=1.0):
        """Smooth step from low (value at start) to high (value at end). start may exceed end."""
        node = self.node("ShaderNodeMapRange")
        node.interpolation_type = "SMOOTHSTEP"
        for item, into in zip((value, start, end, low, high), node.inputs):
            self.put(item, into)
        return node.outputs[0]

    def mix(self, factor, a, b, mode="MIX"):
        """Color a where factor is 0, color b where it is 1."""
        node = self.node("ShaderNodeMix")
        node.data_type = "RGBA"
        node.blend_type = mode
        self.put(factor, node.inputs[0])
        self.put(a, node.inputs[6])  # inputs 6 and 7 are the color pair of this node
        self.put(b, node.inputs[7])
        return node.outputs[2]

    def grey(self, color):
        node = self.node("ShaderNodeRGBToBW")
        self.link(color, node.inputs[0])
        return node.outputs[0]

    # Coordinates

    def scaled(self, coordinates, factor, offset=0.0):
        """Coordinates times factor (a number or one per axis), moved by offset."""
        node = self.node("ShaderNodeMapping")
        node.inputs["Scale"].default_value = factor if isinstance(factor, tuple) else (factor,) * 3
        node.inputs["Location"].default_value = (offset, offset * 0.7, offset * 1.3)
        self.link(coordinates, node.inputs["Vector"])
        return node.outputs[0]

    def around(self, center, axis="X", radius=1.0):
        """Polar coordinates around an axis through center: (arc, distance from the axis, along it).

        For marks thrown or swept around a wheel or a hinge, pass the result as `on=`. The arc is
        in metres at the given radius. It jumps where the angle turns over, on one side of the axis."""
        first = "XYZ".index(axis)
        offset = [self.math("SUBTRACT", value, c) for value, c in zip((self.X, self.Y, self.Z), center)]
        a, b = offset[(first + 1) % 3], offset[(first + 2) % 3]
        distance = self.math("SQRT", self.add(self.mul(a, a), self.mul(b, b)))
        arc = self.mul(self.math("ARCTAN2", b, a), radius)
        return self.combine(arc, distance, offset[first])

    # Patterns

    def noise(self, scale, detail=6, roughness=0.6, stretch=(1, 1, 1), offset=0.0, on=None):
        node = self.node("ShaderNodeTexNoise")
        coordinates = self.pos if on is None else on
        self.link(self.scaled(coordinates, stretch, offset), node.inputs["Vector"])
        node.inputs["Scale"].default_value = scale
        node.inputs["Detail"].default_value = detail
        node.inputs["Roughness"].default_value = roughness
        return node.outputs[0]

    def photo(self, path, per_metre, data=False, on=None):
        """A picture file laid over the object from three sides. data=True for non-color pictures."""
        node = self.node("ShaderNodeTexImage")
        node.image = load_picture(path, "Non-Color" if data else "sRGB")
        node.projection = "BOX"
        node.projection_blend = 0.25
        self.link(self.scaled(self.pos if on is None else on, per_metre), node.inputs[0])
        return node.outputs[0]

    def drops(self, density, scale, size=0.45, on=None, offset=0.0):
        """Single splashes or spots. density (0 to 1) decides how many cells hold one."""
        cells = self.node("ShaderNodeTexVoronoi")
        cells.inputs["Scale"].default_value = scale
        coordinates = self.pos if on is None else on
        self.link(self.scaled(coordinates, 1.0, offset), cells.inputs["Vector"])
        random = self.node("ShaderNodeSeparateColor")  # three random numbers per cell
        self.link(cells.outputs["Color"], random.inputs[0])
        ragged = self.noise(scale * 2.2, 3, 0.6, offset=offset + 1)
        distance = self.add(cells.outputs["Distance"], self.mul(self.add(ragged, -0.5), 0.22))
        big = self.mul(random.outputs[1], random.outputs[1], 0.75)  # most drops stay small
        radius = self.mul(size, self.add(0.25, big))
        shape = self.ramp(distance, radius, self.mul(radius, 0.72))
        filled = self.ramp(self.math("SUBTRACT", density, random.outputs[0]), 0.0, 0.02)
        return self.mul(shape, filled)

    def broken(self, mask, by, edge=0.08, amount=1.0):
        """Give a soft mask a real border: it ends where the fine pattern `by` decides, not in a fade."""
        return self.ramp(self.add(mask, self.mul(self.add(by, -0.5), amount)), 0.5, 0.5 + edge)

    # Causes

    def round_normal(self, radius, samples=5):
        node = self.node("ShaderNodeBevel")
        node.samples = samples
        node.inputs["Radius"].default_value = radius
        return node.outputs[0]

    def rubbed(self, radius=0.01, full=0.90):
        """Edges that stick out and get touched, hit or scraped."""
        dot = self.node("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        self.link(self.round_normal(radius, 4), dot.inputs[0])
        self.link(self.geometry.outputs["Normal"], dot.inputs[1])
        return self.ramp(dot.outputs["Value"], 0.995, full)

    def occlusion(self, distance, up=False):
        """1 where the surroundings are open within distance; up looks at the sky only."""
        node = self.node("ShaderNodeAmbientOcclusion")
        node.samples = CORNER_SAMPLES
        node.inputs["Distance"].default_value = distance
        if up:
            self.link(self.combine(z=1.0), node.inputs["Normal"])
        return node.outputs["AO"]

    def corners(self, distance=0.05):
        """Joints and corners where things collect and nobody cleans."""
        return self.ramp(self.occlusion(distance), 0.92, 0.45)

    def rained_on(self, distance=1.5):
        """Open to the sky; 0 under a roof."""
        return self.ramp(self.occlusion(distance, up=True), 0.15, 0.75)

    def lies_on(self, flat=0.6):
        """Faces that carry what falls from above."""
        return self.ramp(self.NZ, flat, 0.95)

    def facing(self, x, y, low=-0.2, high=0.8):
        """Faces turned to the direction (x, y): weather side, shade side."""
        return self.ramp(self.add(self.mul(self.NX, x), self.mul(self.NY, y)), low, high)

    def from_ground(self, ground, reach):
        """Splash water, damp and dirt rising from the ground at height `ground`."""
        return self.ramp(self.Z, ground + reach, ground)

    def near(self, point, full, none):
        """1 within `full` of a touched or spilled-on point, 0 beyond `none`."""
        distance = self.node("ShaderNodeVectorMath")
        distance.operation = "DISTANCE"
        self.link(self.pos, distance.inputs[0])
        distance.inputs[1].default_value = point
        return self.ramp(distance.outputs["Value"], none, full)

    def runs_down(self, points=(), width=0.012, length=0.3, fine=22):
        """Streaks under the given points (nails, holes, brackets) on steep faces.

        Without points: wash marks everywhere on steep faces."""
        steep = self.ramp(self.math("ABSOLUTE", self.NZ), 0.7, 0.3)
        lines = self.noise(fine, 5, 0.65, (1, 1, 0.05), 5.0)
        if not points:
            return self.mul(steep, self.ramp(lines, 0.45, 0.65))
        streaks = []
        for x, y, z in points:
            dx = self.add(self.X, -x)
            dy = self.add(self.Y, -y)
            away = self.math("SQRT", self.add(self.mul(dx, dx), self.mul(dy, dy)))
            fall = self.math("SUBTRACT", z, self.Z)
            ragged = self.add(away, self.mul(self.add(lines, -0.5), width))
            streaks.append(self.mul(self.ramp(ragged, width, width * 0.25),
                                    self.ramp(fall, -0.004, 0.004),
                                    self.ramp(fall, length, length * 0.1)))
        return self.mul(self.largest(*streaks), steep)

    # Result

    def finish(self, color, roughness, metallic=0.0, height=None, depth=0.004, strength=0.5,
               rounding=0.004):
        """Build the shader and return the material.

        height is a pattern pressed into the normals, depth its size in metres. rounding is the
        radius by which hard edges catch the light."""
        shader = self.node("ShaderNodeBsdfPrincipled")
        shader[KIT] = True  # saved with the file and copied with the material
        self.put(color, shader.inputs["Base Color"])
        self.put(roughness, shader.inputs["Roughness"])
        self.put(metallic, shader.inputs["Metallic"])
        normal = self.round_normal(rounding)
        if height is not None:
            bump = self.node("ShaderNodeBump")
            bump.inputs["Strength"].default_value = strength
            bump.inputs["Distance"].default_value = depth
            self.put(height, bump.inputs["Height"])
            self.link(normal, bump.inputs["Normal"])
            normal = bump.outputs[0]
        self.link(normal, shader.inputs["Normal"])
        output = self.node("ShaderNodeOutputMaterial")
        self.link(shader.outputs[0], output.inputs["Surface"])
        output.is_active_output = True
        return self.material


def kit_shader(material):
    """The kit's shader node of a material, if it still feeds the material output; else None."""
    if not material.use_nodes:
        return None
    output = material.node_tree.get_output_node("CYCLES")
    if not output or not output.inputs["Surface"].is_linked:
        return None
    shader = output.inputs["Surface"].links[0].from_node
    return shader if shader.get(KIT) else None


def check_mesh(obj):
    if obj.type != "MESH":
        raise ValueError('"%s" is not a mesh object. Convert it to a mesh first.' % obj.name)


def check_uv(obj):
    check_mesh(obj)
    layers = obj.data.uv_layers
    if not layers:
        raise ValueError('Game mesh "%s" has no UV map. Unwrap it first.' % obj.name)
    # The bake writes into the active map; image nodes and the glTF export read the one set
    # for rendering. Which of the two is meant cannot be guessed.
    shown = next(layer for layer in layers if layer.active_render)
    if layers.active.name != shown.name:
        raise ValueError('Game mesh "%s" has the UV map "%s" active (baked into) but "%s" set for '
                         "rendering (shown with). Make one map both, simplest by removing the "
                         "other one." % (obj.name, layers.active.name, shown.name))


def check(low, highs, resolution):
    """Stop before anything changes. Returns the materials of the detailed copies."""
    if bpy.context.mode != "OBJECT":
        raise ValueError("Blender is in %s mode. Switch to object mode first." % bpy.context.mode)
    if not isinstance(resolution, int) or resolution < 2 or resolution % 2:
        raise ValueError("Resolution %r is not an even whole number above 0. Use for example "
                         "1024 or 2048." % resolution)
    check_uv(low)
    if not highs:
        raise ValueError("No detailed copy given. Pass a list with at least one mesh object.")
    materials = set()
    for obj in highs:
        check_mesh(obj)
        if obj == low:
            raise ValueError('"%s" is both game mesh and detailed copy. Make a copy for the '
                             "details." % obj.name)
        if not obj.visible_get() or obj.hide_select:
            raise ValueError('Detailed copy "%s" is hidden or cannot be selected. Show it first.'
                             % obj.name)
        if not obj.material_slots:
            raise ValueError('Detailed copy "%s" has no material. Give it one made with '
                             "surface_kit.Surface." % obj.name)
        for slot in obj.material_slots:
            if not slot.material:
                raise ValueError('Detailed copy "%s" has an empty material slot. Give it a material '
                                 "made with surface_kit.Surface or remove the slot." % obj.name)
            if not kit_shader(slot.material):
                raise ValueError(
                    'Material "%s" on "%s" was not made with surface_kit, or its shader no longer '
                    "feeds the output. Rebuild it with surface_kit.Surface (plain nodes can be "
                    "added to its tree) or bake it another way." % (slot.material.name, obj.name))
            materials.add(slot.material)
    return materials


def connect(tree, shader_input, into):
    """Give `into` the same source or value as an input of the kit's shader."""
    if shader_input.is_linked:
        tree.links.new(shader_input.links[0].from_socket, into)
    elif into.type == "VALUE":
        into.default_value = shader_input.default_value
    else:
        into.default_value = tuple(shader_input.default_value)


def read_pixels(image):
    width, height = image.size
    pixels = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(pixels)
    return pixels.reshape(height, width, 4)


def bake_passes(materials, target, resolution, reach, samples, images):
    """Bake color, roughness with metallic, normals and occlusion into `target`, an image node."""
    scene = bpy.context.scene
    added, outputs, result = [], [], {}
    try:
        for material in materials:
            tree = material.node_tree
            shader = kit_shader(material)
            output = tree.get_output_node("CYCLES")
            emission = tree.nodes.new("ShaderNodeEmission")
            added.append((tree, emission))
            packed = tree.nodes.new("ShaderNodeCombineColor")  # roughness red, metallic green
            added.append((tree, packed))
            connect(tree, shader.inputs["Roughness"], packed.inputs[0])
            connect(tree, shader.inputs["Metallic"], packed.inputs[1])
            packed.inputs[2].default_value = 0
            outputs.append((tree, shader, output, emission, packed))
        for channel in ("basecolor", "surface", "normal", "occlusion"):
            # Occlusion is soft and noisy: half the size is enough and four times as fast.
            size = resolution // 2 if channel == "occlusion" else resolution
            image = bpy.data.images.new("surface_kit_" + channel, size, size,
                                        float_buffer=channel == "normal")
            images.append(image)
            image.colorspace_settings.name = "sRGB" if channel == "basecolor" else "Non-Color"
            target.image = image
            for tree, shader, output, emission, packed in outputs:
                # Color, roughness and metallic go out as emitted light, which bakes them as they
                # are. A diffuse color pass would leave metal black.
                if channel == "basecolor":
                    connect(tree, shader.inputs["Base Color"], emission.inputs["Color"])
                    tree.links.new(emission.outputs[0], output.inputs["Surface"])
                elif channel == "surface":
                    tree.links.new(packed.outputs[0], emission.inputs["Color"])
                    tree.links.new(emission.outputs[0], output.inputs["Surface"])
                else:
                    tree.links.new(shader.outputs[0], output.inputs["Surface"])
            scene.cycles.samples = OCCLUSION_SAMPLES if channel == "occlusion" else samples
            done = bpy.ops.object.bake(
                type={"normal": "NORMAL", "occlusion": "AO"}.get(channel, "EMIT"),
                # Everything is passed here so that the scene's own bake settings do not count.
                target="IMAGE_TEXTURES", save_mode="INTERNAL", use_clear=True,
                use_selected_to_active=True, use_cage=False, cage_object="",
                cage_extrusion=reach, max_ray_distance=reach * 2,
                margin=max(4, resolution // 256), use_split_materials=False, uv_layer="",
                normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z")
            if "FINISHED" not in done:
                raise RuntimeError("Blender did not finish the %s bake" % channel)
            result[channel] = read_pixels(image)
    finally:
        for tree, shader, output, emission, packed in outputs:
            tree.links.new(shader.outputs[0], output.inputs["Surface"])
        for tree, node in added:
            tree.nodes.remove(node)
    return result


def bake_scene(low, highs, materials, resolution, reach, samples):
    """Set the scene up, bake, and put everything back as it was, also after an error."""
    scene, layer = bpy.context.scene, bpy.context.view_layer
    hidden = [(obj, obj.hide_render) for obj in scene.objects]
    selected = [obj for obj in layer.objects if obj.select_get()]
    active = layer.objects.active
    # Blender 5 moved the multires switch into the bake settings.
    multires = ((scene.render.bake, "use_multires", False)
                if hasattr(scene.render.bake, "use_multires")
                else (scene.render, "use_bake_multires", False))
    # What would change the pictures, with the value it has during the bake.
    settings = [(scene.render, "engine", "CYCLES"),
                multires,
                (scene.render, "use_simplify", False),  # it can drop subdivision of the detail
                (scene.cycles, "use_denoising", False),
                (scene.cycles, "film_exposure", 1.0),
                (scene.cycles, "sample_clamp_direct", 0.0),  # 0 is off
                (scene.cycles, "sample_clamp_indirect", 0.0),
                (layer, "material_override", None)]  # None: every object shows its own
    old = [(owner, name, getattr(owner, name)) for owner, name, _ in settings]
    old.append((scene.cycles, "samples", scene.cycles.samples))  # set for each pass
    world, made_world = scene.world, None
    images, temporary, mesh, material, distance = [], None, None, None, None
    try:
        for owner, name, value in settings:
            setattr(owner, name, value)
        if not world:
            made_world = scene.world = bpy.data.worlds.new("surface_kit")
        distance = scene.world.light_settings.distance
        scene.world.light_settings.distance = 0.8  # how far the baked occlusion looks, metres

        # A copy of the game mesh carries the picture that is baked into.
        temporary = low.copy()
        mesh = temporary.data = low.data.copy()
        material = bpy.data.materials.new("surface_kit_target")
        material.use_nodes = True
        target = material.node_tree.nodes.new("ShaderNodeTexImage")
        material.node_tree.nodes.active = target
        mesh.materials.clear()
        mesh.materials.append(material)
        mesh.polygons.foreach_set("material_index", [0] * len(mesh.polygons))
        scene.collection.objects.link(temporary)
        temporary.material_slots[0].link = "DATA"
        temporary.hide_viewport = temporary.hide_select = temporary.hide_render = False
        # The copy lies on the detailed copy. Seen by any ray but the camera's, it would shade
        # the detail under it and turn occlusion, and every mask that uses it, black. Blender 4.5
        # already leaves the bake target out; this does not rely on that.
        for kind in RAY_KINDS:
            setattr(temporary, "visible_" + kind, False)

        # Nothing else is rendered. This matters most for the game mesh itself: left visible,
        # it shades the detail under it and the baked occlusion is black.
        keep = set(highs) | {temporary}
        for obj in scene.objects:
            obj.hide_render = obj not in keep
        for obj in layer.objects:
            obj.select_set(obj in keep)
        layer.objects.active = temporary
        return bake_passes(materials, target, resolution, reach, samples, images)
    finally:
        if temporary:
            bpy.data.objects.remove(temporary)
        if mesh:
            bpy.data.meshes.remove(mesh)
        if material:
            bpy.data.materials.remove(material)
        for image in images:
            bpy.data.images.remove(image)
        for obj, hide in hidden:
            obj.hide_render = hide
        for obj in layer.objects:
            obj.select_set(obj in selected)
        layer.objects.active = active
        if distance is not None:
            scene.world.light_settings.distance = distance
        if made_world:
            scene.world = None
            bpy.data.worlds.remove(made_world)
        for owner, name, value in old:
            setattr(owner, name, value)


def save_png(path, pixels, color):
    height, width = pixels.shape[:2]
    image = bpy.data.images.new("surface_kit_save", width, height)
    try:
        image.colorspace_settings.name = "sRGB" if color else "Non-Color"
        full = np.ones((height, width, 4), np.float32)
        full[..., :3] = pixels
        image.pixels.foreach_set(full.ravel())
        image.filepath_raw = path
        image.file_format = "PNG"
        image.save()
    finally:
        bpy.data.images.remove(image)


def bake(low, highs, name, out, resolution, samples=3, reach=0.02):
    """Bake the kit materials of the detailed copies `highs` onto the UV map of `low`.

    Writes <name>_basecolor.png, <name>_orm.png (occlusion red, roughness green, metallic blue)
    and <name>_normal.png into the folder `out` and returns their paths. Only `highs` cast shade.
    resolution is the even edge length in pixels. reach is how far in metres detail may stand
    off the game mesh. Wrong input raises ValueError before anything changes."""
    highs = list(highs)
    materials = check(low, highs, resolution)
    os.makedirs(out, exist_ok=True)
    baked = bake_scene(low, highs, materials, resolution, reach, samples)
    occlusion = baked["occlusion"][..., 0].repeat(2, 0).repeat(2, 1)
    pictures = {"basecolor": baked["basecolor"][..., :3],
                "orm": np.dstack([occlusion, baked["surface"][..., 0], baked["surface"][..., 1]]),
                "normal": baked["normal"][..., :3]}
    paths = {}
    for kind, pixels in pictures.items():
        paths[kind] = os.path.abspath(os.path.join(out, "%s_%s.png" % (name, kind)))
        save_png(paths[kind], pixels, color=kind == "basecolor")
    return paths


def occlusion_group():
    group = bpy.data.node_groups.get(GLTF_GROUP) or bpy.data.node_groups.new(GLTF_GROUP,
                                                                             "ShaderNodeTree")
    if not any(item.name == "Occlusion" for item in group.interface.items_tree):
        group.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    return group


def put_on(obj, paths):
    """Replace the materials of the game mesh `obj` by one that shows the pictures of bake()."""
    check_uv(obj)
    images = {}
    for kind in ("basecolor", "orm", "normal"):
        images[kind] = bpy.data.images.load(paths[kind])
        images[kind].colorspace_settings.name = "sRGB" if kind == "basecolor" else "Non-Color"
    if any(len(polygon.vertices) > 4 for polygon in obj.data.polygons):
        print('WARNING: "%s" has faces with more than four corners. The glTF export drops its '
              "tangents then; triangulate these faces and bake again." % obj.name, file=sys.stderr)

    material = bpy.data.materials.new(obj.name + "_baked")
    material.use_nodes = True
    tree = material.node_tree
    shader = next(node for node in tree.nodes if node.type == "BSDF_PRINCIPLED")

    def picture(kind):
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = images[kind]
        return node.outputs["Color"]

    tree.links.new(picture("basecolor"), shader.inputs["Base Color"])
    channels = tree.nodes.new("ShaderNodeSeparateColor")
    tree.links.new(picture("orm"), channels.inputs[0])
    tree.links.new(channels.outputs[1], shader.inputs["Roughness"])
    tree.links.new(channels.outputs[2], shader.inputs["Metallic"])
    normal = tree.nodes.new("ShaderNodeNormalMap")
    tree.links.new(picture("normal"), normal.inputs["Color"])
    tree.links.new(normal.outputs[0], shader.inputs["Normal"])
    group = tree.nodes.new("ShaderNodeGroup")
    group.node_tree = occlusion_group()
    tree.links.new(channels.outputs[0], group.inputs["Occlusion"])

    obj.data.materials.clear()
    obj.data.materials.append(material)
    obj.material_slots[0].link = "DATA"
    obj.data.polygons.foreach_set("material_index", [0] * len(obj.data.polygons))
    return material

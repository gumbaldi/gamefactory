"""Check surface_kit.py with small bakes; Blender does them once per class, the checks read JSON."""
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/game-factory"
sys.path.insert(0, str(SKILL / "scripts"))
from render_views import background_env, default_blender  # noqa: E402

BLENDER = default_blender()

# Shared by the scripts that run inside Blender. sys.argv: kit folder, work folder.
COMMON = r"""
import contextlib, io, json, sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
kit_folder, folder = sys.argv[-2], Path(sys.argv[-1])
sys.path.insert(0, kit_folder)
import surface_kit

RESULT = {}
COLOR, ROUGH = (0.6, 0.2, 0.1), 0.3

def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj

def mesh_object(name, faces, uv=True):
    # Each face is a list of corners; each face gets its own tile of a 3 x 3 UV grid.
    points = [p for face in faces for p in face]
    starts = [sum(len(f) for f in faces[:i]) for i in range(len(faces))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [list(range(s, s + len(f))) for s, f in zip(starts, faces)])
    if uv:
        layer = mesh.uv_layers.new()
        square = [(0.02, 0.02), (0.31, 0.02), (0.31, 0.31), (0.02, 0.31), (0.165, 0.33)]
        for number, polygon in enumerate(mesh.polygons):
            for corner, loop in enumerate(polygon.loop_indices):
                u, v = square[corner]
                layer.data[loop].uv = (u + number % 3 / 3, v + number // 3 / 3)
    return link(bpy.data.objects.new(name, mesh))

def plane(name, size=1.0, z=0.0, uv=True):
    s = size / 2
    return mesh_object(name, [[(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)]], uv)

def cube(name):
    # 1 m, standing on the ground. Order: +X, -X, +Y, -Y, top, bottom; corners (a, b) run along
    # the two other axes, so a place on a face can be given in metres.
    def face(axis, value, first, second, low_first, low_second, turn=False):
        corners = []
        order = ((0, 0), (1, 0), (1, 1), (0, 1))
        for a, b in (order[:1] + order[:0:-1] if turn else order):  # turn: normal outward
            point = [0.0, 0.0, 0.0]
            point[axis] = value
            point[first] = low_first + a
            point[second] = low_second + b
            corners.append(tuple(point))
        return corners
    return mesh_object(name, [
        face(0, 0.5, 1, 2, -0.5, 0), face(0, -0.5, 1, 2, -0.5, 0, turn=True),
        face(1, 0.5, 0, 2, -0.5, 0, turn=True), face(1, -0.5, 0, 2, -0.5, 0),
        face(2, 1.0, 0, 1, -0.5, -0.5), face(2, 0.0, 0, 1, -0.5, -0.5, turn=True)])

def copy_of(obj, material=None):
    high = obj.copy()
    high.data = obj.data.copy()
    high.name = obj.name + "_high"
    link(high)
    high.data.materials.clear()
    if material:
        high.data.materials.append(material)
    return high

def painted(name, color=COLOR, rough=ROUGH, metal=1.0):
    return surface_kit.Surface(name).finish(color, rough, metal)

def pictures(paths):
    images = {}
    for kind, path in paths.items():
        images[kind] = bpy.data.images.load(path)
        images[kind].colorspace_settings.name = "Non-Color"  # the stored numbers
        images[kind] = surface_kit.read_pixels(images[kind])
    return images

def pixel(image, obj, face, point):
    # The stored value at a point of a quad face, found through the face's UVs.
    mesh = obj.data
    polygon = mesh.polygons[face]
    corners = [obj.matrix_world @ mesh.vertices[v].co for v in polygon.vertices]
    uvs = [mesh.uv_layers.active.data[i].uv for i in polygon.loop_indices]
    across, up = corners[1] - corners[0], corners[3] - corners[0]
    offset = Vector(point) - corners[0]
    a, b = offset.dot(across) / across.length_squared, offset.dot(up) / up.length_squared
    uv = uvs[0] + (uvs[1] - uvs[0]) * a + (uvs[3] - uvs[0]) * b
    height, width = image.shape[:2]
    return [float(v) for v in image[int(uv.y * height), int(uv.x * width), :3]]

def face_of(image, obj, face):
    # All stored values of a face, its outermost pixels left out.
    mesh = obj.data
    uvs = [mesh.uv_layers.active.data[i].uv for i in mesh.polygons[face].loop_indices]
    height, width = image.shape[:2]
    left, right = min(u.x for u in uvs), max(u.x for u in uvs)
    low, high = min(u.y for u in uvs), max(u.y for u in uvs)
    return image[int(low * height) + 1:int(high * height) - 1,
                 int(left * width) + 1:int(right * width) - 1, :3]

def scene_state():
    scene, layer = bpy.context.scene, bpy.context.view_layer
    data = bpy.data
    return {
        "objects": {o.name: [o.hide_render, o.select_get(), o.hide_viewport, o.hide_select,
                             o.visible_shadow, o.visible_diffuse] for o in scene.objects},
        "active": layer.objects.active.name if layer.objects.active else None,
        "engine": scene.render.engine,
        "override": layer.material_override.name if layer.material_override else None,
        "cycles": [scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.film_exposure,
                   scene.cycles.device, scene.cycles.sample_clamp_direct,
                   scene.cycles.sample_clamp_indirect],
        "multires": (scene.render.bake.use_multires if bpy.app.version >= (5, 0, 0)
                     else scene.render.use_bake_multires),
        "simplify": [scene.render.use_simplify, scene.render.simplify_subdivision_render],
        "world": [scene.world.name, scene.world.light_settings.distance] if scene.world else None,
        "bake": [scene.render.bake.target, scene.render.bake.normal_space,
                 scene.render.bake.normal_g, scene.render.bake.use_cage, scene.render.bake.margin],
        "materials": {m.name: [sorted(n.name for n in m.node_tree.nodes),
                               sorted("%s.%s>%s.%s" % (l.from_node.name, l.from_socket.identifier,
                                                       l.to_node.name, l.to_socket.identifier)
                                      for l in m.node_tree.links)]
                      for m in data.materials if m.use_nodes},
        "count": [len(data.objects), len(data.meshes), len(data.materials), len(data.images),
                  len(data.worlds)],
    }

def failure(call):
    try:
        call()
    except Exception as error:
        return "%s: %s" % (type(error).__name__, error)
    return None

def finish():
    (folder / RESULT_FILE).write_text(json.dumps(RESULT), encoding="utf-8")
"""

BAKES = COMMON + r"""
RESULT_FILE = "bakes.json"

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)

# A known color, roughness and metallic, on a cube with a rounded detailed copy. The scene has
# no world and settings of its own that must not count.
fresh()
scene = bpy.context.scene
low = cube("crate")
high = copy_of(low, painted("paint"))
high.modifiers.new("bevel", "BEVEL").width = 0.02
other = plane("bystander", z=-1)
other.hide_render = True
scene.render.bake.normal_space, scene.render.bake.normal_g = "OBJECT", "NEG_Y"
scene.render.bake.use_cage, scene.render.bake.margin = True, 0
if bpy.app.version >= (5, 0, 0):
    scene.render.bake.use_multires = True
else:
    scene.render.use_bake_multires = True
scene.cycles.film_exposure = 3.0
scene.cycles.samples, scene.cycles.use_denoising = 77, True
scene.cycles.sample_clamp_direct = scene.cycles.sample_clamp_indirect = 0.05
bpy.context.view_layer.material_override = bpy.data.materials.new("override")
scene.render.use_simplify, scene.render.simplify_subdivision_render = True, 0
for obj in scene.objects:
    obj.select_set(obj == other)
bpy.context.view_layer.objects.active = other
before = scene_state()
paths = surface_kit.bake(low, [high], "crate", str(folder / "crate"), 64)
RESULT["success_state"] = [before, scene_state()]
RESULT["files"] = sorted(p.name for p in (folder / "crate").iterdir())
images = pictures(paths)
RESULT["sizes"] = {kind: list(image.shape[:2]) for kind, image in images.items()}
RESULT["known"] = {kind: pixel(image, low, 4, (0, 0, 1)) for kind, image in images.items()}

# The same scene, now with a world, and an error in the middle of the bake.
scene.world = bpy.data.worlds.new("sky")
scene.world.light_settings.distance = 5.0
before = scene_state()
read, calls = surface_kit.read_pixels, []

def broken_read(image):
    calls.append(image)
    if len(calls) == 3:
        raise RuntimeError("made up fault")
    return read(image)

surface_kit.read_pixels = broken_read
RESULT["error"] = failure(lambda: surface_kit.bake(low, [high], "x", str(folder / "error"), 16))
surface_kit.read_pixels = read
RESULT["error_state"] = [before, scene_state()]
RESULT["error_files"] = [p.name for p in (folder / "error").iterdir()]

# The pictures on the game mesh, exported.
surface_kit.put_on(low, paths)
bpy.data.objects.remove(high)
bpy.data.objects.remove(other)
bpy.ops.export_scene.gltf(filepath=str(folder / "crate.glb"), export_format="GLB",
                          export_tangents=True)
errors = io.StringIO()
with contextlib.redirect_stderr(errors):
    surface_kit.put_on(low, paths)
    RESULT["quad_warning"] = errors.getvalue()
    hexagon = mesh_object("hexagon", [[(0, 0, 0), (1, 0, 0), (1.5, 0.5, 0), (1, 1, 0),
                                       (0, 1, 0), (-0.5, 0.5, 0)]], uv=False)
    hexagon.data.uv_layers.new()
    surface_kit.put_on(hexagon, paths)
RESULT["ngon_warning"] = errors.getvalue()

# A game mesh that lies exactly on its detailed copy: an open flat face stays bright.
fresh()
low = plane("floor")
surface = surface_kit.Surface("floor")
high = copy_of(low, surface.finish(surface.rained_on(), 0.5))
images = pictures(surface_kit.bake(low, [high], "floor", str(folder / "floor"), 64))
RESULT["floor"] = [pixel(images[kind], low, 0, (0, 0, 0))[0] for kind in ("orm", "basecolor")]

# A scene simplified for quicker renders still bakes the subdivided detail.
def bumpy(simplify):
    fresh()
    low = plane("bumpy")
    bpy.context.scene.render.use_simplify = simplify
    bpy.context.scene.render.simplify_subdivision_render = 0
    high = copy_of(low)
    high.data.clear_geometry()
    high.data.from_pydata([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0),
                           (0, 0, 0.08)], [], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])
    high.data.materials.append(painted("bumpy"))
    modifier = high.modifiers.new("smooth", "SUBSURF")
    modifier.levels = modifier.render_levels = 3
    paths = surface_kit.bake(low, [high], "bumpy", str(folder / "bumpy"), 32, reach=0.1)
    return pictures(paths)["normal"]

RESULT["simplify"] = float(abs(bumpy(True) - bumpy(False)).max())

# Masks with a direction on a cube, five per bake: three in the color, two in roughness and
# metallic.
fresh()
low = cube("block")

def masks_of(name, build):
    surface = surface_kit.Surface(name)
    r, g, b, rough, metal = build(surface)
    color = surface.node("ShaderNodeCombineColor")
    for value, into in zip((r, g, b), color.inputs):
        surface.put(value, into)
    high = copy_of(low, surface.finish(color.outputs[0], rough, metal))
    images = pictures(surface_kit.bake(low, [high], name, str(folder / name), 128))
    bpy.data.objects.remove(high)
    return images

def linear(value):
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

def read(images, face, point):
    color = [linear(v) for v in pixel(images["basecolor"], low, face, point)]
    return color + pixel(images["orm"], low, face, point)[1:]

PLACES = {"x": (0, (0.5, 0, 0.5)), "-x": (1, (-0.5, 0, 0.5)), "y": (2, (0, 0.5, 0.5)),
          "top": (4, (0, 0, 1)), "bottom": (5, (0, 0, 0))}

images = masks_of("sky", lambda s: (s.lies_on(), s.facing(1, 0), s.from_ground(0.0, 0.6),
                                    s.rained_on(), s.rubbed(0.15)))
RESULT["faces"] = {place: read(images, *where) for place, where in PLACES.items()}
# Occlusion is noisy: the open sky is judged by the whole face.
RESULT["sky"] = {place: float(face_of(images["orm"], low, face)[..., 1].mean())
                 for place, (face, _) in PLACES.items()}
RESULT["ground"] = [read(images, 0, (0.5, 0, z))[2] for z in (0.1, 0.9)]
# Sample along the edge and the middle. Individual bevel samples vary between Cycles versions.
RESULT["edge"] = [[read(images, 4, (x, y / 10, 1))[4] for y in range(-3, 4)]
                  for x in (0.47, 0.0)]

images = masks_of("points", lambda s: (
    s.near((0.5, 0, 0.9), 0.1, 0.4), s.runs_down([(0.5, 0, 0.8)], width=0.15, length=0.5),
    s.runs_down([(0.5, 0, 0.8), (0, -0.5, 0.8)], width=0.15, length=0.5), 0.0, 0.0))
RESULT["near"] = [read(images, 0, (0.5, 0, z))[0] for z in (0.85, 0.2)]
RESULT["streak"] = {
    "below": read(images, 0, (0.5, 0, 0.7))[1], "above": read(images, 0, (0.5, 0, 0.9))[1],
    "aside": read(images, 0, (0.5, 0.4, 0.7))[1], "other face": read(images, 1, (-0.5, 0, 0.7))[1],
    "second point": read(images, 3, (0, -0.5, 0.7))[2]}

images = masks_of("wash", lambda s: (s.runs_down(), s.broken(0.0, 0.5), s.broken(1.0, 0.5),
                                     s.from_ground(0.0, 0.5), 0.0))
RESULT["wash"] = [float(face_of(images["basecolor"], low, face)[..., 0].mean())
                  for face in (0, 1, 2, 3, 4)]
RESULT["broken"] = read(images, 4, (0, 0, 1))[1:3]

# Drops: none at density 0, many at density 1, and other places around an axis.
images = masks_of("drops", lambda s: (
    s.drops(0.0, 25), s.drops(1.0, 25), s.drops(1.0, 25, on=s.around((0, 0, 0.5), "X", 0.5)),
    0.0, 0.0))
top = face_of(images["basecolor"], low, 4)
RESULT["drops"] = [float(top[..., i].mean()) for i in range(3)]
RESULT["drops_moved"] = float(abs(top[..., 1] - top[..., 2]).mean())

# Inner corner against open floor.
fresh()
low = mesh_object("angle", [[(0, -0.5, 0), (1, -0.5, 0), (1, 0.5, 0), (0, 0.5, 0)],
                            [(0, 0.5, 0), (0, 0.5, 1), (0, -0.5, 1), (0, -0.5, 0)]])
surface = surface_kit.Surface("angle")
high = copy_of(low, surface.finish(surface.corners(0.3), 0.5))
images = pictures(surface_kit.bake(low, [high], "angle", str(folder / "angle"), 64))
RESULT["corner"] = [pixel(images["basecolor"], low, 0, (x, 0, 0))[0] for x in (0.03, 0.7)]

# Every helper and pattern once in one material, on two detailed copies with attributes.
fresh()
low = cube("all")
picture = bpy.data.images.new("tile", 4, 4)
picture.filepath_raw, picture.file_format = str(folder / "tile.png"), "PNG"
picture.save()
s = surface_kit.Surface("everything")
grain = s.noise(40, stretch=(1, 1, 0.05), offset=2, on=s.part)
photo = s.photo(str(folder / "tile.png"), 2.0)
rough = s.photo(str(folder / "tile.png"), 2.0, data=True, on=s.scaled(s.pos, (1, 2, 1)))
masks = s.largest(s.rubbed(), s.corners(), s.rained_on(), s.lies_on(), s.facing(0, 1),
                  s.from_ground(0, 0.3), s.near((0, 0, 1), 0.1, 0.3), s.runs_down(),
                  s.runs_down([(0.5, 0, 0.8)]), s.drops(0.5, 20),
                  s.broken(s.clamp(s.add(grain, s.invert(s.seed))), s.noise(60)))
color = s.mix(masks, s.mix(0.5, (0.2, 0.1, 0.05), photo, "MULTIPLY"), 0.4)
material = s.finish(color, s.mul(rough, 0.5), 0.0, height=s.add(grain, s.grey(photo)))
high = copy_of(low, material)
for name, kind in (("part", "FLOAT_VECTOR"), ("seed", "FLOAT")):
    high.data.attributes.new(name, kind, "POINT")
second = copy_of(high, material.copy())  # a copied material is a kit material too
RESULT["copy_name"] = second.data.materials[0].name
second.location.x = 2
RESULT["all"] = sorted(surface_kit.bake(low, [high, second], "all", str(folder / "all"), 32))

# One picture file as color and as data, in one material and in a second one, while the scene
# already uses it in another way.
fresh()
low = plane("tiled")
tile = bpy.data.images.new("tile", 4, 4)
tile.pixels.foreach_set([0.5, 0.5, 0.5, 1.0] * 16)
tile.filepath_raw, tile.file_format = str(folder / "grey.png"), "PNG"
tile.save()
bpy.data.images.remove(tile)
earlier = bpy.data.images.load(str(folder / "grey.png"))
earlier.colorspace_settings.name = "Non-Color"
one, two = surface_kit.Surface("one"), surface_kit.Surface("two")
color = one.photo(str(folder / "grey.png"), 1.0)
rough = one.photo(str(folder / "grey.png"), 1.0, data=True)
again = two.photo(str(folder / "grey.png"), 2.0)
RESULT["photo_spaces"] = [socket.node.image.colorspace_settings.name
                          for socket in (color, rough, again)]
RESULT["photo_earlier"] = [earlier.colorspace_settings.name,
                           any(socket.node.image == earlier for socket in (color, again))]
RESULT["photo_shared"] = [color.node.image == again.node.image,
                          color.node.image == rough.node.image, rough.node.image == earlier]
high = copy_of(low, one.finish(color, rough))
images = pictures(surface_kit.bake(low, [high], "tiled", str(folder / "tiled"), 16))
RESULT["photo_baked"] = [pixel(images["basecolor"], low, 0, (0, 0, 0))[0],
                         pixel(images["orm"], low, 0, (0, 0, 0))[1]]

# Wrong input: a message, no picture, nothing changed.
fresh()
low = plane("game")
good = copy_of(low, painted("fine"))
good.name = "good"
foreign = bpy.data.materials.new("foreign")
foreign.use_nodes = True
cut = painted("cut")
cut.node_tree.links.remove(cut.node_tree.get_output_node("CYCLES").inputs["Surface"].links[0])
empty_slot = copy_of(low)
empty_slot.name = "empty_slot"
empty_slot.data.materials.append(None)
curve = link(bpy.data.objects.new("wire", bpy.data.curves.new("wire", "CURVE")))
hidden = copy_of(low, painted("unseen"))
hidden.name = "hidden"
hidden.hide_set(True)
bare = plane("bare", uv=False)
no_material = copy_of(low)
no_material.name = "naked"
split = plane("split")  # baked into one UV map, shown with the other
split.data.uv_layers.new(name="atlas")
split.data.uv_layers.active_index = 1
CASES = {
    "two_uv_maps": (split, [good], 64),
    "foreign": (low, [good, copy_of(low, foreign)], 64),
    "cut": (low, [copy_of(low, cut)], 64),
    "empty_slot": (low, [good, empty_slot], 64),
    "no_material": (low, [no_material], 64),
    "no_uv": (bare, [good], 64),
    "odd": (low, [good], 65),
    "zero": (low, [good], 0),
    "no_highs": (low, [], 64),
    "curve": (low, [curve], 64),
    "same": (low, [low], 64),
    "hidden": (low, [hidden], 64),
}
RESULT["failures"] = {}
for name, (game, highs, size) in CASES.items():
    out = folder / ("fail_" + name)
    before = scene_state()
    message = failure(lambda: surface_kit.bake(game, highs, name, str(out), size))
    RESULT["failures"][name] = {"message": message, "written": out.exists(),
                                "unchanged": before == scene_state()}

before = scene_state()
message = failure(lambda: surface_kit.put_on(split, {}))
RESULT["failures"]["two_uv_maps_put_on"] = {"message": message, "written": False,
                                            "unchanged": before == scene_state()}

bpy.context.view_layer.objects.active = good
bpy.ops.object.mode_set(mode="EDIT")
message = failure(lambda: surface_kit.bake(low, [good], "edit", str(folder / "fail_edit"), 64))
RESULT["failures"]["edit_mode"] = {"message": message, "written": (folder / "fail_edit").exists(),
                                   "unchanged": bpy.context.mode == "EDIT_MESH"}

# For the second Blender: a kit material saved in a file.
fresh()
low = plane("kept")
copy_of(low, painted("stored"))
bpy.ops.wm.save_as_mainfile(filepath=str(folder / "saved.blend"))
finish()
"""

RELOAD = COMMON + r"""
RESULT_FILE = "reload.json"
bpy.ops.wm.open_mainfile(filepath=str(folder / "saved.blend"))
low = bpy.data.objects["kept"]
high = bpy.data.objects["kept_high"]
paths = surface_kit.bake(low, [high], "kept", str(folder / "kept"), 16)
RESULT["color"] = pixel(pictures(paths)["basecolor"], low, 0, (0, 0, 0))
finish()
"""


def run_blender(script, root, *args):
    result = subprocess.run([BLENDER, "--background", "--factory-startup", "--threads", "8",
                             "--python-exit-code", "1", "--python", str(script), "--", *args],
                            cwd=root, capture_output=True, text=True, timeout=300,
                            env=background_env())
    if result.returncode:
        raise AssertionError(result.stdout[-4000:] + result.stderr[-4000:])
    return result


def srgb(value):
    return value * 12.92 if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055


@unittest.skipUnless(BLENDER, "Blender is not on PATH: surface_kit.py is not baked")
class BakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        for name, text in (("bakes", BAKES), ("reload", RELOAD)):
            script = cls.root / (name + ".py")
            script.write_text(text, encoding="utf-8")
            run_blender(script, cls.root, str(SKILL / "scripts"), str(cls.root))
        cls.result = json.loads((cls.root / "bakes.json").read_text(encoding="utf-8"))
        cls.reload = json.loads((cls.root / "reload.json").read_text(encoding="utf-8"))

    def near(self, found, wanted, delta=0.02):
        for one, other in zip(found, wanted, strict=True):
            self.assertAlmostEqual(one, other, delta=delta, msg="%s != %s" % (found, wanted))

    def test_three_pictures_hold_the_known_color_roughness_and_metallic(self):
        self.assertEqual(self.result["files"],
                         ["crate_basecolor.png", "crate_normal.png", "crate_orm.png"])
        self.assertEqual(self.result["sizes"], dict.fromkeys(("basecolor", "normal", "orm"), [64, 64]))
        known = self.result["known"]
        self.near(known["basecolor"], [srgb(v) for v in (0.6, 0.2, 0.1)])
        occlusion, roughness, metallic = known["orm"]
        self.assertGreater(occlusion, 0.95)
        self.near([roughness, metallic], [0.3, 1.0])
        self.near(known["normal"], [0.5, 0.5, 1.0])

    def test_a_game_mesh_on_its_detail_does_not_darken_it(self):
        occlusion, open_to_sky = self.result["floor"]
        self.assertGreater(occlusion, 0.95)
        self.assertGreater(open_to_sky, 0.95)

    def test_saved_and_copied_materials_still_bake(self):
        self.near(self.reload["color"], [srgb(v) for v in (0.6, 0.2, 0.1)])
        self.assertEqual(self.result["copy_name"], "everything.001")

    def test_one_picture_as_color_and_as_data(self):
        self.assertEqual(self.result["photo_spaces"], ["sRGB", "Non-Color", "sRGB"])
        self.assertEqual(self.result["photo_earlier"], ["Non-Color", False])
        # The two color uses share one image, the data use takes the one that was there.
        self.assertEqual(self.result["photo_shared"], [True, False, True])
        # A grey of 0.5: read as color it goes back into the color picture as it was.
        self.near(self.result["photo_baked"], [0.5, 0.5])

    def test_a_simplified_scene_bakes_like_any_other(self):
        self.assertLess(self.result["simplify"], 0.01)

    def test_every_mask_and_pattern_bakes(self):
        self.assertEqual(self.result["all"], ["basecolor", "normal", "orm"])

    def test_masks_with_a_direction_follow_it(self):
        faces = self.result["faces"]  # per face: lies_on, facing +X, from_ground
        sky = self.result["sky"]
        self.assertGreater(sky["top"], 0.95)
        self.assertLess(sky["x"], sky["top"] - 0.2)
        self.assertGreater(sky["x"], sky["bottom"] + 0.3)
        self.assertLess(sky["bottom"], 0.05)
        self.near([faces[n][0] for n in ("top", "x", "bottom")], [1, 0, 0], 0.03)
        self.near([faces[n][1] for n in ("x", "-x")], [1, 0], 0.03)
        low, high = self.result["ground"]
        self.assertGreater(low, 0.85)
        self.assertLess(high, 0.05)
        edge, middle = self.result["edge"]
        self.assertGreater(sum(edge) / len(edge), 0.5)
        self.assertLess(max(middle), 0.05)

    def test_near_and_runs_down_start_at_their_points(self):
        close, far = self.result["near"]
        self.assertGreater(close, 0.9)
        self.assertLess(far, 0.05)
        streak = self.result["streak"]
        self.assertGreater(streak["below"], 0.7, streak)
        self.assertGreater(streak["second point"], 0.7, streak)
        for place in ("above", "aside", "other face"):
            self.assertLess(streak[place], 0.05, streak)

    def test_wash_marks_drops_broken_and_corners(self):
        *sides, top = self.result["wash"]
        self.assertLess(top, 0.01)
        for side in sides:
            self.assertGreater(side, 0.03, sides)
        self.near(self.result["broken"], [0, 1])
        none, many, around = self.result["drops"]
        self.assertLess(none, 0.005)
        self.assertGreater(many, 0.03)
        self.assertGreater(around, 0.03)
        self.assertGreater(self.result["drops_moved"], 0.03)
        corner, open_floor = self.result["corner"]
        self.assertGreater(corner, 0.6)
        self.assertLess(open_floor, 0.1)

    def test_the_scene_is_as_before_after_success_and_error(self):
        self.assertEqual(*self.result["success_state"])
        self.assertIn("made up fault", self.result["error"])
        self.assertEqual(*self.result["error_state"])
        self.assertEqual(self.result["error_files"], [])

    def test_wrong_input_is_named_and_nothing_happens(self):
        wanted = {
            "foreign": ('"foreign"', "surface_kit.Surface"),
            "cut": ('"cut"', "no longer feeds the output"),
            "empty_slot": ('"empty_slot"', "empty material slot"),
            "no_material": ('"naked"', "has no material"),
            "no_uv": ('"bare"', "Unwrap it first"),
            "odd": ("65", "even"),
            "zero": ("0", "even"),
            "no_highs": ("No detailed copy", "Pass a list"),
            "curve": ('"wire"', "Convert it to a mesh"),
            "same": ('"game"', "Make a copy"),
            "hidden": ('"hidden"', "Show it first"),
            "edit_mode": ("EDIT_MESH", "Switch to object mode"),
            "two_uv_maps": ('"split"', '"atlas"', '"UVMap"', "removing the other"),
            "two_uv_maps_put_on": ('"split"', '"atlas"', '"UVMap"', "removing the other"),
        }
        self.assertEqual(set(wanted), set(self.result["failures"]))
        for name, words in wanted.items():
            with self.subTest(name):
                found = self.result["failures"][name]
                self.assertIsNotNone(found["message"])
                self.assertTrue(found["message"].startswith("ValueError: "), found["message"])
                for word in words:
                    self.assertIn(word, found["message"])
                self.assertFalse(found["written"])
                self.assertTrue(found["unchanged"])

    def test_the_exported_file_holds_color_normal_and_packed_channels(self):
        data = (self.root / "crate.glb").read_bytes()
        length = struct.unpack("<I", data[12:16])[0]
        document = json.loads(data[20:20 + length])
        material, = document["materials"]
        surface = material["pbrMetallicRoughness"]

        def image_of(entry):
            return document["textures"][entry["index"]]["source"]

        color = image_of(surface["baseColorTexture"])
        packed = image_of(surface["metallicRoughnessTexture"])
        normal = image_of(material["normalTexture"])
        self.assertEqual(image_of(material["occlusionTexture"]), packed)
        self.assertEqual(len({color, packed, normal}), 3)
        self.assertIn("TANGENT", document["meshes"][0]["primitives"][0]["attributes"])

    def test_godot_probe_reads_the_glb_without_extracting_textures(self):
        godot = shutil.which("godot")
        if not godot or not subprocess.check_output([godot, "--version"], timeout=15).startswith(b"4."):
            self.skipTest("Godot 4 is required for the GLB probe")
        folder = self.root / "probe"
        folder.mkdir()
        model = folder / "crate.glb"
        shutil.copyfile(self.root / model.name, model)
        probe = SKILL / "scripts/glb_probe.gd"
        result = subprocess.run([godot, "--headless", "--script", str(probe), "--", str(model)],
                                cwd=folder, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(next(line for line in result.stdout.splitlines() if line.startswith("{")))
        self.assertEqual(report["mesh_instances"], 1)
        self.assertEqual(report["surfaces_without_uv0"], 0)
        self.assertEqual(list(folder.glob("*.png")), [])

    def test_faces_with_more_than_four_corners_are_warned_about(self):
        self.assertEqual(self.result["quad_warning"], "")
        self.assertIn("WARNING", self.result["ngon_warning"])
        self.assertIn('"hexagon"', self.result["ngon_warning"])

    def test_the_example_on_the_page_runs(self):
        page = (SKILL / "references/surfaces.md").read_text(encoding="utf-8")
        example = page.split("```python\n", 1)[1].split("```", 1)[0]
        placeholder = "path/to/game-factory/scripts"
        self.assertIn(placeholder, example)
        folder = self.root / "example"
        folder.mkdir()
        script = folder / "example.py"
        keep_clean = "import sys\nsys.dont_write_bytecode = True  # no cache files in the skill\n"
        script.write_text(keep_clean + example.replace(placeholder, (SKILL / "scripts").as_posix()),
                          encoding="utf-8")
        run_blender(script, folder)
        self.assertGreater((folder / "post.glb").stat().st_size, 1000)
        self.assertEqual(sorted(p.name for p in (folder / "textures").iterdir()),
                         ["post_basecolor.png", "post_normal.png", "post_orm.png"])


if __name__ == "__main__":
    unittest.main()

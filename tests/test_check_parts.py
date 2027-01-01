"""Check check_parts.py with small models that Blender builds once per class."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/check_parts.py"
sys.path.insert(0, str(SCRIPT.parent))
from render_views import background_env, default_blender  # noqa: E402

BLENDER = default_blender()

# Every model has a 2 x 1 x 1 m box as "body"; boxes are (name, low corner, high corner).
BUILD = r"""
import bpy, sys
folder = sys.argv[-1]

def box(name, low, high):
    x, y, z = zip(low, high)
    points = [(a, b, c) for a in x for b in y for c in z]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj

def model(file, *boxes, join=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made = [box("body", (-1, -.5, 0), (1, .5, 1))] + [box(*b) for b in boxes]
    if join:
        for obj in made:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = made[0]
        bpy.ops.object.join()
    if file.endswith(".glb"):
        bpy.ops.export_scene.gltf(filepath=folder + "/" + file)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=folder + "/" + file)

# A knob flush on the end, one sunk into the top, a part hidden inside the body and a foot
# 0.5 mm below it.
model("good.glb",
      ("flush", (1, -.1, .4), (1.1, .1, .6)),
      ("sunk", (-.9, -.1, .9), (-.7, .1, 1.0)),
      ("hidden", (-.2, -.2, .3), (.2, .2, .6)),
      ("foot", (.5, -.1, -.05), (.6, .1, -.0005)), join=True)
model("apart.blend", ("knob", (1.01, -.1, .4), (1.0 + .11, .1, .6)))
model("group.blend", ("sign", (-.2, -.1, 1.2), (.2, .1, 1.3)),
      ("lamp", (.2, -.1, 1.2), (.3, .1, 1.3)))
model("crossed.blend", ("low", (-2, -.05, 1.0005), (2, .05, 1.1)),
      ("high", (-.05, -2, 1.1005), (.05, 2, 1.2)))
model("joined.glb", ("knob", (1.01, -.1, .4), (1.11, .1, .6)), join=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.save_as_mainfile(filepath=folder + "/empty.blend")
"""


@unittest.skipUnless(BLENDER, "Blender is not on PATH: check_parts.py is not tested")
class PartsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        build = cls.root / "build.py"
        build.write_text(BUILD, encoding="utf-8")
        subprocess.run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(build), "--", str(cls.root)], check=True,
                       capture_output=True, env=background_env())

    def check(self, model, *args, code=0, **job):
        extra = []
        if job:
            data = {"forward": "+X", "dimensions_m": {"length": 2, "width": 1, "height": 1}}
            data.update(job)
            (self.root / "job.json").write_text(json.dumps(data), encoding="utf-8")
            extra = ["--job", str(self.root / "job.json")]
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root / model), *extra, *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_touching_parts_and_correct_size_pass(self):
        output = self.check("good.glb", dimensions_m={"length": 2.1, "width": 1, "height": 1.05})
        self.assertIn("5 parts", output)
        self.assertIn("main body", output)
        self.assertIn("PASSED", output)

    def test_partial_size_checks_only_supplied_axes_in_model_orientation(self):
        output = self.check("good.glb", "--partial-size", forward="-Y", dimensions_m={"width": 2.1})
        self.assertIn("size width  passed", output)
        self.assertIn("size length NOT CHECKED", output)
        self.assertIn("size height NOT CHECKED", output)
        self.assertIn("PASSED (partial size check)", output)
        output = self.check("good.glb", "--partial-size", code=6,
                            dimensions_m={"length": 2.1, "height": 1.3})
        self.assertIn("size height WRONG", output)
        self.assertIn("FAILED (partial size check)", output)

    def test_partial_size_requires_explicit_opt_in_and_valid_targets(self):
        self.check("good.glb", code=2, dimensions_m={"width": 1})
        self.check("good.glb", "--partial-size", code=2)
        for size in ({}, {"width": 1, "heigth": 1}, {"width": True}, {"length": 0}):
            with self.subTest(size=size):
                self.check("good.glb", "--partial-size", code=2, dimensions_m=size)

    def test_one_centimetre_gap_is_named(self):
        output = self.check("apart.blend", code=6)
        self.assertIn("gap 10.0 mm from knob to body", output)
        self.assertIn("size: NOT CHECKED", output)
        self.check("apart.blend", "--gap", "0.011")

    def test_joined_glb_is_split_into_pieces_not_at_hard_edges(self):
        output = self.check("joined.glb", code=6)
        self.assertIn("2 parts", output)
        self.assertIn("body#2 at centre (1.060, 0.000, 0.500)", output)
        self.check("joined.glb", separate_parts=["body#2"], dimensions_m={
            "length": 2.11, "width": 1, "height": 1})

    def test_declared_part_passes_and_group_is_reported(self):
        size = {"length": 2, "width": 1, "height": 1.3}
        output = self.check("group.blend", code=6, dimensions_m=size)
        self.assertIn("FLOATING group of 2", output)
        self.assertIn("gap 200.0 mm", output)
        output = self.check("group.blend", code=6, dimensions_m=size, separate_parts=["sign"])
        self.assertIn("lamp at", output)
        self.check("group.blend", dimensions_m=size, separate_parts=["sign", "lamp"])

    def test_crossed_edges_within_the_gap_touch(self):
        self.check("crossed.blend")
        self.assertIn("gap 0.5 mm", self.check("crossed.blend", "--gap", "0.0001", code=6))

    def test_unknown_name_is_an_error(self):
        output = self.check("apart.blend", code=2, separate_parts=["knop"])
        self.assertIn("knop", output)
        self.assertIn("knob", output)

    def test_wrong_size_names_the_axis(self):
        size = {"length": 2.1, "width": 1, "height": 1.3125}
        output = self.check("good.glb", code=6, dimensions_m=size)
        self.assertIn("size height WRONG", output)
        self.assertIn("-20.0 %", output)
        self.assertIn("size length passed", output)
        self.check("good.glb", "--tolerance", "21", dimensions_m=size)

    def test_nothing_to_check_never_passes(self):
        self.assertNotIn("PASSED", self.check("empty.blend", code=4))
        (self.root / "junk.glb").write_bytes(b"junk")
        self.assertNotIn("PASSED", self.check("junk.glb", code=4))
        self.check("gone.glb", code=2)


if __name__ == "__main__":
    unittest.main()

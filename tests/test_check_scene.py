"""Check check_scene.py with small rooms that Blender builds once per class."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/check_scene.py"
sys.path.insert(0, str(SCRIPT.parent))
from render_views import background_env, default_blender  # noqa: E402

BLENDER = default_blender()

# A house of 2 x 2 x 2 m, faces outwards. Faces can be left out. Sticks are thin triangles.
BUILD = r"""
import bpy, sys
folder = sys.argv[-1]
CUBE = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
POINTS = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (0, 2)]

def add(name, points, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    mesh.materials.append(bpy.data.materials.new(name + " paint"))
    bpy.context.scene.collection.objects.link(obj)

def model(file, faces, *sticks, sheet=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    add("house", POINTS, faces)
    for name, a, b in sticks:
        add(name, [a, b, (b[0], b[1], b[2] + .05)], [(0, 1, 2)])
    if sheet:
        add("sheet", [(-3, 3, 0), (3, 3, 0), (3, 3, 3), (-3, 3, 3)], sheet)
    bpy.ops.wm.save_as_mainfile(filepath=folder + "/" + file)

model("closed.blend", CUBE, ("twig", (0, -2, 1), (0, -1.001, 1)))
model("open.blend", CUBE[:5])
model("pierced.blend", CUBE, ("twig", (0, -2, 1), (0, -.5, 1)))
model("sheet.blend", CUBE, sheet=[(0, 1, 2, 3), (3, 2, 1, 0)])
# A door 1 m wide and 4 cm thick in front of the house, its hinge at x = 2, and a post in its way.
DOOR = [(x, y, z) for x in (2, 3) for y in (-2.04, -2) for z in (0, 2)]
POST = [(x, y, z) for x in (1.95, 2.05) for y in (-2.85, -2.75) for z in (0, 2)]
HINGE = [(x, y, z) for x in (1.98, 2.02) for y in (-2.02, -1.98) for z in (.5, .6)]
bpy.ops.wm.read_factory_settings(use_empty=True)
add("door", DOOR, CUBE)
add("iron", HINGE + POST, CUBE + [tuple(i + 8 for i in face) for face in CUBE])
add("post", [(x + 9, y, z) for x, y, z in POST], CUBE)
bpy.ops.wm.save_as_mainfile(filepath=folder + "/door.blend")
model("back.blend", CUBE, sheet=[(3, 2, 1, 0)])
"""


@unittest.skipUnless(BLENDER, "Blender is not on PATH: check_scene.py is not tested")
class SceneTests(unittest.TestCase):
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

    def check(self, model, *args, code=0):
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root / model), *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_closed_house_and_touching_twig_pass(self):
        output = self.check("closed.blend", "--eye=0,-4,1.6", "--eye=4,4,5", "--ignore", "twig")
        self.assertIn("HOLES: 0 of 12000", output)
        self.assertIn("PASSED", self.check("closed.blend", "--soft", "twig"))

    def test_missing_roof_is_found_only_from_above(self):
        self.check("open.blend", "--eye=0,-4,1")
        output = self.check("open.blend", "--eye=0,-4,5", code=6)
        self.assertIn("x house / house paint near", output)
        self.assertIn("FAILED", output)

    def test_twig_through_a_wall_is_found(self):
        output = self.check("pierced.blend", "--soft", "twig", code=6)
        self.assertIn("twig / twig paint through house / house paint", output)
        self.assertIn("(0.00, -1.00, 1.0", output)

    def test_sheets(self):
        self.check("sheet.blend", "--eye=0,5,1.6", "--eye=0,-4,5")
        seen_from_behind = [e for e in ("--eye=0,5,1.6", "--eye=0,2,1.6")
                            if subprocess.run([sys.executable, str(SCRIPT), str(self.root / "back.blend"), e],
                                              capture_output=True).returncode == 6]
        self.assertEqual(len(seen_from_behind), 1)
        self.check("back.blend", *seen_from_behind, "--two-sided", "sheet")
        self.check("back.blend", *seen_from_behind, "--two-sided", "sheet paint")

    def test_moving_part(self):
        output = self.check("door.blend", "--turn=door@2,-2,0@z@-120", code=6)
        self.assertIn("MOVING door over 120 degrees: hits", output)
        # The hinge belongs to the same object as the post, and only the post is in the way.
        self.assertRegex(output, r"iron / iron paint after (6\d|7\d)% of the way")
        self.assertRegex(output, r"is that meant\? iron / iron paint near .*m from the hinge line")
        self.assertIn("nothing new", self.check("door.blend", "--turn=door@2,-2,0@z@-70"))
        self.assertIn("nothing new", self.check("door.blend", "--turn=door@2,-2,0@z@90"))
        self.check("door.blend", "--turn=door@2,-2,0@z@-120", "--ignore", "iron")
        self.assertIn("nothing new", self.check("door.blend", "--slide=door@1,0,0"))
        self.assertIn("over 1.00 m: hits", self.check("door.blend", "--slide=door@0,-1,0", "--slide=post@-9,0,0",
                                                     "--slide=post@1,0,0", code=6))

    def test_bad_input(self):
        self.assertIn("--turn needs", self.check("door.blend", "--turn=door@2,-2@z@90", code=2))
        self.assertIn("--slide needs", self.check("door.blend", "--slide=door@0,0,0", code=2))
        self.assertIn("no such object or material: gate", self.check("door.blend", "--slide=gate@0,1,0", code=2))
        self.assertIn("no such object or material: nothing", self.check("closed.blend", "--soft", "nothing", code=2))
        self.assertIn("three numbers", self.check("closed.blend", "--eye=1,2", code=2))
        self.assertIn("at least one", self.check("closed.blend", code=2))


if __name__ == "__main__":
    unittest.main()

"""Check render_views.py: real renders with Blender, and the Blender call with stand-ins."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

try:
    from PIL import Image
except ImportError:
    Image = None

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts"
sys.path.insert(0, str(SCRIPTS))
import render_views  # noqa: E402

BLENDER = render_views.default_blender()
PICTURES = ["%s.png" % view for view in render_views.VIEWS]
RESULTS = ["render_info.json"] + PICTURES

# Front is +X, so the object's left is +Y. A 2 x 1 x 1 m body carries a red knob at its front
# left top. The knob is hidden in the viewport only, so it must be rendered. The two green
# boxes are switched off for rendering, one itself and one through its collection.
BUILD = r"""
import bpy, sys
folder = sys.argv[-1]

def box(name, low, high, color, collection=None):
    x, y, z = zip(low, high)
    points = [(a, b, c) for a in x for b in y for c in z]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj

GREY, RED, GREEN = (.5, .5, .5, 1), (1, 0, 0, 1), (0, 1, 0, 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
box("body", (-1, -.5, 0), (1, .5, 1), GREY)
box("knob", (.6, .2, 1), (1, .5, 1.5), RED).hide_viewport = True
box("hidden", (-1, -.5, 1), (-.4, .5, 2), GREEN).hide_render = True
off = bpy.data.collections.new("off")
bpy.context.scene.collection.children.link(off)
off.hide_render = True
box("in_hidden_collection", (-.3, -1.5, 0), (.3, -.5, 2), GREEN, off)
bpy.ops.wm.save_as_mainfile(filepath=folder + "/model.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
box("hidden", (-1, -.5, 0), (1, .5, 1), GREEN).hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=folder + "/nothing_visible.blend")
"""


def temporary_folder(add_cleanup):
    folder = tempfile.TemporaryDirectory()
    add_cleanup(folder.cleanup)
    return Path(folder.name)


def old_results(out):
    out.mkdir()
    for name in RESULTS:
        (out / name).write_text("old", encoding="utf-8")


def render(model, out, *args):
    return subprocess.run([sys.executable, str(SCRIPTS / "render_views.py"), str(model),
                           "--out", str(out), "--forward", "+X", "--res", "96", *args],
                          capture_output=True, text=True)


@unittest.skipUnless(BLENDER, "Blender is not on PATH: render_views.py is not rendered")
class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = temporary_folder(cls.addClassCleanup)
        build = cls.root / "build.py"
        build.write_text(BUILD, encoding="utf-8")
        subprocess.run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(build), "--", str(cls.root)], check=True,
                       capture_output=True, env=render_views.background_env())
        cls.out = cls.root / "all"
        result = render(cls.root / "model.blend", cls.out)
        if result.returncode:
            raise AssertionError(result.stdout + result.stderr)
        cls.info = json.loads((cls.out / "render_info.json").read_text(encoding="utf-8"))

    def test_hidden_objects_do_not_count_for_the_size(self):
        size = self.info["size_m"]
        for name, metres in (("length", 2), ("width", 1), ("height", 1.5)):
            self.assertAlmostEqual(size[name], metres, places=5, msg=name)

    @unittest.skipIf(Image is None, "Pillow is not installed: the pictures are not read")
    def test_views_are_not_mirrored_and_show_no_hidden_object(self):
        # Where the knob is, seen from the picture's centre: (right, down).
        expected = {"front": (1, -1), "back": (-1, -1), "left": (-1, -1), "right": (1, -1),
                    "top": (-1, 1)}
        for view, sides in expected.items():
            with self.subTest(view=view):
                with Image.open(self.out / (view + ".png")) as opened:
                    image = opened.convert("RGBA")
                self.assertEqual(image.getpixel((0, 0))[3], 0, "background is not transparent")
                red, green = [], 0
                for y in range(image.height):
                    for x in range(image.width):
                        r, g, b, a = image.getpixel((x, y))
                        if a > 128 and r > 2 * g and r > 2 * b:
                            red.append((x, y))
                        green += a > 128 and g > 2 * r and g > 2 * b
                self.assertEqual(green, 0, "a hidden object is in the picture")
                self.assertTrue(red, "the knob is not in the picture")
                for axis, side in enumerate(sides):
                    offset = sum(p[axis] for p in red) / len(red) - image.width / 2
                    self.assertGreater(offset * side, 5)

    def test_views_not_asked_for_lose_their_old_picture(self):
        out = self.root / "some"
        old_results(out)
        result = render(self.root / "model.blend", out, "--views", "front")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sorted(p.name for p in out.iterdir()), ["front.png", "render_info.json"])
        self.assertTrue((out / "front.png").read_bytes().startswith(b"\x89PNG"))

    def test_model_without_visible_geometry_leaves_no_old_picture(self):
        out = self.root / "failed"
        old_results(out)
        result = render(self.root / "nothing_visible.blend", out)
        self.assertEqual(result.returncode, 4, result.stdout + result.stderr)
        self.assertIn("no visible geometry", result.stderr)
        self.assertEqual(list(out.iterdir()), [])


class CallTests(unittest.TestCase):
    """What render_views.py asks of Blender; stand-ins, so these run without Blender."""

    def setUp(self):
        self.root = temporary_folder(self.addCleanup)
        self.model = self.root / "model.blend"
        self.model.write_bytes(b"")
        self.out = self.root / "out"

    def fail_render(self, returncode, written):
        """Run main() with a Blender that writes only some files; return its command line."""
        def blender(command, **_):
            for name in written:
                (self.out / name).write_text("half done", encoding="utf-8")
            return subprocess.CompletedProcess(command, returncode, "", "")

        with mock.patch.object(render_views.subprocess, "run", side_effect=blender) as run:
            with self.assertRaises(render_views.Failure) as raised:
                render_views.main([str(self.model), "--out", str(self.out), "--forward", "+X",
                                   "--blender", sys.executable])
        self.assertEqual(raised.exception.code, render_views.BLENDER_FAILED)
        return run.call_args.args[0]

    def test_lts_is_preferred_unless_an_executable_is_requested(self):
        programs = {"blender-5.2": "/lts", "blender": "/other"}
        with mock.patch.object(render_views.shutil, "which", side_effect=programs.get):
            self.assertEqual(render_views.find_blender(None), "/lts")
            self.assertEqual(render_views.find_blender("blender"), "/other")
            with self.assertRaises(render_views.Failure):
                render_views.find_blender("missing")
            del programs["blender-5.2"]
            self.assertEqual(render_views.find_blender(None), "/other")

    def test_blender_starts_without_user_settings_and_file_scripts(self):
        command = self.fail_render(1, [])
        options = command[:command.index("--")]
        self.assertIn("--factory-startup", options)
        self.assertIn("--disable-autoexec", options)

    def test_model_is_opened_without_its_scripts(self):
        bpy = mock.MagicMock()
        render_views.load_model(bpy, str(self.model))
        bpy.ops.wm.open_mainfile.assert_called_once_with(
            filepath=str(self.model), load_ui=False, use_scripts=False)

    def test_half_finished_render_leaves_no_picture(self):
        # Blender reports an error, or reports success although pictures are missing.
        for returncode, written in ((1, RESULTS), (0, ["render_info.json", "front.png"])):
            with self.subTest(returncode=returncode):
                self.fail_render(returncode, written)
                self.assertEqual(list(self.out.iterdir()), [])


if __name__ == "__main__":
    unittest.main()

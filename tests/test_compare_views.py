"""Check the model sheet comparison with small synthetic pictures, without Blender."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts"
BACKGROUND = (214, 214, 214, 255)


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def run_script(self, name, *args, code=0, env=None):
        result = subprocess.run([sys.executable, str(SCRIPTS / name), *map(str, args)],
                                capture_output=True, text=True, env=env)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result


@unittest.skipIf(Image is None, "Pillow is not installed")
class CompareTests(Folder):
    def setUp(self):
        super().setUp()
        self.job = {"name": "block", "dimensions_m": {"length": 2, "width": 1, "height": 1},
                    "forward": "+X", "sheet": "sheet.png",
                    "views": {"side": {"box": [0, 0, 300, 200], "direction": "left"}}}

    def sheet(self, *shapes, size=(300, 200)):
        image = Image.new("RGBA", size, BACKGROUND)
        draw = ImageDraw.Draw(image)
        for shape in shapes:
            draw.rectangle(shape, fill=(180, 20, 20, 255), outline=(0, 0, 0, 255))
        image.save(self.root / "sheet.png")

    def renders(self, *shapes, height=1.0, view="left"):
        """Stand-in for render_views.py: 100 pixels per metre."""
        folder = self.root / "renders"
        folder.mkdir(exist_ok=True)
        image = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
        for shape in shapes:
            ImageDraw.Draw(image).rectangle(shape, fill=(90, 90, 90, 255))
        image.save(folder / (view + ".png"))
        (folder / "render_info.json").write_text(json.dumps({
            "forward": "+X", "m_per_px": 0.01, "views": {view: {}},
            "size_m": {"length": 2.0, "width": 1.0, "height": height}}))

    def compare(self, code=0, renders=True):
        path = self.root / "job.json"
        path.write_text(json.dumps(self.job))
        extra = ["--renders", self.root / "renders"] if renders else []
        self.run_script("compare_views.py", path, "--out", self.root / "out", *extra, code=code)
        report = self.root / "out/compare.json"
        return json.loads(report.read_text()) if report.exists() else None

    def test_same_shape_overlaps(self):
        self.sheet((50, 50, 249, 149))
        self.renders((30, 80, 229, 179))
        report = self.compare()
        view = report["views"]["side"]
        self.assertGreater(view["overlap"], 0.98)
        self.assertEqual(view["stretch"], {"x": 1.0, "y": 1.0})
        self.assertEqual(report["size"]["height"]["deviation_percent"], 0)
        for name in ("ref_side.png", "mask_side.png", "compare_side.png"):
            self.assertTrue((self.root / "out" / name).is_file())

    def test_wrong_drawing_is_stretched_to_real_proportions(self):
        self.sheet((50, 40, 249, 164))  # 25 percent too tall
        self.renders((30, 80, 229, 179))
        view = self.compare()["views"]["side"]
        self.assertGreater(view["overlap"], 0.98)
        self.assertAlmostEqual(view["stretch"]["x"] / view["stretch"]["y"], 1.25, places=2)

    def test_low_model_is_named_in_metres(self):
        self.sheet((50, 50, 249, 149))
        self.renders((30, 100, 229, 179), height=0.8)
        report = self.compare()
        self.assertEqual(report["size"]["height"],
                         {"model_m": 0.8, "real_m": 1, "deviation_m": -0.2,
                          "deviation_percent": -20.0})
        self.assertAlmostEqual(report["views"]["side"]["overlap"], 0.8, places=2)

    def test_side_facing_right_is_mirrored_when_stated(self):
        self.sheet((50, 100, 249, 149), (200, 50, 249, 100))  # high part on the right
        self.renders((30, 130, 229, 179), (30, 80, 79, 130))  # high part on the left
        self.assertLess(self.compare()["views"]["side"]["overlap"], 0.8)
        self.job["views"]["side"]["front_points"] = "right"
        self.assertGreater(self.compare()["views"]["side"]["overlap"], 0.97)

    def test_ground_row_and_hand_mask_remove_the_ground_line(self):
        self.sheet((50, 50, 249, 149), (10, 148, 289, 156))
        self.renders((30, 80, 229, 179))
        self.assertLess(self.compare()["views"]["side"]["overlap"], 0.9)
        self.job["views"]["side"]["ground_row"] = 148
        self.assertGreater(self.compare()["views"]["side"]["overlap"], 0.97)
        del self.job["views"]["side"]["ground_row"]
        mask = Image.new("L", (300, 200), 0)
        ImageDraw.Draw(mask).rectangle((50, 50, 249, 149), fill=255)
        mask.save(self.root / "hand.png")
        self.job["views"]["side"]["mask"] = "hand.png"
        self.assertGreater(self.compare()["views"]["side"]["overlap"], 0.98)

    def test_each_view_is_cut_from_the_sheet(self):
        self.sheet((50, 50, 249, 149), (350, 50, 449, 149), size=(500, 200))
        self.job["views"]["front"] = {"box": [300, 0, 500, 200], "direction": "front"}
        self.compare(renders=False)
        for name, width in (("side", 300), ("front", 200)):
            with Image.open(self.root / "out" / ("ref_%s.png" % name)) as cut:
                self.assertEqual(cut.size, (width, 200))

    def test_unreliable_masks_get_no_score(self):
        self.renders((30, 80, 229, 179))
        for shape in ((0, 50, 249, 149), (100, 100, 105, 105), None):
            with self.subTest(shape=shape):
                self.sheet(*([shape] if shape else []))
                view = self.compare(code=5)["views"]["side"]
                self.assertFalse(view["reliable"])
                self.assertTrue(view["reason"])
                self.assertNotIn("overlap", view)

    def test_empty_render_gets_no_score(self):
        self.sheet((50, 50, 249, 149))
        self.renders()
        self.assertNotIn("overlap", self.compare(code=5)["views"]["side"])

    def test_bad_input_leaves_no_older_report(self):
        self.sheet((50, 50, 249, 149))
        self.renders((30, 80, 229, 179))
        self.assertTrue(self.compare())
        (self.root / "renders/left.png").unlink()
        self.assertIsNone(self.compare(code=2))
        self.job["sheet"] = "gone.png"
        self.assertIsNone(self.compare(code=2, renders=False))
        del self.job["dimensions_m"]
        self.assertIsNone(self.compare(code=2, renders=False))

    def test_missing_pillow(self):
        fake = self.root / "fake/PIL"
        fake.mkdir(parents=True)
        (fake / "__init__.py").write_text("raise ImportError('not installed')")
        result = self.run_script("compare_views.py", "job.json", "--out", self.root / "out",
                                 code=3, env=dict(os.environ, PYTHONPATH=str(fake.parent)))
        self.assertIn("Pillow", result.stderr)


class RenderFailureTests(Folder):
    """The part of render_views.py that runs without Blender."""

    def render(self, code, model="model.glb", *extra):
        return self.run_script("render_views.py", self.root / model, "--out", self.root / "out",
                               *extra, code=code).stderr

    def test_bad_input_and_missing_blender(self):
        self.assertIn("not found", self.render(2))
        (self.root / "model.glb").write_bytes(b"x")
        self.assertIn("forward", self.render(2))
        self.assertIn("Blender not found",
                      self.render(3, "model.glb", "--forward", "+X", "--blender", "no-such-blender"))

    def test_failing_blender_removes_older_renders(self):
        (self.root / "model.glb").write_bytes(b"x")
        old = self.root / "out/left.png"
        old.parent.mkdir()
        old.write_bytes(b"old")
        # Python stands in for a Blender that fails: it rejects Blender's options.
        error = self.render(4, "model.glb", "--forward", "+X", "--blender", sys.executable)
        self.assertIn("Blender failed", error)
        self.assertFalse(old.exists())


if __name__ == "__main__":
    unittest.main()

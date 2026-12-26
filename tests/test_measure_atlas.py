"""Verify read-only atlas measurements with synthetic alpha values."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    from PIL import Image
except ImportError:
    Image = None


SCRIPT = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/measure_atlas.py"


@unittest.skipIf(Image is None, "Pillow unavailable")
class AtlasTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "sheet.png"
        image = Image.new("RGBA", (12, 6), (50, 50, 50, 0))
        image.putpixel((1, 2), (0, 0, 0, 1))
        image.putpixel((4, 3), (0, 0, 0, 255))
        image.putpixel((7, 4), (0, 0, 0, 127))
        image.save(self.file)

    def invoke(self, *args, data=None, code=0):
        before = self.file.read_bytes()
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.file), *args],
                                input=json.dumps(data), text=True, capture_output=True)
        self.assertEqual(self.file.read_bytes(), before)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stdout) if result.stdout else result.stderr

    def test_grid_in_original_coordinates_includes_faint_edges(self):
        result = self.invoke("--grid", "2", "1")
        self.assertEqual(result["bounds"], {"r1c1": [1, 2, 4, 2], "r1c2": [7, 4, 1, 1]})
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["min_alpha"], 1)

    def test_explicit_threshold_keeps_pixels_at_the_cutoff(self):
        result = self.invoke("--grid", "2", "1", "--min-alpha", "127")
        self.assertEqual(result["bounds"], {"r1c1": [4, 3, 1, 1], "r1c2": [7, 4, 1, 1]})
        self.assertEqual(result["min_alpha"], 127)
        self.assertIn("between 1 and 255", self.invoke("--grid", "2", "1", "--min-alpha", "0", code=2))

    def test_variable_regions_and_planned_blanks(self):
        cells = [["map", 0, 0, 6, 6], ["Ö", 6, 3, 3, 3], [None, 9, 0, 3, 6]]
        result = self.invoke("--cells", "-", data=cells)
        self.assertEqual(result["bounds"]["Ö"], [7, 4, 1, 1])
        self.assertEqual(result["issues"], [])

    def test_flags_invalid_cells_without_overwriting_ids(self):
        cells = [["a", 1, 2, 4, 2], ["a", 6, 0, 6, 6], [None, 6, 0, 6, 6],
                 ["b", 9, 0, 3, 6], ["c", 11, 0, 4, 5]]
        result = self.invoke("--cells", "-", data=cells, code=1)
        self.assertEqual(result["bounds"], {"a": [1, 2, 4, 2]})
        for warning in ("edge", "duplicates", "blank", "empty", "invalid"):
            self.assertIn(warning, " ".join(result["issues"]))

    def test_rejects_bad_grid_missing_id_and_opaque_input(self):
        self.assertIn("divide", self.invoke("--grid", "5", "1", code=2))
        self.assertIn("ID", self.invoke("--cells", "-", data=[["", 0, 0, 6, 6]], code=2))
        Image.new("RGB", (4, 4)).save(self.file)
        self.assertIn("transparency", self.invoke("--grid", "1", "1", code=2))

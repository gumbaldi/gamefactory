"""Check the shared catalog without a local voice database."""
import json
from pathlib import Path
import unittest


class CatalogTests(unittest.TestCase):
    def test_shared_trials(self):
        path = Path(__file__).resolve().parents[1] / "skills/game-voice-production/references/voice-catalog.json"
        catalog = json.loads(path.read_text(encoding="utf-8"))
        seen = set()
        for trial in catalog["trials"]:
            with self.subTest(trial=trial["id"]):
                self.assertNotIn(trial["id"], seen)
                seen.add(trial["id"])
                self.assertEqual(set(trial), {
                    "id", "preset", "target", "reference_model", "design_prompt",
                    "design_revision", "design_seed", "design_settings",
                    "successful_renders", "observed_traits", "languages", "rating", "lessons",
                })
                preset = catalog["presets"][trial["preset"]]
                generator = catalog["generators"][preset["generator"]]
                self.assertTrue(generator["revision"] and generator["model"])
                self.assertIsInstance(preset["seed"], int)
                self.assertTrue(preset["settings"])
                self.assertGreater(trial["successful_renders"], 0)
                if trial["rating"] is not None:
                    self.assertIn(trial["rating"], range(1, 6))
                    self.assertTrue(trial["observed_traits"])
        self.assertTrue(seen)

"""Check the shared catalog without a local voice database."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import voice_catalog_index as index


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = json.loads(index.CATALOG.read_text(encoding="utf-8"))

    def test_public_profiles(self):
        catalog = self.catalog
        profiles = catalog["profiles"]
        ids = {p["id"] for p in profiles}
        self.assertEqual(len(ids), len(profiles))
        self.assertTrue({f"V{i:03}" for i in range(1, 145)} <= ids)
        trials = {t["id"]: t for t in catalog["trials"]}
        self.assertTrue(ids.isdisjoint(trials))
        required = {"id", "listener", "sex", "age", "pitch_hz", "observed_traits", "languages",
                    "design_preset", "design_language", "design_seed", "design_prompt", "preset"}
        for p in profiles:
            with self.subTest(profile=p["id"]):
                self.assertRegex(p["id"], r"^V[0-9]{3,}$")
                self.assertTrue(required <= set(p) <= required | {"design_summary", "trial"})
                self.assertTrue(p["observed_traits"] and p["languages"])
                self.assertIn(p["listener"], ("model", "human"))
                self.assertGreater(p["age"], 0)
                if p["pitch_hz"] is not None:
                    self.assertGreater(p["pitch_hz"], 0)
                for score in p["languages"].values():
                    self.assertIn(score, range(11))
                design = catalog["design_presets"][p["design_preset"]]
                self.assertEqual(design["model"], "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign")
                self.assertEqual(set(design), {"model", "revision", "runtime", "settings"})
                if p["design_seed"] is not None:
                    self.assertIsInstance(p["design_seed"], int)
                    self.assertTrue(design["revision"] and design["settings"])
                if "design_summary" in p:
                    self.assertIsNone(p["design_prompt"])
                preset = catalog["presets"][p["preset"]]
                generator = catalog["generators"][preset["generator"]]
                self.assertTrue(generator["model"] and generator["method"] and generator["runtime"])
                self.assertRegex(generator["revision"], r"^sha256:[a-f0-9]{64}$")
                self.assertIsInstance(preset["seed"], int)
                self.assertTrue(preset["settings"])
                self.assertIn(preset["language"], p["languages"])
                if "trial" in p:
                    trial = trials[p["trial"]]
                    self.assertEqual(trial["preset"], p["preset"])
                    self.assertEqual(trial["reference_model"], design["model"])
                    self.assertEqual(trial["design_prompt"], p["design_prompt"])

    def test_public_index_matches_json(self):
        page = index.CATALOG.with_suffix(".md").read_text(encoding="utf-8")
        self.assertEqual(index.update(page, self.catalog), page, "Run python3 tools/voice_catalog_index.py")
        for profile in self.catalog["profiles"]:
            self.assertEqual(page.count("| " + profile["id"] + " |"), 1)

    def test_no_private_recipe_fields(self):
        private = {"reference", "identity", "transcript", "text", "audio", "bundle", "inputs",
                   "recipe_id", "hashes", "origin", "profile", "demo", "path", "reviews"}

        def check(value):
            if isinstance(value, dict):
                self.assertFalse(private.intersection(value))
                for item in value.values():
                    check(item)
            elif isinstance(value, list):
                for item in value:
                    check(item)
            elif isinstance(value, str):
                self.assertNotIn("base64,", value)
                self.assertFalse(value.startswith("UklGR"))

        check(self.catalog)

    def test_shared_trials(self):
        catalog = self.catalog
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

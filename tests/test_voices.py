"""Portable voice profile tests. No model or game assets required."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import wave

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/game-voice-production/scripts"
sys.path.insert(0, str(SCRIPTS))
import library
import profiles
import qwen_cast
sys.path.pop(0)


def wav(value):
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setparams((1, 2, 24000, 0, "NONE", "NONE"))
        w.writeframes(bytes([value, 0]) * 100)
    return out.getvalue()


class VoiceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.db = library.connect(self.folder / "db")
        self.addCleanup(self.db.close)
        self.meta = dict(model="Test", revision="R1", origin="Lab", profile="Actor",
                         language="English", text="Hello.", usage="Trial", status="Reference")
        self.anchor = library.store(self.db, self.meta, wav(1))
        self.spec = dict(name="Actor", origin="Lab", language="English", reference=self.anchor,
                         transcript="Hello.", usage="Trial", seed=0, direction="</script>")

    def qualify(self, **overrides):
        recipe = profiles.build_recipe(self.db, {**self.spec, **overrides}, "Test", "R1", {})
        key = profiles.key_for(recipe)
        meta = dict(self.meta, text="Goodbye.", recipe_id=key, status="Tested")
        demo = library.store(self.db, meta, wav(3))
        self.db.execute("INSERT INTO profiles VALUES (?,?,?,?)", (key, library.encode(recipe), demo, "Test"))
        return key, demo

    def page(self):
        path = self.folder / "out.html"
        library.catalog(self.db, path, "Test", "R1")
        raw = path.read_text().split('id="data">', 1)[1].split('</script>', 1)[0]
        return json.loads(raw)

    def test_only_qualified_profiles_and_review(self):
        with self.assertRaises(ValueError):
            self.page()
        key, demo = self.qualify()
        review = self.folder / "reviews.json"
        review.write_text(json.dumps([dict(id=demo, favorite=True, notes="Clear")]))
        library.review(self.db, review)
        item, = self.page()
        self.assertEqual(item["meta"]["recipe_id"], key)
        self.assertTrue(item["favorite"])
        self.assertEqual(item["notes"], "Clear")
        self.assertEqual(item["meta"]["direction"], "</script>")
        with self.assertRaises(ValueError):
            library.catalog(self.db, self.folder / "other.html", "Test", "R2")

    def test_portable_split_preserves_recipe_and_detects_changes(self):
        identity = library.store(self.db, self.meta, wav(2))
        key, _ = self.qualify(identity=identity)
        bundle = json.loads(self.page()[0]["bundle"])
        db, recipe = profiles.unpack(bundle, "Test", "R1", {})
        self.addCleanup(db.close)
        self.assertEqual(profiles.key_for(recipe), key)
        self.assertEqual(profiles.take(db, identity)["audio"], wav(2))
        self.assertEqual(profiles.take(db, self.anchor)["audio"], wav(1))
        bundle["inputs"]["identity"] = bundle["inputs"]["reference"]
        with self.assertRaises(ValueError):
            profiles.unpack(bundle, "Test", "R1", {})
        bundle["recipe"]["seed"] = 1
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            profiles.unpack(bundle, "Test", "R1", {})

    def test_runtime_model_and_name_constraints(self):
        key, _ = self.qualify()
        self.assertEqual(profiles.load_recipe(self.db, "Actor", "Test", "R1", {})["seed"], 0)
        for args in [("Test", "R2", {}), ("Other", "R1", {}), ("Test", "R1", {"threads": 2})]:
            with self.assertRaises(ValueError):
                profiles.load_recipe(self.db, key, *args)
        other, _ = self.qualify(seed=1)
        self.assertNotEqual(key, other)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            profiles.load_recipe(self.db, "Actor", "Test", "R1", {})

    def test_invalid_inputs(self):
        for raw in (wav(0), wav(1)[:-12]):
            with self.assertRaises(ValueError):
                library.store(self.db, self.meta, raw)
        for settings in ({"temperature": -1.0}, {"top_p": 1.5}, {"unknown": 1}):
            with self.assertRaises(ValueError):
                profiles.build_recipe(self.db, dict(self.spec, settings=settings), "Test", "R1", {})
        self.db.execute("UPDATE takes SET audio=?", (wav(9),))
        with self.assertRaises(ValueError):
            profiles.take(self.db, self.anchor)

    def test_checkpoint_includes_tokenizer(self):
        sub = self.folder / "speech_tokenizer"
        sub.mkdir()
        (self.folder / "config.json").write_text(json.dumps(dict(
            tts_model_type="base", tts_model_size="1b7", tokenizer_type="qwen3_tts_tokenizer_12hz")))
        for folder in (self.folder, sub):
            (folder / "model.safetensors").write_bytes(b"fixture")
        first = qwen_cast.checkpoint(self.folder)
        (sub / "model.safetensors").write_bytes(b"changed")
        self.assertNotEqual(first, qwen_cast.checkpoint(self.folder))

    def test_example_jobs(self):
        jobs = json.loads((SCRIPTS.parent / "references/auditions.json").read_text())
        for job in jobs:
            qwen_cast.validate(job, "voice_design", self.db)
            with self.assertRaises(ValueError):
                qwen_cast.validate(job, "base", self.db)

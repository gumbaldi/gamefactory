"""Portable voice profile tests. No model or game assets required.

The speech model and the audio libraries are replaced by small stand-ins. They
test the gates and file handling of the scripts, not how anything sounds.
Tests that render need numpy and are skipped without it.
"""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import random
import sys
import tempfile
import types
import unittest
from unittest import mock
import wave

# Import numpy here: mock.patch.dict(sys.modules) would unload a later first import.
try:
    import numpy
except ImportError:
    numpy = None

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/game-voice-production/scripts"
sys.path.insert(0, str(SCRIPTS))
import library
import neighbours
import profiles
import qwen_cast
import voice_run
import vox_cpm
sys.path.pop(0)


def wav(value):
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setparams((1, 2, 24000, 0, "NONE", "NONE"))
        w.writeframes(bytes([value, 0]) * 100)
    return out.getvalue()


def checkpoint_folder(folder, mode="base"):
    """A tiny folder that passes for a checkpoint. It holds no real weights."""
    (folder / "speech_tokenizer").mkdir(parents=True)
    (folder / "config.json").write_text(json.dumps(dict(
        tts_model_type=mode, tts_model_size="1b7", tokenizer_type="qwen3_tts_tokenizer_12hz")))
    for part in (folder, folder / "speech_tokenizer"):
        (part / "model.safetensors").write_bytes(b"fixture")
    return folder


class VoiceFixture(unittest.TestCase):
    """A private database with one reference take, used by the tests below."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.db = library.connect(self.folder / "db")
        self.addCleanup(self.db.close)
        self.meta = dict(model="Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", revision="R1", origin="Lab", profile="Actor",
                         language="English", text="Hello.", usage="Trial", status="Reference")
        self.anchor = library.store(self.db, self.meta, wav(1))
        self.spec = dict(name="Actor", origin="Lab", language="English", reference=self.anchor,
                         transcript="Hello.", usage="Trial", seed=0, direction="</script>")

    def qualify(self, **overrides):
        recipe = profiles.build_recipe(self.db, {**self.spec, **overrides}, "Test", "R1", {})
        key = profiles.key_for(recipe)
        meta = dict(self.meta, model="Test", text="Goodbye.", recipe_id=key, status="Tested")
        demo = library.store(self.db, meta, wav(3))
        self.db.execute("INSERT INTO profiles VALUES (?,?,?,?)", (key, library.encode(recipe), demo, "Test"))
        return key, demo

    def page(self, *, archive=False):
        path = self.folder / "out.html"
        library.catalog(self.db, path, "Test", "R1", archive=archive)
        raw = path.read_text().split('id="data">', 1)[1].split('</script>', 1)[0]
        return json.loads(raw)

class VoiceTests(VoiceFixture):
    def test_source_models_survive_search_and_export_without_changing_the_recipe(self):
        source = library.store(self.db, dict(self.meta, model="Unknown generator", revision="unverified"), wav(4))
        identity = library.store(self.db, dict(self.meta, model="Voice designer", revision="v2"), wav(5))
        key, _ = self.qualify(reference=source, identity=identity)
        self.db.execute("INSERT INTO heard VALUES (?,?)", (key, library.encode(dict(
            sex="male", age=42, character="low", listener="test"))))
        self.assertFalse(library.find(self.db, model="test", source_model="DESIGN"))
        item, = library.find(self.db, model="test", source_model="DESIGN", archive=True)
        self.assertEqual((item["id"], item["model"], item["revision"]), (key, "Test", "R1"))
        self.assertEqual(item["source_models"], {
            "reference": dict(model="Unknown generator", revision="unverified"),
            "identity": dict(model="Voice designer", revision="v2")})
        self.assertFalse(library.find(self.db, model="designer", archive=True))
        self.assertFalse(library.find(self.db, source_model="Test", archive=True))
        card, = self.page(archive=True)
        self.assertEqual(card["meta"]["source_models"], item["source_models"])
        bundle = json.loads(card["bundle"])
        db, recipe = profiles.unpack(bundle, "Test", "R1", {})
        self.addCleanup(db.close)
        self.assertEqual(profiles.key_for(recipe), key)
        self.assertEqual(library.source_models(db, recipe), item["source_models"])
        del bundle["source_models"]
        db, recipe = profiles.unpack(bundle, "Test", "R1", {})
        self.addCleanup(db.close)
        self.assertEqual(library.source_models(db, recipe)["identity"]["model"], "Unknown generator")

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

    def test_heard_traits_stand_beside_the_direction(self):
        recipe = dict(self.spec, model="m", revision="r", hashes={})
        self.db.execute("INSERT OR IGNORE INTO profiles VALUES (?,?,?,?)", ("p1", library.encode(recipe), self.anchor, "m"))
        path = self.folder / "heard.json"
        good = dict(id="p1", listener="model", sex="female", age=40, character="low and dry", native={"English": 9})
        path.write_text(json.dumps([good]))
        library.hear(self.db, path)
        traits = self.db.execute("SELECT traits FROM heard").fetchone()[0]
        self.assertEqual(library.in_short(traits), "female, about 40, low and dry (English 9/10)")
        self.assertEqual(library.in_short(None), "not heard yet")
        ask = lambda *words, **limits: [item["id"] for item in library.find(self.db, *words, **limits)]
        self.assertEqual(ask("dry voice", sex="female", age=(42, 60), language="English"), ["p1"])
        self.assertEqual(ask(language="German"), [])
        voice = library.find(self.db)[0]
        self.assertEqual((voice["age"], voice["sex"], voice["native"]), (40, "female", {"English": 9}))
        self.assertEqual(ask(sex="male") + ask(age=(60, 70)), [])
        self.assertEqual(library.span("50-80") + library.span("40"), (50, 80, 40, 40))
        for wrong in (dict(id="missing"), dict(sex="old"), dict(age="40"), dict(native={"English": 11}), dict(extra=1)):
            path.write_text(json.dumps([{**good, **wrong}]))
            with self.subTest(wrong), self.assertRaises(ValueError):
                library.hear(self.db, path)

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
        with self.assertRaisesRegex(ValueError, "Bundle input mismatch"):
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


class CommandFixture(VoiceFixture):
    """Runs the three scripts as commands, with stand-ins for everything heavy."""

    def setUp(self):
        super().setUp()
        self.db.commit()
        self.dbfile = self.folder / "db"
        self.base = checkpoint_folder(self.folder / "base")
        self.design = checkpoint_folder(self.folder / "design", "voice_design")
        # Start with an open mask, so that the scripts have to close it themselves.
        self.addCleanup(os.umask, os.umask(0o022))
        self.loads, self.seen, self.imports_offline = [], [], []
        self.during_render = lambda: None
        self.samples = None if numpy is None else numpy.full(24000, 0.5, dtype="float32")
        self.patch(mock.patch.dict(os.environ, {"NUMBA_CACHE_DIR": str(self.folder)}))
        os.environ.pop("HF_HUB_OFFLINE", None)
        self.patch(mock.patch.dict(sys.modules, self.stand_ins()))
        for script in (profiles, qwen_cast):
            self.patch(mock.patch.object(script, "version", lambda name: "0-test"))

    def patch(self, patcher):
        patcher.start()
        self.addCleanup(patcher.stop)

    def stand_ins(self):
        """Only the calls that the scripts make."""
        test = self
        torch = types.ModuleType("torch")
        torch.__version__, torch.bfloat16, torch.float32 = "0-test", "bfloat16", "float32"
        torch.seed = None
        torch.manual_seed = lambda seed: setattr(torch, "seed", seed)
        torch.set_num_threads = lambda count: None

        def read(stream, dtype):
            with wave.open(stream, "rb") as w:
                pcm = w.readframes(w.getnframes())
                return numpy.frombuffer(pcm, "<i2").astype(dtype) / 32768, w.getframerate()

        def write(stream, samples, rate, format, subtype):
            with wave.open(stream, "wb") as w:
                w.setparams((1, 2, rate, 0, "NONE", "NONE"))
                w.writeframes((samples * 32767).astype("<i2").tobytes())

        soundfile = types.ModuleType("soundfile")
        soundfile.__version__, soundfile.read, soundfile.write = "0-test", read, write

        class Engine:
            def create_voice_clone_prompt(self, **kwargs):
                return [types.SimpleNamespace(ref_spk_embedding=None)]

            def _merge_generate_kwargs(self, **kwargs):
                return kwargs

            def generate(self, **kwargs):
                test.seen.append(dict(torch=torch.seed, numpy=numpy.random.random(),
                                      python=random.random(),
                                      offline=os.environ.get("HF_HUB_OFFLINE")))
                test.during_render()
                return [test.samples], 24000

            generate_voice_clone = generate_voice_design = generate

        class Model:
            @staticmethod
            def from_pretrained(folder, **kwargs):
                test.loads.append(os.environ.get("HF_HUB_OFFLINE"))
                return Engine()

        qwen = types.ModuleType("qwen_tts")
        qwen.Qwen3TTSModel = Model
        return dict(torch=torch, soundfile=soundfile, qwen_tts=qwen)

    def command(self, main, *args):
        """Run one script with these arguments and return what it printed."""
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["script", *map(str, args)]):
            with contextlib.redirect_stdout(out):
                main()
        return out.getvalue()

    def refused(self, message, main, *args):
        """The script must stop with this argument error."""
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors), self.assertRaises(SystemExit):
            self.command(main, *args)
        self.assertIn(message, errors.getvalue())

    def speak(self, *extra, folder=None):
        return (profiles.main, folder or self.base, "--db", self.dbfile, "--text", "Goodbye.", *extra)

    def cast(self, jobs, *extra, folder=None):
        path = self.json_file("jobs.json", jobs)
        return (qwen_cast.run, folder or self.base, path, "--db", self.dbfile, *extra)

    def json_file(self, name, value):
        path = self.folder / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def recipe(self, **overrides):
        """A qualified profile that matches the checkpoint folder and the stand-ins."""
        _, model, revision = qwen_cast.checkpoint(self.base)
        recipe = profiles.build_recipe(self.db, {**self.spec, **overrides}, model, revision,
                                       profiles.runtime_info(3))
        key = profiles.key_for(recipe)
        self.db.execute("INSERT INTO profiles VALUES (?,?,?,?)",
                        (key, library.encode(recipe), self.anchor, model))
        self.db.commit()
        return key, recipe

    def job(self, mode="base", **overrides):
        job = dict(origin="Lab", profile="Actor", text="Goodbye.", language="English",
                   usage="Trial", seed=7)
        if mode == "base":
            job.update(parent=self.anchor, reference_text="Hello.")
        else:
            job.update(direction="Calm")
        return {**job, **overrides}

    def count(self, table):
        return self.db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]

    def change_take(self, audio, keep_digest=True):
        if keep_digest:
            self.db.execute("UPDATE takes SET audio=? WHERE id=?", (audio, self.anchor))
        else:
            self.db.execute("UPDATE takes SET audio=?, digest=? WHERE id=?",
                            (audio, hashlib.sha256(audio).hexdigest(), self.anchor))
        self.db.commit()

    def assert_private(self, path, mode=0o600):
        self.assertEqual(path.stat().st_mode & 0o777, mode, path.name)


class VoxTests(CommandFixture):
    def setUp(self):
        super().setUp()
        self.vox = self.folder / "vox"
        self.vox.mkdir()
        self.patch(mock.patch.dict(os.environ, {"GAMEFACTORY_VOXCPM2": str(self.vox)}))
        self.patch(mock.patch.object(vox_cpm, "version", lambda name: "test"))
        (self.vox / "config.json").write_text('{"architecture":"voxcpm2"}')
        for name in ("model.safetensors", "audiovae.pth", "tokenizer.json"):
            (self.vox / name).write_bytes(b"fixture")

    def test_vox_dialogue_cannot_use_vox_design_for_new_casts(self):
        source = library.store(self.db, dict(self.meta, model=vox_cpm.MODEL), wav(6))
        self.db.commit()
        spec = self.json_file("bad.json", [dict(self.spec, reference=source)])
        self.refused("direct Qwen VoiceDesign", *self.speak(
            "--engine", "voxcpm2", "--qualify", spec, "--check", folder=self.vox))
        self.assertEqual(self.count("profiles"), 0)

    def test_vox_fingerprint_and_settings(self):
        model, revision = vox_cpm.checkpoint(self.vox)
        for name in ("model.safetensors", "audiovae.pth", "tokenizer.json"):
            path = self.vox / name
            path.write_bytes(b"changed")
            self.assertNotEqual(vox_cpm.checkpoint(self.vox)[1], revision)
            path.unlink()
            with self.assertRaisesRegex(ValueError, "Missing"):
                vox_cpm.checkpoint(self.vox)
            path.write_bytes(b"fixture")
        for changes in (dict(identity=self.anchor), dict(settings={"temperature": 0.9}),
                        dict(settings={"continuation": 1}), dict(settings={"inference_timesteps": 0})):
            with self.assertRaises(ValueError):
                profiles.build_recipe(self.db, dict(self.spec, **changes), model, revision, {})

    def test_vox_style_is_optional_and_round_trips_with_the_profile(self):
        model, revision = vox_cpm.checkpoint(self.vox)
        def build(settings):
            return profiles.build_recipe(self.db, dict(self.spec, settings=settings), model, revision, {})

        plain = build({})
        self.assertNotIn("style", plain["settings"])
        styled = build({"style": "soft, dry rasp"})
        self.assertNotEqual(profiles.key_for(plain), profiles.key_for(styled))
        bundle = dict(id=profiles.key_for(styled), recipe=styled,
                      inputs={"reference": library.attachment(self.db, self.anchor)})
        db, restored = profiles.unpack(bundle, model, revision, {})
        self.addCleanup(db.close)
        engine = mock.Mock()
        for recipe, expected in ((plain, "Wait."), (restored, "(soft, dry rasp)Wait."),
                                 (restored, "(soft, dry rasp)Wait.")):
            vox_cpm.generate(engine, recipe, "Wait.", wav(1))
            args = engine.generate.call_args.kwargs
            self.assertEqual(args["text"], expected)
            self.assertNotIn("style", args)
        self.assertEqual(profiles.key_for(restored), bundle["id"])
        for invalid in ("", " ", " untrimmed", "two\nlines", "nested (cue)", "cue)", 1, None):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                build({"style": invalid})
        with self.assertRaises(ValueError):
            self.recipe(settings={"style": "soft"})
        with self.assertRaisesRegex(ValueError, "continuation"):
            build({"style": "soft", "continuation": True})

    @unittest.skipUnless(numpy, "numpy is not installed")
    def test_vox_profile_and_bundle_select_their_own_engine(self):
        calls = []

        def generate(**args):
            reference = Path(args["reference_wav_path"])
            self.assertEqual(reference.read_bytes(), wav(1))
            self.assertEqual(args["prompt_wav_path"], str(reference))
            self.assertEqual(args["prompt_text"], self.spec["transcript"])
            calls.append(reference)
            return self.samples

        engine = types.SimpleNamespace(tts_model=types.SimpleNamespace(sample_rate=48000), generate=generate)
        spec = self.json_file("vox.json", [dict(self.spec, settings=dict(continuation=True))])
        with mock.patch.object(vox_cpm, "load", return_value=engine):
            self.command(*self.speak("--engine", "voxcpm2", "--qualify", spec,
                                     "--authorized-reference", folder=self.vox))
            key, = self.db.execute("SELECT id FROM profiles").fetchone()
            page = self.folder / "page.html"
            library.catalog(self.db, page)
            card, = json.loads(page.read_text().split('id="data">', 1)[1].split('</script>', 1)[0])
            self.assertEqual(card["meta"]["model"], vox_cpm.MODEL)
            self.assertEqual(card["meta"]["source_models"]["reference"]["model"], self.meta["model"])
            bundle = self.json_file("portable.json", json.loads(card["bundle"]))
            for flag, value in (("--profile", key), ("--bundle", bundle)):
                output = self.folder / (flag + ".wav")
                self.command(profiles.main, "--db", self.dbfile, flag, value, "--text", "New line.",
                             "--output", output, "--authorized-reference")
                with wave.open(str(output)) as track:
                    self.assertEqual(track.getframerate(), 48000)
            self.refused("temperature", profiles.main, "--db", self.dbfile, "--profile", "Actor",
                         "--text", "Test", "--temperature", "0.5", "--check")
            (self.vox / "tokenizer.json").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                self.command(profiles.main, "--db", self.dbfile, "--profile", key, "--text", "Test", "--check")
        self.assertEqual(len(calls), 3)
        self.assertTrue(all(not path.exists() for path in calls))
        self.assertFalse(self.loads)


class SpeechGateTests(CommandFixture):
    def test_only_direct_voice_design_inputs_qualify_for_base(self):
        for model in (vox_cpm.MODEL, "Unknown generator", "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
                      "Other/VoiceDesign", self.meta["model"] + "-copy"):
            source = library.store(self.db, dict(self.meta, model=model, parent=self.anchor), wav(4))
            self.db.commit()
            for field in ("reference", "identity"):
                with self.subTest(model=model, field=field):
                    spec = self.json_file("bad.json", [self.spec, dict(self.spec, **{field: source})])
                    self.refused("direct Qwen VoiceDesign", *self.speak("--qualify", spec, "--check"))
        self.assertEqual(self.count("profiles"), 0)
        self.assertFalse(self.loads)
        key, _ = self.recipe(reference=source)
        self.assertIn("1 profiles", self.command(*self.speak("--profile", key, "--check")))

    """Refusals of the two speech scripts. None of them may load a model."""

    def tearDown(self):
        self.assertEqual(self.loads, [], "a model was loaded")

    def test_base_needs_authorized_reference(self):
        key, recipe = self.recipe()
        self.refused("--authorized-reference", *self.speak("--profile", key, "--output", self.folder / "a.wav"))
        bundle = self.json_file("bundle.json", dict(
            id=key, recipe=recipe, inputs={"reference": library.attachment(self.db, self.anchor)}))
        unused = self.folder / "unused.sqlite3"
        self.refused("--authorized-reference", *self.speak(
            "--bundle", bundle, "--output", self.folder / "a.wav", "--db", unused))
        self.assertFalse(unused.exists(), "a bundle run must not open a database")
        self.refused("--authorized-reference", *self.cast([self.job()]))

    def test_output_is_never_an_existing_file(self):
        key, _ = self.recipe()
        output = self.folder / "old.wav"
        output.write_bytes(b"precious")
        self.refused("new output file", *self.speak(
            "--profile", key, "--output", output, "--authorized-reference"))
        self.assertEqual(output.read_bytes(), b"precious")
        self.refused("new output file", *self.speak(
            "--qualify", self.json_file("q.json", [self.spec]), "--output", self.folder / "new.wav",
            "--authorized-reference"))

    def test_incomplete_requests(self):
        key, _ = self.recipe()
        self.refused("Provide --output", *self.speak("--profile", key, "--authorized-reference"))
        self.refused("positive thread count", *self.speak("--profile", key, "--threads", "0", "--check"))
        self.refused("positive thread count", profiles.main, self.base, "--text", " ",
                     "--profile", key, "--check")
        self.refused("Base checkpoint is required", *self.speak(
            "--profile", key, "--check", folder=self.design))
        self.refused("No profile supplied", *self.speak(
            "--qualify", self.json_file("q.json", []), "--authorized-reference"))
        spec = dict(self.spec, transcript="goodbye.")
        self.refused("new line", *self.speak(
            "--qualify", self.json_file("q.json", [spec]), "--authorized-reference"))
        for jobs, extra in (([], ()), ({}, ()), ([self.job()], ("--threads", "0"))):
            self.refused("array of jobs", *self.cast(jobs, *extra))

    def test_changed_input_stops_before_loading(self):
        key, _ = self.recipe()
        self.change_take(wav(9), keep_digest=False)
        self.refused("Input mismatch", *self.speak("--profile", key, "--check"))

    def test_every_job_is_checked_before_loading(self):
        jobs = [self.job(), self.job(parent="missing")]
        with self.assertRaisesRegex(ValueError, "Missing or damaged"):
            self.command(*self.cast(jobs, "--authorized-reference"))

    def test_check_only_validates(self):
        key, _ = self.recipe()
        self.assertIn("1 profiles", self.command(*self.speak("--profile", key, "--check")))
        self.assertIn("1 jobs", self.command(*self.cast([self.job()], "--check")))
        self.assertEqual(self.count("takes"), 1)


@unittest.skipIf(numpy is None, "numpy is not installed")
class SeveralTakesTests(CommandFixture):
    def test_numbered_takes_leave_the_profile_alone(self):
        key, recipe = self.recipe()
        before = self.db.execute("SELECT recipe FROM profiles").fetchone()[0]
        out = self.command(*self.speak("--text", "Good-bye.", "--takes", "2", "--profile", key, "--language", "German",
                                       "--temperature", "0.7", "--output", self.folder / "a.wav", "--authorized-reference"))
        self.assertEqual(sorted(p.name for p in self.folder.glob("a*.wav")), [f"a-{i}.wav" for i in (1, 2, 3, 4)])
        self.assertEqual([row["torch"] - recipe["seed"] for row in self.seen], [0, 1, 0, 1])
        self.assertIn('"Good-bye."', out)
        self.assertEqual(self.db.execute("SELECT recipe FROM profiles").fetchone()[0], before)

    def test_refuses_before_loading(self):
        key, _ = self.recipe()
        (self.folder / "a-2.wav").write_bytes(b"precious")
        self.refused("new output file", *self.speak("--takes", "2", "--profile", key, "--output", self.folder / "a.wav",
                                                    "--authorized-reference"))
        self.refused("its own settings", *self.speak("--takes", "2", "--qualify", self.json_file("q.json", [self.spec])))
        self.assertEqual(self.loads, [])


class DamagedTakeTests(CommandFixture):
    def test_export_refuses_a_damaged_take(self):
        self.change_take(wav(9))
        target = self.folder / "out"
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.command(library.main, "--db", self.dbfile, "export", self.anchor, target)
        self.assertFalse(target.exists())

    def test_damaged_parent_stops_before_loading(self):
        self.change_take(wav(9))
        with self.assertRaisesRegex(ValueError, "damaged"):
            self.command(*self.cast([self.job()], "--authorized-reference"))
        self.assertEqual(self.loads, [])

    @unittest.skipUnless(numpy, "numpy is not installed, so no rendering can run")
    def test_near_silent_audition_is_not_stored(self):
        self.samples = numpy.full(24000, 0.00005, dtype="float32")
        with self.assertRaisesRegex(ValueError, "Invalid generated audio"):
            self.command(*self.cast([self.job("voice_design")], folder=self.design))
        self.assertEqual(self.count("takes"), 1)


class ValidationTests(CommandFixture):
    def test_jobs(self):
        cases = [("Unknown job", dict(extra=1)), ("trimmed", dict(usage=" ")),
                 ("uint32", dict(seed=-1)), ("uint32", dict(seed=2**32)), ("uint32", dict(seed=True)),
                 ("Unsupported", dict(settings={"do_sample": 1})),
                 ("Invalid temperature", dict(settings={"temperature": 0})),
                 ("Invalid temperature", dict(settings={"temperature": float("inf")})),
                 ("top_p <= 1", dict(settings={"top_p": 1.5})),
                 ("Integer required", dict(settings={"top_k": 1.5})),
                 ("Missing or damaged", dict(parent="missing"))]
        for message, change in cases:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                qwen_cast.validate(self.job(**change), "base", self.db)

    def test_recipes(self):
        cases = [("trimmed", dict(usage="")), ("uint32", dict(seed=-1)), ("uint32", dict(seed=1.0)),
                 ("Unexpected", dict(extra=1)), ("settings", dict(settings={"unknown": 1})),
                 ("Invalid value", dict(settings={"top_k": 1.5})),
                 ("Invalid value", dict(settings={"temperature": -1.0})),
                 ("top_p", dict(settings={"top_p": 1.5}))]
        for message, change in cases:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                profiles.build_recipe(self.db, {**self.spec, **change}, "Test", "R1", {})

    def test_foreign_recipes_and_bundles(self):
        recipe = profiles.build_recipe(self.db, self.spec, "Test", "R1", {})
        inputs = {"reference": library.attachment(self.db, self.anchor)}
        for field, value in (("model", "X"), ("revision", "X"), ("runtime", {"a": 1}), ("method", "X")):
            other = dict(recipe, **{field: value})
            key = profiles.key_for(other)
            self.db.execute("INSERT INTO profiles VALUES (?,?,?,?)",
                            (key, library.encode(other), self.anchor, "Test"))
            with self.subTest(field=field):
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    profiles.load_recipe(self.db, key, "Test", "R1", {})
                with self.assertRaisesRegex(ValueError, "Incompatible"):
                    profiles.unpack(dict(id=key, recipe=other, inputs=inputs), "Test", "R1", {})
        # A recipe stored under an ID that does not belong to it.
        self.db.execute("INSERT INTO profiles VALUES (?,?,?,?)",
                        ("forged", library.encode(recipe), self.anchor, "Test"))
        with self.assertRaisesRegex(ValueError, "mismatch"):
            profiles.load_recipe(self.db, "forged", "Test", "R1", {})
        short = dict(recipe, settings={})
        with self.assertRaisesRegex(ValueError, "Unexpected bundle"):
            profiles.unpack(dict(id=profiles.key_for(short), recipe=short, inputs=inputs), "Test", "R1", {})

    def test_checkpoints(self):
        config = json.loads((self.base / "config.json").read_text())
        (self.base / "config.json").write_text(json.dumps(dict(config, tokenizer_type="other")))
        with self.assertRaisesRegex(ValueError, "12 Hz"):
            qwen_cast.checkpoint(self.base)
        (self.design / "speech_tokenizer/model.safetensors").unlink()
        with self.assertRaisesRegex(ValueError, "Missing checkpoint weights"):
            qwen_cast.checkpoint(self.design)


@unittest.skipUnless(numpy, "numpy is not installed, so no rendering can run")
class RenderTests(CommandFixture):
    def test_timing_separates_load_and_render_without_changing_profiles(self):
        key, recipe = self.recipe(seed=7)
        for command in (self.speak("--profile", key, "--output", self.folder / "result.wav"),
                        self.cast([self.job()])):
            with contextlib.redirect_stderr(io.StringIO()) as log:
                self.command(*command, "--authorized-reference", "--timing")
            load, take = map(json.loads, log.getvalue().splitlines())
            self.assertEqual(list(load), ["load_seconds"])
            self.assertEqual(take["speech_seconds"], 1.)
            self.assertEqual(take["speech_rtf"], take["render_seconds"])
        self.assertEqual(profiles.lookup(self.db, key), (key, recipe))

    def test_timing_keeps_internal_pauses_and_ignores_padding(self):
        out = io.BytesIO()
        with wave.open(out, "wb") as w:
            w.setparams((1, 2, 24000, 0, "NONE", "NONE"))
            quiet = bytes(24000)
            tone = bytes([0, 10]) * 12000
            w.writeframes(quiet + tone + quiet + tone + quiet)
        measured = voice_run.timing(out.getvalue(), 3.)
        self.assertEqual(measured["audio_seconds"], 2.5)
        self.assertAlmostEqual(measured["speech_seconds"], 1.5, delta=.05)
        self.assertAlmostEqual(measured["speech_rtf"], 2., delta=.08)
        self.assertIsNone(voice_run.timing(wav(0), 1.)["speech_rtf"])

    def test_offline_seed_and_storage_with_a_profile(self):
        key, _ = self.recipe(seed=7)
        output = self.folder / "new.wav"
        self.command(*self.speak("--profile", key, "--output", output, "--authorized-reference"))
        self.assert_offline_and_seeded()
        self.assertTrue(output.read_bytes().startswith(b"RIFF"))
        self.assert_private(output)

    def test_qualification_is_stored(self):
        new = self.folder / "private" / "voices.sqlite3"
        spec = self.json_file("q.json", [dict(self.spec, seed=7)])
        self.command(*self.speak("--qualify", spec, "--authorized-reference"))
        self.assert_offline_and_seeded()
        self.assertEqual((self.count("takes"), self.count("profiles")), (2, 1))
        self.assertIn("Already qualified",
                      self.command(*self.speak("--qualify", spec, "--authorized-reference")))
        self.assertEqual(self.count("takes"), 2)
        # The later --db wins: a new database is private.
        with self.assertRaisesRegex(ValueError, "Missing or damaged"):
            self.command(*self.speak("--qualify", spec, "--authorized-reference", "--db", new))
        self.assert_private(new)
        self.assert_private(new.parent, 0o700)

    def test_offline_seed_and_storage_with_jobs(self):
        for mode, folder, extra in (("base", self.base, ["--authorized-reference"]),
                                    ("voice_design", self.design, [])):
            with self.subTest(mode=mode):
                self.loads.clear()
                self.seen.clear()
                os.environ.pop("HF_HUB_OFFLINE", None)
                before = self.count("takes")
                self.command(*self.cast([self.job(mode)], *extra, folder=folder))
                self.assert_offline_and_seeded()
                self.assertEqual(self.count("takes"), before + 1)
        new = self.folder / "private" / "voices.sqlite3"
        self.command(*self.cast([self.job("voice_design")], "--db", new, folder=self.design))
        self.assert_private(new)

    def assert_offline_and_seeded(self):
        self.assertEqual(self.loads, ["1"], "offline mode must be set before the model loads")
        random.seed(7)
        numpy.random.seed(7)
        self.assertEqual(self.seen, [dict(torch=7, numpy=numpy.random.random(),
                                          python=random.random(), offline="1")])

    def test_file_appearing_during_rendering_is_kept(self):
        key, _ = self.recipe()
        output = self.folder / "late.wav"
        self.during_render = lambda: output.write_bytes(b"precious")
        with self.assertRaises(FileExistsError):
            self.command(*self.speak("--profile", key, "--output", output, "--authorized-reference"))
        self.assertEqual(output.read_bytes(), b"precious")

    def bad_samples(self):
        good = numpy.full(24000, 0.5, dtype="float32")
        nan, infinite = good.copy(), good.copy()
        nan[5], infinite[5] = numpy.nan, numpy.inf
        return dict(silent=good * 0, nan=nan, infinite=infinite, short=good[:100])

    def test_profiles_reject_bad_output(self):
        key, _ = self.recipe()
        spec = self.json_file("q.json", [dict(self.spec, seed=1)])
        output = self.folder / "bad.wav"
        good = numpy.full(24000, 0.5, dtype="float32")
        bad = dict(self.bad_samples(), quiet=good * 0.0001, stereo=numpy.stack([good, good], axis=1))
        for name, self.samples in bad.items():
            for choice in (("--profile", key, "--output", output), ("--qualify", spec)):
                with self.subTest(name=name, choice=choice[0]):
                    with self.assertRaisesRegex(ValueError, "invalid output"):
                        self.command(*self.speak(*choice, "--authorized-reference"))
                    self.assertFalse(output.exists())
                    self.assertEqual((self.count("takes"), self.count("profiles")), (1, 1))

    def test_jobs_reject_bad_output(self):
        for name, self.samples in self.bad_samples().items():
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "Invalid generated audio"):
                    self.command(*self.cast([self.job()], "--authorized-reference"))
                self.assertEqual(self.count("takes"), 1)

    def test_render_refuses_another_reference(self):
        _, recipe = self.recipe()
        self.change_take(wav(9), keep_digest=False)
        with self.assertRaisesRegex(ValueError, "Wrong audio reference"):
            profiles.render(self.db, mock.Mock(), recipe, "Goodbye.", sys.modules["torch"], numpy,
                            sys.modules["soundfile"])


class LibraryCommandTests(CommandFixture):
    def library(self, *args, db=None):
        return self.command(library.main, "--db", db or self.dbfile, *args)

    def test_archive_keeps_old_ids_out_of_casting_and_reset(self):
        old = library.store(self.db, dict(self.meta, model=vox_cpm.MODEL), wav(7))
        active, _ = self.qualify()
        archived, _ = self.qualify(identity=old)
        for key in (active, archived):
            self.db.execute("INSERT INTO heard VALUES (?,?)", (key, library.encode(dict(
                sex="male", age=42, character="low", listener="test"))))
        self.db.commit()
        with mock.patch.object(library, "HOME", self.folder):
            for flags, expected, filename in (([], active, "audition.html"),
                                               (["--archive"], archived, "archive.html")):
                self.assertEqual(self.library("list", *flags).split("\t")[0], expected)
                self.assertEqual(len(self.library("list", *flags).splitlines()), 1)
                self.assertEqual(json.loads(self.library("find", *flags))["id"], expected)
                self.library("page", *flags)
                raw = (self.folder / filename).read_text().split('id="data">', 1)[1].split('</script>', 1)[0]
                card, = json.loads(raw)
                self.assertEqual(card["meta"]["recipe_id"], expected)
        self.assertIn("No voice fits", self.library("find", "--source-model", "VoxCPM2"))
        self.assertEqual(self.count("profiles"), 2)

    def test_export_never_overwrites_and_is_private(self):
        target = self.folder / "export"
        self.library("export", self.anchor, target)
        self.assert_private(target, 0o700)
        for name in ("take.wav", "manifest.json"):
            self.assert_private(target / name)
        (target / "take.wav").write_bytes(b"precious")
        with self.assertRaises(FileExistsError):
            self.library("export", self.anchor, target)
        self.assertEqual((target / "take.wav").read_bytes(), b"precious")
        self.refused("Unknown take ID", library.main, "--db", self.dbfile,
                     "export", "missing", self.folder / "none")
        self.assertFalse((self.folder / "none").exists())

    def test_export_folder_is_private_on_its_own(self):
        with mock.patch.object(library.os, "umask"):
            self.library("export", self.anchor, self.folder / "export")
        self.assert_private(self.folder / "export", 0o700)

    def test_database_and_page_are_private(self):
        new = self.folder / "private" / "voices.sqlite3"
        self.library("inputs", db=new)
        self.assert_private(new)
        self.assert_private(new.parent, 0o700)
        self.qualify()
        self.db.commit()
        page = self.folder / "pages" / "page.html"
        self.library("page", "--output", page)
        self.assert_private(page)
        self.assert_private(page.parent, 0o700)

    def test_folders_are_private_without_the_command(self):
        # Callers of the functions have no restrictive umask.
        db = library.connect(self.folder / "direct" / "voices.sqlite3")
        self.addCleanup(db.close)
        self.assert_private(self.folder / "direct", 0o700)
        self.qualify()
        library.catalog(self.db, self.folder / "listen" / "page.html")
        self.assert_private(self.folder / "listen", 0o700)

    def test_page_target(self):
        self.qualify()
        self.db.commit()
        # The database is named .html here, so only the database check can refuse it.
        database = self.folder / "voices.html"
        database.write_bytes(self.dbfile.read_bytes())
        before = database.read_bytes()
        link = self.folder / "link.html"
        link.symlink_to(database)
        for output in (database, link):
            with self.assertRaisesRegex(ValueError, "differ from the database"):
                self.library("page", "--output", output, db=database)
            self.assertEqual(database.read_bytes(), before)
        other = self.folder / "page.txt"
        with self.assertRaisesRegex(ValueError, ".html path"):
            self.library("page", "--output", other)
        self.assertFalse(other.exists())
        with self.assertRaisesRegex(ValueError, "--model"):
            library.catalog(self.db, self.folder / "p.html", revision="R1")

    def test_page_refuses_changed_attachments(self):
        identity = library.store(self.db, self.meta, wav(2))
        _, demo = self.qualify(identity=identity)
        page = self.folder / "page.html"
        for take in (demo, self.anchor, identity):
            with self.subTest(take=take):
                audio = self.db.execute("SELECT audio FROM takes WHERE id=?", (take,)).fetchone()[0]
                self.db.execute("UPDATE takes SET audio=? WHERE id=?", (wav(9), take))
                with self.assertRaisesRegex(ValueError, "damaged attachment"):
                    library.catalog(self.db, page)
                self.assertFalse(page.exists())
                self.db.execute("UPDATE takes SET audio=? WHERE id=?", (audio, take))

    def test_manifest_stays_in_its_folder(self):
        folder = self.folder / "manifest"
        folder.mkdir()
        (folder / "in.wav").write_bytes(wav(4))
        outside = self.folder / "out.wav"
        outside.write_bytes(wav(5))
        (folder / "link.wav").symlink_to(outside)
        good = dict(self.meta, file="in.wav")
        for name in ("../out.wav", str(outside), "link.wav"):
            with self.subTest(name=name):
                path = self.json_file("manifest/m.json", [good, dict(self.meta, file=name)])
                with self.assertRaisesRegex(ValueError, "manifest directory"):
                    self.library("import", path)
                self.assertEqual(self.count("takes"), 1)
        for items in ([], {}, ["in.wav"]):
            with self.subTest(items=items), self.assertRaises(ValueError):
                self.library("import", self.json_file("manifest/m.json", items))
        self.library("import", self.json_file("manifest/m.json", [good]))
        self.assertEqual(self.count("takes"), 2)

    def test_malformed_reviews(self):
        good = dict(id=self.anchor, favorite=True, notes="Clear")
        for items in ({}, ["x"], [dict(good, favorite=1)], [dict(good, notes=None)],
                      [dict(good, id=" ")], [good, {}]):
            with self.subTest(items=items):
                with self.assertRaises(ValueError):
                    self.library("review", self.json_file("r.json", items))
                self.assertEqual(self.count("reviews"), 0)
        with self.assertRaises(library.sqlite3.IntegrityError):
            self.library("review", self.json_file("r.json", [dict(good, id="missing")]))
        self.assertEqual(self.count("reviews"), 0)

    def test_stored_takes_are_complete(self):
        stereo = io.BytesIO()
        with wave.open(stereo, "wb") as w:
            # 8-bit stereo has as many bytes per frame as PCM16 mono, so only
            # the format check can refuse it.
            w.setparams((2, 1, 24000, 0, "NONE", "NONE"))
            w.writeframes(bytes([1, 1]) * 100)
        cases = [(self.meta, stereo.getvalue()), (dict(self.meta, usage=""), wav(1)),
                 (dict(self.meta, parent="missing"), wav(1))]
        for meta, audio in cases:
            with self.assertRaises(ValueError):
                library.store(self.db, meta, audio)
        self.assertEqual(self.count("takes"), 1)


class NeighbourTests(VoiceFixture):
    def test_only_active_synthetic_demos_are_encoded_without_changing_the_database(self):
        self.qualify(name="Unmarked")
        self.meta["synthetic"] = True
        key, demo = self.qualify()
        archived = library.store(self.db, dict(self.meta, model="Other model"), wav(4))
        self.qualify(name="Archived", reference=archived)
        self.db.commit()
        path = self.folder / "db"
        before = path.read_bytes()
        embed = mock.Mock(return_value="vector")
        self.assertEqual(neighbours.vectors(path, embed), {key: "vector"})
        embed.assert_called_once_with(library.take(self.db, demo)["audio"])
        self.assertEqual(path.read_bytes(), before)
        with self.db:
            self.db.execute("UPDATE takes SET audio=? WHERE id=?", (wav(2), demo))
        with self.assertRaisesRegex(ValueError, "damaged"):
            neighbours.vectors(path, embed)
        embed.assert_called_once()

    @unittest.skipUnless(numpy, "needs numpy")
    def test_shortlist_excludes_self_and_has_no_similarity_cutoff(self):
        pool = {key: numpy.array(vector) for key, vector in
                dict(me=[1, 0], other=[0, 1], closer=[.8, .6]).items()}
        self.assertEqual(neighbours.nearest("me", pool["me"], pool, 1), [{"id": "closer", "cosine": .8}])

    @unittest.skipUnless(numpy, "needs numpy")
    def test_trial_and_library_have_separate_shortlists(self):
        self.addCleanup(os.umask, os.umask(0o077))
        self.meta["synthetic"] = True
        existing, _ = self.qualify(name="Library")
        self.db.commit()
        main = self.folder / "db"
        trial = self.folder / "trial"
        trial.write_bytes(main.read_bytes())
        self.db = library.connect(trial)
        self.addCleanup(self.db.close)
        self.db.execute("DELETE FROM profiles")
        first, _ = self.qualify(name="First")
        second, _ = self.qualify(name="Second")
        self.db.commit()
        output = io.StringIO()
        args = ["neighbours", "--db", str(main), "--trial-db", str(trial), first]
        with mock.patch.object(sys, "argv", args), contextlib.redirect_stdout(output), \
                mock.patch.object(neighbours, "encoder", return_value=lambda _: numpy.array([1.])):
            neighbours.main()
        self.assertEqual(json.loads(output.getvalue()), dict(id=first, library=[dict(id=existing, cosine=1.)],
                                                            trial=[dict(id=second, cosine=1.)]))


@unittest.skipUnless(sys.platform.startswith("linux"), "the guard requires Linux")
class GuardTests(CommandFixture):
    def test_guard_supervises_both_commands_once_without_importing_models(self):
        key, _ = self.recipe()
        for command in (self.speak("--profile", key), self.cast([self.job()])):
            with mock.patch.object(voice_run, "supervise", return_value=7) as guard:
                with self.assertRaises(SystemExit) as result:
                    self.command(*command, "--guarded")
                self.assertEqual(result.exception.code, 7)
                self.assertEqual(guard.call_args.args[0], [sys.executable, "-B", "script", *map(str, command[1:])])
                self.command(*command, "--guarded", "--check")
                guard.assert_called_once()
        self.assertEqual(self.loads, [])

    @mock.patch.object(voice_run.time, "sleep")
    def test_start_requires_stable_headroom_and_current_oom_baseline(self, sleep):
        self.patch(mock.patch.object(sys, "stderr", io.StringIO()))
        ready = (8000, 47, .2)
        with mock.patch.object(voice_run, "memory", side_effect=[ready] * 4 + [(7799, 47, .2)] + [ready] * 10):
            self.assertEqual(voice_run.wait_ready(), 47)
        self.assertEqual(sleep.call_count, 13)
        with mock.patch.object(voice_run, "memory", side_effect=[ready, (8500, 48, 0)]):
            with self.assertRaisesRegex(RuntimeError, "OOM"):
                voice_run.wait_ready()

    def test_another_guard_is_refused_before_wait_or_launch(self):
        import fcntl
        with open(voice_run.__file__, "rb") as lock, mock.patch.object(voice_run, "wait_ready") as ready:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaisesRegex(RuntimeError, "Another guarded"):
                voice_run.supervise(["test"])
            ready.assert_not_called()

    @mock.patch.object(voice_run, "wait_ready", return_value=11)
    @mock.patch.object(voice_run.subprocess, "Popen")
    def test_pressure_or_oom_kills_and_reaps_only_our_child(self, launch, ready):
        for stats, rss, anon in [((4000, 11, 0), 1, 1), ((8000, 12, 0), 1, 1),
                                 ((8000, 11, 5), 1, 1), ((8000, 11, 0), 6260, 1),
                                 ((8000, 11, 0), 5000, 2500)]:
            child = launch.return_value = mock.Mock(pid=1234)
            child.poll.return_value = None
            status = f"VmRSS: {rss * 1024} kB\nRssAnon: {anon * 1024} kB"
            with mock.patch.object(voice_run, "memory", return_value=stats), \
                    mock.patch.object(voice_run.time, "sleep", side_effect=AssertionError("Guard missed the limit")), \
                    mock.patch.object(Path, "read_text", return_value=status):
                with self.assertRaisesRegex(RuntimeError, "limit reached"):
                    voice_run.supervise(["test"])
            child.kill.assert_called_once_with()
            child.wait.assert_called_once_with()
            self.assertFalse(Path(launch.call_args.kwargs["env"]["GAMEFACTORY_SCRATCH"]).exists())


class AuditionPageTests(unittest.TestCase):
    def test_every_model_language_marks_its_text(self):
        """Screen readers and hyphenation need the language of each audition, not only German."""
        page = (SCRIPTS / "audition.html").read_text(encoding="utf-8")
        for pair in ("chinese:'zh'", "english:'en'", "japanese:'ja'", "korean:'ko'", "german:'de'",
                     "french:'fr'", "russian:'ru'", "portuguese:'pt'", "spanish:'es'", "italian:'it'"):
            with self.subTest(pair):
                self.assertIn(pair, page)

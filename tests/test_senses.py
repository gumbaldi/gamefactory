"""Scene sheets and the question to a model that sees and hears, with a stand-in service."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave

SCRIPTS = Path(__file__).parents[1] / "skills/game-factory/scripts"
sys.path.insert(0, str(SCRIPTS))
import ask_senses  # noqa: E402
import scene_sheets  # noqa: E402

try:
    from PIL import Image
except ImportError:
    Image = None

SERVICE = '''
import json, sys
for line in sys.stdin:
    m = json.loads(line); n = m.get("id"); p = m.get("params", {})
    say = lambda x: print(json.dumps(x), flush=True)
    if m["method"] == "initialize": say({"id": n, "result": {}})
    if m["method"] == "model/list":
        say({"method": "note", "params": {}})
        say({"id": n, "result": {"data": [{"model": "eyes", "inputModalities": ["text", "image"]},
                                          {"model": "ears", "inputModalities": ["text", "image", "audio"]}]}})
    if m["method"] == "thread/start":
        assert p["sandbox"] == "read-only" and p["approvalPolicy"] == "never"
        say({"id": n, "result": {"thread": {"id": p["model"]}}})
    if m["method"] == "turn/start":
        say({"id": n, "result": {}})
        if MODE == "fail":
            say({"method": "turn/completed", "params": {"turn": {"status": "failed", "error": "limit"}}}); continue
        say({"method": "item/completed", "params": {"item": {"type": "agentMessage", "text": json.dumps(p["input"])}}})
        say({"method": "thread/tokenUsage/updated", "params": {"tokenUsage": {"total": {"totalTokens": 7}}}})
        say({"method": "turn/completed", "params": {"turn": {"status": "completed"}}})
'''


def sound(path, seconds, rate=8000):
    with wave.open(str(path), "wb") as target:
        target.setparams((1, 2, rate, 0, "NONE", ""))
        target.writeframes(b"\1\0" * int(seconds * rate))


class Folder(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)


@unittest.skipIf(Image is None, "Pillow is not installed")
class SheetTests(Folder):
    def test_pictures_and_sound_cover_the_same_time(self):
        frames = self.folder / "frames"
        frames.mkdir()
        for i in range(25):
            Image.new("RGB", (64, 36), (i * 10, 0, 0)).save(frames / f"f{i:03d}.png")
        sound(self.folder / "s.wav", 2.5)
        out = self.folder / "out"
        subprocess.run([sys.executable, "-B", SCRIPTS / "scene_sheets.py", frames, out, "--sound", self.folder / "s.wav",
                        "--fps", "10", "--width", "64"], check=True, capture_output=True)
        items = json.loads((out / "scene.json").read_text())
        self.assertEqual([next(iter(i)) for i in items], ["text", "image", "image", "audio", "text", "image", "audio"])
        with wave.open(str(out / items[-1]["audio"])) as last:
            self.assertEqual(last.getnframes(), 4000)
        with Image.open(out / items[2]["image"]) as page:
            self.assertEqual(page.size, (320, 72))
            self.assertAlmostEqual(page.getpixel((10, 20))[0], 100, delta=6)  # second 1.0 is picture 10
        self.assertEqual(len(ask_senses.items_of([out / "scene.json"])), 7)


class AskTests(Folder):
    def ask(self, paths, mode="", model=None):
        service = self.folder / "service.py"
        service.write_text(f"MODE = {mode!r}\n{SERVICE}", encoding="utf-8")
        return ask_senses.ask("What is it?", ask_senses.items_of(paths), None, model, "low", 20,
                              (sys.executable, str(service)))

    def test_hides_names_and_picks_a_model_that_hears(self):
        sound(self.folder / "good take.wav", 0.1)
        answer, model, used = self.ask([self.folder / "good take.wav"])
        self.assertEqual((model, used), ("ears", 7))
        sent = json.loads(answer)
        self.assertEqual([part.get("text") for part in sent], ["What is it?", "Number 1:", None])
        self.assertEqual(sent[2]["type"], "localAudio")

    def test_recordings_get_a_pause_at_the_end(self):
        sound(self.folder / "a.wav", 0.1)
        copies = self.folder / "copies"
        copies.mkdir()
        part = ask_senses.items_of([self.folder / "a.wav"], copies)[1]
        with wave.open(part["path"]) as copy:
            self.assertEqual(copy.getnframes(), 800 + 4000)
        with wave.open(str(self.folder / "a.wav")) as original:
            self.assertEqual(original.getnframes(), 800)

    def test_pictures_alone_need_no_ears(self):
        (self.folder / "a.png").write_bytes(b"x")
        self.assertEqual(self.ask([self.folder / "a.png"])[1], "eyes")

    def test_failure_is_no_answer(self):
        sound(self.folder / "a.wav", 0.1)
        with self.assertRaisesRegex(SystemExit, "limit"):
            self.ask([self.folder / "a.wav"], "fail")
        with self.assertRaisesRegex(SystemExit, "can hear"):
            ask_senses.hearing_model([{"model": "eyes", "inputModalities": ["text", "image"]}], True)

    def test_refuses_unknown_and_missing_files(self):
        (self.folder / "a.txt").write_text("x")
        for name in ("a.txt", "missing.wav"):
            with self.assertRaises(ValueError):
                ask_senses.items_of([self.folder / name])

    def test_a_list_reaches_only_media_in_its_own_folder(self):
        inside = self.folder / "scene"
        inside.mkdir()
        sound(self.folder / "private.wav", 0.1)
        (inside / "notes.txt").write_text("x")
        (inside / "link.wav").symlink_to(self.folder / "private.wav")
        for entry in ({"audio": "../private.wav"}, {"audio": str(self.folder / "private.wav")},
                      {"audio": "link.wav"}, {"image": "notes.txt"}):
            (inside / "scene.json").write_text(json.dumps([entry]))
            with self.subTest(entry), self.assertRaisesRegex(ValueError, "beside"):
                ask_senses.items_of([inside / "scene.json"])


if __name__ == "__main__":
    unittest.main()

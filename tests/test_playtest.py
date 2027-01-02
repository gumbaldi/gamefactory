"""Check the playtest recorder: what is saved, who may talk to it and how words and places are joined."""
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/game-factory/scripts"
sys.path.insert(0, str(SCRIPTS))
import playtest  # noqa: E402


def word(text, start, end=None, probability=0.9):
    return {"word": text, "start": start, "end": end or start + 0.3, "probability": probability}


def pin(moment, n, t, **more):
    return {"type": "pin", "moment": moment, "n": n, "t": t, "x": 0.5, "y": 0.25, **more}


class SessionCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def session(self, events, words=None, review=None):
        folder = self.root / "20260101-120000"
        (folder / "frames").mkdir(parents=True)
        (folder / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
        if words is not None:
            (folder / "transcript.json").write_text(json.dumps({"words": words}), encoding="utf-8")
        if review is not None:
            (folder / "review.json").write_text(json.dumps(review), encoding="utf-8")
        return folder


class ReportTests(SessionCase):
    MOMENT = [{"type": "moment", "id": 1, "t": 10, "frozen": True, "state": {"place": "harbor"}},
              pin(1, 1, 11.4, hit={"object": "lamp"}), pin(1, 2, 12.4, hit={"object": "sign"}),
              {"type": "moment_end", "moment": 1, "t": 14, "note": ""}]

    def test_words_carry_the_place_pointed_at_while_speaking(self):
        words = [word("this", 11), word("is", 11.35), word("darker", 11.7), word("than", 12), word("that.", 12.35)]
        items = playtest.build_items(self.MOMENT, words, [])
        self.assertEqual(items[0]["words"], "this [1] is darker than [2] that.")
        self.assertEqual([p["hit"]["object"] for p in items[0]["pins"]], ["lamp", "sign"])

    def test_undone_pin_disappears(self):
        items = playtest.build_items(self.MOMENT + [{"type": "undo", "moment": 1, "n": 2, "t": 13}], [], [])
        self.assertEqual([p["n"] for p in items[0]["pins"]], [1])

    def test_sentence_across_the_edge_stays_whole(self):
        words = [word("The", 9.4), word("lamp", 9.8), word("is", 10.2), word("too", 10.6), word("dark.", 11, 11.5)]
        items = playtest.build_items(self.MOMENT, words, [])
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["words"], "The lamp is too dark. [1] [2]".replace("dark. [1]", "[1] dark."))

    def test_remark_during_play_gets_the_last_picture_and_situation(self):
        events = [{"type": "state", "t": 3, "state": {"place": "roof"}}, {"type": "state", "t": 9, "state": {"place": "yard"}}]
        items = playtest.build_items(events, [word("Nice.", 4)], [(3.5, "frames/00003500.jpg"), (9, "frames/00009000.jpg")])
        self.assertEqual((items[0]["state"], items[0]["picture"]), ({"place": "roof"}, "frames/00003500.jpg"))

    def test_running_package_and_variant_follow_each_picture(self):
        events = [{"type": "start", "t": 0, "build": "old", "variant": "default"},
                  {"type": "state", "t": 2, "state": {"build": "loaded", "variant": "night"}},
                  {"type": "moment", "id": 1, "t": 10, "state": {"build": "preview-7", "variant": "day"}},
                  *self.MOMENT[1:], {"type": "moment", "id": 2, "t": 20}]
        folder = self.session(events, [word("Good.", 3)])
        items = playtest.write_report(folder)
        self.assertEqual([(i["id"], i["build"], i["variant"]) for i in items],
                         [("S1", "loaded", "night"), ("P1", "preview-7", "day"), ("P2", "old", "default")])
        report = (folder / "report.md").read_text()
        self.assertIn("Session build (fallback)", report)
        self.assertIn("**Build:** preview-7", report)
        self.assertIn("**Variant:** day", report)

    def test_typed_session_is_ready_to_review_without_transcription(self):
        events = [{"type": "start", "t": 0, "voice": "off"},
                  {"type": "moment", "id": 1, "t": 1, "frozen": False},
                  {"type": "moment_end", "moment": 1, "t": 2, "note": "Faster here"}]
        folder = self.session(events)
        playtest.save(folder, "event", {}, b'{"type":"end","t":3,"reviewReady":true}')
        self.assertFalse(json.loads((folder / "report.json").read_text())[0]["audio"])
        report = (folder / "report.md").read_text()
        self.assertIn("Faster here", report)
        self.assertIn("Picture only", report)
        self.assertNotIn("not transcribed", report)
        self.assertNotIn("nothing recognized", report)

    def test_empty_moment_is_skipped_but_an_interrupted_one_is_kept(self):
        opened = {"type": "moment", "id": 1, "t": 1}
        self.assertEqual(playtest.build_items([opened, {"type": "moment_end", "moment": 1, "t": 2}], [], []), [])
        self.assertEqual(playtest.build_items([opened], [], [])[0]["picture"], "moment-01.jpg")

    def test_crash_leaves_a_readable_report(self):
        folder = self.session(self.MOMENT)
        with open(folder / "events.jsonl", "a", encoding="utf-8") as file:
            file.write('{"type": "pin", "mom')
        self.assertEqual(len(playtest.write_report(folder)), 1)
        text = (folder / "report.md").read_text(encoding="utf-8")
        for hint in ("not transcribed", "without a normal finish", "Not yet confirmed"):
            self.assertIn(hint, text)

    def test_player_decides_what_comes_next(self):
        events = self.MOMENT + [{"type": "moment", "id": 2, "t": 20}, pin(2, 1, 21), {"type": "moment_end", "moment": 2, "t": 22},
                                {"type": "moment", "id": 3, "t": 30}, pin(3, 1, 31), {"type": "moment_end", "moment": 3, "t": 32}]
        folder = self.session(events, [], {"P1": {"kind": "change", "top": True, "text": "Brighter lamp"},
                                           "P2": {"kind": "keep"}, "P3": {"kind": "drop"}})
        playtest.write_report(folder)
        text = (folder / "report.md").read_text(encoding="utf-8")
        self.assertLess(text.index("## Most important to the player"), text.index("Brighter lamp"))
        self.assertLess(text.index("## Keep as it is"), text.index("### P2"))
        self.assertNotIn("### P3", text)
        self.assertIn("1 remarks were withdrawn", text)

    def test_doubtful_recognition_is_marked(self):
        item = playtest.build_items(self.MOMENT, [word("mumble", 11, probability=0.2)], [])[0]
        self.assertTrue(item["unclear"])


class SpeechTests(unittest.TestCase):
    def test_each_moment_is_transcribed_on_its_own(self):
        import playtest_transcribe
        events = [{"type": "start", "voice": "pointing"}, {"type": "moment", "id": 1, "t": 10},
                  {"type": "moment_end", "moment": 1, "t": 14}, {"type": "moment", "id": 2, "t": 30}]
        self.assertEqual(playtest_transcribe.spans(events, 40.0), [(9.7, 14.6), (29.7, 40.0)])
        self.assertEqual(playtest_transcribe.spans([{"type": "start", "voice": "always"}], 40.0), [(0.0, 40.0)])


    def test_invented_closing_phrase_is_dropped(self):
        import playtest_transcribe
        real = [word("looks", 1), word("odd", 1.4, probability=0.02)]
        invented = [{"word": w, "start": 2, "end": 2, "probability": p} for w, p in
                    (("Thanks", 0.01), ("for", 0.9), ("watching", 0.6), ("this.", 0.9))]
        self.assertEqual(playtest_transcribe.without_invented_end(real + invented), real)
        self.assertEqual(playtest_transcribe.without_invented_end(real), real)


class SavingTests(SessionCase):
    def test_repeated_sound_piece_is_stored_once_and_a_gap_is_refused(self):
        for number, body in ((0, b"a"), (0, b"a"), (1, b"b")):
            playtest.save(self.root, "audio", {"n": str(number)}, body)
        with self.assertRaises(ValueError):
            playtest.save(self.root, "audio", {"n": "3"}, b"d")
        self.assertEqual((self.root / "audio.webm").read_bytes(), b"ab")

    def test_unexpected_names_and_verdicts_are_refused(self):
        for what, query, body in (("picture", {"name": "../moment-01.jpg"}, b""), ("frame", {"t": "../1"}, b""),
                                  ("event", {}, b'{"type": "pin"}'), ("review", {}, b'{"P1": {"kind": "maybe"}}'),
                                  ("other", {}, b"")):
            with self.subTest(what=what), self.assertRaises(ValueError):
                playtest.save(self.root, what, query, body)
        self.assertEqual(list(self.root.iterdir()), [])


class ServerTests(SessionCase):
    def setUp(self):
        super().setUp()
        game = self.root / "game"
        game.mkdir()
        (game / "index.html").write_text("<title>Sample</title>", encoding="utf-8")
        (game / "code.wasm.gz").write_bytes(b"x")
        (self.root / "private.txt").write_text("private", encoding="utf-8")
        args = ["serve", "--game", str(game), "--out", str(self.root / "out"), "--port", "0"]
        parser_args = {}
        original = playtest.make_server
        playtest.make_server = lambda parsed: parser_args.setdefault("args", parsed) and (_ for _ in ()).throw(SystemExit)
        try:
            with self.assertRaises(SystemExit):
                playtest.main(args)
        finally:
            playtest.make_server = original
        self.server = playtest.make_server(parser_args["args"])
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.port = self.server.server_address[1]

    def ask(self, method, path, body=None, **headers):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request(method, path, body, headers)
        answer = connection.getresponse()
        data = answer.read()
        connection.close()
        return answer, data

    def test_session_is_recorded_and_read_back(self):
        name = json.loads(self.ask("POST", "/playtest/api/start")[1])["session"]
        self.assertEqual(self.ask("POST", f"/playtest/api/{name}/event", b'{"type": "end", "t": 1}')[0].status, 200)
        self.assertEqual(json.loads(self.ask("GET", f"/playtest/sessions/{name}/events.jsonl")[1])["type"], "end")
        self.assertEqual(self.ask("GET", f"/playtest/sessions/{name}/%2e%2e/%2e%2e/private.txt")[0].status, 404)
        self.assertEqual(self.ask("POST", "/playtest/api/..%2f../event", b"{}")[0].status, 404)

    def test_other_websites_are_refused(self):
        self.assertEqual(self.ask("GET", "/playtest/config", Host="attacker.example")[0].status, 403)
        self.assertEqual(self.ask("POST", "/playtest/api/start", Origin="https://attacker.example")[0].status, 403)
        self.assertEqual(list((self.root / "out").iterdir()), [])

    def test_game_and_packed_files_are_served(self):
        self.assertIn(b"Sample", self.ask("GET", "/index.html?level=2")[1])
        answer, _ = self.ask("GET", "/code.wasm.gz")
        self.assertEqual((answer.getheader("Content-Type"), answer.getheader("Content-Encoding")), ("application/wasm", "gzip"))

    def test_microphone_is_only_open_while_pointing_unless_asked(self):
        self.assertEqual(json.loads(self.ask("GET", "/playtest/config")[1])["voice"], "pointing")

    def test_missing_game_is_named(self):
        result = subprocess.run([sys.executable, str(SCRIPTS / "playtest.py"), "serve", "--out", str(self.root / "o")],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--capture window", result.stderr)


@unittest.skipUnless(os.environ.get("PLAYWRIGHT_MODULE"), "needs PLAYWRIGHT_MODULE for a real browser")
class BrowserTests(SessionCase):
    def test_pointing_in_a_moving_game(self):
        self.run_recorder("action")

    def test_nested_live_game_without_microphone(self):
        self.run_recorder("live", "--voice", "off", "--build", "old", "--variant", "default")

    def run_recorder(self, kind, *options):
        server = subprocess.Popen([sys.executable, str(SCRIPTS / "playtest.py"), "serve", "--game", str(ROOT / "tests/playtest/action"),
                                   "--out", str(self.root), "--port", "0", *options], stdout=subprocess.PIPE, text=True)
        try:
            url = server.stdout.readline().split()[-1]
            result = subprocess.run(["node", str(ROOT / "tests/playtest/check.cjs"), url, kind],
                                    capture_output=True, text=True, timeout=90)
        finally:
            server.terminate()
            server.wait()
            server.stdout.close()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()

import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/game-factory/scripts"))
import decide


class DecideTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        (self.home / "a.png").write_bytes(b"0123456789")
        (self.home / "secret.png").write_bytes(b"private")
        (self.home / "line.txt").write_text("Größe <b>", encoding="utf-8")

    def write(self, **more):
        data = {"title": "Sign", "questions": [{"id": "sign", "options": [
            {"id": "A", "media": ["a.png", "line.txt"]}, {"id": "B"}]}], **more}
        path = self.home / "choice.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_rejects_unclear_descriptions(self):
        option = {"id": "A"}
        for questions in ([], [{"options": [option]}], [{"id": "x", "kind": "one"}],
                          [{"id": "x", "options": [option, option]}], [{"id": "x", "kind": "maybe", "options": [option]}],
                          [{"id": "x"}, {"id": "x"}], [{"id": "x", "media": ["missing.png"]}],
                          [{"id": "x", "media": [{"url": "javascript:alert(1)"}]}]):
            with self.subTest(questions=questions), self.assertRaises(ValueError):
                decide.load(self.write(questions=questions))

    def test_serves_listed_files_to_this_computer_only(self):
        server = decide.make_server(self.write(), 0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f"http://localhost:{server.server_address[1]}"

        def get(path, **headers):
            try:
                with urllib.request.urlopen(urllib.request.Request(base + path, headers=headers), timeout=5) as answer:
                    return answer.status, answer.read()
            except urllib.error.HTTPError as error:
                with error:
                    return error.code, error.read()

        option = json.loads(get("/data")[1])["questions"][0]["options"][0]
        self.assertEqual([item["kind"] for item in option["media"]], ["image", "text"])
        self.assertEqual(option["media"][1]["text"], "Größe <b>")
        self.assertEqual(get("/media/0"), (200, b"0123456789"))
        self.assertEqual(get("/media/0", Range="bytes=2-4"), (206, b"234"))
        for path in ("/media/1", "/media/../secret.png", "/secret.png", "/choice.json"):
            self.assertEqual(get(path)[0], 404, path)
        self.assertEqual(get("/data", Host="other.example")[0], 403)


if __name__ == "__main__":
    unittest.main()

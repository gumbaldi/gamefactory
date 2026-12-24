"""Check the source register and the update check with local repositories, without a network."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/check_sources.py"


class UpdateCheckTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.upstream = self.root / "upstream"
        self.upstream.mkdir()
        self.git("init", "-q")
        self.commit("guide/SKILL.md", "first")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.copy = self.root / "copy/SKILL.md"
        self.copy.parent.mkdir()
        self.copy.write_text("first", encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.upstream), "-c", "user.name=t",
                               "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                               *args], check=True, capture_output=True, text=True).stdout

    def commit(self, name, text, *options):
        path = self.upstream / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "Change " + name, *options)

    def source(self, **changes):
        return dict({"id": "sample", "repository": self.upstream.as_uri(), "commit": self.base,
                     "reviewed": None, "watch": ["guide"],
                     "stored": [{"upstream": "guide", "local": "copy"}]}, **changes)

    def run_check(self, code, *sources):
        register = self.root / "sources.json"
        register.write_text(json.dumps({"sources": sources or [self.source()]}), encoding="utf-8")
        before = self.copy.read_bytes(), register.read_bytes()
        result = subprocess.run([sys.executable, str(SCRIPT), "--register", str(register)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        self.assertEqual(before, (self.copy.read_bytes(), register.read_bytes()))
        return result.stdout

    def test_unchanged_source(self):
        self.assertIn("no news", self.run_check(0))

    def test_linked_source_is_not_fetched(self):
        output = self.run_check(0, {"id": "tool", "status": "linked", "repository": "https://example.invalid/tool"})
        self.assertNotIn("tool", output)

    def test_incomplete_entry_does_not_stop_the_others(self):
        broken = self.source(id="broken")
        del broken["stored"]
        output = self.run_check(2, broken, self.source())
        self.assertIn("missing in the register: stored", output)
        self.assertIn("no news", output)

    def test_lists_only_news_in_watched_paths(self):
        self.commit("guide/SKILL.md", "second")
        self.commit("other/notes.md", "noise")
        output = self.run_check(0)
        self.assertIn("1 new commits", output)
        self.assertIn("M guide/SKILL.md", output)
        self.assertNotIn("other/notes.md", output)

    def test_reports_edited_added_and_missing_copies(self):
        self.copy.write_text("mine", encoding="utf-8")
        (self.copy.parent / "extra.md").write_text("x", encoding="utf-8")
        output = self.run_check(1)
        self.assertIn("edited copy/SKILL.md", output)
        self.assertIn("added copy/extra.md", output)
        self.copy.rename(self.copy.with_name("moved.md"))
        self.copy.write_text("first", encoding="utf-8")
        self.commit("guide/more.md", "x")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.assertIn("missing copy/more.md", self.run_check(1))

    def test_unreachable_source_does_not_stop_the_others(self):
        gone = self.source(id="gone", repository=(self.root / "gone").as_uri())
        output = self.run_check(2, gone, self.source())
        first, second = output.split("sample (")
        self.assertIn("NOT CHECKED", first)
        self.assertNotIn("no news", first)
        self.assertIn("no news", second)

    def test_rewritten_history_is_not_up_to_date(self):
        self.commit("guide/SKILL.md", "rewritten", "--amend")
        output = self.run_check(2)
        self.assertIn("NOT CHECKED", output)
        self.assertNotIn("no news", output)

    def test_wrong_watched_path_is_not_up_to_date(self):
        output = self.run_check(2, self.source(watch=["giude"]))
        self.assertIn("NOT CHECKED", output)
        self.assertNotIn("no news", output)


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))["sources"]

    def test_entries_are_complete(self):
        self.assertEqual(len({s["id"] for s in self.sources}), len(self.sources))
        for source in self.sources:
            with self.subTest(source["id"]):
                self.assertTrue(source["repository"].startswith("https://"))
                if source["status"] == "linked":
                    self.assertTrue(source["used_in"])
                else:
                    self.assertRegex(source["commit"], r"^[0-9a-f]{40}$")
                    self.assertTrue(source["watch"])
                for field in ("license", "use", "status"):
                    self.assertTrue(source[field], field)
                for path in source["used_in"] + [s["local"] for s in source["stored"]]:
                    self.assertTrue((ROOT / path).exists(), path)
                if source["stored"]:
                    self.assertIn("LICENSE", {s["upstream"] for s in source["stored"]})

    def test_downloaded_programs_are_named(self):
        setup = json.loads((ROOT / "tools/tools.json").read_text(encoding="utf-8"))
        programs = {"micromamba"}.union(*(t.get("programs", {}) for t in setup["tools"].values()))
        self.assertEqual(programs - {s["id"] for s in self.sources}, set())

    def test_outside_projects_are_not_copied(self):
        self.assertEqual([s["id"] for s in self.sources if s["stored"]], [])
        self.assertFalse((ROOT / "third_party").exists())


if __name__ == "__main__":
    unittest.main()

import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/game-factory/scripts"))
import cleanup


@unittest.skipUnless(Path("/proc/self/cwd").exists(), "needs the list of running programs")
class CleanupTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.repo, self.work = self.home / "game", self.home / "work"
        self.repo.mkdir()
        self.work.mkdir()
        self.git("init", "-q", "-b", "main")
        self.put(self.repo / "level.txt", "saved level")
        self.put(self.repo / "STATUS.md", "Open handoff: named-task\nPicture: needed-picture.png")
        self.put(self.repo / ".gitignore", "out/\n.env\n")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "Start")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                       check=True, capture_output=True)

    def put(self, path, text, days=3):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        old = time.time() - days * 86400
        os.utime(path, (old, old))
        return path

    def survey(self):
        plan = cleanup.survey(self.repo, [self.work])
        return plan, {Path(item["path"]).name: item for item in plan["items"]}

    def remove(self, plan, *ids):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return cleanup.remove(plan, ids)

    def test_sorts_by_what_would_be_lost(self):
        self.put(self.work / "copy" / "level.txt", "saved level")
        self.put(self.work / "fresh-copy" / "level.txt", "saved level", days=0)
        self.put(self.work / "partly" / "level.txt", "saved level")
        self.put(self.work / "partly" / "other.txt", "only here")
        self.put(self.work / "named-task" / "result.txt", "only here too")
        self.put(self.repo / "needed-picture.png", "picture")
        self.put(self.repo / "draft.txt", "draft")
        self.put(self.repo / "out" / "build.bin", "build")
        self.put(self.repo / ".gamefactory" / "notes.md", "private")
        self.put(self.repo / "tools" / "__pycache__" / "x.pyc", "cache")
        (self.repo / "level.txt").write_text("changed", encoding="utf-8")
        _, items = self.survey()
        self.assertEqual({name: item["verdict"] for name, item in items.items()}, {
            "copy": "clear", "tools": "ask", "fresh-copy": "ask", "partly": "ask", "draft.txt": "ask", "out": "ask",
            "named-task": "keep", "needed-picture.png": "keep"})

    def test_deletes_only_what_was_listed_and_is_unchanged(self):
        self.put(self.work / "copy" / "level.txt", "saved level")
        self.put(self.work / "grown" / "a.txt", "one")
        self.put(self.repo / "draft.txt", "draft")
        plan, items = self.survey()
        self.put(self.work / "grown" / "b.txt", "two")
        self.assertEqual(self.remove(plan, items["copy"]["id"], items["grown"]["id"], items["draft.txt"]["id"], "zz"), 2)
        self.assertFalse((self.work / "copy").exists())
        self.assertFalse((self.repo / "draft.txt").exists())
        self.assertTrue((self.work / "grown" / "b.txt").exists())
        self.assertTrue((self.repo / "level.txt").exists())

    def test_never_follows_links_or_leaves_the_folders(self):
        outside = self.put(self.home / "elsewhere" / "original.txt", "original")
        (self.work / "link").symlink_to(outside.parent)
        plan, items = self.survey()
        self.assertEqual(items["link"]["verdict"], "ask")
        self.assertEqual(self.remove(plan, items["link"]["id"]), 0)
        self.assertTrue(outside.exists())
        items["link"].update(path=str(outside), look=cleanup.look(outside))
        self.assertEqual(self.remove(plan, items["link"]["id"]), 1)
        self.assertTrue(outside.exists())

    def test_keeps_what_a_program_uses(self):
        self.put(self.work / "server" / "page.html", "page")
        with subprocess.Popen([sys.executable, "-c", "print('up', flush=True); input()"], cwd=self.work / "server",
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as program:
            program.stdout.readline()
            plan, items = self.survey()
            self.assertEqual(items["server"]["verdict"], "keep")
            self.assertEqual(self.remove(plan, items["server"]["id"]), 1)
            program.communicate("\n")
        self.assertTrue((self.work / "server" / "page.html").exists())

    def test_unsaved_working_copy_survives(self):
        self.git("worktree", "add", "-q", "--detach", str(self.home / "clean"))
        self.git("worktree", "add", "-q", "--detach", str(self.home / "dirty"))
        self.put(self.home / "dirty" / "new.txt", "unsaved")
        plan, items = self.survey()
        self.assertEqual((items["clean"]["verdict"], items["dirty"]["verdict"]), ("ask", "ask"))
        self.assertEqual(self.remove(plan, items["clean"]["id"], items["dirty"]["id"]), 1)
        self.assertFalse((self.home / "clean").exists())
        self.assertTrue((self.home / "dirty" / "new.txt").exists())


if __name__ == "__main__":
    unittest.main()

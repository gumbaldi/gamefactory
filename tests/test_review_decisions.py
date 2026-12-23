"""Run the documented shell block that finds the decisions file and hides it from Git."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

PAGE = Path(__file__).resolve().parents[1] / "skills/game-critic/references/decisions.md"
NAME = ".gamefactory/review-decisions.md"


@unittest.skipUnless(shutil.which("git") and shutil.which("sh"), "needs git and sh")
class ReviewDecisions(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name).resolve()
        self.game = self.top / "my game"
        self.game.mkdir()
        self.git("init", "-q")
        (self.game / "part").mkdir()
        self.commit("part/game.txt", "x")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                               "-c", "commit.gpgsign=false", "-c", "protocol.file.allow=always", *args],
                              cwd=cwd or self.game, check=True, text=True, capture_output=True).stdout

    def commit(self, name, text):
        path = self.game / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.git("add", "-f", name)
        self.git("commit", "-qm", "test")

    def block(self, cwd):
        script, = re.findall(r"```sh\n(.*?)```", PAGE.read_text(encoding="utf-8"), flags=re.S)
        result = subprocess.run(["sh", "-c", script], cwd=cwd, check=True, text=True, capture_output=True)
        return result.stdout.strip()

    def assert_ready(self, cwd, file):
        self.assertEqual(self.block(cwd), f"READY {file}")
        file.parent.mkdir(exist_ok=True)
        file.write_text("x", encoding="utf-8")

    def test_main_checkout_and_second_run(self):
        self.assert_ready(self.game, self.game / NAME)
        self.assertEqual(self.git("status", "--porcelain"), "")
        exclude = (self.game / ".git/info/exclude").read_bytes()
        self.assert_ready(self.game, self.game / NAME)
        self.assertEqual((self.game / ".git/info/exclude").read_bytes(), exclude)

    def test_worktree_and_game_in_a_subfolder_use_the_main_checkout(self):
        other = self.top / "other"
        self.git("worktree", "add", "-q", str(other))
        self.assert_ready(other / "part", self.game / "part" / NAME)
        self.assertEqual(self.git("status", "--porcelain") + self.git("status", "--porcelain", cwd=other), "")

    def test_submodule_uses_its_own_checkout(self):
        outer = self.top / "outer"
        outer.mkdir()
        self.git("init", "-q", cwd=outer)
        self.git("submodule", "add", "-q", str(self.game), "game", cwd=outer)
        self.assert_ready(outer / "game", outer / "game" / NAME)
        self.assertEqual(self.git("status", "--porcelain", cwd=outer / "game"), "")

    def test_tracked_file_is_reported(self):
        self.commit(NAME, "x")
        before = (self.game / ".git/info/exclude").read_bytes()
        self.assertEqual(self.block(self.game), f"TRACKED {self.game / NAME}")
        self.assertEqual((self.game / ".git/info/exclude").read_bytes(), before)

    def test_rule_of_the_game_that_shows_the_file(self):
        self.commit(".gitignore", f"!{NAME}\n")
        self.assertEqual(self.block(self.game), f"NOT-IGNORED {self.game / NAME}")

    def test_game_without_git(self):
        plain = self.top / "plain"
        plain.mkdir()
        self.assertEqual(self.block(plain), "NO-GIT")


if __name__ == "__main__":
    unittest.main()

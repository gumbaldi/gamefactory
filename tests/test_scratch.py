"""Exercise the temporary job runner with real subprocesses and isolated settings."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest


RUNNER = Path(__file__).resolve().parents[1] / "skills/game-factory/scripts/scratch.py"
CHILD = """
import os, sys, tempfile
from pathlib import Path
root = Path(os.environ["GAMEFACTORY_SCRATCH"])
assert root == Path(tempfile.gettempdir())
assert all(Path(os.environ[k]) == root for k in ("TMP", "TEMP", "TMPDIR"))
with tempfile.NamedTemporaryFile(delete=False) as out:
    out.write(b"disposable")
(root / "nested").mkdir()
(root / "nested" / "report").write_text("temporary")
print(root)
sys.exit(int(sys.argv[1]))
"""


class ScratchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.storage = self.home / "storage with spaces"
        self.game = self.storage / "work" / "example"
        self.game.mkdir(parents=True)
        self.config = self.home / "tools.json"
        self.config.write_text(json.dumps({"storage": str(self.storage)}))
        self.env = dict(os.environ, GAMEFACTORY_SETUP_CONFIG=str(self.config), TMPDIR=str(self.home))

    def job(self, *options, game="example", result=0):
        return subprocess.run([sys.executable, "-B", str(RUNNER), *options, game, "check",
                               "--", sys.executable, "-B", "-c", CHILD, str(result)],
                              env=self.env, cwd=self.home, text=True, capture_output=True)

    def test_scoped_cleanup_and_command_status(self):
        old = self.game / "gf-example-check-unrelated"
        old.mkdir()
        (old / "keep").write_text("protected")
        for result in (0, 7):
            run = self.job(result=result)
            self.assertEqual(run.returncode, result, run.stderr)
            output = Path(run.stdout.strip())
            self.assertEqual(output.parent, self.game)
            self.assertFalse(output.exists())
            self.assertEqual(list(self.game.iterdir()), [old])
            self.assertEqual((old / "keep").read_text(), "protected")

    def test_project_override_and_explicit_local_fallback(self):
        self.config.unlink()
        self.assertNotEqual(self.job().returncode, 0)
        for options, parent in [(("--storage", str(self.home)), self.home / "work" / "example"),
                                (("--local",), self.home)]:
            run = self.job(*options)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(Path(run.stdout.strip()).parent, parent)
            self.assertFalse(Path(run.stdout.strip()).exists())

    def test_unavailable_or_invalid_storage_never_falls_back_silently(self):
        self.assertNotEqual(self.job(game="../escape").returncode, 0)
        for data in ("{", "[]", json.dumps({"storage": str(self.home / "absent")})):
            self.config.write_text(data)
            run = self.job()
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(run.stdout)
        self.assertFalse((self.home / "absent").exists())

    def test_linked_workspace_is_left_alone(self):
        self.game.rmdir()
        self.game.symlink_to(self.home, target_is_directory=True)
        run = self.job()
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(run.stdout)
        self.assertTrue(self.config.is_file())

    def test_failed_launch_leaves_no_directory(self):
        run = subprocess.run([sys.executable, "-B", str(RUNNER), "example", "check", "--",
                              str(self.home / "no-such-command")], env=self.env, capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(list(self.game.iterdir()))

    @unittest.skipUnless(os.name == "posix", "Requires catchable SIGTERM")
    def test_cancelled_job_removes_only_its_directory(self):
        wait = "import time; print('started', flush=True); time.sleep(5)"
        with subprocess.Popen([sys.executable, "-B", str(RUNNER), "example", "check", "--",
                               sys.executable, "-c", wait], env=self.env, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, text=True) as proc:
            self.assertEqual(proc.stdout.readline().strip(), "started")
            proc.send_signal(signal.SIGTERM)
            self.assertNotEqual(proc.wait(timeout=4), 0)
        self.assertFalse(list(self.game.iterdir()))

    def test_failed_record_replacement_keeps_original_and_no_scratch(self):
        fail = """
import os, runpy, sys
from pathlib import Path
sys.argv = sys.argv[1:]
sys.path.insert(0, str(Path(sys.argv[0]).parent))
def reject(*args):
    raise OSError("replacement rejected")
os.replace = reject
runpy.run_path(sys.argv[0], run_name="__main__")
"""
        for tool, init, update, relative in (
            ("work.py", ["start", "test", "plan"], ["pass", "test", "scope", "lead", "goal"],
             ".gamefactory/work/test.json"),
            ("project_queue.py", ["init", "map"], ["register", "travel"],
             "docs/work-queue/active.json"),
        ):
            with self.subTest(tool=tool):
                script = str(RUNNER.with_name(tool))
                subprocess.run([sys.executable, "-B", script, *init], cwd=self.home, check=True,
                               capture_output=True)
                path = self.home / relative
                before = path.read_bytes()
                run = subprocess.run([sys.executable, "-B", "-c", fail, script, *update],
                                     cwd=self.home, capture_output=True, text=True)
                self.assertIn("replacement rejected", run.stderr)
                self.assertEqual(path.read_bytes(), before)
                self.assertEqual(list(path.parent.iterdir()), [path])

    def test_retained_work_has_a_label_and_separate_disposable_files(self):
        for result in (0, 7):
            run = self.job("--keep", "--until", "review is complete", result=result)
            self.assertEqual(run.returncode, result, run.stderr)
            work, temp = map(Path, run.stdout.splitlines())
            self.assertEqual(work.parent, self.game)
            self.assertEqual(temp.parent, work)
            self.assertFalse(temp.exists())
            record = json.loads((work / ".gamefactory-work.json").read_text())
            self.assertEqual(record["state"], "failed" if result else "finished")
            self.assertEqual(record["until"], "review is complete")
            self.assertNotIn("command", record)

    def test_allocate_retained_work_and_override_without_command(self):
        self.env["GAMEFACTORY_STORAGE"] = str(self.home)
        args = [sys.executable, "-B", str(RUNNER), "--keep", "example", "check"]
        run = subprocess.run(args, env=self.env, text=True, capture_output=True, check=True)
        work = Path(run.stdout.strip())
        self.assertEqual(work.parent, self.home / "work" / "example")
        self.assertTrue(work.is_dir())
        self.assertNotEqual(self.job("--local", "--keep").returncode, 0)

    def test_disposable_caches_and_nested_helpers_use_the_job(self):
        code = """
import os, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from scratch import temporary_directory
work = Path(os.environ["GAMEFACTORY_WORK"])
for key in ("NUMBA_CACHE_DIR", "MPLCONFIGDIR", "PIP_CACHE_DIR", "npm_config_cache"):
    assert work in Path(os.environ[key]).parents
with temporary_directory("nested") as temp:
    assert Path(temp).parent == work
assert not Path(temp).exists()
"""
        subprocess.run([sys.executable, "-B", str(RUNNER), "example", "check", "--", sys.executable,
                        "-c", code, str(RUNNER.parent)], env=self.env, check=True, capture_output=True)
        self.assertFalse(list(self.game.iterdir()))

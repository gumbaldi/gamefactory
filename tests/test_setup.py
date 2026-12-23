"""Check tools/setup.py with a small made-up tool from a local repository, without a network."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/setup.py"

# The made-up tool: its setup step notes that it ran, keeps data and writes a configuration that
# holds an absolute path. FAKE_FAIL stands for a lost connection, a file BROKEN for a bad release.
INSTALL = """
import json, os, sys
from pathlib import Path
data, runtime = Path(sys.argv[1]), Path(sys.argv[2])
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write("install\\n")
config = data / "config.txt"
if not config.exists():
    config.write_text("kept")
if os.environ.get("FAKE_FAIL") or (Path(__file__).parent / "BROKEN").exists():
    sys.exit(7)
(runtime / "config.json").write_text(json.dumps({"bank": str(config)}))
"""
LIBRARY = """
import json, os, sys
from pathlib import Path
KEY = '%s'
library = Path(sys.argv[1]) / "library"
cache = Path(sys.argv[2])
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write("library " + KEY + "\\n")
cache.mkdir(parents=True, exist_ok=True)
(cache / "archive").write_text("big")
library.mkdir(exist_ok=True)
(library / ("sound-" + KEY)).write_text(KEY)
(library / "index.json").write_text(json.dumps({"files": [{"path": "sound-" + KEY}]}))
"""
# Stands for a drive that cannot store permissions, inside the setup process.
NO_CHMOD = """
import os, runpy, sys
def refuse(*args, **kwargs):
    raise PermissionError(1, "Operation not permitted")
os.chmod = os.fchmod = os.utime = refuse
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def size(peak=0.001, **more):
    return dict(about="test data", download_gb=0.001, disk_gb=0.001, peak_gb=peak,
                basis="estimate", **more)


class SetupTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve() / "with space"
        self.upstream = self.root / "up stream"
        self.store = self.root / "big drive"
        for path in (self.upstream / "skill", self.store):
            path.mkdir(parents=True)
        self.git("init", "-q")
        self.commit({"skill/SKILL.md": "guide", "skill/install.py": INSTALL,
                     "skill/library.py": LIBRARY % "one"})
        definition = {
            "purpose": "test", "skill": "skill", "default": "small",
            "env": {"FAKE_CONFIG": "{runtime}/config.json"},
            "steps": [{"run": ["{skill}/install.py", "{data}", "{runtime}"]}],
            "variants": {
                "small": size(),
                "big": size(steps=[{
                    "run": ["{skill}/library.py", "{data}", "{cache}/fetched"],
                    "once": ["{skill}/library.py", "KEY = '(\\w+)'"],
                    "index": "{data}/library/index.json", "discard": "{cache}/fetched"}]),
                "huge": size(peak=10 ** 9)}}
        (self.root / "tools.json").write_text(json.dumps({"tools": {"fake": definition}}))
        self.register()
        self.tool = self.store / "fake"
        self.env = dict(os.environ, GAMEFACTORY_SETUP_CONFIG=str(self.root / "settings.json"),
                        FAKE_LOG=str(self.root / "log"))
        self.env.pop("FAKE_FAIL", None)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.upstream), "-c", "user.name=t",
                               "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                               *args], check=True, capture_output=True, text=True).stdout

    def commit(self, files):
        for name, text in files.items():
            path = self.upstream / name
            if text is None:
                path.unlink()
            else:
                path.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "change")
        self.head = self.git("rev-parse", "HEAD").strip()

    def register(self):
        (self.root / "sources.json").write_text(json.dumps({"sources": [{
            "id": "fake", "repository": self.upstream.as_uri(), "license": "MIT",
            "commit": self.head}]}))

    def setup_tool(self, code, *args, wrapper=(), **env):
        command = [sys.executable, *wrapper, str(SCRIPT), "--definitions", str(self.root / "tools.json"),
                   "--register", str(self.root / "sources.json"), *map(str, args)]
        result = subprocess.run(command, env=dict(self.env, **env), capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def install(self, *args):
        self.setup_tool(0, "path", self.store)
        return self.setup_tool(0, "install", "fake", "--yes", *args)

    def log(self):
        path = self.root / "log"
        return path.read_text().split("\n")[:-1] if path.exists() else []

    def marker(self):
        return json.loads((self.tool / "gamefactory-tool.json").read_text())

    def version(self):
        return self.tool / "versions" / self.marker()["active"]["version"]

    def test_no_place_chosen_installs_nothing(self):
        output = self.setup_tool(1, "install", "fake", "--yes")
        self.assertIn("setup.py path", output)
        self.assertEqual(list(self.store.iterdir()), [])
        self.assertIn("not chosen", self.setup_tool(0, "list"))

    def test_place_for_one_tool_wins(self):
        other = self.root / "other drive"
        self.setup_tool(0, "path", self.store)
        self.setup_tool(0, "path", "--tool", "fake", other)
        self.setup_tool(0, "install", "fake", "--yes")
        self.assertTrue((other / "fake").is_dir())
        self.assertIn("setup.py move", self.setup_tool(1, "path", "--tool", "fake", self.store))

    def test_unsuitable_places_are_refused(self):
        self.assertIn("root of a drive", self.setup_tool(1, "path", Path(self.root.anchor)))
        self.assertIn("Git repository", self.setup_tool(1, "path", self.upstream / "tools"))
        self.assertIn("not connected", self.setup_tool(1, "path", self.root / "gone/place"))

    def test_nothing_happens_without_consent(self):
        self.setup_tool(0, "path", self.store)
        output = self.setup_tool(3, "install", "fake")
        self.assertIn("download", output)
        self.assertIn(str(self.tool), output)
        self.assertEqual(list(self.store.iterdir()), [])

    def test_too_little_space_is_refused(self):
        self.setup_tool(0, "path", self.store)
        self.assertIn("not enough space", self.setup_tool(1, "install", "fake", "--variant", "huge", "--yes"))
        self.assertEqual(list(self.store.iterdir()), [])

    def test_install_where_and_repeat(self):
        self.assertIn("not installed", self.setup_tool(1, "where", "fake"))
        self.install()
        where = self.setup_tool(0, "where", "fake")
        self.assertIn("FAKE_CONFIG=%s" % (self.version() / "runtime" / "config.json"), where)
        self.assertIn(str(self.version() / "code" / "skill"), where)
        self.assertFalse((self.version() / "code" / ".git").exists())
        self.assertIn("Nothing to do", self.setup_tool(0, "install", "fake", "--yes"))
        self.assertIn("Nothing to do", self.setup_tool(0, "install", "fake"))
        self.assertEqual(self.log(), ["install"])

    def test_interrupted_install_can_be_repeated(self):
        self.setup_tool(0, "path", self.store)
        output = self.setup_tool(1, "install", "fake", "--yes", FAKE_FAIL="1")
        self.assertIn("not installed yet", output)
        self.assertIsNone(self.marker()["active"])
        self.setup_tool(1, "where", "fake")
        self.assertIn("unfinished", self.setup_tool(0, "list"))
        self.setup_tool(0, "install", "fake", "--yes")
        self.setup_tool(0, "where", "fake")

    def test_failed_update_keeps_the_old_version(self):
        self.install()
        old, version = self.head, self.version()
        self.commit({"skill/BROKEN": "x"})
        self.register()
        self.assertIn("setup.py update fake", self.setup_tool(0, "list"))
        self.setup_tool(3, "update", "fake")
        self.assertIn("stays in use", self.setup_tool(1, "update", "fake", "--yes"))
        self.assertEqual(self.marker()["active"]["commit"], old)
        self.assertEqual((version / "data" / "config.txt").read_text(), "kept")
        self.assertIn(str(version), self.setup_tool(0, "where", "fake"))

    def test_update_keeps_unchanged_data(self):
        self.install("--variant", "big")
        sound = self.version() / "data" / "library" / "sound-one"
        inode = sound.stat().st_ino
        self.assertFalse((self.tool / "cache" / "fetched").exists())
        self.commit({"skill/SKILL.md": "new guide"})
        self.register()
        self.setup_tool(0, "update", "fake", "--yes")
        self.assertEqual(self.log(), ["install", "library one", "install"])
        self.assertEqual((self.version() / "data" / "library" / "sound-one").stat().st_ino, inode)
        self.assertEqual(len(list((self.tool / "versions").iterdir())), 1)
        config = json.loads((self.version() / "runtime" / "config.json").read_text())
        self.assertTrue(Path(config["bank"]).is_file())
        self.commit({"skill/library.py": LIBRARY % "two"})
        self.register()
        self.setup_tool(0, "update", "fake", "--yes")
        self.assertIn("library two", self.log())
        self.assertIn("up to date", self.setup_tool(0, "update", "fake", "--yes"))

    def test_remove_needs_consent_and_keeps_foreign_files(self):
        self.install()
        (self.tool / "my notes.txt").write_text("mine")
        self.assertIn(str(self.tool), self.setup_tool(3, "remove", "fake"))
        self.assertTrue(self.version().exists())
        self.assertIn("my notes.txt", self.setup_tool(0, "remove", "fake", "--yes"))
        self.assertEqual([p.name for p in self.tool.iterdir()], ["my notes.txt"])

    def test_foreign_folder_is_left_alone(self):
        self.tool.mkdir()
        (self.tool / "photo").write_text("mine")
        self.setup_tool(0, "path", self.store)
        for command in ("install", "remove"):
            self.assertIn("not made by this setup", self.setup_tool(1, command, "fake", "--yes"))
        self.assertIn("not made by this setup",
                      self.setup_tool(1, "move", "fake", self.root / "other", "--yes"))
        self.assertEqual((self.tool / "photo").read_text(), "mine")

    @unittest.skipIf(os.name == "nt", "needs symbolic links")
    def test_links_are_never_followed(self):
        self.install()
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "photo").write_text("mine")
        os.symlink(outside, self.version() / "data" / "link")
        real = self.store / "real"
        self.tool.rename(real)
        self.tool.symlink_to(real)
        self.assertIn("link", self.setup_tool(1, "remove", "fake", "--yes"))
        self.tool.unlink()
        real.rename(self.tool)
        self.setup_tool(0, "remove", "fake", "--yes")
        self.assertEqual((outside / "photo").read_text(), "mine")
        self.install()
        versions = self.tool / "versions"
        versions.rename(self.root / "kept")
        versions.symlink_to(outside)
        self.assertIn("is a link", self.setup_tool(1, "remove", "fake", "--yes"))
        self.assertEqual((outside / "photo").read_text(), "mine")

    def check_moved(self, target):
        self.setup_tool(0, "where", "fake")
        self.assertFalse(self.tool.exists())
        self.tool = target / "fake"
        config = json.loads((self.version() / "runtime" / "config.json").read_text())
        self.assertEqual(Path(config["bank"]), self.version() / "data" / "config.txt")
        self.assertIn(str(self.version() / "runtime"), self.setup_tool(0, "where", "fake"))
        self.assertEqual(self.log(), ["install", "library one"], "moving downloads nothing")

    def test_move(self):
        self.install("--variant", "big")
        target = self.root / "new drive"
        self.setup_tool(3, "move", "fake", target)
        self.setup_tool(0, "move", "fake", target, "--yes")
        self.check_moved(target)

    def test_interrupted_move_can_be_repeated(self):
        self.install("--variant", "big")
        target = self.root / "new drive"
        (target / "fake" / "versions").mkdir(parents=True)
        half = dict(self.marker(), moving_from=str(self.tool))
        (target / "fake" / "gamefactory-tool.json").write_text(json.dumps(half))
        self.setup_tool(0, "move", "fake", target, "--yes")
        self.check_moved(target)

    @unittest.skipUnless(os.path.isdir("/dev/shm") and os.stat("/dev/shm").st_dev
                         != os.stat(tempfile.gettempdir()).st_dev, "needs a second drive")
    def test_move_to_another_drive(self):
        self.install("--variant", "big")
        folder = tempfile.TemporaryDirectory(dir="/dev/shm")
        self.addCleanup(folder.cleanup)
        target = Path(folder.name).resolve()
        self.setup_tool(0, "move", "fake", target, "--yes")
        self.check_moved(target)

    def test_drive_without_permissions(self):
        wrapper = ["-c", NO_CHMOD]
        output = self.setup_tool(0, "path", self.store, wrapper=wrapper)
        self.assertIn("no Linux permissions", output)
        self.setup_tool(0, "install", "fake", "--variant", "big", "--yes", wrapper=wrapper)
        shim = self.version() / "runtime" / "shim"
        self.assertTrue((shim / "sitecustomize.py").is_file())
        self.assertIn(str(shim), self.setup_tool(0, "where", "fake"))
        self.commit({"skill/SKILL.md": "new guide"})
        self.register()
        self.setup_tool(0, "update", "fake", "--yes", wrapper=wrapper)

    @unittest.skipUnless(os.path.exists("/proc/self/status"), "needs a second drive")
    def test_shim_ignores_the_failure_only_on_its_own_drive(self):
        self.setup_tool(0, "path", self.store, wrapper=["-c", NO_CHMOD])
        self.setup_tool(0, "install", "fake", "--yes", wrapper=["-c", NO_CHMOD])
        shim = self.version() / "runtime" / "shim" / "sitecustomize.py"
        probe = ("import os, runpy, sys\n"
                 "def refuse(*a, **k): raise PermissionError(1, 'no')\n"
                 "os.chmod = os.fchmod = os.utime = refuse\n"
                 "runpy.run_path(sys.argv[1])\n"
                 "os.chmod(sys.argv[1], 0o644)\n"
                 "with open(sys.argv[1]) as f: os.fchmod(f.fileno(), 0o644)\n"
                 "os.utime(sys.argv[1], ns=(0, 0))\n"
                 "print('tolerated')\n"
                 "os.chmod('/proc/self/status', 0o644)\n")
        result = subprocess.run([sys.executable, "-c", probe, str(shim)], capture_output=True, text=True)
        self.assertIn("tolerated", result.stdout)
        self.assertIn("PermissionError", result.stderr)

    @unittest.skipIf(os.name == "nt", "needs symbolic links")
    def test_links_in_the_source_are_refused(self):
        os.symlink("/etc/hostname", self.upstream / "skill" / "link")
        self.commit({})
        self.register()
        self.setup_tool(0, "path", self.store)
        self.assertIn("link or special file", self.setup_tool(1, "install", "fake", "--yes"))

    def add_build_tool(self, checksum):
        """A tool like a compiled generator: a submodule, a model file, a build and a copy."""
        part = self.root / "part"
        part.mkdir()
        (part / "lib.txt").write_text("library")
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "part"]):
            subprocess.run(["git", "-C", str(part), "-c", "user.name=t", "-c",
                            "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args],
                           check=True, capture_output=True)
        self.git("-c", "protocol.file.allow=always", "submodule", "add", "-q", part.as_uri(), "vendor/part")
        self.commit({})
        model = self.root / "weights" / "resolve" / "rev1"
        model.mkdir(parents=True)
        (model / "model.bin").write_bytes(b"weights")
        compile_it = ("import sys, shutil; from pathlib import Path; "
                      "shutil.copy(sys.argv[1], Path(sys.argv[2]) / 'program')")
        data = json.loads((self.root / "tools.json").read_text())
        data["tools"]["fake"].update(
            needs=["git"],
            weights=[{"source": "model", "file": "model.bin", "to": "models",
                      "sha256": checksum}],
            steps=[{"exec": [sys.executable, "-c", compile_it, "{code}/vendor/part/lib.txt", "{temp}"]},
                   {"copy": {"from": "{temp}", "files": ["program"], "to": "{runtime}/bin"}}])
        (self.root / "tools.json").write_text(json.dumps(data))
        sources = json.loads((self.root / "sources.json").read_text())
        sources["sources"][0]["commit"] = self.head
        sources["sources"].append({"id": "model", "repository": (self.root / "weights").as_uri(),
                                   "commit": "rev1", "license": "MIT"})
        (self.root / "sources.json").write_text(json.dumps(sources))

    def test_submodule_model_file_and_build(self):
        self.add_build_tool(hashlib.sha256(b"weights").hexdigest())
        self.install()
        self.assertEqual((self.version() / "runtime" / "bin" / "program").read_text(), "library")
        self.assertEqual((self.version() / "data" / "models" / "model.bin").read_bytes(), b"weights")

    def test_unused_submodules_are_not_fetched(self):
        self.add_build_tool(hashlib.sha256(b"weights").hexdigest())
        self.change(lambda tool: (tool.update(submodules=False), tool.update(steps=[])))
        self.install()
        self.assertEqual(list((self.version() / "code" / "vendor").rglob("*.txt")), [])

    def test_wrong_checksum_is_refused(self):
        self.add_build_tool("0" * 64)
        self.setup_tool(0, "path", self.store)
        self.assertIn("checksum", self.setup_tool(1, "install", "fake", "--yes"))
        self.assertEqual(list(self.tool.rglob("model.bin*")), [])

    def test_missing_compiler_is_named(self):
        data = json.loads((self.root / "tools.json").read_text())
        data["tools"]["fake"]["needs"] = ["no-such-compiler"]
        (self.root / "tools.json").write_text(json.dumps(data))
        self.setup_tool(0, "path", self.store)
        self.assertIn("no-such-compiler", self.setup_tool(1, "install", "fake", "--yes"))

    def test_python_outside_the_range_is_refused(self):
        data = json.loads((self.root / "tools.json").read_text())
        data["tools"]["fake"]["python_below"] = [3, 0]
        (self.root / "tools.json").write_text(json.dumps(data))
        self.setup_tool(0, "path", self.store)
        self.assertIn("older than 3.0", self.setup_tool(1, "install", "fake", "--yes"))

    def test_where_after_remove_left_a_foreign_file(self):
        self.setup_tool(0, "path", self.store)
        self.install()
        (self.tool / "mine.txt").write_text("keep")
        self.setup_tool(0, "remove", "fake", "--yes")
        out = self.setup_tool(1, "where", "fake")
        self.assertIn("not installed", out)
        self.assertEqual((self.tool / "mine.txt").read_text(), "keep")

    def test_step_for_another_platform_is_skipped(self):
        data = json.loads((self.root / "tools.json").read_text())
        data["tools"]["fake"]["steps"] = data["tools"]["fake"].get("steps", []) + [
            {"platform": "no-such-system", "exec": ["no-such-program"]}]
        (self.root / "tools.json").write_text(json.dumps(data))
        self.setup_tool(0, "path", self.store)
        self.install()

    def change(self, edit):
        data = json.loads((self.root / "tools.json").read_text())
        edit(data["tools"]["fake"])
        (self.root / "tools.json").write_text(json.dumps(data))

    def test_changed_build_step_is_an_update_that_keeps_the_old_until_done(self):
        self.setup_tool(0, "path", self.store)
        self.install()
        first = self.version()
        self.change(lambda tool: tool["variants"]["small"].update(disk_gb=1, about="other words"))
        self.assertIn("Nothing to do", self.setup_tool(0, "update", "fake", "--yes"))
        self.change(lambda tool: tool["steps"].append({"run": ["-c", "pass"]}))
        self.assertIn("setup.py update fake", self.setup_tool(0, "list"))
        self.setup_tool(0, "update", "fake", "--yes")
        self.assertNotEqual(self.version(), first)
        self.assertFalse(first.exists())

    def test_changed_settings_update_without_building_anything(self):
        self.setup_tool(0, "path", self.store)
        self.install()
        first, runs = self.version(), self.log()
        self.change(lambda tool: tool["env"].update(EXTRA="{runtime}"))
        self.assertIn("setup.py update fake", self.setup_tool(0, "list"))
        self.assertIn("nothing is downloaded or built", self.setup_tool(3, "update", "fake"))
        self.setup_tool(0, "update", "fake", "--yes")
        self.assertEqual((self.version(), self.log()), (first, runs))
        self.assertIn("EXTRA=" + str(first / "runtime"), self.setup_tool(0, "where", "fake"))
        self.assertIn("Nothing to do", self.setup_tool(0, "update", "fake", "--yes"))

    def test_list_uses_the_size_recorded_at_install(self):
        self.setup_tool(0, "path", self.store)
        self.install()
        (self.tool / "cache" / "later").write_bytes(b"x" * 5_000_000)
        self.assertNotIn("0.005", self.setup_tool(0, "list"))
        self.assertIn("0.005", self.setup_tool(0, "list", "--measure"))
        self.assertIn("0.005", self.setup_tool(0, "list"), "a new count is kept")
        record = self.marker()
        del record["active"]["size_gb"]
        (self.tool / "gamefactory-tool.json").write_text(json.dumps(record))
        self.assertIn("size not counted", self.setup_tool(0, "list"), "listing never counts files by itself")

    def test_a_larger_variant_reuses_the_data(self):
        self.setup_tool(0, "path", self.store)
        self.install()
        before = (self.version() / "data" / "config.txt").stat().st_ino
        self.install("--variant", "big")
        self.assertEqual((self.version() / "data" / "config.txt").stat().st_ino, before)

    def add_pieces(self):
        piece = ("import sys; from pathlib import Path; "
                 "[(Path(sys.argv[1]) / ('piece-' + n)).touch(exist_ok=True) for n in sys.argv[2].split(',')]")
        self.change(lambda tool: tool.update(add={
            "about": "pieces one, two and three", "variants": ["small"], "gb": {"each": 0.001},
            "env": {"PIECES": "{add}"}, "steps": [{"run": ["-c", piece, "{data}", "{add}"]}]}))

    def test_single_pieces_are_added_to_what_is_there(self):
        self.add_pieces()
        self.setup_tool(0, "path", self.store)
        self.assertIn("pieces one", self.setup_tool(0, "list"))
        self.install()
        self.install("--add", "one")
        first = (self.version() / "data" / "piece-one").stat().st_ino
        self.install("--add", "two")
        self.assertEqual((self.version() / "data" / "piece-one").stat().st_ino, first)
        self.assertIn("PIECES=one,two", self.setup_tool(0, "where", "fake"))
        self.assertIn("Nothing to do", self.setup_tool(0, "install", "fake", "--add", "one", "--yes"))
        self.assertIn("Nothing to do", self.setup_tool(0, "update", "fake", "--yes"))

    def test_pieces_are_refused_where_they_make_no_sense(self):
        self.setup_tool(0, "path", self.store)
        self.assertIn("single parts", self.setup_tool(1, "install", "fake", "--add", "one", "--yes"))
        self.add_pieces()
        self.assertIn("single parts",
                      self.setup_tool(1, "install", "fake", "--variant", "big", "--add", "one", "--yes"))
        self.assertIn("not a name", self.setup_tool(1, "install", "fake", "--add", "../x", "--yes"))
        self.assertFalse(self.tool.exists())

    def test_the_wait_is_announced_without_a_duration(self):
        self.setup_tool(0, "path", self.store)
        out = self.setup_tool(3, "install", "fake")
        self.assertIn("several minutes", out)
        self.assertIn("in the background", out)

    def test_unsupported_platform_is_refused_before_anything(self):
        data = json.loads((self.root / "tools.json").read_text())
        data["tools"]["fake"]["platforms"] = ["no-such-system"]
        (self.root / "tools.json").write_text(json.dumps(data))
        self.setup_tool(0, "path", self.store)
        self.assertIn("only set up for no-such-system", self.setup_tool(1, "install", "fake", "--yes"))
        self.assertFalse(self.tool.exists())

    def test_a_run_at_the_same_time_keeps_its_entry(self):
        self.setup_tool(0, "path", self.store)
        # Another run records its tool right after this one has read the settings.
        other = ("import json, sys\n"
                 "exec(compile(open(sys.argv[1]).read(), sys.argv[1], 'exec'), "
                 "g := {'__name__': 'setup', '__file__': sys.argv[1]})\n"
                 "real = g['load_config']\n"
                 "def once():\n"
                 "    g['load_config'] = real\n"
                 "    config = real()\n"
                 "    g['write_json'](g['config_file'](), dict(config, installed=dict(config['installed'], other='x')))\n"
                 "    return config\n"
                 "g['load_config'] = once\n"
                 "sys.exit(g['main'](sys.argv[2:]))\n")
        subprocess.run([sys.executable, "-c", other, str(SCRIPT),
                        "--definitions", str(self.root / "tools.json"),
                        "--register", str(self.root / "sources.json"), "install", "fake", "--yes"],
                       env=self.env, check=True, capture_output=True)
        stored = json.loads((self.root / "settings.json").read_text())
        self.assertEqual(sorted(stored["installed"]), ["fake", "other"])

    def test_incomplete_import_is_not_ready(self):
        self.commit({"skill/library.py": LIBRARY.replace('[{"path": "sound-" + KEY}]', "[]") % "one"})
        self.register()
        self.setup_tool(0, "path", self.store)
        self.assertIn("incomplete", self.setup_tool(1, "install", "fake", "--variant", "big", "--yes"))
        self.assertTrue((self.tool / "cache" / "fetched" / "archive").exists())


class DefinitionTests(unittest.TestCase):
    def test_every_tool_is_registered_and_complete(self):
        data = json.loads((ROOT / "tools/tools.json").read_text(encoding="utf-8"))
        sources = {s["id"]: s for s in
                   json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))["sources"]}
        for name, tool in data["tools"].items():
            with self.subTest(name):
                self.assertEqual(sources[name]["status"], "setup")
                self.assertNotIn("commit", tool, "the register holds the version")
                self.assertIn(tool["default"], tool["variants"])
                self.assertEqual(tool["variants"][tool["default"]]["disk_gb"],
                                 min(v["disk_gb"] for v in tool["variants"].values()),
                                 "the default is the smallest set")
                for variant in tool["variants"].values():
                    for field in ("about", "download_gb", "disk_gb", "peak_gb", "basis"):
                        self.assertIn(field, variant)
                    self.assertGreaterEqual(variant["peak_gb"], variant["disk_gb"])
                for requirements in tool.get("pip", []):
                    if requirements.startswith("{locks}"):
                        text = (ROOT / "tools/locks" / requirements.split("/")[1]).read_text()
                        self.assertIn("--hash=sha256:", text)
                for item in tool.get("weights", []):
                    self.assertEqual(sources[item["source"]]["status"], "setup")
                    self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
                for step in tool.get("steps", []):
                    if step.get("copy", {}).get("from") == "{runners}":
                        for file in step["copy"]["files"]:
                            self.assertTrue((ROOT / "tools/runners" / file).is_file())
                for program in tool.get("programs", {}).values():
                    for platform, lock in program.get("conda", {}).items():
                        self.assertRegex(data["micromamba"][platform]["sha256"], r"^[0-9a-f]{64}$")
                        lines = (ROOT / "tools/locks" / lock).read_text().split("@EXPLICIT\n")[1].split()
                        for line in lines:
                            self.assertRegex(line, r"^https://\S+#sha256:[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()

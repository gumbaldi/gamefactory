"""Check tools/setup.py with a small made-up tool from a local repository, without a network."""
import hashlib
import http.server
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/setup.py"
sys.path.insert(0, str(ROOT / "tools"))
import setup  # noqa: E402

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


# Stands for a step that is cut off: runs the setup with one of its functions replaced.
PATCHED = """
import sys; sys.path.insert(0, sys.argv.pop(1)); import setup
def cut(*args, **kwargs):
    raise OSError("cut")
exec(sys.argv.pop(1))
sys.exit(setup.main(sys.argv[2:]))
"""
# Stands for the Python the tool runs on, so that no real pip runs: it notes where pip was started,
# what lay in that folder and the arguments. Everything else goes to the real Python.
FAKE_PYTHON = """#!/bin/sh
if [ "$1" = -c ]; then echo %s; exit 0; fi
if [ "$1 $2" = "-m pip" ]; then { pwd; echo "files: $(ls -A)"; printf '%%s\\n' "$@"; } > '%s'; exit 0; fi
exec '%s' "$@"
"""
# Stands for a nearly full drive: FREE bytes are left.
FULL = """
import os, runpy, shutil, sys
real = shutil.disk_usage
shutil.disk_usage = lambda path: real(path)._replace(free=int(os.environ["FREE"]))
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def patched(code):
    return ["-c", PATCHED, str(ROOT / "tools"), code]


def other_python():
    """A Python of another minor version than this one, or None."""
    for name in ("python3.12", "python3.13", "python3.11", "python3.10"):
        path = shutil.which(name)
        if path and name != "python%d.%d" % sys.version_info[:2] \
                and not subprocess.run([path, "-c", ""], capture_output=True).returncode:
            return path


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

    def test_no_module_from_the_storage_place_is_loaded(self):
        planted = self.root / "planted ran"
        plant = "import os, sys; open(os.path.join(sys.argv[1], 'json.py'), 'w').write(%r)" % (
            "open(%r, 'w')" % str(planted))
        self.change(lambda tool: tool["steps"].extend([{"run": ["-c", plant, "{cache}/tmp"]},
                                                       {"run": ["-c", "import json"]}]))
        self.setup_tool(0, "path", self.store)
        self.install()
        self.assertFalse(planted.exists())

    def test_where_of_a_collection_of_skills(self):
        """A source with many skills and no setup of its own: no packages, variables or check."""
        def collection(tool):
            del tool["env"], tool["steps"]
            tool.update(skill="skills", read="GROUP/NAME/SKILL.md")

        self.change(collection)
        (self.upstream / "skills/genres/puzzle").mkdir(parents=True)
        self.commit({"skills/genres/puzzle/SKILL.md": "guide"})
        self.register()
        self.install()
        where = self.setup_tool(0, "where", "fake")
        folder = self.version() / "code" / "skills"
        self.assertIn("skills: %s (read GROUP/NAME/SKILL.md there)" % folder, where)
        self.assertTrue((folder / "genres/puzzle/SKILL.md").is_file())
        if setup.keeps_permissions(self.store):  # else the setup sets a variable of its own
            self.assertNotIn("environment variables", where)

    def test_get_fetches_small_guides_only(self):
        def text_only(tool):
            del tool["env"], tool["steps"]
            tool["small"] = True

        data = dict(XDG_DATA_HOME=str(self.root / "data"))
        self.assertIn("never install unasked", self.setup_tool(1, "get", "fake", **data))
        self.assertFalse((self.root / "data").exists())
        self.change(text_only)
        self.assertIn("skill: ", self.setup_tool(0, "get", "fake", **data))
        self.assertTrue((self.root / "data/gamefactory/fake/gamefactory-tool.json").is_file())
        self.assertNotIn("Ready", self.setup_tool(0, "get", "fake", **data))

    def test_only_plain_text_guides_are_marked_small(self):
        tools = json.loads((SCRIPT.parent / "tools.json").read_text(encoding="utf-8"))["tools"]
        small = {name: tool for name, tool in tools.items() if tool.get("small")}
        self.assertEqual(set(small), {"humanizer", "awesome-gamedev-agent-skills"})
        for tool in small.values():
            self.assertFalse({"pip", "steps", "programs", "weights", "needs"} & set(tool))
            self.assertLess(tool["variants"][tool["default"]]["disk_gb"], .05)

    def test_without_packages_another_python_will_do(self):
        def plain(tool):
            del tool["env"], tool["steps"]

        self.change(plain)
        self.install()
        marker = self.store / "fake" / setup.MARKER
        data = json.loads(marker.read_text())
        data["active"]["python_version"] = "3.1"  # a Python that is gone
        marker.write_text(json.dumps(data))
        self.assertNotIn("was not found", self.setup_tool(0, "where", "fake"))
        self.assertIn("Nothing to do", self.install())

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
        self.assertIn("move your files away", self.setup_tool(1, "install", "fake", "--yes"))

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


    def second_drive(self):
        if not (os.path.isdir("/dev/shm")
                and os.stat("/dev/shm").st_dev != os.stat(tempfile.gettempdir()).st_dev):
            self.skipTest("needs a second drive")
        folder = tempfile.TemporaryDirectory(dir="/dev/shm")
        self.addCleanup(folder.cleanup)
        return Path(folder.name).resolve()

    @unittest.skipIf(os.name == "nt", "needs a shell script")
    def test_a_program_with_a_lock_comes_from_the_lock_even_if_on_path(self):
        micromamba = self.root / "micromamba"
        micromamba.write_text('#!/bin/sh\nwhile [ "$1" != --prefix ]; do shift; done\n'
                              'mkdir -p "$2/bin" "$2/lib" && : > "$2/bin/fluidsynth" && : > "$2/lib/lib.so"\n')
        data = json.loads((self.root / "tools.json").read_text())
        data["micromamba"] = {setup.this_platform(): {
            "url": micromamba.as_uri(), "sha256": hashlib.sha256(micromamba.read_bytes()).hexdigest()}}
        data["tools"]["fake"]["programs"] = {"fluidsynth": {"conda": {setup.this_platform(): "lock.txt"}}}
        data["tools"]["fake"]["steps"].append(
            {"copy": {"from": "{runtime}/conda/lib", "files": ["lib.so"], "to": "{runtime}/lib"}})
        (self.root / "tools.json").write_text(json.dumps(data))
        (self.root / "bin").mkdir()
        (self.root / "bin" / "fluidsynth").write_text("#!/bin/sh\n")
        (self.root / "bin" / "fluidsynth").chmod(0o755)
        self.setup_tool(0, "path", self.store)
        self.setup_tool(0, "install", "fake", "--yes",
                        PATH=str(self.root / "bin") + os.pathsep + os.environ["PATH"])
        self.assertIn(str(self.version() / "runtime" / "conda"), self.marker()["active"]["programs"]["fluidsynth"])

    def test_space_already_used_is_not_needed_again(self):
        self.setup_tool(0, "path", self.store)
        full = dict(wrapper=["-c", FULL], FREE="500000")
        self.assertIn("not enough space", self.setup_tool(1, "install", "fake", "--yes", **full))
        self.setup_tool(1, "install", "fake", "--yes", FAKE_FAIL="1")
        (self.tool / "cache" / "fetched").write_bytes(b"x" * 2_000_000)
        self.setup_tool(0, "install", "fake", "--yes", **full)
        self.commit({"skill/SKILL.md": "new guide"})
        self.register()
        self.setup_tool(0, "update", "fake", "--yes", **full)

    def snapshot(self, folder):
        """Every file, folder and link below a folder, with its content."""
        return {str(path.relative_to(folder)): os.readlink(path) if path.is_symlink()
                else path.read_bytes() if path.is_file() else None
                for path in folder.rglob("*")}

    def assert_every_command_refuses(self, message, **env):
        (self.tool / "photo").write_text("mine")
        before = self.snapshot(self.tool)
        other = self.root / "other"
        for command in (["install", "fake"], ["move", "fake", other], ["remove", "fake"]):
            with self.subTest(command=command[0]):
                self.assertIn(message, self.setup_tool(1, *command, "--yes", **env))
                self.assertEqual(self.snapshot(self.tool), before)
                self.assertFalse(other.exists())

    def test_a_marker_of_another_maker_or_tool_is_refused(self):
        self.install()
        good = self.marker()
        for key, value in (("made_by", "someone else"), ("tool", "another tool")):
            with self.subTest(key):
                (self.tool / setup.MARKER).write_text(json.dumps(dict(good, **{key: value})))
                self.assert_every_command_refuses("not made by this setup")

    def test_the_home_folder_is_left_alone_even_with_a_marker(self):
        self.install()
        self.assert_every_command_refuses("home folder or a repository",
                                          HOME=str(self.tool), USERPROFILE=str(self.tool))

    def test_a_repository_is_left_alone_even_with_a_marker(self):
        self.install()
        (self.tool / ".git").mkdir()
        self.assert_every_command_refuses("home folder or a repository")

    @unittest.skipIf(os.name == "nt", "needs symbolic links")
    def test_a_linked_marker_is_not_proof(self):
        self.install()
        outside = self.root / "marker.json"
        (self.tool / setup.MARKER).rename(outside)
        (self.tool / setup.MARKER).symlink_to(outside)
        before = outside.read_bytes()
        self.assert_every_command_refuses("not made by this setup")
        self.assertEqual(outside.read_bytes(), before)

    @unittest.skipIf(os.name == "nt", "needs symbolic links")
    def test_a_linked_temporary_folder_is_refused(self):
        self.install()
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "photo").write_text("mine")
        (self.tool / "cache" / "tmp").symlink_to(outside)
        output = self.setup_tool(1, "install", "fake", "--variant", "big", "--yes")
        self.assertIn("nothing behind it is touched", output)
        self.assertEqual(self.snapshot(outside), {"photo": b"mine"})

    def test_only_folders_inside_the_tool_folder_are_discarded(self):
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "photo").write_text("mine")
        self.install()
        doomed = [str(outside), "{cache}/../../../outside"]
        if os.name != "nt":
            (self.tool / "cache" / "link").symlink_to(self.root)
            doomed.append("{cache}/link/outside")
        for path in doomed:
            with self.subTest(path):
                self.change(lambda tool: tool["variants"]["big"]["steps"][0].update(discard=path))
                output = self.setup_tool(1, "install", "fake", "--variant", "big", "--yes")
                self.assertIn("only folders inside the tool folder", output)
                self.assertEqual(self.snapshot(outside), {"photo": b"mine"})

    def fetch_prepared(self, member=None, gitlink=None):
        """Run fetch_code on an archive or a file listing that a Git repository cannot easily hold."""
        real_run, real_listing, real_fetch = setup.run, subprocess.run, setup.fetch_code

        def run(command, env=None):
            real_run(command, env)
            if member and "archive" in command:
                with tarfile.open(command[command.index("--output") + 1], "w") as tar:
                    info = tarfile.TarInfo(member)
                    info.size = 4
                    tar.addfile(info, io.BytesIO(b"evil"))

        def listing(command, **options):
            result = real_listing(command, **options)
            if gitlink and "ls-tree" in command:
                result.stdout += "160000 commit %s\t%s\0" % (self.head, gitlink)
            return result

        if gitlink:
            url = (self.root / "part").as_uri()
            self.commit({".gitmodules": '[submodule "p"]\n\tpath = %s\n\turl = %s\n' % (gitlink, url)})
        with mock.patch.object(setup, "run", run), mock.patch.object(setup.subprocess, "run", listing), \
                mock.patch.object(setup, "fetch_code") as submodule:
            with self.assertRaises(setup.Refused) as refused:
                real_fetch(self.upstream.as_uri(), self.head, self.root / "code" / "target")
        submodule.assert_not_called()
        return str(refused.exception)

    def test_archive_members_outside_the_target_are_refused(self):
        for member in ("../escaped", str(self.root / "escaped")):
            with self.subTest(member):
                self.assertIn("unsafe path", self.fetch_prepared(member=member))
                self.assertEqual(list(self.root.rglob("escaped")), [])

    def test_a_submodule_path_that_leads_outside_is_refused(self):
        self.assertIn("unexpected submodule", self.fetch_prepared(gitlink="../escaped"))

    def test_a_submodule_of_another_url_scheme_is_refused(self):
        self.add_build_tool(hashlib.sha256(b"weights").hexdigest())
        # A plain path: Git could fetch it, but it is not the file:// scheme of the repository.
        modules = (self.upstream / ".gitmodules").read_text()
        self.commit({".gitmodules": modules.replace((self.root / "part").as_uri(), str(self.root / "part"))})
        sources = json.loads((self.root / "sources.json").read_text())
        sources["sources"][0]["commit"] = self.head
        (self.root / "sources.json").write_text(json.dumps(sources))
        self.setup_tool(0, "path", self.store)
        self.assertIn("unexpected submodule", self.setup_tool(1, "install", "fake", "--yes"))
        self.assertEqual(list(self.tool.rglob("lib.txt")), [])

    @unittest.skipIf(os.name == "nt", "needs a shell script")
    def test_pip_takes_only_hashed_wheels_and_starts_in_an_empty_folder(self):
        python, log = self.root / "python", self.root / "pip.log"
        python.write_text(FAKE_PYTHON % ("%d.%d" % sys.version_info[:2], log, sys.executable))
        python.chmod(0o755)
        self.change(lambda tool: tool.update(pip=["{skill}/requirements.txt"]))
        self.install("--python", python)
        folder, files, *arguments = log.read_text().splitlines()
        self.assertEqual((Path(folder).name, files), ("empty", "files: "))
        self.assertIn("--require-hashes", arguments)
        self.assertEqual(arguments[arguments.index("--only-binary") + 1], ":all:")

    def assert_move_refused(self, message, target):
        before = self.snapshot(self.tool), target.exists() and self.snapshot(target)
        for consent, code in (([], 1), (["--yes"], 1)):
            self.assertIn(message, self.setup_tool(code, "move", "fake", target, *consent,
                                                   wrapper=["-c", FULL], FREE="0"))
            self.assertEqual((self.snapshot(self.tool), target.exists() and self.snapshot(target)), before)

    def test_move_without_room_on_the_other_drive_is_refused(self):
        target = self.second_drive()
        self.install()
        self.assert_move_refused("not enough space", target)

    def test_move_into_the_tool_folder_is_refused(self):
        self.install()
        for target in (self.tool, self.tool / "inside"):
            with self.subTest(target.name):
                self.assert_move_refused("inside the tool folder", target)

    def test_move_to_an_occupied_target_is_refused(self):
        self.install()
        target = self.root / "new drive"
        shutil.copytree(self.tool, target / "fake")
        (target / "fake" / "photo").write_text("mine")
        self.assert_move_refused("already holds an installation", target)

    def test_move_deletes_only_an_old_folder_of_this_setup(self):
        self.install()
        old = self.root / "not ours"
        (old / "versions").mkdir(parents=True)
        (old / "versions" / "photo").write_text("mine")
        (old / setup.MARKER).write_text(json.dumps({"made_by": "someone else", "tool": "fake"}))
        before = self.snapshot(old)
        # The note of an unfinished move, pointing at a folder of someone else.
        (self.tool / setup.MARKER).write_text(json.dumps(dict(self.marker(), moving_from=str(old))))
        self.assertIn("not made by this setup", self.setup_tool(1, "move", "fake", self.store, "--yes"))
        self.assertEqual(self.snapshot(old), before)

    def check_interrupted_move(self, target, code):
        self.install("--variant", "big")
        self.setup_tool(1, "move", "fake", target, "--yes", wrapper=patched(code))
        self.setup_tool(0, "move", "fake", target, "--yes")
        self.check_moved(target)
        self.assertNotIn("moving_from", self.marker())

    def test_move_cut_off_before_the_settings_can_be_repeated(self):
        self.check_interrupted_move(self.root / "new drive", "setup.settings = cut")

    def test_move_cut_off_while_fitting_paths_can_be_repeated(self):
        self.check_interrupted_move(self.root / "new drive", "setup.relocate = cut")

    def test_copy_cut_off_in_the_middle_can_be_repeated(self):
        self.check_interrupted_move(self.second_drive(), """
real, count = setup.shutil.copyfile, []
def some(*args):
    count.append(1)
    return real(*args) if len(count) < 4 else cut()
setup.shutil.copyfile = some""")

    def test_a_half_copy_is_never_taken_for_the_installation(self):
        target = self.second_drive()
        self.install("--variant", "big")
        self.setup_tool(1, "move", "fake", target, "--yes", wrapper=patched("setup.shutil.copyfile = cut"))
        self.store.rename(self.root / "unplugged")
        self.assertIn("not whole", self.setup_tool(1, "move", "fake", target, "--yes"))
        self.assertNotIn("Found", self.setup_tool(0, "path", "--tool", "fake", target))
        self.setup_tool(1, "where", "fake")
        self.assertNotIn("Nothing to do", self.setup_tool(0, "install", "fake", "--yes"))
        self.assertNotIn("moving_from", (target / "fake" / "gamefactory-tool.json").read_text())

    def test_move_to_another_drive_cut_off_while_fitting_paths_can_be_repeated(self):
        self.check_interrupted_move(self.second_drive(), "setup.relocate = cut")

    def test_move_to_another_drive_cut_off_while_deleting_can_be_repeated(self):
        self.check_interrupted_move(self.second_drive(), "setup.remove_ours = cut")

    def test_a_storage_place_with_a_new_path_is_found_again(self):
        self.install("--variant", "big")
        renamed = self.root / "other letter"
        self.store.rename(renamed)
        hint = "path --tool fake"
        for command in (["install", "fake"], ["remove", "fake"], ["move", "fake", renamed]):
            self.assertIn(hint, self.setup_tool(1, *command, "--yes"))
        self.assertIn(hint, self.setup_tool(1, "where", "fake"))
        self.assertIn("paths", self.setup_tool(0, "path", "--tool", "fake", renamed))
        self.check_moved(renamed)

    def test_a_new_place_replaces_one_that_cannot_be_reached(self):
        self.install()
        self.store.rename(self.root / "unplugged")
        other = self.root / "other drive"
        self.assertIn("nothing is deleted", self.setup_tool(0, "path", "--tool", "fake", other))
        self.setup_tool(0, "install", "fake", "--yes")
        self.assertTrue((other / "fake" / "versions").is_dir())

    @unittest.skipIf(os.name == "nt", "needs symbolic links")
    def test_a_vanished_python_is_replaced(self):
        mine = self.root / "python3"
        mine.symlink_to(sys.executable)
        self.install("--python", mine)
        self.assertIn("python: %s" % mine, self.setup_tool(0, "where", "fake"))
        self.assertEqual(self.marker()["active"]["python_version"], "%d.%d" % sys.version_info[:2])
        mine.unlink()
        self.assertNotIn(str(mine), self.setup_tool(0, "where", "fake"))
        self.setup_tool(0, "install", "fake", "--yes")
        self.setup_tool(0, "install", "fake", "--yes", "--python", sys.executable)
        self.assertIn("python: %s" % sys.executable, self.setup_tool(0, "where", "fake"))
        self.assertEqual(self.log(), ["install"], "the same minor version builds nothing")

    @unittest.skipUnless(other_python(), "needs a second Python version")
    def test_another_python_version_builds_the_packages_again(self):
        package = ("import sys; from pathlib import Path; p = Path(sys.argv[1]) / 'pylib'; "
                   "p.mkdir(exist_ok=True); (p / ('%d.%d' % sys.version_info[:2])).touch()")
        self.change(lambda tool: tool["steps"].append({"run": ["-c", package, "{data}"]}))
        self.setup_tool(0, "path", self.store)
        self.install()
        other = other_python()
        self.assertIn("built again", self.setup_tool(3, "install", "fake", "--python", other))
        self.setup_tool(0, "update", "fake", "--yes", "--python", other)
        version = self.marker()["active"]["python_version"]
        self.assertNotEqual(version, "%d.%d" % sys.version_info[:2])
        self.assertEqual([p.name for p in (self.version() / "data" / "pylib").iterdir()], [version])
        self.assertIn("python: %s" % other, self.setup_tool(0, "where", "fake"))
        self.assertIn("Nothing to do", self.setup_tool(0, "install", "fake", "--yes"))

    def test_a_half_deleted_install_is_not_installed(self):
        self.install("--variant", "big")
        shutil.rmtree(self.version() / "data")
        self.setup_tool(1, "where", "fake")
        self.setup_tool(0, "install", "fake", "--yes")
        self.assertTrue((self.version() / "data" / "library" / "sound-one").is_file())
        shutil.rmtree(self.version() / "runtime")
        self.assertIn("not installed yet", self.setup_tool(1, "install", "fake", "--yes", FAKE_FAIL="1"))
        self.setup_tool(1, "where", "fake")
        self.setup_tool(0, "install", "fake", "--yes")
        self.assertIn("fake: big", self.setup_tool(0, "where", "fake"), "the repeat keeps the variant")

    def test_an_interrupted_remove_is_not_installed(self):
        self.install()
        self.setup_tool(1, "remove", "fake", "--yes", wrapper=patched("setup.shutil.rmtree = cut"))
        self.setup_tool(1, "where", "fake")
        self.assertIn("unfinished", self.setup_tool(0, "list"))

    def test_move_to_a_drive_without_permissions(self):
        self.install()
        target = self.root / "windows drive"
        self.setup_tool(0, "move", "fake", target, "--yes", wrapper=["-c", NO_CHMOD])
        self.tool = target / "fake"
        shim = self.version() / "runtime" / "shim"
        self.assertTrue((shim / "sitecustomize.py").is_file())
        self.assertIn("PYTHONPATH=%s" % shim, self.setup_tool(0, "where", "fake"))

    @unittest.skipIf(os.name == "nt", "needs a file lock")
    def test_measuring_writes_nothing_while_a_setup_works(self):
        import fcntl
        self.install()
        record = self.marker()
        del record["active"]["size_gb"]
        (self.tool / "gamefactory-tool.json").write_text(json.dumps(record))
        with open(self.tool / "setup.lock", "a+") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            self.assertIn("another setup", self.setup_tool(0, "list", "--measure"))
        self.assertEqual(self.marker(), record)

    @unittest.skipIf(os.name == "nt", "needs a shell script")
    def test_no_program_named_in_the_storage_folder_is_run(self):
        self.install()
        ran = self.root / "ran"
        trap = self.tool / "python3"
        trap.write_text('#!/bin/sh\ntouch "%s"\n' % ran)
        trap.chmod(0o755)
        marker = self.marker()
        marker["active"]["python"] = str(trap)  # as an older installation, or a tampered drive
        (self.tool / "gamefactory-tool.json").write_text(json.dumps(marker))
        (self.root / "settings.json").write_text(json.dumps(
            {"storage": str(self.store), "installed": {"fake": str(self.store)}}))
        self.assertNotIn(str(trap), self.setup_tool(0, "where", "fake"))
        self.setup_tool(0, "list")
        self.setup_tool(0, "install", "fake", "--yes")
        self.commit({"skill/SKILL.md": "new guide"})
        self.register()
        self.setup_tool(3, "update", "fake")
        self.setup_tool(0, "update", "fake", "--yes")
        self.assertFalse(ran.exists())

    def test_a_smaller_variant_says_that_the_data_stays(self):
        self.change(lambda tool: tool["variants"]["big"].update(disk_gb=2))
        self.setup_tool(0, "path", self.store)
        self.install("--variant", "big")
        self.assertIn("stays on disk", self.setup_tool(3, "install", "fake", "--variant", "small"))


class DownloadTests(unittest.TestCase):
    def test_a_broken_connection_keeps_the_part(self):
        data, cut = b"x" * 3_000_000, [True]

        class Server(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                start = int((self.headers.get("Range") or "bytes=0-")[6:-1])
                self.send_response(206 if start else 200)
                self.send_header("Content-Length", str(len(data) - start))
                self.end_headers()
                self.wfile.write(data[start:2_000_000] if cut else data[start:])

        server = http.server.HTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = "http://127.0.0.1:%d/model" % server.server_port
        with tempfile.TemporaryDirectory() as folder:
            target, part = Path(folder) / "model", Path(folder) / "model.part"
            with self.assertRaisesRegex(setup.Refused, "connection broke"):
                setup.download(url, hashlib.sha256(data).hexdigest(), target)
            self.assertEqual(part.stat().st_size, 2_000_000)
            cut.clear()
            setup.download(url, hashlib.sha256(data).hexdigest(), target)
            self.assertEqual(target.read_bytes(), data)
            target.unlink()
            with self.assertRaisesRegex(setup.Refused, "checksum"):
                setup.download(url, "0" * 64, target)
            self.assertEqual(list(Path(folder).iterdir()), [])


class RunnerTests(unittest.TestCase):
    def test_moss_refuses_a_missing_output_folder_before_computing(self):
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, "-B", str(ROOT / "tools/runners/moss_sound.py"), "a door",
                                     str(Path(folder) / "none" / "door.wav")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("no such folder", result.stderr)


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

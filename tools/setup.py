"""Install outside tools and guides into a storage place you choose, and update, move or remove them.

The tools are listed in tools.json beside this file, their repository, commit and license in
sources.json. Nothing is installed, moved or removed without --yes, except that 'get' fetches guides
marked as small. Each tool gets one folder:

  <storage>/<tool>/gamefactory-tool.json   proof that this setup made the folder
  <storage>/<tool>/versions/<version>/     code (the outside repository), runtime, data
  <storage>/<tool>/cache/                  downloads and caches

'install NAME' takes the smallest useful set. --variant or --add (single parts) take more, and what
is already there is used again.

Exit code 0: done. 1: refused or failed, the message says why. 3: waiting for --yes.
"""
import argparse
import concurrent.futures
import configparser
import contextlib
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MARKER = "gamefactory-tool.json"
MADE_BY = "gamefactory tools/setup.py"
OURS = ("versions", "cache", "setup.lock", MARKER)
CONFIG_ENV = "GAMEFACTORY_SETUP_CONFIG"
GONE = "(drive not connected?); if it has another path now: setup.py path --tool %s FOLDER"
# Written only where chmod fails, such as a Windows drive seen from WSL. Outside tools and pip
# set permissions and file times; this ignores exactly that failure for files on the same drive.
SHIM = '''import os

_drive = os.stat(__file__).st_dev


def _tolerate(real):
    def call(target, *args, **kwargs):
        try:
            return real(target, *args, **kwargs)
        except PermissionError:
            if os.stat(target).st_dev != _drive:
                raise

    return call


for _name in ("chmod", "fchmod", "utime"):
    if hasattr(os, _name):
        setattr(os, _name, _tolerate(getattr(os, _name)))
'''


class Refused(Exception):
    pass


class Unconfirmed(Exception):
    pass


# Files and settings

def config_file():
    if os.environ.get(CONFIG_ENV):
        return Path(os.environ[CONFIG_ENV])
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "gamefactory" / "tools.json"


def read_json(path, missing=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return missing
    except (OSError, ValueError) as error:
        raise Refused("cannot read %s: %s" % (path, error))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = path.with_name(path.name + ".new")
    new.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    os.replace(new, path)


def load_config():
    config = read_json(config_file(), {})
    for key in ("places", "installed", "python"):
        config.setdefault(key, {})
    return config


@contextlib.contextmanager
def settings(config):
    """Change the stored choices. They are read again under a lock and `config` is brought up to
    date, so that a run working at the same time keeps its own entries."""
    path = config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path.with_name(path.name + ".lock"), "a+") as handle:
        with contextlib.suppress(ImportError):  # Windows: no lock
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        config.clear()
        config.update(load_config())
        yield config
        write_json(path, config)


def load_tools(definitions, register):
    """Each tool definition with repository, commit and license taken from the source register."""
    data = read_json(definitions)
    sources = {s["id"]: s for s in read_json(register)["sources"]}
    for name, tool in data["tools"].items():
        source = sources.get(name)
        if not source:
            raise Refused(name + " is not in the source register " + str(register))
        tool.update(name=name, repository=source["repository"], commit=source["commit"],
                    license=source["license"], locks=Path(definitions).resolve().parent / "locks",
                    runners=Path(definitions).resolve().parent / "runners",
                    micromamba=data.get("micromamba", {}))
        for item in tool.get("weights", []):
            weights = sources.get(item["source"])
            if not weights:
                raise Refused(item["source"] + " is not in the source register " + str(register))
            item.update(repository=weights["repository"], commit=weights["commit"])
    return data["tools"]


# Folders

def is_link(path):
    """A symbolic link or, on Windows, a junction: anything that leads somewhere else."""
    path = str(path)
    try:
        return os.path.islink(path) or bool(os.readlink(path))
    except OSError:
        return False


def in_repository(path):
    return any((folder / ".git" / "HEAD").is_file() or (folder / ".git").is_file()
               for folder in [path, *path.parents])


def check_place(text):
    """A storage place as an absolute path. Large tools never go into a repository or onto /."""
    place = Path(text).expanduser().resolve()
    if place == Path(place.anchor):
        raise Refused("%s is the root of a drive; choose a folder on it" % place)
    if in_repository(place):
        raise Refused("%s lies in a Git repository; choose a folder outside" % place)
    if place.exists() and not place.is_dir():
        raise Refused("%s is not a folder" % place)
    return place


def marker_of(root, name):
    """The marker of a tool folder this setup made, None if the folder is absent or empty."""
    if not os.path.lexists(root):
        return None
    if is_link(root) or not root.is_dir():
        raise Refused("%s is a link or a file, not a tool folder; it is left alone" % root)
    if not any(root.iterdir()):
        return None
    path = root / MARKER
    marker = None if is_link(path) or not path.is_file() else read_json(path)
    if not isinstance(marker, dict) or marker.get("made_by") != MADE_BY or marker.get("tool") != name:
        raise Refused("%s was not made by this setup (no matching %s); it is left alone. If these are "
                      "your own files left after a removal, move your files away and repeat" % (root, MARKER))
    if root == Path.home() or (root / ".git").exists():
        raise Refused("%s is the home folder or a repository; it is left alone" % root)
    for entry in OURS:
        if is_link(root / entry):
            raise Refused("%s is a link; nothing behind it is touched" % (root / entry))
    return marker


def size_of(path):
    """Bytes used below a folder. Links are not followed and hard links count once."""
    paths = [os.path.join(folder, name) for folder, _, files in os.walk(path) for name in files]
    total, seen = 0, set()
    # On a Windows drive seen from WSL every look at a file takes milliseconds: ask for many at once.
    with concurrent.futures.ThreadPoolExecutor(32) as pool:
        for info in pool.map(os.lstat, paths):
            if not info.st_ino or (info.st_dev, info.st_ino) not in seen:
                seen.add((info.st_dev, info.st_ino))
                total += info.st_size
    return total


WAIT = "Installing can take several minutes, longer for large sets, and can run in the background."


def gb(number):
    return "%.2g GB" % number if number < 10 else "%.0f GB" % number


def free_gb(path):
    while not path.exists():
        path = path.parent
    return shutil.disk_usage(path).free / 1e9


def keeps_permissions(folder):
    with tempfile.NamedTemporaryFile(dir=folder) as probe:
        try:
            os.chmod(probe.name, 0o600)
            return True
        except OSError:
            return False


def add_shim(runtime):
    (runtime / "shim").mkdir(exist_ok=True)
    (runtime / "shim" / "sitecustomize.py").write_text(SHIM, encoding="utf-8")
    return str(runtime / "shim")


def make_executable(path):
    try:
        os.chmod(path, 0o755)
    except OSError:
        if not os.access(path, os.X_OK):
            raise


def clone(source, target, link):
    """Copy a tree without chmod. With `link`, files are hard linked where the drive can, so an
    update keeps large data without a second copy. Installers replace files and do not write
    into them, so the old version stays as it was."""
    done = {}
    for folder, folders, files in os.walk(source):
        here = Path(target) / os.path.relpath(folder, source)
        here.mkdir(parents=True, exist_ok=True)
        for name in folders + files:
            old, new = os.path.join(folder, name), here / name
            if name == MARKER:  # the caller writes it
                continue
            if is_link(old):
                if not os.path.lexists(new):
                    os.symlink(os.readlink(old), new)
                continue
            if name in folders:
                continue
            info = os.lstat(old)
            first = old if link else done.get((info.st_dev, info.st_ino))
            if os.path.lexists(new):
                new.unlink()
            try:
                if not first:
                    raise OSError("copy")
                os.link(first, new)
            except OSError:
                shutil.copyfile(old, new)
                if info.st_mode & 0o100:
                    make_executable(new)
            if info.st_ino:
                done[(info.st_dev, info.st_ino)] = new


def relocate(folder, old, new):
    """Rewrite absolute paths below `old` in the JSON files of a folder that was copied or moved."""
    def moved(value):
        if isinstance(value, str):
            if value == old or value.startswith((old + "/", old + os.sep)):
                return new + value[len(old):]
            return os.pathsep.join(map(moved, value.split(os.pathsep))) if os.pathsep in value else value
        if isinstance(value, list):
            return [moved(item) for item in value]
        if isinstance(value, dict):
            # The note of an unfinished move names the old place and stays.
            return {key: item if key == "moving_from" else moved(item) for key, item in value.items()}
        return value

    for path in Path(folder).rglob("*.json"):
        if path.is_file() and not is_link(path):
            try:
                value = json.loads(path.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if moved(value) != value:
                write_json(path, moved(value))


def built_in(record):
    """The tool folder the paths of a record were written for."""
    mark = os.sep + os.path.join("versions", record["version"]) + os.sep
    return next((value.split(mark)[0] for value in record["env"].values() if mark in value), None)


def settle(root, old):
    """Fit an installation that now lies at `root` and was built at `old`: its paths, and the shim
    where the drive keeps no permissions. It can be repeated; the marker loses the note of a move."""
    if old and old != str(root):
        relocate(root, old, str(root))
    marker = read_json(root / MARKER)
    record = marker["active"]
    if record and not keeps_permissions(root):
        shim = add_shim(root / "versions" / record["version"] / "runtime")
        search = record["env"].get("PYTHONPATH", "").split(os.pathsep)
        record["env"]["PYTHONPATH"] = os.pathsep.join([shim] + [p for p in search if p not in ("", shim)])
        write_json(root / MARKER, marker)


def forget_move(root):
    marker = read_json(root / MARKER)
    if marker.pop("moving_from", None):
        write_json(root / MARKER, marker)


def remove_ours(root):
    """Delete what this setup made. Anything else someone put into the tool folder stays."""
    for entry in OURS:
        path = root / entry
        if path.is_dir() and not is_link(path):
            shutil.rmtree(path)
        elif os.path.lexists(path):
            path.unlink()
    left = sorted(p.name for p in root.iterdir())
    if left:
        print("Kept, because the setup did not create it: %s in %s" % (", ".join(left), root))
    else:
        root.rmdir()


@contextlib.contextmanager
def locked(root):
    """One setup at a time per tool. The system drops the lock when the process ends."""
    with open(root / "setup.lock", "a+") as handle:
        try:
            import fcntl
        except ImportError:  # Windows: no lock, do not run two setups for one tool
            yield
            return
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Refused("another setup is working in " + str(root))
        yield


# Building one version of a tool

def run(command, env=None, cwd=None, quiet=False):
    """Run a program and show what it says; with `quiet`, show its last lines only if it fails."""
    print("+ " + " ".join(str(part) for part in command), flush=True)
    hide = dict(stdout=subprocess.PIPE, stderr=subprocess.STDOUT, errors="replace") if quiet else {}
    result = subprocess.run([str(part) for part in command], env=env, cwd=cwd, **hide)
    if result.returncode:
        if quiet:
            print("\n".join(result.stdout.splitlines()[-30:]))
        raise Refused("command failed with exit code %d: %s" % (result.returncode, command[0]))


def fetch_code(repository, commit, target, with_submodules=True):
    """The files of exactly one commit and of its submodules, without a Git folder. Git cannot
    create a repository on a drive without permissions, so it works in a temporary folder that is
    removed again."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    with tempfile.TemporaryDirectory() as temporary:
        repo, archive = os.path.join(temporary, "source.git"), os.path.join(temporary, "code.tar")
        run(["git", "init", "--quiet", "--bare", repo], env)
        run(["git", "-C", repo, "fetch", "--quiet", "--depth", "1", "--", repository, commit], env)
        run(["git", "-C", repo, "-c", "core.autocrlf=false", "-c", "core.eol=lf", "archive",
             "--format=tar", "--output", archive, commit], env)
        listing = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "-z", commit], env=env,
                                 capture_output=True, text=True, check=True).stdout
        submodules = [(row.split("\t", 1)[1], row.split()[2]) for row in listing.split("\0")
                      if row.startswith("160000 ")]
        shutil.rmtree(target, ignore_errors=True)
        target.mkdir(parents=True)
        with tarfile.open(archive) as tar:
            for member in tar:
                parts = Path(member.name).parts
                if Path(member.name).is_absolute() or ".." in parts:
                    raise Refused("unsafe path in the source: " + member.name)
                path = target.joinpath(*parts)
                if member.isdir():
                    path.mkdir(parents=True, exist_ok=True)
                elif member.isfile():
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(tar.extractfile(member).read())
                else:
                    raise Refused("the source holds a link or special file: " + member.name)
    if submodules and with_submodules:
        modules = configparser.ConfigParser(interpolation=None)
        modules.read(target / ".gitmodules", encoding="utf-8")
        urls = {modules[s]["path"]: modules[s]["url"] for s in modules.sections()}
        for path, pinned in submodules:  # the commit above fixes the commit of each submodule
            url = urls.get(path, "")
            if not url.startswith(repository.split("://")[0] + "://") or ".." in Path(path).parts:
                raise Refused("unexpected submodule: " + path + " " + url)
            fetch_code(url, pinned, target / path)


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def download(url, sha256, target):
    """Fetch a file and accept it only with its recorded checksum. A part that is already there is
    continued, so a broken connection costs no second download of gigabytes."""
    if target.is_file() and sha256_of(target) == sha256:
        return
    print("downloading " + url, flush=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    have = part.stat().st_size if part.is_file() else 0
    request = urllib.request.Request(url, headers={"Range": "bytes=%d-" % have} if have else {})
    length = 0  # of the whole file, as announced
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            resumed = response.getcode() == 206
            if response.headers.get("Content-Length"):
                length = int(response.headers["Content-Length"]) + (have if resumed else 0)
            with open(part, "ab" if resumed else "wb") as handle:
                shutil.copyfileobj(response, handle, 1 << 20)
    except urllib.error.HTTPError as error:
        if error.code != 416:  # 416: the part is already complete
            raise
    except http.client.HTTPException as error:
        raise Refused("the connection broke (%r): %s" % (error, url))
    if part.stat().st_size < length:
        raise Refused("the connection broke after %d of %d bytes: %s" % (part.stat().st_size, length, url))
    if sha256_of(part) != sha256:
        part.unlink()
        raise Refused("the download does not match its recorded checksum: " + url)
    os.replace(part, target)


def this_platform():
    machine = platform.machine().lower()
    return "%s-%s" % (sys.platform.rstrip("0123456789"), {"amd64": "x86_64"}.get(machine, machine))


def find_python(tool, wanted=None, minor=None, prefer=None):
    """(path, "3.x") of a Python the tool can run on: the one named, else the preferred one, this one
    or one on PATH, of the `minor` version its packages were built for. Only the user's command line,
    settings file and PATH name programs here, never the storage folder."""
    least = tuple(tool.get("python", [3, 9]))
    below = tuple(tool.get("python_below", [4, 0]))  # pinned packages exist for some versions only
    probe = "import sys%s; v = sys.version_info[:2]; print('%%d.%%d' %% v); sys.exit(not %r <= v < %r)" % (
        ", pip" if tool.get("pip") else "", least, below)
    if wanted or minor and not least <= tuple(map(int, minor.split("."))) < below:
        minor = None
    names = [wanted] if wanted else [prefer, sys.executable, minor and "python" + minor, "python3.12",
                                     "python3.13", "python3.11", "python3.10", "python3", "python"]
    for name in filter(None, names):
        path = shutil.which(name)
        if path:
            result = subprocess.run([path, "-c", probe], capture_output=True, text=True)
            if result.returncode == 0 and minor in (None, result.stdout.strip()):
                return path, result.stdout.strip()
    if minor:
        raise Refused("%s was built for Python %s, which was not found; install it, or name another "
                      "with 'setup.py install %s --python PATH' (the packages are then built again)"
                      % (tool["name"], minor, tool["name"]))
    raise Refused("%s needs Python %d.%d or newer%s%s; name one with --python"
                  % (tool["name"], *least, " and older than %d.%d" % below if "python_below" in tool else "",
                     " with pip" if tool.get("pip") else ""))


def built_for(root, record):
    """The Python minor version of an installation. Older records lack it: the file names of the
    compiled packages say it."""
    if record.get("python_version"):
        return record["python_version"]
    for _, _, files in os.walk(root / "versions" / record["version"] / "runtime" / "pylib"):
        for name in files:
            match = re.search(r"\.(?:cpython-|cp)3(\d+)-[\w-]+\.(?:so|pyd)$", name)
            if match:
                return "3." + match.group(1)


def needed_minor(tool, root, record):
    """The Python minor version the next run must use. A tool that only is copied, without packages
    or build steps, is tied to none."""
    if record and (tool.get("pip") or tool.get("steps")
                   or tool["variants"].get(record["variant"], {}).get("steps")):
        return built_for(root, record)


def conda_environment(tool, lock, target, cache, env):
    pin = tool["micromamba"].get(this_platform())
    binary = cache / ("micromamba-" + pin["sha256"][:12])
    download(pin["url"], pin["sha256"], binary)
    make_executable(binary)
    # Its own home, so that it writes nothing into the user's.
    env = dict(env, HOME=str(cache / "home"), USERPROFILE=str(cache / "home"),
               MAMBA_ROOT_PREFIX=str(cache / "mamba"), CONDA_PKGS_DIRS=str(cache / "mamba" / "pkgs"))
    (cache / "home").mkdir(exist_ok=True)
    run([binary, "create", "--yes", "--quiet", "--no-rc", "--prefix", target,
         "--file", tool["locks"] / lock], env, quiet=True)  # warns about permissions on some drives


def programs(tool, paths, env):
    """The programs a tool starts: found on PATH, or installed into the version's runtime folder."""
    found = {}
    for name, how in tool.get("programs", {}).items():
        if how.get("posix_only") and os.name == "nt":
            continue
        if "wheel" in how:
            matches = sorted((paths["runtime"] / "pylib").glob(how["wheel"]))
            if not matches:
                raise Refused(name + " is missing from the installed Python packages")
            make_executable(matches[0])
            found[name] = str(matches[0])
        elif this_platform() in how.get("conda", {}):
            # Always then, also if PATH has the program: steps take libraries from this environment.
            conda_environment(tool, how["conda"][this_platform()], paths["runtime"] / "conda",
                              paths["cache"], env)
            found[name] = str(paths["runtime"] / "conda" / "bin" / name)
        elif shutil.which(name):
            found[name] = shutil.which(name)
        else:
            raise Refused("install %s with your package manager, then repeat" % name)
    return found


def fill(text, values):
    return re.sub(r"\{(\w+)\}", lambda m: str(values[m.group(1)]), text)


def check_index(path):
    """A checked import: the library index lists files and every one of them is there."""
    files = (read_json(path, {}) or {}).get("files", [])
    missing = [f["path"] for f in files if not (path.parent / f["path"]).is_file()]
    if not files or missing:
        raise Refused("the import is incomplete: %d of %d files missing in %s"
                      % (len(missing), len(files), path.parent))


def parts_of(tool, variant, add):
    """The steps and environment of a variant, with those of single parts added to it."""
    chosen, more = tool["variants"][variant], tool["add"] if add else {}
    steps = tool.get("steps", []) + chosen.get("steps", []) + more.get("steps", [])
    return steps, {**tool.get("env", {}), **chosen.get("env", {}), **more.get("env", {})}


def from_runners(step):
    return step.get("copy", {}).get("from") == "{runners}"


def digest_of(tool, parts):
    text = json.dumps(parts, sort_keys=True)
    digest = hashlib.sha256(text.encode("utf-8"))
    for name in sorted(set(re.findall(r"[\w.-]+\.(?:txt|py)", text))):  # lock files and runners
        for folder in (tool["locks"], tool["runners"]):
            if (folder / name).is_file():
                digest.update((folder / name).read_bytes())
    return digest.hexdigest()


def fingerprints(tool, variant, add):
    """Two digests of a variant. The first changes when what lies on disk has to be built again, the
    second when only what the setup records for the tool changed. Sizes and descriptions count for
    neither."""
    steps, env = parts_of(tool, variant, add)
    built = {key: tool.get(key) for key in ("skill", "python", "pip", "needs", "programs", "submodules")}
    built["weights"] = [(w["file"], w["sha256"], w["to"]) for w in tool.get("weights", [])]
    built["steps"] = [step for step in steps if not from_runners(step)]
    built["add"] = add
    recorded = {"env": env, "runners": [step for step in steps if from_runners(step)]}
    return digest_of(tool, built), digest_of(tool, recorded)


def values_of(tool, vdir, cache, programs, add):
    """What the {placeholders} of a definition stand for."""
    values = {name: vdir / name for name in ("code", "runtime", "data")}
    values.update(cache=cache, locks=tool["locks"], runners=tool["runners"], add=",".join(add))
    values["skill"] = values["code"] / tool.get("skill", ".")
    values.update(programs)
    return values


def copy_files(step, values):
    source, goal = (Path(fill(step["copy"][key], values)) for key in ("from", "to"))
    goal.mkdir(parents=True, exist_ok=True)
    for name in step["copy"]["files"]:
        shutil.copyfile(source / name, goal / name)
        make_executable(goal / name)


def apply_settings(tool, root, record):
    """Bring the record of an installed version to the current definition, building nothing."""
    add = record.get("add", [])
    steps, env = parts_of(tool, record["variant"], add)
    values = values_of(tool, root / "versions" / record["version"], root / "cache",
                       record.get("programs", {}), add)
    for step in filter(from_runners, steps):
        copy_files(step, values)
    search = record["env"].get("PYTHONPATH")
    record["env"] = {key: fill(value, values) for key, value in env.items()}
    if search:
        record["env"]["PYTHONPATH"] = search
    record["settings"] = fingerprints(tool, record["variant"], add)[1]


def build(tool, root, variant, add, active, python, minor):
    """Make versions/<commit>-<variant> complete and return its record. The active version is not
    changed; its data is taken over as hard links."""
    definition, settings_digest = fingerprints(tool, variant, add)
    version = "%s-%s-%s-py%s" % (tool["commit"][:12], variant, definition[:6], minor)
    vdir = root / "versions" / version
    previous = root / "versions" / active["version"] if active else None
    if previous == vdir:  # the active version is damaged: build it again in place
        previous = None
    elif tool.get("rebuild_on_repeat") and vdir.exists():
        shutil.rmtree(vdir)
    paths = {name: vdir / name for name in ("code", "runtime", "data")}
    paths["cache"] = root / "cache"
    shutil.rmtree(paths["runtime"], ignore_errors=True)
    if is_link(paths["cache"] / "tmp"):
        raise Refused("%s is a link; nothing behind it is touched" % (paths["cache"] / "tmp"))
    shutil.rmtree(paths["cache"] / "tmp", ignore_errors=True)  # left by an interrupted run
    for path in [paths["runtime"], paths["data"], paths["cache"] / "tmp"]:
        path.mkdir(parents=True, exist_ok=True)
    fetch_code(tool["repository"], tool["commit"], paths["code"], tool.get("submodules", True))
    if previous and (previous / "data").is_dir():
        clone(previous / "data", paths["data"], link=True)
        if built_for(root, active) not in (None, minor):  # its packages do not load: build them again
            for packages in list(paths["data"].rglob("pylib")):
                shutil.rmtree(packages)
        relocate(paths["data"], str(previous), str(vdir))

    cache = paths["cache"]
    env = dict(os.environ, TMPDIR=str(cache / "tmp"), TMP=str(cache / "tmp"), TEMP=str(cache / "tmp"),
               XDG_CACHE_HOME=str(cache / "xdg"), PIP_CACHE_DIR=str(cache / "pip"),
               PIP_DISABLE_PIP_VERSION_CHECK="1", PYTHONDONTWRITEBYTECODE="1")
    search = []
    if not keeps_permissions(paths["runtime"]):
        search.append(add_shim(paths["runtime"]))
    if tool.get("pip"):
        search.append(str(paths["runtime"] / "pylib"))
    env["PYTHONPATH"] = os.pathsep.join(search)

    absent = [name for name in tool.get("needs", []) if not shutil.which(name)]
    if absent:
        raise Refused("install %s with your package manager, then repeat" % ", ".join(absent))
    for item in tool.get("weights", []):
        download("%s/resolve/%s/%s" % (item["repository"], item["commit"], item["file"]),
                 item["sha256"], paths["data"] / item["to"] / item["file"])

    values = values_of(tool, vdir, paths["cache"], {}, add)
    # Python also loads modules from the folder it is started in: use a private, empty one, never the
    # storage place. It is removed again.
    scratch = tempfile.TemporaryDirectory()
    empty = os.path.join(scratch.name, "empty")
    os.mkdir(empty)
    for requirements in tool.get("pip", []):
        run([python, "-m", "pip", "install", "--quiet", "--upgrade", "--only-binary", ":all:",
             "--require-hashes", "--target", paths["runtime"] / "pylib",
             "--requirement", fill(requirements, values)], env, cwd=empty)
    found = {name: str(program) for name, program in programs(tool, paths, env).items()}
    values.update(found)

    steps, settings_env = parts_of(tool, variant, add)
    tool_env = {key: fill(value, values) for key, value in settings_env.items()}
    env.update(tool_env)
    once = {}
    # A build folder for programs compiled from source. Build tools set permissions, which some
    # drives cannot, so it lies in the system's temporary folder.
    values["temp"] = os.path.join(scratch.name, "build")
    os.mkdir(values["temp"])
    for number, step in enumerate(steps):
        key = None
        if step.get("platform", this_platform()) != this_platform():
            continue
        if "once" in step:  # skip data that the previous version already holds
            file, pattern = step["once"]
            match = re.search(pattern, Path(fill(file, values)).read_text(encoding="utf-8"))
            key = match and match.group(1)
            once[str(number)] = key
        if key and previous and active.get("once", {}).get(str(number)) == key:
            pass
        elif "run" in step:  # a Python script of the tool
            arguments = step["run"] + (step.get("posix_args", []) if os.name != "nt" else [])
            run([python, *(fill(a, values) for a in arguments)], env, cwd=empty)
        elif "exec" in step:  # a program, such as a compiler's driver
            run([fill(a, values) for a in step["exec"]], env, cwd=empty, quiet=True)
        elif "copy" in step:  # files out of the build folder
            copy_files(step, values)
        if "index" in step:
            check_index(Path(fill(step["index"], values)))
        if "keys" in step:
            file, keys = step["keys"]
            absent = [k for k in keys if k not in read_json(fill(file, values), {})]
            if absent:
                raise Refused("the tool's setup left out: " + ", ".join(absent))
        if "discard" in step:
            doomed = Path(fill(step["discard"], values))
            if root.resolve() not in doomed.resolve().parents:  # also through ".." and links
                raise Refused("only folders inside the tool folder are discarded: " + str(doomed))
            shutil.rmtree(doomed, ignore_errors=True)
    if "check" in tool:
        run([python, *(fill(a, values) for a in tool["check"])], env, cwd=empty)
    scratch.cleanup()
    shutil.rmtree(cache / "tmp", ignore_errors=True)
    if search:
        tool_env["PYTHONPATH"] = os.pathsep.join(search)
    return {"version": version, "commit": tool["commit"], "variant": variant, "python_version": minor,
            "definition": definition, "settings": settings_digest, "add": add, "programs": found,
            "env": tool_env, "once": once}


# Commands

def storage_of(config, name):
    return config["installed"].get(name) or config["places"].get(name) or config.get("storage")


def installed(config, tool):
    """(tool folder, marker) of a tool; both None when no storage place is chosen."""
    place = storage_of(config, tool["name"])
    if not place:
        return None, None
    root = Path(place) / tool["name"]
    return root, marker_of(root, tool["name"])


def complete(root, record):
    """Whether what the record needs is on disk; a half-deleted installation does not count."""
    if not record or record.get("incomplete"):
        return False
    version = root / "versions" / record["version"]
    return (all((version / name).is_dir() for name in ("code", "runtime", "data"))
            and all(os.path.exists(program) for program in record.get("programs", {}).values()))


def current(tool, record):
    """(what is built, what is recorded) each as the register and the definitions describe it now."""
    built, recorded = fingerprints(tool, record["variant"], record.get("add", []))
    return ((record["commit"], record.get("definition")) == (tool["commit"], built),
            record.get("settings") == recorded)


def added(tool, variant, record, asked):
    """The single parts a variant is to hold: those it has and those now asked for."""
    takes = variant in tool.get("add", {}).get("variants", [])
    names = set(filter(None, (asked or "").split(",")))
    if names and not takes:
        raise Refused("%s takes single parts only in: %s"
                      % (tool["name"], ", ".join(tool.get("add", {}).get("variants", [])) or "no variant"))
    for name in names:
        if not re.fullmatch(r"[a-z0-9_]+", name):
            raise Refused("not a name of a part: " + name)
    return sorted(names | set((record or {}).get("add", []))) if takes else []


def confirm(args, what):
    if not args.yes:
        raise Unconfirmed("Nothing was done. To %s, repeat with --yes." % what)


def sizes(variant):
    return "download %s, on disk %s, needed while installing %s (%s)" % (
        gb(variant["download_gb"]), gb(variant["disk_gb"]), gb(variant["peak_gb"]), variant["basis"])


def offer(tool):
    print("%s: %s" % (tool["name"], tool["purpose"]))
    print("  license: %s; also installs: %s" % (tool["license"], tool.get("also", "nothing")))
    for name, variant in tool["variants"].items():
        default = " (default)" if name == tool["default"] else ""
        print("  %s%s: %s; %s" % (name, default, variant["about"], sizes(variant)))
    if "add" in tool:
        print("  single parts for %s (--add NAME): %s" % (", ".join(tool["add"]["variants"]), tool["add"]["about"]))


def recorded_size(root, marker):
    """The size counted at the last install; counted again only if none was recorded."""
    size = (marker.get("active") or {}).get("size_gb")
    return size if size is not None else size_of(root) / 1e9


def count_size(root, marker):
    marker["active"]["size_gb"] = round(size_of(root) / 1e9, 4)
    write_json(root / MARKER, marker)
    return marker["active"]["size_gb"]


def cmd_list(args, tools, config):
    for tool in tools.values():
        offer(tool)
        place = storage_of(config, tool["name"])
        if not place:
            print("  storage: not chosen (setup.py path FOLDER)\n  installed: no")
            continue
        print("  storage: %s (free %s)" % (place, gb(free_gb(Path(place)))))
        try:
            root, marker = installed(config, tool)
        except Refused as error:
            print("  installed: unknown, " + str(error))
            continue
        record = marker and marker.get("active")
        if not record or not complete(root, record):
            missing = tool["name"] in config["installed"] and not root.exists()
            print("  installed: " + ("recorded, but the folder is not there " + GONE % tool["name"]
                                     if missing else "unfinished, repeat the install" if marker else "no"))
            continue
        size = record.get("size_gb")
        if args.measure:
            try:
                with locked(root):  # read again: an update may have finished since
                    marker = installed(config, tool)[1]
                    record = marker["active"]
                    size = count_size(root, marker)
            except Refused as error:
                print("  size not counted again: %s" % error)
        parts = ", plus " + ",".join(record["add"]) if record.get("add") else ""
        print("  installed: %s%s, version %s, %s at %s"
              % (record["variant"], parts, record["commit"][:10],
                 "size not counted (list --measure)" if size is None else gb(size), root))
        built, recorded = current(tool, record)
        if not built:
            print("  the register or the definition of this tool changed: setup.py update " + tool["name"])
        elif not recorded:
            print("  settings of this tool changed, nothing to download: setup.py update " + tool["name"])
    print("Sizes of installed tools are those counted at install (list --measure counts again).")
    print(WAIT)


def cmd_path(args, tools, config):
    if args.tool and args.tool not in tools:
        raise Refused("unknown tool: " + args.tool)
    if not args.folder:
        print("settings file: %s" % config_file())
        print("general storage place: %s" % (config.get("storage") or "not chosen"))
        for name in tools:
            print("  %s: %s" % (name, storage_of(config, name) or "not chosen"))
        return
    place = check_place(args.folder)
    recorded = config["installed"].get(args.tool) if args.tool else None
    changes = args.tool and recorded != str(place)
    if changes and recorded and (Path(recorded) / args.tool / MARKER).is_file():
        raise Refused("%s is installed elsewhere; use: setup.py move %s %s"
                      % (args.tool, args.tool, place))
    if not place.exists():
        if not place.parent.is_dir():
            raise Refused("%s does not exist (drive not connected?)" % place.parent)
        place.mkdir()
    there = marker_of(place / args.tool, args.tool) if changes else None
    found = there and not there.get("partial") and there.get("active")
    if found:  # the drive or folder has another path now
        settle(place / args.tool, str(Path(recorded) / args.tool) if recorded else built_in(found))
        forget_move(place / args.tool)
        print("Found the installation in %s. It is used from now on; its paths were fitted." % (place / args.tool))
    elif changes and recorded:
        print("The installation recorded in %s cannot be reached, and %s holds no copy of it. It is "
              "forgotten; nothing is deleted. Install it again with: setup.py install %s"
              % (recorded, place, args.tool))
    with settings(config):
        if args.tool:
            config["places"][args.tool] = str(place)
            if found:
                config["installed"][args.tool] = str(place)
            elif changes:
                config["installed"].pop(args.tool, None)
                config["python"].pop(args.tool, None)
        else:
            config["storage"] = str(place)
    print("Storage place for %s: %s (free %s)" % (args.tool or "all tools", place, gb(free_gb(place))))
    if not keeps_permissions(place):
        print("This drive keeps no Linux permissions (a Windows drive in WSL, for example). The setup "
              "handles that; everything still goes into this folder.")


def cmd_install(args, tools, config, update=False):
    tool = tools[args.tool]
    place = storage_of(config, tool["name"])
    if not place:
        raise Refused("no storage place chosen, so nothing is installed. Choose one for all tools with "
                      "'setup.py path FOLDER' or for this one with 'setup.py path --tool %s FOLDER'."
                      % tool["name"])
    place = check_place(place)
    if not place.is_dir():
        raise Refused("the storage place %s is not there %s" % (place, GONE % tool["name"]))
    root, marker = installed(config, tool)
    record = (marker or {}).get("active")
    if update and not record:
        raise Refused(tool["name"] + " is not installed")
    variant = (getattr(args, "variant", None) or (record or {}).get("variant") or tool["default"])
    if variant not in tool["variants"]:
        raise Refused("%s has no variant '%s' (there are: %s)"
                      % (tool["name"], variant, ", ".join(tool["variants"])))
    if this_platform() not in tool.get("platforms", [this_platform()]):
        raise Refused("%s is only set up for %s so far" % (tool["name"], " and ".join(tool["platforms"])))
    add = added(tool, variant, record, getattr(args, "add", None))
    minor = needed_minor(tool, root, record)
    python, version = find_python(tool, args.python, minor, config["python"].get(tool["name"]))
    whole = complete(root, record)
    if whole and (record["variant"], record.get("add", [])) == (variant, add):
        built, recorded = current(tool, record)
        if built and minor in (None, version):
            if not recorded:
                print("%s: only its settings changed; nothing is downloaded or built." % tool["name"])
                confirm(args, "update" if update else "install")
                with locked(root):
                    apply_settings(tool, root, record)
                    write_json(root / MARKER, marker)
            if (config["installed"].get(tool["name"]), config["python"].get(tool["name"])) != (str(place), python):
                with settings(config):
                    config["installed"][tool["name"]] = str(place)
                    config["python"][tool["name"]] = python
            print("%s is up to date: %s, version %s at %s.%s"
                  % (tool["name"], variant, tool["commit"][:10], root, " Nothing to do." if recorded else ""))
            if update:
                print("New upstream versions are only reported by tools/check_sources.py.")
            return
    chosen, free = tool["variants"][variant], free_gb(place)
    more = sum(tool["add"]["gb"].get(name, tool["add"]["gb"]["each"]) for name in add) if add else 0
    print("%s %s (%s): %s" % ("Update" if update else "Install", tool["name"], variant, tool["purpose"]))
    print("  license: %s; also installs: %s" % (tool["license"], tool.get("also", "nothing")))
    print("  source: %s at %s%s" % (tool["repository"], tool["commit"][:10],
                                    ", installed now: " + record["commit"][:10] if record else ""))
    print("  size: " + sizes(chosen))
    if add:
        print("  plus the parts %s: up to about %s more" % (",".join(add), gb(more)))
    print("  target: %s (free %s); downloads and caches stay there" % (root, gb(free)))
    if minor not in (None, version):
        print("  the Python packages are built again for Python %s (now %s)" % (version, minor))
    if record and chosen["disk_gb"] < tool["variants"].get(record["variant"], chosen)["disk_gb"]:
        print("  the data of '%s' stays on disk; for a smaller folder, remove the tool and install it again"
              % record["variant"])
    print("  " + WAIT)
    need = chosen["peak_gb"] + more
    if free < need and marker:
        need -= size_of(root) / 1e9  # what lies there already is used again
    if free < need:
        raise Refused("not enough space: %s more needed, %s free" % (gb(need), gb(free)))
    confirm(args, "update" if update else "install")
    root.mkdir(exist_ok=True)
    marker = marker or {"made_by": MADE_BY, "tool": tool["name"], "active": None}
    write_json(root / MARKER, marker)
    with settings(config):
        config["installed"][tool["name"]] = str(place)
        config["python"][tool["name"]] = python
    with locked(root):
        previous = marker["active"]
        if previous and not whole:  # damaged: run every step again, and do not count it until that worked
            previous = marker["active"] = dict(previous, once={}, incomplete=True)
            write_json(root / MARKER, marker)
        try:
            record = build(tool, root, variant, add, previous, python, version)
        except (Refused, OSError, KeyboardInterrupt) as error:
            old = marker["active"]
            raise Refused("%s\n%s Repeat the command to continue; downloaded files are kept."
                          % (str(error) or "stopped",
                             "The installed version %s stays in use." % old["commit"][:10]
                             if old and not old.get("incomplete")
                             else "%s is not installed yet." % tool["name"]))
        marker["active"] = record
        if marker.pop("partial", None):  # a new installation where a copy had stopped half way
            marker.pop("moving_from", None)
        write_json(root / MARKER, marker)
        for other in (root / "versions").iterdir():
            if other.name != record["version"] and not is_link(other):
                shutil.rmtree(other, ignore_errors=True)
        size = count_size(root, marker)
    print("Ready: %s, %s at %s. See: setup.py where %s" % (tool["name"], gb(size), root, tool["name"]))


def cmd_update(args, tools, config):
    args.variant = None
    cmd_install(args, tools, config, update=True)


def cmd_remove(args, tools, config):
    tool = tools[args.tool]
    root, marker = installed(config, tool)
    if not marker:
        if root and tool["name"] in config["installed"] and not root.parent.is_dir():
            raise Refused("%s is not there %s" % (root.parent, GONE % tool["name"]))
        print(tool["name"] + " is not installed. Nothing to remove.")
        return
    print("Remove %s: %s, %s" % (tool["name"], root, gb(recorded_size(root, marker))))
    confirm(args, "remove it")
    with locked(root):  # only to see that nobody else works there: a Windows drive cannot
        pass            # delete or rename a folder while a file in it is open
    write_json(root / MARKER, dict(marker, active=None))  # an interrupted removal is not installed
    remove_ours(root)
    with settings(config):
        config["installed"].pop(tool["name"], None)
        config["python"].pop(tool["name"], None)
    print("Removed.")


def cmd_move(args, tools, config):
    """Every state an interruption can leave is finished by repeating the command: the target notes
    where it comes from until all is done, and the settings change as soon as the files are there."""
    tool = tools[args.tool]
    name = tool["name"]
    root, marker = installed(config, tool)
    place = check_place(args.folder)
    target = place / name
    there = marker_of(target, name) if root else None
    origin = (there or {}).get("moving_from")
    resume = bool(origin) and (target == root or origin == str(root))
    if not resume:
        if not marker:
            if name in config["installed"] and not root.exists():
                raise Refused("%s is not there %s" % (root, GONE % name))
            raise Refused(name + " is not installed")
        if target == root:
            print("%s is already at %s. Nothing to do." % (name, root))
            return
        if root in place.parents or place == root:
            raise Refused("the new place lies inside the tool folder")
        if not place.is_dir() and not place.parent.is_dir():
            raise Refused("%s does not exist (drive not connected?)" % place.parent)
        if there:
            raise Refused("%s already holds an installation of %s" % (target, name))
    old = Path(origin) if resume else root
    there_already = resume and (target == root or not (old / MARKER).is_file())
    if there_already and there.get("partial"):
        raise Refused("%s is not there (drive not connected?) and the copy in %s is not whole" % (old, target))
    place_exists = place if place.is_dir() else place.parent
    same_drive = not resume and os.stat(place_exists).st_dev == os.stat(root).st_dev
    copy = not same_drive and not there_already
    # Only a copy to another drive needs room, and it takes far longer than counting the files.
    size, free = size_of(old) / 1e9 if copy else recorded_size(target if there_already else old,
                                                              there if there_already else marker), free_gb(place)
    print("%s %s: %s (%s) to %s (free %s)"
          % ("Finish the move of" if resume else "Move", name, old, gb(size), target, gb(free)))
    need = size - (size_of(target) / 1e9 if copy and resume else 0)
    if copy and free < need:
        raise Refused("not enough space: %s needed, %s free" % (gb(need), gb(free)))
    confirm(args, "move it")
    place.mkdir(exist_ok=True)
    if not there_already:
        with locked(old):  # as in remove: released before the folder is renamed
            pass
    if same_drive:
        write_json(old / MARKER, dict(marker, moving_from=str(old)))
        if target.exists():
            target.rmdir()
        os.rename(old, target)
    elif copy:
        target.mkdir(exist_ok=True)
        half = marker["active"] and dict(marker["active"], incomplete=True)  # until the copy is whole
        write_json(target / MARKER, dict(marker, active=half, moving_from=str(old), partial=True))
        clone(old, target, link=False)
        write_json(target / MARKER, dict(read_json(old / MARKER), moving_from=str(old)))
    with settings(config):
        config["installed"][name] = str(place)
        config["places"][name] = str(place)
    settle(target, str(old))
    if old != target and (old / MARKER).is_file():
        marker_of(old, name)  # only a folder of this setup, without links
        remove_ours(old)
    forget_move(target)
    print("Moved. See: setup.py where " + name)


def cmd_where(args, tools, config):
    tool = tools[args.tool]
    try:
        root, marker = installed(config, tool)
    except Refused as error:  # for example files of your own left behind after a removal
        root, marker = None, None
        print(error)
    record = (marker or {}).get("active")
    if not record or not complete(root, record):
        if root and tool["name"] in config["installed"] and not root.exists():
            print("%s is recorded at %s, but the folder is not there %s" % (tool["name"], root, GONE % tool["name"]))
        else:
            if tool.get("small"):
                print("%s is not installed. Fetch this small guide: setup.py get %s" % (tool["name"], tool["name"]))
                return 1
            print(tool["name"] + " is not installed. Offer it with its size; never install unasked.")
        offer(tool)
        print(WAIT)
        print("Install after consent: setup.py install %s --yes (the default is the smallest set)"
              % tool["name"])
        return 1
    if marker.get("moving_from") not in (None, str(root)):
        print("A move was not finished. Repeat: setup.py move %s %s --yes" % (tool["name"], root.parent))
    code = root / "versions" / record["version"] / "code"
    parts = ", plus " + ",".join(record["add"]) if record.get("add") else ""
    print("%s: %s%s, version %s" % (tool["name"], record["variant"], parts, record["commit"][:10]))
    print("folder: %s" % root)
    if tool.get("skill"):  # "read" marks a folder that holds many skills
        print("%s: %s (read %s there)" % ("skills" if "read" in tool else "skill", code / tool["skill"],
                                          tool.get("read", "SKILL.md")))
    else:
        print("code: %s (read README.md there)" % code)
    try:
        print("python: %s" % find_python(tool, None, needed_minor(tool, root, record), config["python"].get(tool["name"]))[0])
    except Refused as error:
        print("python: %s" % error)
    if record["env"]:
        print("set these environment variables for its scripts:")
    for key, value in record["env"].items():
        print("  %s=%s" % (key, value))


def cmd_get(args, tools, config):
    """Small guides are text only and pinned, so they are fetched when needed. The rest needs consent."""
    tool = tools[args.tool]
    root, marker = installed(config, tool)
    if tool.get("small") and not complete(root, (marker or {}).get("active")):
        if not storage_of(config, tool["name"]):
            base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
            place = check_place(Path(base) / "gamefactory")
            place.mkdir(parents=True, exist_ok=True)
            with settings(config):
                config["places"][tool["name"]] = str(place)
        args.yes, args.python = True, None
        cmd_install(args, tools, config)
    return cmd_where(args, tools, config)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="setup.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--definitions", type=Path, default=ROOT / "tools/tools.json")
    parser.add_argument("--register", type=Path, default=ROOT / "sources.json")
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, function, help, tool=True, yes=False):
        command = commands.add_parser(name, help=help, description=help)
        command.set_defaults(function=function)
        if tool:
            command.add_argument("tool")
        if yes:
            command.add_argument("--yes", action="store_true", help="the user has agreed: do it")
        return command

    listing = add("list", cmd_list, "show the tools, their sizes and where they are", tool=False)
    listing.add_argument("--measure", action="store_true",
                         help="count the installed files again (takes a while)")
    path = add("path", cmd_path, "show or choose the storage place", tool=False)
    path.add_argument("folder", nargs="?")
    path.add_argument("--tool", help="choose a place for this tool only, or give the new path of its drive or folder")
    install = add("install", cmd_install, "install a tool or another variant of it", yes=True)
    install.add_argument("--variant")
    install.add_argument("--add", help="single parts on top of a small variant, comma-separated (see list)")
    update = add("update", cmd_update, "move to the version now recorded in the register", yes=True)
    for command in (install, update):
        command.add_argument("--python", help="the Python the tool runs on")
    add("move", cmd_move, "move a tool to another storage place", yes=True).add_argument("folder")
    add("remove", cmd_remove, "delete a tool the setup installed", yes=True)
    add("where", cmd_where, "show how to use an installed tool")
    add("get", cmd_get, "like where, but fetches a small guide first if it is missing")
    args = parser.parse_args(argv)
    try:
        tools = load_tools(args.definitions, args.register)
        if getattr(args, "tool", None) and args.command != "path" and args.tool not in tools:
            raise Refused("unknown tool: %s (there are: %s)" % (args.tool, ", ".join(tools)))
        return args.function(args, tools, load_config()) or 0
    except Unconfirmed as message:
        print(message)
        return 3
    except (Refused, OSError) as error:
        print("setup: %s" % error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

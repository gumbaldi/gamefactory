"""Run a foreground job in scoped storage. Use --keep for work that must outlive it."""
import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tempfile


MARKER = ".gamefactory-work.json"


def configured_storage():
    """Use the general storage setting from Gamefactory setup, never a tool installation."""
    if os.environ.get("GAMEFACTORY_STORAGE"):
        return os.environ["GAMEFACTORY_STORAGE"]
    config = os.environ.get("GAMEFACTORY_SETUP_CONFIG")
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    path = Path(config) if config else Path(base) / "gamefactory" / "tools.json"
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    if not isinstance(settings, dict) or not isinstance(settings.get("storage", ""), str):
        raise ValueError(f"Invalid storage setting in {path}")
    return settings.get("storage")


def task_parent(storage, game, create=True):
    label(game)
    root = Path(storage).expanduser()
    if not root.is_absolute() or not root.is_dir():
        raise ValueError(f"Storage unavailable: {root}")
    root = root.resolve(strict=True)
    if root == root.parent:
        raise ValueError("Choose a storage directory below the drive root")
    for name in ("work", game):
        child = root / name
        if child.is_symlink() or child.resolve().parent != root:
            raise ValueError(f"Unexpected link in workspace: {child}")
        if create:
            child.mkdir(exist_ok=True, mode=0o700)
        root = child
    return root


def label(value):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", value):
        raise argparse.ArgumentTypeError("Use a short identifier with letters, digits, - or _")
    return value


def private_folder(folder):
    if os.name != "posix":
        return True  # Access is controlled by the storage ACL.
    info = Path(folder).stat()
    return info.st_uid == os.getuid() and not info.st_mode & 0o077


def temporary_directory(task, private=False):
    """For helpers run directly or inside an existing job. Never place private audio on an open mount."""
    parent = os.environ.get("GAMEFACTORY_SCRATCH")
    if not parent:
        storage = configured_storage()
        if storage:
            game = re.sub("[^A-Za-z0-9_-]", "-", Path.cwd().name).lstrip("-_")[:64]
            parent = task_parent(storage, game or "shared")
    prefix = f"gf-{label(task)}-"
    temp = tempfile.TemporaryDirectory(dir=parent, prefix=prefix)
    if private and not private_folder(temp.name):
        temp.cleanup()
        if Path("/dev/shm").is_dir():
            temp = tempfile.TemporaryDirectory(dir="/dev/shm", prefix=prefix)
            if private_folder(temp.name):
                return temp
            temp.cleanup()
        raise ValueError("Choose private storage for this job")
    return temp


def job_environment(folder, work):
    """Route disposable output only. Leave installed models, tools, settings and credentials alone."""
    cache = Path(folder) / "cache"
    env = dict(os.environ, TMPDIR=folder, TEMP=folder, TMP=folder,
               GAMEFACTORY_SCRATCH=folder, GAMEFACTORY_WORK=str(work),
               PYTHONDONTWRITEBYTECODE="1", PIP_CACHE_DIR=str(cache / "pip"),
               NUMBA_CACHE_DIR=str(cache / "numba"), MPLCONFIGDIR=str(cache / "matplotlib"),
               npm_config_cache=str(cache / "npm"), RUFF_CACHE_DIR=str(cache / "ruff"),
               MYPY_CACHE_DIR=str(cache / "mypy"))
    return env


def terminate(signum, frame):
    # Unwind the foreground process and directory contexts on ordinary cancellation.
    raise SystemExit(128 + signum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--storage", help="project storage root, overriding general storage")
    mode.add_argument("--local", action="store_true", help="use system temp for a local-only job")
    parser.add_argument("--keep", action="store_true", help="keep GAMEFACTORY_WORK and print its path")
    parser.add_argument("--until", help="what must happen before retained work can be removed")
    parser.add_argument("--private", action="store_true", help="require owner-only directory permissions on POSIX")
    parser.add_argument("game", type=label)
    parser.add_argument("task", type=label)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.local and args.keep:
        parser.error("Choose storage for retained work")
    if args.until and not args.keep:
        parser.error("--until needs --keep")
    if not args.command and not args.keep:
        parser.error("Supply a foreground command after the task")
    storage = None if args.local else args.storage or configured_storage()
    if not storage and not args.local:
        parser.error("No storage chosen. Supply --storage or use --local for a small job")
    parent = task_parent(storage, args.game) if storage else None
    prefix = f"gf-{args.game}-{args.task}-"
    with ExitStack() as stack:
        if args.keep:
            work = Path(tempfile.mkdtemp(dir=parent, prefix=prefix))
        else:
            work = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=parent, prefix=prefix)))
        if args.private and not private_folder(work):
            if args.keep:
                work.rmdir()
            parser.error("Choose storage with private permissions")
        marker = work / MARKER
        record = dict(game=args.game, task=args.task, host=socket.gethostname(), pid=os.getpid(),
                      until=args.until, state="running" if args.command else "kept")
        marker.write_text(json.dumps(record), encoding="utf-8")
        if args.keep:
            print(work, flush=True)
        if not args.command:
            return 0
        result = None
        try:
            folder = stack.enter_context(tempfile.TemporaryDirectory(dir=work, prefix="tmp-")) if args.keep else str(work)
            print(f"Disposable directory: {folder}", file=sys.stderr, flush=True)
            result = subprocess.run(args.command, env=job_environment(folder, work)).returncode
            return result
        finally:
            if args.keep:
                record["state"] = "finished" if result == 0 else "failed"
                # Replace the marker without following a link left by a child process.
                with tempfile.NamedTemporaryFile(mode="w", dir=work, delete=False) as out:
                    json.dump(record, out)
                os.replace(out.name, marker)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate)
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"Temporary job failed: {error}")

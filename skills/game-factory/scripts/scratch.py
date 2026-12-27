"""Run one foreground job with disposable temporary storage. Keep results outside it."""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile


def configured_storage():
    """Use the general storage setting from Gamefactory setup, never a tool installation."""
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


def task_parent(storage, game):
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
        child.mkdir(exist_ok=True, mode=0o700)
        root = child
    return root


def label(value):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", value):
        raise argparse.ArgumentTypeError("Use a short identifier with letters, digits, - or _")
    return value


def terminate(signum, frame):
    # Unwind the foreground process and directory contexts on ordinary cancellation.
    raise SystemExit(128 + signum)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--storage", help="project storage root, overriding general storage")
    mode.add_argument("--local", action="store_true", help="use system temp for a local-only job")
    parser.add_argument("game", type=label)
    parser.add_argument("task", type=label)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command:
        parser.error("Supply a foreground command after the task")
    storage = None if args.local else args.storage or configured_storage()
    if not storage and not args.local:
        parser.error("No storage chosen. Supply --storage or use --local for a small job")
    parent = task_parent(storage, args.game) if storage else None
    prefix = f"gf-{args.game}-{args.task}-"
    with tempfile.TemporaryDirectory(dir=parent, prefix=prefix) as folder:
        print(f"Disposable directory: {folder}", file=sys.stderr, flush=True)
        env = dict(os.environ, TMPDIR=folder, TEMP=folder, TMP=folder, GAMEFACTORY_SCRATCH=folder)
        return subprocess.run(args.command, env=env).returncode


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate)
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(f"Temporary job failed: {error}")
